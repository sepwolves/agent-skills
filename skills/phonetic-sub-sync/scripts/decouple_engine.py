import os
import sys
import json
import re
import shutil
import tempfile
import argparse
import asyncio
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DICT_PATH = os.path.join(SCRIPT_DIR, "..", "resources", "polyphone_dict.json")

DEFAULT_MODEL = "s2.1-pro-free"
FISH_TTS_URL = "https://api.fish.audio/v1/tts"

VOICE_PRESETS = {
    "zhoutao": ("5d07e8c1a1654268882ed75c81cbcd83", "周涛-纪录片中国 (默认男声/历史/财经/B站深度科普)"),
    "yizhipian": ("9ec97d84b4d24902bf30d8259ceac1a1", "译制片女声 (默认女声/知性女性叙事)"),
}

VOICE_ALIASES = {
    "zhoutao": "zhoutao",
    "male": "zhoutao",
    "doc": "zhoutao",
    "yizhipian": "yizhipian",
    "nv": "yizhipian",
    "female": "yizhipian",
    "her": "yizhipian",
    # 旧音色别名向后兼容映射（迁移至 Fish Audio）
    "yunxi": "zhoutao",
    "yunjian": "zhoutao",
    "yunyang": "zhoutao",
    "yunxia": "zhoutao",
    "zh-cn-yunxineural": "zhoutao",
    "zh-cn-yunjianneural": "zhoutao",
    "zh-cn-yunyangneural": "zhoutao",
    "zh-cn-yunxianeural": "zhoutao",
    "xiaoxiao": "yizhipian",
    "xiaoyi": "yizhipian",
    "zh-cn-xiaoxiaoneural": "yizhipian",
    "zh-cn-xiaoyineural": "yizhipian",
}

LEGACY_MIGRATED_KEYS = {
    "yunxi", "yunjian", "yunyang", "yunxia",
    "zh-cn-yunxineural", "zh-cn-yunjianneural", "zh-cn-yunyangneural", "zh-cn-yunxianeural",
    "xiaoxiao", "xiaoyi", "zh-cn-xiaoxiaoneural", "zh-cn-xiaoyineural",
}


def get_fish_api_key() -> str:
    """从环境变量读取 Fish Audio API Key（严禁硬编码）。"""
    key = os.environ.get("FISH_AUDIO_API_KEY") or os.environ.get("FISH_API_KEY")
    if not key or not key.strip():
        raise RuntimeError(
            "未检测到 FISH_AUDIO_API_KEY 环境变量（兼容 FISH_API_KEY）。"
            "请先配置 Fish Audio API Key 后重试。"
        )
    return key.strip()


def resolve_fish_voice(voice_input: str) -> tuple[str, str]:
    """将预设名、旧别名或 32 位 reference_id 解析为 (reference_id, display_name)。"""
    raw = (voice_input or "zhoutao").strip()
    low = raw.lower()
    if low in VOICE_ALIASES:
        preset_key = VOICE_ALIASES[low]
        ref_id, desc = VOICE_PRESETS[preset_key]
        if low in LEGACY_MIGRATED_KEYS:
            print(f"[迁移提示] 旧音色 '{raw}' 已自动映射至 Fish Audio 预设 '{preset_key}' ({desc})")
        return ref_id, desc
    if re.fullmatch(r"[0-9a-fA-F]{32}", raw):
        return raw, f"自定义音色 ({raw[:8]}...)"
    print(f"[提示] 未识别的音色标识 '{raw}'，回退至默认音色 '周涛-纪录片中国'")
    return VOICE_PRESETS["zhoutao"]


def load_polyphone_dict():
    """加载内置多音字纠偏字典"""
    if os.path.exists(DICT_PATH):
        try:
            with open(DICT_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("mappings", {})
        except Exception as e:
            print(f"[警告] 加载多音字字典失败: {e}")
    return {}


def format_time(sec: float) -> str:
    """将秒数转为标准 SRT 时间戳 00:00:00,000"""
    sec = max(0.0, float(sec))
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms >= 1000:
        s += 1
        ms = 0
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def ffprobe_duration(path: str) -> float:
    """使用 ffprobe 精确测量音频时长（秒）。"""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        path,
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return float(out)


def synthesize_fish_audio(text: str, reference_id: str, out_mp3: str, model: str = DEFAULT_MODEL, api_key: str | None = None) -> str:
    """调用 Fish Audio HTTP API 合成单段 MP3 音频。"""
    token = api_key or get_fish_api_key()
    payload = json.dumps({
        "text": text,
        "reference_id": reference_id,
        "format": "mp3",
        "mp3_bitrate": 192,
        "chunk_length": 300,
        "normalize": True,
        "latency": "normal",
        "temperature": 0.65,
        "top_p": 0.7,
        "repetition_penalty": 1.2,
    }).encode("utf-8")
    req = urllib.request.Request(
        FISH_TTS_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "model": model,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            audio = resp.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="ignore")[:300]
        raise RuntimeError(f"Fish Audio API 请求失败 (HTTP {e.code}): {detail}") from e
    if len(audio) < 1000:
        raise RuntimeError(f"Fish Audio 返回音频过短 ({len(audio)} bytes)")
    with open(out_mp3, "wb") as f:
        f.write(audio)
    return out_mp3


def clean_and_normalize_wav(src_mp3: str, dst_wav: str) -> float:
    """标准音频后处理链：高通滤波 + 首尾静音裁切 + loudnorm 响度标准化 + 44.1kHz 16-bit 立体声。"""
    af = (
        "highpass=f=70,"
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-48dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-48dB,"
        "areverse,"
        "loudnorm=I=-16:TP=-1.5:LRA=11"
    )
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", src_mp3,
        "-af", af,
        "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le",
        dst_wav,
    ]
    subprocess.run(cmd, check=True)
    return ffprobe_duration(dst_wav)


