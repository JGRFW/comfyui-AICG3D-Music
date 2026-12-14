# -*- coding: utf-8 -*-
"""音乐引擎：模型加载 → 条件编码 → 空 latent → 采样 → 音频解码。

自动识别三类 ACE 系模型：
- ACE-Step 1.0        （TextEncodeAceStepAudio 同款接口）
- ACE-Step 1.5        （带 bpm / 调性 / 语言 / 音频语义码）
- ACE Music 系列      （新版 ComfyUI 的 AceMusicFlash 节点，存在时自动衔接）
"""

import math
import os

import torch

import comfy.model_management
import comfy.sample
import comfy.samplers
import comfy.sd
import comfy.utils
import folder_paths

try:
    import node_helpers
except Exception:  # 老版本 ComfyUI 没有该模块时自行兜底
    node_helpers = None

_MODELS = {}
_FAMILY_NAMES = {"ace": "ACE-Step 1.0", "ace15": "ACE-Step 1.5", "ace_music": "ACE Music 系列"}


# ------------------------------------------------------------------ 模型
def checkpoint_list():
    try:
        return folder_paths.get_filename_list("checkpoints")
    except Exception:
        return []


def _ckpt_path(name):
    p = folder_paths.get_full_path("checkpoints", name)
    if not p or not os.path.isfile(p):
        raise RuntimeError(f"找不到模型文件：{name}（请放到 models/checkpoints 下）")
    return p


def load_model(name, force=False):
    path = _ckpt_path(name)
    key = (path, os.path.getmtime(path))
    if not force and key in _MODELS:
        return _MODELS[key]

    comfy.model_management.throw_exception_if_processing_interrupted()
    try:
        embeddings = folder_paths.get_folder_paths("embeddings")
    except Exception:
        embeddings = None

    try:
        model, clip, vae, _ = comfy.sd.load_checkpoint_guess_config(
            path, output_vae=True, output_clip=True, embedding_directory=embeddings)
    except Exception as e:
        raise RuntimeError(
            f"模型加载失败：{name}\n原因：{e}\n"
            "提示：ACE Music v1 等新架构需要较新的 ComfyUI 内核，"
            "当前内核若不支持请升级 ComfyUI 后再试。")

    if model is None or vae is None:
        raise RuntimeError(
            f"无法识别模型结构：{name}\n"
            "请确认这是 ACE 系（ACE-Step / ACE Music）的整合 checkpoint。")

    for old in list(_MODELS):
        if old != key:
            _MODELS.pop(old, None)
    _MODELS[key] = (model, clip, vae)
    return model, clip, vae


def detect_family(model, clip):
    # model.model.model_config 可能是对象也可能是 dict，两种都取，别直接 .get
    mc = getattr(getattr(model, "model", None), "model_config", None)
    if mc is None:
        mc = {}
    audio_model = str(getattr(mc, "audio_model", "") or "").lower()
    if not audio_model and isinstance(mc, dict):
        audio_model = str(mc.get("audio_model", "") or "").lower()
    if audio_model == "ace":
        return "ace"
    if audio_model in ("ace1.5", "ace15"):
        return "ace15"
    if "music" in audio_model:
        return "ace_music"

    te = getattr(clip, "cond_stage_model", None)
    te_name = type(te).__name__.lower() if te is not None else ""
    if hasattr(te, "qwen3_06b") or "ace15" in te_name:
        return "ace15"
    if "acet5" in te_name:
        return "ace"
    return "unknown"


def family_label(family):
    return _FAMILY_NAMES.get(family, "未知架构")


# ------------------------------------------------------------------ 条件编码
def _zero_condition(conditioning):
    out = []
    for t in conditioning:
        d = t[1].copy()
        for key in ("pooled_output", "conditioning_lyrics", "conditioning_scale", "direct_context"):
            if d.get(key) is not None:
                d[key] = torch.zeros_like(d[key])
        out.append([torch.zeros_like(t[0]), d])
    return out


