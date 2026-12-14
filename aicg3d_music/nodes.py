# -*- coding: utf-8 -*-
"""comfyui-AICG3D-Music 的 4 个节点。

① 音乐设计台   曲风 / 人声 / 配器 / 氛围 / 速度调性时长  →  音乐设计包
② 歌词与提示台 设计包 + 歌词 + 段落标签 + 补充 + 排除     →  歌曲包
③ 音乐引擎     模型 / 采样器 / 调度器 / 特性开关        →  音频
④ 母带输出     归一化 / 限幅 / 淡入淡出 / 多格式导出

连线只有 3 根，一条直线串到底：①→②→③→④。
"""

import os
import time

import folder_paths

from . import captions, data, engine, mastering

CATEGORY = "AICG3D/音乐"

_MUSIC_TYPE = "AICG3D_MUSIC"
_LYRICS_TYPE = "AICG3D_LYRICS"

_SECTION_TEMPLATES = {
    "自由填写": "",
    "流行标准（主歌-副歌-主歌-副歌-桥段-副歌）":
        "[Verse 1]\n\n\n[Chorus]\n\n\n[Verse 2]\n\n\n[Chorus]\n\n\n[Bridge]\n\n\n[Final Chorus]\n",
    "抒情慢歌（主歌-副歌-副歌）":
        "[Verse 1]\n\n\n[Chorus]\n\n\n[Verse 2]\n\n\n[Chorus]\n\n\n[Outro]\n",
    "说唱三段（主歌-钩子-主歌）":
        "[Intro]\n\n\n[Verse 1]\n\n\n[Hook]\n\n\n[Verse 2]\n\n\n[Hook]\n",
    "短曲（主歌-副歌）":
        "[Verse]\n\n\n[Chorus]\n",
    "纯器乐段落":
        "[Intro]\n\n\n[Theme]\n\n\n[Development]\n\n\n[Climax]\n\n\n[Outro]\n",
}