def make_silence_wav(duration: float, dst_wav: str) -> None:
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-t", f"{duration:.3f}",
        "-c:a", "pcm_s16le",
        dst_wav,
    ]
    subprocess.run(cmd, check=True)


def split_text_to_sentences(text: str) -> list[str]:
    """按句号、问号、感叹号、分号及换行切分为独立短句，用于 Fish Audio 分句合成与毫秒对齐。"""
    parts = re.split(r"(?<=[。！？；\n])", text.strip())
    sentences = []
    for p in parts:
        s = p.strip()
        if s and re.search(r"[\w\u4e00-\u9fa5]", s):
            sentences.append(s)
    return sentences


def _safe_split_part(p: str, max_chars: int) -> list[str]:
    """超长子句安全拆分（避免腰斩连续英文或数字 token）。"""
    if len(p) <= max_chars:
        return [p]
    chunks = []
    rest = p
    while len(rest) > max_chars:
        mid = max_chars
        # 如果切点在连续英文/数字词内部，优先向左退到词边界
        if mid < len(rest) and re.match(r"[A-Za-z0-9_]", rest[mid - 1]) and re.match(r"[A-Za-z0-9_]", rest[mid]):
            left = mid
            while left > 1 and re.match(r"[A-Za-z0-9_]", rest[left - 1]):
                left -= 1
            if left > 1:
                mid = left
        chunks.append(rest[:mid].strip())
        rest = rest[mid:].strip()
    if rest:
        chunks.append(rest)
    return [c for c in chunks if c]


def split_cues_to_short_lines(raw_cues, max_chars=13):
    """
    单行 8~13 字顺延切分算法（严格防溢出铁律）：
    将长句子按标点与自然语意拆解，并在时间轴上按字符占比线性平摊时间。
    """
    fine_cues = []
    for st, et, content in raw_cues:
        subparts = re.split(r"[，。！？：；、“”\"'\n]", content)
        subparts = [p.strip() for p in subparts if p.strip()]
        if not subparts:
            subparts = [content.strip()]

        final_parts = []
        for p in subparts:
            final_parts.extend(_safe_split_part(p, max_chars))

        total_chars = sum(len(p) for p in final_parts) or 1
        dur = max(0.0, et - st)
        cur_st = st
        for p in final_parts:
            p_dur = dur * (len(p) / total_chars)
            fine_cues.append((cur_st, cur_st + p_dur, p))
            cur_st += p_dur
    return fine_cues