def encode(clip, family, caption, lyrics, cfg, negative_caption="", negative_lyrics="", lm_temperature=0.85):
    if family == "ace_music":
        return _ace_music_encode(clip, caption, lyrics, cfg, bool(cfg.get("abc_draft", False)))

    if family == "ace15":
        kwargs = dict(
            lyrics=lyrics,
            bpm=int(cfg.get("bpm", 120)),
            duration=float(cfg.get("duration", 60.0)),
            timesignature=int(cfg.get("timesignature", 4)),
            language=str(cfg.get("language", "en")),
            keyscale=str(cfg.get("keyscale", "C major")),
            seed=int(cfg.get("seed", 0)),
            generate_audio_codes=bool(cfg.get("audio_codes", True)),
            cfg_scale=float(cfg.get("lm_cfg", 2.0)),
            temperature=float(lm_temperature),
            top_p=0.9,
            top_k=0,
            min_p=0.0,
        )
        if negative_caption.strip():
            kwargs["caption_negative"] = negative_caption
        if negative_lyrics.strip():
            kwargs["lyrics_negative"] = negative_lyrics
        try:
            tokens = clip.tokenize(caption, **kwargs)
        except TypeError:
            # 老内核的 1.5 编码器参数较少，退回最小可用集合
            tokens = clip.tokenize(caption, lyrics=lyrics)
        return clip.encode_from_tokens_scheduled(tokens)

    # ACE-Step 1.0：只有 tags + lyrics
    tokens = clip.tokenize(caption, lyrics=lyrics)
    cond = clip.encode_from_tokens_scheduled(tokens)
    if node_helpers is not None:
        cond = node_helpers.conditioning_set_values(cond, {"lyrics_strength": 1.0})
    return cond


# ------------------------------------------------------------------ ACE Music 官方节点衔接
def _core_node(names):
    try:
        import nodes as comfy_nodes
    except Exception:
        return None
    for name in names:
        cls = comfy_nodes.NODE_CLASS_MAPPINGS.get(name)
        if cls is not None:
            return cls
    return None


def _core_defaults(cls):
    spec = cls.INPUT_TYPES()
    values = {}
    for section in ("required", "optional"):
        for name, item in spec.get(section, {}).items():
            kind = item[0]
            opts = item[1] if len(item) > 1 and isinstance(item[1], dict) else {}
            if "default" in opts:
                values[name] = opts["default"]
            elif kind == "INT":
                values[name] = 0
            elif kind == "FLOAT":
                values[name] = 0.0
            elif kind == "STRING":
                values[name] = ""
            elif kind == "BOOLEAN":
                values[name] = False
            elif isinstance(kind, (list, tuple)) and kind:
                values[name] = kind[0]
    return values


def _call_core(cls, **provided):
    spec = cls.INPUT_TYPES()
    allowed = set(spec.get("required", {})) | set(spec.get("optional", {}))
    kwargs = _core_defaults(cls)
    for key, value in provided.items():
        if key in allowed and value is not None:
            kwargs[key] = value
    fn = getattr(cls(), cls.FUNCTION)
    return _unwrap(fn(**kwargs))


def _unwrap(result):
    """新版内核的节点返回 NodeOutput（.args 里才是真返回值），这里统一拆开"""
    args = getattr(result, "args", None)
    if isinstance(args, tuple) and not isinstance(result, (tuple, list, dict)):
        return args
    return result


def _latent_payload(latent):
    """把内核给的 LATENT（可能是 dict / 命名元组 / 自定义对象）统一成 dict"""
    if isinstance(latent, (tuple, list)):
        latent = latent[0] if len(latent) == 1 else latent[0]
    if isinstance(latent, dict):
        return latent
    samples = getattr(latent, "samples", None)
    if samples is None:
        try:
            samples = latent[0]
        except Exception:
            samples = None
    out = {"samples": samples, "type": "audio"}
    for key in ("downscale_ratio_spacial", "downscale_ratio_temporal", "batch_index"):
        value = getattr(latent, key, None)
        if value:
            out[key] = value
    return out


def _ace_music_encode(clip, caption, lyrics, cfg, abc_draft=False):
    encoder = _core_node(["TextEncodeAceMusicFlash", "AceMusicFlashGenerateMusic", "TextEncodeAceMusic"])
    if encoder is None:
        raise RuntimeError(
            "检测到 ACE Music 系模型，但当前 ComfyUI 内核没有 AceMusic 文本编码节点。\n"
            "ACE Music v1 Flash 的节点随 ComfyUI 2026-12-11 之后的版本提供（PR 18379），\n"
            "请升级 ComfyUI 内核后重试，本插件会自动衔接，不用改工作流。")

    duration = float(cfg.get("duration", 60.0))
    seed = int(cfg.get("seed", 0))
    plan, abc = None, None

    if abc_draft:
        generator = _core_node(["AceMusicFlashGenerateABC"])
        if generator is not None:
            try:
                result = _call_core(generator, clip=clip, caption=caption, lyrics=lyrics,
                                    duration=duration, seed=seed)
                if isinstance(result, (tuple, list)) and result:
                    abc = result[0]
                    plan = result[1] if len(result) > 1 else None
            except Exception:
                abc, plan = None, None

    kwargs = dict(clip=clip, caption=caption, lyrics=lyrics, duration=duration, seed=seed)
    if abc:
        kwargs["abc"] = abc
    if plan:
        kwargs["plan"] = plan
    try:
        result = _call_core(encoder, **kwargs)
    except Exception as e:
        raise RuntimeError(f"ACE Music 条件编码失败：{e}")

    seconds = None
    if isinstance(result, (tuple, list)) and result:
        if len(result) > 1 and isinstance(result[1], (int, float)) and float(result[1]) > 0:
            seconds = float(result[1])
        return result[0], seconds
    return result, seconds


