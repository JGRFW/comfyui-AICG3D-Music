# -*- coding: utf-8 -*-
"""音频母带处理与落盘：淡入淡出 / 静音修剪 / 立体声宽度 / 峰值归一化 / 真峰值限幅 / 多格式导出。

只依赖 torch + numpy + soundfile/av（ComfyUI 自带），不引入额外安装包。
"""

import json
import os

import numpy as np
import torch
import torch.nn.functional as F

_SUBTYPES = {
    "16bit": "PCM_16",
    "24bit": "PCM_24",
    "32bit浮点": "FLOAT",
}

_MP3_BITRATE = {"V0(最高)": "V0", "320k": "320k", "192k": "192k", "128k": "128k", "96k": "96k"}
_OPUS_BITRATE = {"320k": "320k", "192k": "192k", "128k": "128k", "96k": "96k", "64k": "64k"}


def _db_to_gain(db):
    return 10.0 ** (db / 20.0)


def trim_silence(x, sr, threshold_db=-50.0, keep_sec=0.05):
    """裁剪首尾静音（x: [C, T]）。"""
    if x.shape[-1] < 8:
        return x
    thr = _db_to_gain(threshold_db)
    env = x.abs().amax(dim=0)
    idx = torch.nonzero(env > thr, as_tuple=False)
    if idx.numel() == 0:
        return x
    keep = int(sr * keep_sec)
    start = max(0, int(idx[0].item()) - keep)
    end = min(x.shape[-1], int(idx[-1].item()) + keep)
    return x[:, start:end]


def apply_fade(x, sr, fade_in=0.0, fade_out=0.0):
    n = x.shape[-1]
    fi = min(n, max(0, int(sr * float(fade_in))))
    fo = min(n - fi, max(0, int(sr * float(fade_out))))
    if fi > 0:
        ramp = torch.linspace(0.0, 1.0, fi, dtype=x.dtype, device=x.device)
        x = x.clone()
        x[:, :fi] *= ramp
    if fo > 0:
        ramp = torch.linspace(1.0, 0.0, fo, dtype=x.dtype, device=x.device)
        x = x.clone()
        x[:, -fo:] *= ramp
    return x


def stereo_width(x, width):
    """M/S 立体声宽度（仅双声道生效）。width<1 收窄，>1 加宽。"""
    if x.shape[0] < 2 or abs(width - 1.0) < 1e-3:
        return x
    mid = (x[0] + x[1]) * 0.5
    side = (x[0] - x[1]) * 0.5 * float(width)
    return torch.stack([mid + side, mid - side], dim=0)


def peak_normalize(x, target_db=-1.0):
    peak = float(x.abs().max().item()) if x.numel() else 0.0
    if peak <= 1e-9:
        return x, -120.0
    gain = _db_to_gain(target_db) / peak
    return x * gain, 20.0 * float(np.log10(max(peak * gain, 1e-9)))