class AICG3D_MusicDesigner:
    """音乐设计台：按「风格 → 人声 → 配器 → 氛围 → 速度」的顺序把选择组装成风格描述。"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "配方预设": (list(data.PRESETS.keys()), {"default": "自定义",
                    "tooltip": "成套配方会一次性覆盖下面所有选择；选「自定义」才按你挑的来。"}),
                "曲风": (data.labels(data.GENRES), {"default": "流行 Pop"}),
                "细分风格": (data.labels(data.SUBGENRES), {"default": "无（不指定）"}),
                "融合风格": (data.labels(data.FUSIONS), {"default": "无（不融合）"}),
                "人声": (data.labels(data.VOCALS), {"default": "女声 female vocal"}),
                "人声音色": (data.labels(data.TEXTURES), {"default": "不指定"}),
                "主奏乐器": (data.labels(data.LEAD_INSTRUMENTS), {"default": "钢琴 piano"}),
                "辅助乐器一": (data.labels(data.AUX_INSTRUMENTS), {"default": "合成器铺底 synth pad"}),
                "辅助乐器二": (data.labels(data.AUX_INSTRUMENTS), {"default": "电子鼓 electronic drums"}),
                "节奏组": (data.labels(data.RHYTHMS), {"default": "不指定"}),
                "情绪": (data.labels(data.MOODS), {"default": "温柔 gentle"}),
                "律动": (data.labels(data.GROOVES), {"default": "不指定"}),
                "制作质感": (data.labels(data.PRODUCTIONS), {"default": "精致 polished"}),
                "年代": (data.labels(data.ERAS), {"default": "不限"}),
                "空间感": (data.labels(data.SPACES), {"default": "不指定"}),
                "BPM": ("INT", {"default": 100, "min": 40, "max": 220, "step": 1,
                    "tooltip": "每分钟拍数。开启「BPM 跟随曲风」时按曲风自动取值。"}),
                "BPM跟随曲风": ("BOOLEAN", {"default": True,
                    "tooltip": "开启后自动采用该曲风的常见速度，忽略上面的 BPM。"}),
                "调性": (data.KEYSCALES, {"default": "C 大调"}),
                "拍号": (data.TIME_SIGNATURES, {"default": "4/4"}),
                "语言": (data.labels(data.LANGUAGES), {"default": "中文（zh）"}),
                "时长(秒)": ("FLOAT", {"default": 120.0, "min": 5.0, "max": 600.0, "step": 1.0,
                    "tooltip": "成品时长。ACE Music 最长 600 秒；ACE-Step 1.5 建议 60~180 秒。"}),
                "批量": ("INT", {"default": 1, "min": 1, "max": 4, "step": 1}),
                "随机搭配": ("BOOLEAN", {"default": False,
                    "tooltip": "按「种子」随机组一整套风格，用来找灵感。"}),
                "种子": ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFF,
                    "control_after_generate": True}),
                "描述形式": (["标签式（推荐）", "描述式（自然语言）"], {"default": "标签式（推荐）",
                    "tooltip": "标签式兼容所有模型；描述式适合带大语言模型文本编码器的模型。"}),
            }
        }

    RETURN_TYPES = (_MUSIC_TYPE,)
    RETURN_NAMES = ("音乐设计包",)
    FUNCTION = "build"
    CATEGORY = CATEGORY
    DESCRIPTION = "选择曲风、人声、配器、氛围、速度与时长，输出音乐设计包。"

    def build(self, 配方预设, 曲风, 细分风格, 融合风格, 人声, 人声音色, 主奏乐器,
              辅助乐器一, 辅助乐器二, 节奏组, 情绪, 律动, 制作质感, 年代, 空间感,
              BPM, BPM跟随曲风, 调性, 拍号, 语言, **kwargs):
        duration = float(kwargs.get("时长(秒)", 120.0))
        batch = int(kwargs.get("批量", 1))
        randomize = bool(kwargs.get("随机搭配", False))
        seed = int(kwargs.get("种子", 0))
        mode_label = kwargs.get("描述形式", "标签式（推荐）")

        tags = {
            "genre": data.GENRE_MAP.get(曲风, ""),
            "subgenre": data.SUBGENRE_MAP.get(细分风格, ""),
            "fusion": data.FUSION_MAP.get(融合风格, ""),
            "vocal": data.VOCAL_MAP.get(人声, ""),
            "texture": data.TEXTURE_MAP.get(人声音色, ""),
            "lead": data.LEAD_MAP.get(主奏乐器, ""),
            "aux1": data.AUX_MAP.get(辅助乐器一, ""),
            "aux2": data.AUX_MAP.get(辅助乐器二, ""),
            "rhythm": data.RHYTHM_MAP.get(节奏组, ""),
            "mood": data.MOOD_MAP.get(情绪, ""),
            "groove": data.GROOVE_MAP.get(律动, ""),
            "production": data.PRODUCTION_MAP.get(制作质感, ""),
            "era": data.ERA_MAP.get(年代, ""),
            "space": data.SPACE_MAP.get(空间感, ""),
        }

        bpm = int(BPM)
        preset_name = 配方预设
        if randomize:
            pick = captions.random_selection(seed, bpm_auto=bool(BPM跟随曲风), bpm=BPM)
            tags.update({k: v for k, v in pick.items() if k != "bpm"})
            bpm = int(pick.get("bpm", BPM)) if BPM跟随曲风 else int(BPM)
            preset_name = "随机搭配"
        elif 配方预设 != "自定义":
            pick = captions.preset_selection(配方预设, bpm_auto=bool(BPM跟随曲风), bpm=BPM)
            if pick:
                tags.update({k: v for k, v in pick.items() if k != "bpm"})
                bpm = int(pick.get("bpm", BPM)) if BPM跟随曲风 else int(BPM)
        elif BPM跟随曲风:
            bpm = int(data.GENRE_BPM.get(tags["genre"], BPM))

        cn = {k: data.cn_of(v) for k, v in tags.items() if v}
        mode = "描述式" if mode_label.startswith("描述") else "标签式"
        keyscale = data.keyscale_tag(调性)
        caption = captions.build_caption(
            tags, cn_labels=cn, mode=mode, extra="", bpm=bpm,
            keyscale=调性, timesignature=拍号)

        pack = {
            "caption": caption,
            "bpm": bpm,
            "duration": duration,
            "timesignature": int((拍号 or "4/4").split("/")[0]),
            "timesig_label": 拍号 or "4/4",
            "keyscale": keyscale,
            "keyscale_label": 调性,
            "language": data.language_code(语言),
            "language_label": 语言,
            "seed": seed,
            "batch": batch,
            "genre": tags.get("genre", ""),
            "vocal": tags.get("vocal", ""),
            "mode": mode,
            "lm_cfg": 2.0,
            "preset": preset_name,
            "summary": captions.describe_preset(tags, cn, bpm),
        }
        print(f"[AICG3D 音乐设计台] {pack['summary']} | {caption[:100]}")
        return (pack,)


class AICG3D_MusicPrompt:
    """歌词与提示台：接住设计包，补上歌词与提示，打包后交给引擎。"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "歌词": ("STRING", {"default": "[Verse 1]\n\n\n[Chorus]\n", "multiline": True,
                    "tooltip": "支持 [Verse] [Chorus] [Bridge] 等段落标签；纯音乐可留空。"}),
                "结构模板": (list(_SECTION_TEMPLATES.keys()), {"default": "自由填写",
                    "tooltip": "歌词为空时自动套用这套段落骨架，往里填词就行。"}),
                "纯音乐": ("BOOLEAN", {"default": False,
                    "tooltip": "开启后不唱词（同时建议把设计台的人声设为纯音乐）。"}),
                "补充描述": ("STRING", {"default": "", "multiline": True,
                    "tooltip": "追加到风格后面的词，例如：雨夜、霓虹灯、副歌爆发。中英文都行。"}),
                "排除描述": ("STRING", {"default": "", "multiline": True,
                    "tooltip": "不想要的东西，例如：走音、破音、噪声、突然静音。"}),
            },
            "optional": {
                "音乐设计": (_MUSIC_TYPE, {"tooltip": "从 ① 音乐设计台接过来；不接也能单独用。"}),
            },
        }

    RETURN_TYPES = (_MUSIC_TYPE,)
    RETURN_NAMES = ("歌曲包",)
    FUNCTION = "prepare"
    CATEGORY = CATEGORY
    DESCRIPTION = "填写歌词与提示词，连同设计包一起交给引擎。"

    def prepare(self, 歌词, 结构模板, 纯音乐, 补充描述, 排除描述, 音乐设计=None):
        lyrics = (歌词 or "").strip()
        extra = (补充描述 or "").strip()

        if 纯音乐:
            lyrics = "[Instrumental]"
            if "instrumental" not in extra.lower():
                extra = (extra + ", instrumental, no vocals").strip(", ")
        elif not lyrics and 结构模板 in _SECTION_TEMPLATES and _SECTION_TEMPLATES[结构模板]:
            lyrics = _SECTION_TEMPLATES[结构模板]

        pack = dict(音乐设计 or {})
        pack.update({
            "lyrics": lyrics,
            "prompt": extra,
            "negative": (排除描述 or "").strip(),
            "words": len(lyrics.replace("\n", "").replace("[", "").replace("]", "")),
            "lines": len(lyrics.splitlines()),
        })
        if lyrics and not 纯音乐:
            print(f"[AICG3D 歌词台] {pack['words']} 字 / {pack['lines']} 行")
        return (pack,)