# ------------------------------------------------------------------ latent / 采样 / 解码
def audio_sample_rate(vae):
    rate = getattr(vae, "audio_sample_rate_output", None) or getattr(vae, "audio_sample_rate", None) or 44100
    return int(rate)


def empty_latent(model, vae, seconds, batch_size=1):
    try:
        latent_format = model.get_model_object("latent_format")
    except Exception:
        latent_format = None
    channels = int(getattr(latent_format, "latent_channels", 8))
    dims = int(getattr(latent_format, "latent_dimensions", 2))
    ratio = getattr(latent_format, "temporal_downscale_ratio", None)
    sr = audio_sample_rate(vae)

    device = comfy.model_management.intermediate_device()
    dtype = comfy.model_management.intermediate_dtype()
    seconds = max(1.0, float(seconds))

    if dims == 2:  # ACE-Step 1.0: [B, C, 16, L]，L 对应 512*8 个采样点
        length = max(1, int(seconds * sr / 4096))
        samples = torch.zeros([batch_size, channels, 16, length], device=device, dtype=dtype)
        return {"samples": samples, "type": "audio"}

    ratio = int(ratio or 1764)
    length = max(1, int(round(seconds * sr / ratio)))
    samples = torch.zeros([batch_size, channels, length], device=device, dtype=dtype)
    return {"samples": samples, "type": "audio", "downscale_ratio_temporal": ratio}


def sample_latent(model, positive, negative, latent, seed, steps, cfg_scale,
                  sampler_name, scheduler, denoise=1.0):
    latent_image = comfy.sample.fix_empty_latent_channels(
        model, latent["samples"], latent.get("downscale_ratio_spacial"), latent.get("downscale_ratio_temporal"))

    noise = comfy.sample.prepare_noise(latent_image, seed)

    callback = None
    try:
        import latent_preview
        callback = latent_preview.prepare_callback(model, steps)
    except Exception:
        callback = None

    return comfy.sample.sample(
        model, noise, steps, cfg_scale, sampler_name, scheduler, positive, negative, latent_image,
        denoise=denoise, noise_mask=None, callback=callback,
        disable_pbar=not comfy.utils.PROGRESS_BAR_ENABLED, seed=seed)