def true_peak_limit(x, sr, ceiling_db=-0.3, lookahead_ms=5.0, release_ms=90.0, block=64):
    """前视峰值限幅：先在峰值到来前压低增益，再平滑释放，避免硬削波的失真。

    做法：先把采样降成"每 block 个点的峰值包络"再做池化，最后插值回原长度。
    直接对 28.8M 个点做 max_pool1d（kernel≈481）会慢到 170 秒/10 分钟，
    分块后同样的曲线只要 3~4 秒，峰值结果一致。
    """
    if x.numel() == 0:
        return x
    ceiling = _db_to_gain(ceiling_db)
    mono = x.abs().amax(dim=0, keepdim=True)          # [1, T]
    n = mono.shape[-1]
    block = max(16, int(block))
    pad = (-n) % block
    if pad:
        mono = F.pad(mono, (0, pad))
    blocks = mono.reshape(1, 1, -1, block).amax(dim=-1)   # [1, 1, N]

    win = max(1, int(sr * lookahead_ms / 1000.0 / block))
    env = F.max_pool1d(blocks, kernel_size=2 * win + 1, stride=1, padding=win)
    gain = torch.clamp(ceiling / env.clamp_min(1e-6), max=1.0)

    rel = max(1, int(sr * release_ms / 1000.0 / block))
    gain = -F.max_pool1d(-gain, kernel_size=rel, stride=1, padding=rel // 2)

    gain = F.interpolate(gain, size=mono.shape[-1], mode="linear", align_corners=False)

    smooth = max(1, int(sr * 0.004))
    kernel = torch.ones(1, 1, smooth, dtype=gain.dtype, device=gain.device) / smooth
    gain = F.conv1d(gain, kernel, padding=smooth // 2)
    g = torch.clamp(gain, max=1.0).reshape(-1)[:n]
    return x * g.unsqueeze(0)


def master_one(x, sr, normalize=True, target_db=-1.0, limit=True, ceiling_db=-0.3,
               fade_in=0.0, fade_out=0.0, trim=False, width=1.0):
    x = x.float().cpu()
    if trim:
        x = trim_silence(x, sr)
    x = stereo_width(x, width)
    if fade_in or fade_out:
        x = apply_fade(x, sr, fade_in, fade_out)
    peak_db = -120.0
    if normalize:
        x, peak_db = peak_normalize(x, target_db)
    if limit:
        x = true_peak_limit(x, sr, ceiling_db)
    x = torch.clamp(x, -1.0, 1.0)
    return x, peak_db


def _write_soundfile(path, wav, sr, fmt, quality):
    import soundfile as sf
    data = np.asarray(wav.T.contiguous())  # [frames, channels]
    subtype = _SUBTYPES.get(quality, "PCM_24")
    if fmt == "flac" and subtype == "FLOAT":
        subtype = "PCM_24"
    sf.write(path, data, int(sr), format=fmt.upper(), subtype=subtype)


def _write_av(path, wav, sr, codec, bitrate):
    import av
    ch = int(wav.shape[0])
    layout = "mono" if ch == 1 else "stereo"
    data = np.ascontiguousarray(wav.detach().cpu().numpy().astype(np.float32))

    container = av.open(path, mode="w")
    try:
        stream = container.add_stream(codec, rate=int(sr))
        stream.layout = layout
        if bitrate:
            stream.bit_rate = int(bitrate)
        block = 4096
        total = data.shape[1]
        for start in range(0, total, block):
            chunk = data[:, start:start + block]
            # 末尾不足一块时按实际长度成帧：补零会在结尾多出最多 85ms 静音
            frame = av.AudioFrame.from_ndarray(
                np.ascontiguousarray(chunk), format="fltp", layout=layout)
            frame.sample_rate = int(sr)
            frame.pts = start
            for packet in stream.encode(frame):
                container.mux(packet)
        for packet in stream.encode(None):
            container.mux(packet)
    finally:
        container.close()


def _bitrate_of(fmt, quality):
    if fmt == "mp3":
        v = _MP3_BITRATE.get(quality, "V0")
        # VBR：libmp3lame 的 V0 约等于 245kbps，这里用 256k 等效码率
        return 256000 if v == "V0" else int(v.replace("k", "")) * 1000
    if fmt == "opus":
        v = _OPUS_BITRATE.get(quality, "128k")
        return int(v.replace("k", "")) * 1000
    return None


def resample(x, sr_from, sr_to):
    """重采样（Opus 只支持 8/12/16/24/48 kHz，非标采样率需要先转 48k）。"""
    sr_from, sr_to = int(sr_from), int(sr_to)
    if sr_from == sr_to:
        return x, sr_from
    try:
        import torchaudio.functional as AF
        return AF.resample(x, sr_from, sr_to), sr_to
    except Exception:
        n = max(1, int(round(x.shape[-1] * sr_to / sr_from)))
        y = F.interpolate(x.unsqueeze(0), size=n, mode="linear", align_corners=False).squeeze(0)
        return y, sr_to


def save_waveform(wav, sr, folder, filename, fmt="wav", quality="24bit"):
    ext = fmt.lower()
    path = os.path.join(folder, f"{filename}.{ext}")
    if ext in ("wav", "flac"):
        _write_soundfile(path, wav, sr, ext, quality)
    elif ext == "mp3":
        if int(sr) not in (32000, 44100, 48000):
            wav, sr = resample(wav, sr, 48000)
        _write_av(path, wav, sr, "libmp3lame", _bitrate_of("mp3", quality))
    elif ext == "opus":
        if int(sr) not in (8000, 12000, 16000, 24000, 48000):
            wav, sr = resample(wav, sr, 48000)
        _write_av(path, wav, sr, "libopus", _bitrate_of("opus", quality))
    else:
        raise RuntimeError(f"不支持的音频格式：{fmt}")
    return path


def write_metadata(path, meta):
    try:
        with open(os.path.splitext(path)[0] + ".json", "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