class AICG3D_MusicEngine:
    """音乐引擎：模型加载 + 条件编码 + 采样 + 解码，一次完成。"""

    @classmethod
    def INPUT_TYPES(cls):
        models = engine.checkpoint_list()
        if not models:
            models = ["（未找到模型，请放入 models/checkpoints）"]
        return {
            "required": {
                "音乐设计": (_MUSIC_TYPE, {"tooltip": "从 ② 歌词与提示台接过来（含设计包 + 歌词）。"}),
                "模型": (models, {"default": models[0]}),
                "步数": ("INT", {"default": 15, "min": 1, "max": 200,
                    "tooltip": "ACE Music 官方推荐 15 步；ACE-Step 1.0/1.5 用 15~30 步。"}),
                "CFG": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 30.0, "step": 0.1,
                    "tooltip": "蒸馏模型用 1.0；非蒸馏模型可试 3~7。"}),
                "采样器": (comfy_samplers(), {"default": _default_sampler(),
                    "tooltip": "ACE Music 官方模板用 ab3；没有时用 euler 也可以。"}),
                "调度器": (comfy_schedulers(), {"default": "simple"}),
                "降噪": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 1.0, "step": 0.01}),
                "种子": ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFF,
                    "control_after_generate": True, "tooltip": "换了种子就是换一版演绎。"}),
                "ABC编曲草稿": ("BOOLEAN", {"default": False,
                    "tooltip": "ACE Music 专属：先用 ABC 记谱法写旋律与和弦，可控性更强但更慢。"}),
                "语义码生成": ("BOOLEAN", {"default": True,
                    "tooltip": "ACE-Step 1.5 专属：先由语言模型生成音频语义码，音质更好但更慢。"}),
                "语义码创造力": ("FLOAT", {"default": 0.85, "min": 0.0, "max": 2.0, "step": 0.01,
                    "tooltip": "语言模型采样温度，0.7~1.0 比较稳。"}),
                "分块解码": ("BOOLEAN", {"default": False,
                    "tooltip": "显存不足或长音频时开启，用分块方式解码 VAE。"}),
                "模型架构": (["自动识别", "ACE-Step 1.0", "ACE-Step 1.5", "ACE Music 系列"],
                    {"default": "自动识别", "tooltip": "一般保持自动；识别异常时才手动指定。"}),
                "强制重载模型": ("BOOLEAN", {"default": False,
                    "tooltip": "换了同名模型文件或显存异常时开启，强制重新读取。"}),
            }
        }

    RETURN_TYPES = ("AUDIO",)
    RETURN_NAMES = ("音频",)
    FUNCTION = "run"
    CATEGORY = CATEGORY
    DESCRIPTION = "加载 ACE 系音乐模型并完成编码、采样与解码。"

    def run(self, 音乐设计, 模型, 步数, CFG, 采样器, 调度器, 降噪, 种子,
            ABC编曲草稿, 语义码生成, 语义码创造力, 分块解码, 模型架构, 强制重载模型):
        design = dict(音乐设计 or {})
        lyric = design
        audio, info = engine.generate(
            model_name=模型,
            caption=design.get("caption", ""),
            cfg=design,
            lyrics=lyric.get("lyrics", ""),
            prompt_extra=lyric.get("prompt", ""),
            negative=lyric.get("negative", ""),
            forced_family=模型架构,
            steps=int(步数),
            cfg_scale=float(CFG),
            sampler_name=采样器,
            scheduler=调度器,
            denoise=float(降噪),
            seed=int(种子),
            lm_temperature=float(语义码创造力),
            audio_codes=bool(语义码生成),
            abc_draft=bool(ABC编曲草稿),
            tiled=bool(分块解码),
            reload=bool(强制重载模型),
        )
        audio["meta"] = {
            "engine": info,
            "caption": design.get("caption", ""),
            "lyrics": lyric.get("lyrics", ""),
            "bpm": design.get("bpm"),
            "keyscale": design.get("keyscale"),
            "timesig": design.get("timesig_label"),
            "language": design.get("language_label"),
            "seed_sample": int(种子),
            "seed_compose": design.get("seed"),
        }
        print(f"[AICG3D 音乐引擎] {info}")
        return (audio,)