def generate_decoupled_tts_sync(
    text: str,
    voice: str = "zhoutao",
    rate: str = "+0%",
    volume: str = "+0%",
    audio_out: str = "旁白配音.mp3",
    srt_out: str = "旁白字幕.srt",
    custom_dict: dict | None = None,
    model: str = DEFAULT_MODEL,
    pause_after: float = 0.25,
) -> bool:
    """
    Fish Audio 音字分流核心引擎（同步实现）：
    1. 读音轨 (Audio Track)：多音字自动映射为单一同音字，锁死准确发音；
    2. 字幕轨 (Visual Track)：始终保留原始正字（绝不泄露借音字），并按 ffprobe 精确句时长切分为 8~13 字单行 SRT。
    """
    del rate, volume  # 保留参数签名兼容旧调用方
    api_key = get_fish_api_key()
    ref_id, voice_desc = resolve_fish_voice(voice)
    print(f"[Fish Audio] 模型: {model} | 音色: {voice_desc} ({ref_id})")

    poly_map = load_polyphone_dict()
    if custom_dict:
        poly_map.update(custom_dict)

    sentences = split_text_to_sentences(text)
    if not sentences:
        raise ValueError("输入文本为空，无法生成配音。")

    detected_replacements = {}
    for orig, phon in poly_map.items():
        if orig in text:
            detected_replacements[orig] = phon

    if detected_replacements:
        print(f"[音字分流] 检测到 {len(detected_replacements)} 处多音字风险，已执行读音轨纠偏：")
        for o, p in detected_replacements.items():
            print(f"  - [{o}] -> 读音置换为 [{p}]（字幕轨保留正字 [{o}]）")
    else:
        print("[音字分流] 未检测到高频多音字，读音轨与字幕轨保持一致。")

    raw_cues = []
    concat_parts = []
    cursor = 0.0

    with tempfile.TemporaryDirectory(prefix="fish_tts_") as tmpdir:
        for idx, orig_sent in enumerate(sentences, 1):
            audio_sent = orig_sent
            for orig, phon in poly_map.items():
                if orig in audio_sent:
                    audio_sent = audio_sent.replace(orig, phon)

            raw_mp3 = os.path.join(tmpdir, f"seg_{idx:04d}.mp3")
            norm_wav = os.path.join(tmpdir, f"seg_{idx:04d}.wav")
            synthesize_fish_audio(audio_sent, ref_id, raw_mp3, model=model, api_key=api_key)
            dur = clean_and_normalize_wav(raw_mp3, norm_wav)

            seg_start = cursor
            seg_end = cursor + dur
            raw_cues.append((seg_start, seg_end, orig_sent))
            concat_parts.append(norm_wav)
            cursor = seg_end

            if idx < len(sentences) and pause_after > 0:
                sil_wav = os.path.join(tmpdir, f"sil_{idx:04d}.wav")
                make_silence_wav(pause_after, sil_wav)
                concat_parts.append(sil_wav)
                cursor += pause_after

        concat_list = os.path.join(tmpdir, "concat.txt")
        with open(concat_list, "w", encoding="utf-8") as f:
            for p in concat_parts:
                escaped = p.replace("\\", "/").replace("'", "'\\''")
                f.write(f"file '{escaped}'\n")

        out_dir = os.path.dirname(os.path.abspath(audio_out))
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)

        if audio_out.lower().endswith(".wav"):
            cmd = [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "concat", "-safe", "0", "-i", concat_list,
                "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le",
                audio_out,
            ]
        else:
            cmd = [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "concat", "-safe", "0", "-i", concat_list,
                "-ar", "44100", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k",
                audio_out,
            ]
        subprocess.run(cmd, check=True)

    fine_cues = split_cues_to_short_lines(raw_cues, max_chars=13)

    srt_dir = os.path.dirname(os.path.abspath(srt_out))
    if srt_dir:
        os.makedirs(srt_dir, exist_ok=True)
    with open(srt_out, "w", encoding="utf-8") as f:
        for idx, (s, e, c) in enumerate(fine_cues, 1):
            f.write(f"{idx}\n{format_time(s)} --> {format_time(e)}\n{c}\n\n")

    print(f"[完成] 音频生成: {audio_out} ({os.path.getsize(audio_out)} bytes, {cursor:.2f}s)")
    print(f"[完成] 字幕生成: {srt_out} (共 {len(fine_cues)} 条单行切片，严格 ≤13 字，100% 正字还原)")
    return True


async def generate_decoupled_tts(
    text: str,
    voice: str = "zhoutao",
    rate: str = "+0%",
    volume: str = "+0%",
    audio_out: str = "旁白配音.mp3",
    srt_out: str = "旁白字幕.srt",
    custom_dict: dict | None = None,
    model: str = DEFAULT_MODEL,
    pause_after: float = 0.25,
) -> bool:
    """异步包装入口，保持与旧 asyncio.run(generate_decoupled_tts(...)) 调用完全兼容。"""
    return generate_decoupled_tts_sync(
        text=text,
        voice=voice,
        rate=rate,
        volume=volume,
        audio_out=audio_out,
        srt_out=srt_out,
        custom_dict=custom_dict,
        model=model,
        pause_after=pause_after,
    )


def main():
    parser = argparse.ArgumentParser(description="Fish Audio 音字分流 (Phonetic-Text Decoupling) 独立处理引擎")
    parser.add_argument("input_file", help="文本文件路径，或直接输入纯文本")
    parser.add_argument("--voice", "-v", default="zhoutao", help="Fish Audio 音色预设 (zhoutao, yizhipian) 或 32 位 reference_id")
    parser.add_argument("--model", "-m", default=DEFAULT_MODEL, help=f"Fish Audio 模型 (默认 {DEFAULT_MODEL})")
    parser.add_argument("--pause", "-p", type=float, default=0.25, help="句间气口停顿秒数 (默认 0.25)")
    parser.add_argument("--rate", "-r", default="+0%", help="兼容保留参数（Fish Audio 由模型自然韵律控制）")
    parser.add_argument("--audio_out", "-a", default="旁白配音.mp3", help="音频输出路径")
    parser.add_argument("--srt_out", "-s", default="旁白字幕.srt", help="SRT 字幕输出路径")
    parser.add_argument("--dict", "-d", default=None, help="外部 JSON 字典路径")

    args = parser.parse_args()

    if os.path.exists(args.input_file):
        with open(args.input_file, "r", encoding="utf-8") as f:
            text = f.read()
    else:
        text = args.input_file

    custom_dict = None
    if args.dict and os.path.exists(args.dict):
        with open(args.dict, "r", encoding="utf-8") as f:
            custom_dict = json.load(f)

    generate_decoupled_tts_sync(
        text=text,
        voice=args.voice,
        rate=args.rate,
        audio_out=args.audio_out,
        srt_out=args.srt_out,
        custom_dict=custom_dict,
        model=args.model,
        pause_after=args.pause,
    )


if __name__ == "__main__":
    main()