def decode_audio(vae, samples, tiled=False, tile_size=512):
    latent = samples["samples"] if isinstance(samples, dict) else samples
    if getattr(latent, "is_nested", False):
        latent = latent.unbind()[-1]

    if tiled:
        tile = int(max(64, tile_size))
        try:
            wav = vae.decode_tiled(latent, tile_x=tile, tile_y=tile, overlap=max(16, tile // 8))
        except Exception as e:
            # 音频 VAE 不一定实现了分块接口，退回整块解码，别让整次生成白跑
            print(f"[AICG3D 音乐引擎] 分块解码不可用（{e}），改用整块解码")
            wav = vae.decode(latent)
    else:
        wav = vae.decode(latent)

    wav = wav.movedim(-1, 1).float().cpu()
    peak = float(wav.abs().max().item()) if wav.numel() else 0.0
    if peak > 1.0:
        wav = wav / peak * 0.995
    return {"waveform": wav, "sample_rate": audio_sample_rate(vae)}


def peak_db(wav):
    peak = float(wav.abs().max().item()) if wav.numel() else 0.0
    return 20.0 * math.log10(max(peak, 1e-9))


def generate(model_name, caption, cfg, lyrics="", prompt_extra="", negative="",
             forced_family="自动识别", steps=15, cfg_scale=1.0, sampler_name="euler",
             scheduler="simple", denoise=1.0, seed=0, lm_temperature=0.85,
             audio_codes=True, abc_draft=False, tiled=False, tile_size=512, reload=False):
    """执行整条音乐生成链路，返回 (AUDIO, info)"""
    forced = {"自动识别": "auto", "ACE-Step 1.0": "ace", "ACE-Step 1.5": "ace15",
              "ACE Music 系列": "ace_music"}.get(forced_family, "auto")

    model, clip, vae = load_model(model_name, force=reload)
    family = detect_family(model, clip)
    if forced != "auto":
        family = forced
    if family == "unknown":
        if _core_node(["TextEncodeAceMusicFlash", "AceMusicFlashGenerateMusic"]) is not None:
            family = "ace_music"
        else:
            raise RuntimeError(
                "无法识别该模型的架构。\n"
                "本插件支持：ACE-Step 1.0 / ACE-Step 1.5 / ACE Music 系列。\n"
                "若这是 ACE Music v1 等新模型，请升级 ComfyUI 内核后再试。")

    duration = float(cfg.get("duration", 60.0))
    batch = int(cfg.get("batch", 1))
    cfg = dict(cfg)
    cfg["duration"] = duration
    cfg["audio_codes"] = bool(audio_codes)
    cfg["abc_draft"] = bool(abc_draft)

    full_caption = caption if not prompt_extra.strip() else f"{caption}, {prompt_extra.strip()}"
    # 设计台选「纯音乐」时，强制不唱词
    if str(cfg.get("vocal", "")).lower() == "instrumental":
        lyrics = "[Instrumental]"
        if "instrumental" not in full_caption.lower():
            full_caption = f"{full_caption}, instrumental, no vocals"
    # ACE Music 只认 caption 文本，速度/调性/拍号要写进描述才生效
    if family == "ace_music":
        tempo_bits = []
        if cfg.get("bpm"):
            tempo_bits.append(f"{int(cfg['bpm'])} BPM")
        if cfg.get("keyscale"):
            tempo_bits.append(str(cfg["keyscale"]))
        if cfg.get("timesig_label"):
            tempo_bits.append(f"{cfg['timesig_label']} time signature")
        if tempo_bits:
            full_caption = f"{full_caption}, " + ", ".join(tempo_bits)

    encoded = encode(clip, family, full_caption, lyrics, cfg,
                     negative_caption=negative, negative_lyrics=negative if not lyrics.strip() else "",
                     lm_temperature=lm_temperature)

    latent_seconds = duration
    if family == "ace_music" and isinstance(encoded, tuple):
        positive, model_seconds = encoded
        if model_seconds:
            latent_seconds = float(model_seconds)
    else:
        positive = encoded[0] if isinstance(encoded, tuple) else encoded

    if family == "ace_music":
        latent_node = _core_node(["EmptyAceMusicFlashLatentAudio"])
        if latent_node is not None:
            latent = _latent_payload(_call_core(latent_node, seconds=latent_seconds, batch_size=batch))
        else:
            latent = empty_latent(model, vae, latent_seconds, batch)
    else:
        latent = empty_latent(model, vae, latent_seconds, batch)

    # 排除描述：能编码就用真实负向条件，编不了再退回全零条件，保证不会破坏生成
    negative_cond = None
    if negative.strip():
        try:
            neg = encode(clip, family, negative, "",
                         cfg, negative_caption=negative, negative_lyrics=negative)
            negative_cond = neg[0] if isinstance(neg, tuple) else neg
        except Exception as e:
            print(f"[AICG3D 音乐引擎] 负向提示不可用（{e}），改用零条件")
            negative_cond = None
    if negative_cond is None:
        negative_cond = _zero_condition(positive)

    comfy.model_management.throw_exception_if_processing_interrupted()
    samples = sample_latent(model, positive, negative_cond, latent, int(seed), int(steps),
                            float(cfg_scale), sampler_name, scheduler, float(denoise))

    audio = decode_audio(vae, {"samples": samples}, tiled=tiled, tile_size=tile_size)

    info = (
        f"架构：{family_label(family)} | 速度：{cfg.get('bpm')} BPM | 调性：{cfg.get('keyscale_label') or cfg.get('keyscale')} | "
        f"拍号：{cfg.get('timesig_label') or str(cfg.get('timesignature')) + '/4'} | 目标时长：{latent_seconds:.1f}s | 批量：{batch} | "
        f"采样：{sampler_name}/{scheduler} · {steps}步 · CFG {cfg_scale} | "
        f"音频：{audio['sample_rate']}Hz · {audio['waveform'].shape[-1] / audio['sample_rate']:.1f}s · "
        f"峰值 {peak_db(audio['waveform']):.1f}dB"
    )
    return audio, info