def comfy_samplers():
    try:
        import comfy.samplers as _s
        return list(_s.KSampler.SAMPLERS)
    except Exception:
        return ["euler", "euler_ancestral", "dpmpp_2m", "dpmpp_2m_sde", "dpmpp_sde", "uni_pc", "lcm"]


def comfy_schedulers():
    try:
        import comfy.samplers as _s
        return list(_s.KSampler.SCHEDULERS)
    except Exception:
        return ["normal", "karras", "exponential", "sgm_uniform", "simple", "ddim_uniform", "beta"]


def _default_sampler():
    pool = comfy_samplers()
    return "ab3" if "ab3" in pool else "euler"


class AICG3D_MusicMaster:
    """母带输出：响度与动态处理 + 多格式导出 + 元数据。"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "音频": ("AUDIO", {}),
                "文件名前缀": ("STRING", {"default": "AICG3D音乐/AICG3D",
                    "tooltip": "支持子目录与 %year% %month% %day% 变量。"}),
                "格式": (["wav", "flac", "mp3", "opus"], {"default": "wav"}),
                "音质": (["24bit", "16bit", "32bit浮点", "V0(最高)", "320k", "192k", "128k", "96k", "64k"],
                    {"default": "24bit", "tooltip": "wav/flac 用位深，mp3/opus 用码率，不匹配的自动忽略。"}),
                "开启归一化": ("BOOLEAN", {"default": True}),
                "峰值电平(dBFS)": ("FLOAT", {"default": -1.0, "min": -30.0, "max": 0.0, "step": 0.1,
                    "tooltip": "-1.0 适合流媒体；-0.3 更响；-3 以上留更多余量。"}),
                "真峰值限幅": ("BOOLEAN", {"default": True,
                    "tooltip": "前视限幅防爆音，比硬削波干净。"}),
                "淡入(秒)": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 10.0, "step": 0.05}),
                "淡出(秒)": ("FLOAT", {"default": 0.8, "min": 0.0, "max": 10.0, "step": 0.05}),
                "修剪首尾静音": ("BOOLEAN", {"default": True}),
                "立体声宽度": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 2.0, "step": 0.05}),
                "写入元数据": ("BOOLEAN", {"default": True,
                    "tooltip": "在音频旁边生成同名 json，记录参数与歌词。"}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("文件清单",)
    FUNCTION = "save"
    CATEGORY = CATEGORY
    OUTPUT_NODE = True
    DESCRIPTION = "母带处理并导出音频文件。"

    def save(self, 音频, 文件名前缀, 格式, 音质, 开启归一化, **kwargs):
        target_db = float(kwargs.get("峰值电平(dBFS)", -1.0))
        真峰值限幅 = kwargs.get("真峰值限幅", True)
        fade_in = float(kwargs.get("淡入(秒)", 0.0))
        fade_out = float(kwargs.get("淡出(秒)", 0.0))
        trim = kwargs.get("修剪首尾静音", False)
        width = float(kwargs.get("立体声宽度", 1.0))
        meta_on = kwargs.get("写入元数据", True)

        if not 音频 or "waveform" not in 音频:
            raise RuntimeError("没有可保存的音频输入。")

        waveform = 音频["waveform"]
        sr = int(音频["sample_rate"])
        meta = 音频.get("meta", {}) or {}
        if waveform.dim() == 2:
            waveform = waveform.unsqueeze(0)

        prefix = 文件名前缀 or "AICG3D音乐/AICG3D"
        output_dir = folder_paths.get_output_directory()
        folder, filename, counter, subfolder, _ = folder_paths.get_save_image_path(prefix, output_dir)
        os.makedirs(folder, exist_ok=True)

        fmt = 格式.lower()
        if fmt in ("mp3", "opus"):
            quality = 音质 if 音质 in ("V0(最高)", "320k", "192k", "128k", "96k", "64k") else "320k"
        else:
            quality = 音质 if 音质 in ("16bit", "24bit", "32bit浮点") else "24bit"

        files, ui_audio = [], []
        # 限幅上限跟着目标电平走：目标 -6dB 时限幅卡在 -0.3 就形同虚设
        ceiling = min(float(target_db), -0.1) if 开启归一化 else -0.3
        for i in range(waveform.shape[0]):
            idx = counter + i
            name = f"{filename}_{idx:05}_"
            out, peak = mastering.master_one(
                waveform[i], sr,
                normalize=bool(开启归一化), target_db=target_db,
                limit=bool(真峰值限幅), ceiling_db=ceiling,
                fade_in=fade_in, fade_out=fade_out, trim=bool(trim), width=width)
            path = mastering.save_waveform(out, sr, folder, name, fmt, quality)
            size_mb = os.path.getsize(path) / 1024 / 1024
            files.append(f"{os.path.basename(path)}  ({size_mb:.2f}MB)")
            ui_audio.append({"filename": os.path.basename(path), "subfolder": subfolder, "type": "output"})

            if meta_on:
                mastering.write_metadata(path, {
                    "title": os.path.basename(path),
                    "created": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "sample_rate": sr,
                    "duration_sec": round(out.shape[-1] / sr, 2),
                    "channels": int(out.shape[0]),
                    "source_peak_dB": round(peak, 2),
                    "target_peak_dB": target_db if 开启归一化 else None,
                    "limiter": bool(真峰值限幅),
                    "fade_in_sec": fade_in,
                    "fade_out_sec": fade_out,
                    "stereo_width": width,
                    "format": fmt,
                    "quality": quality,
                    **meta,
                })

        summary = "\n".join(files)
        print(f"[AICG3D 母带输出] {summary}")
        return {"ui": {"audio": ui_audio}, "result": (summary,)}


class AICG3D_MusicStudio:
    """音乐引擎·母带：③+④ 合体 —— 编码采样 → 归一化限幅 → 多格式导出，一次完成。

    控件按「先引擎后母带」上下排列；同时输出音频（画布内试听）与文件清单。
    """

    @classmethod
    def INPUT_TYPES(cls):
        eng = AICG3D_MusicEngine.INPUT_TYPES()["required"]
        mas = AICG3D_MusicMaster.INPUT_TYPES()["required"]
        required = {"音乐设计": eng["音乐设计"]}
        for k, v in eng.items():
            if k != "音乐设计":
                required[k] = v
        for k, v in mas.items():
            if k != "音频":
                required[k] = v
        return {"required": required}

    RETURN_TYPES = ("AUDIO", "STRING")
    RETURN_NAMES = ("音频", "文件清单")
    FUNCTION = "run"
    CATEGORY = CATEGORY
    OUTPUT_NODE = True
    DESCRIPTION = "加载模型完成采样，直接做母带并导出文件；节点上自带试听播放器。"

    def run(self, 音乐设计, 模型, 步数, CFG, 采样器, 调度器, 降噪, 种子,
            ABC编曲草稿, 语义码生成, 语义码创造力, 分块解码, 模型架构, 强制重载模型,
            文件名前缀, 格式, 音质, 开启归一化, **kwargs):
        audio, = AICG3D_MusicEngine().run(
            音乐设计, 模型, 步数, CFG, 采样器, 调度器, 降噪, 种子,
            ABC编曲草稿, 语义码生成, 语义码创造力, 分块解码, 模型架构, 强制重载模型)
        saved = AICG3D_MusicMaster().save(
            audio, 文件名前缀, 格式, 音质, 开启归一化, **kwargs)
        return {"ui": saved["ui"], "result": (audio, saved["result"][0])}


NODE_CLASS_MAPPINGS = {
    "AICG3D_MusicDesigner": AICG3D_MusicDesigner,
    "AICG3D_MusicPrompt": AICG3D_MusicPrompt,
    "AICG3D_MusicEngine": AICG3D_MusicEngine,
    "AICG3D_MusicMaster": AICG3D_MusicMaster,
    "AICG3D_MusicStudio": AICG3D_MusicStudio,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "AICG3D_MusicDesigner": "AICG3D 音乐设计台",
    "AICG3D_MusicPrompt": "AICG3D 歌词与提示台",
    "AICG3D_MusicEngine": "AICG3D 音乐引擎",
    "AICG3D_MusicMaster": "AICG3D 母带输出",
    "AICG3D_MusicStudio": "AICG3D 音乐引擎·母带",
}
