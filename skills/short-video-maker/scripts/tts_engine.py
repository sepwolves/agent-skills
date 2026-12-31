import os
import re
import sys
import json
import tempfile
import importlib.util
import subprocess
import urllib.error
import urllib.request

DEFAULT_MODEL = "s2.1-pro-free"
FISH_TTS_URL = "https://api.fish.audio/v1/tts"
DECOUPLE_SCRIPT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "phonetic-sub-sync", "scripts", "decouple_engine.py"))

VOICE_MAP = {
    "zhoutao": "5d07e8c1a1654268882ed75c81cbcd83",    # 周涛-纪录片中国
    "yizhipian": "9ec97d84b4d24902bf30d8259ceac1a1",  # 译制片女声
    "female": "9ec97d84b4d24902bf30d8259ceac1a1",
    "nv": "9ec97d84b4d24902bf30d8259ceac1a1",
    # 旧音色别名向后兼容
    "yunxi": "5d07e8c1a1654268882ed75c81cbcd83",
    "yunjian": "5d07e8c1a1654268882ed75c81cbcd83",
    "yunyang": "5d07e8c1a1654268882ed75c81cbcd83",
    "xiaoxiao": "9ec97d84b4d24902bf30d8259ceac1a1",
    "xiaoyi": "9ec97d84b4d24902bf30d8259ceac1a1",
}


def _resolve_ref_id(voice: str) -> str:
    raw = (voice or "zhoutao").strip()
    low = raw.lower()
    if low in VOICE_MAP:
        return VOICE_MAP[low]
    if re.fullmatch(r"[0-9a-fA-F]{32}", raw):
        return raw
    return VOICE_MAP["zhoutao"]


def _fmt_srt_ts(sec: float) -> str:
    sec = max(0.0, float(sec))
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms >= 1000:
        s += 1
        ms = 0
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _fallback_fish_tts(text: str, voice: str, audio_out: str, srt_out: str, model: str = DEFAULT_MODEL, pause_after: float = 0.25) -> bool:
    api_key = os.environ.get("FISH_AUDIO_API_KEY") or os.environ.get("FISH_API_KEY")
    if not api_key or not api_key.strip():
        raise RuntimeError("未检测到 FISH_AUDIO_API_KEY 环境变量（兼容 FISH_API_KEY）。")
    ref_id = _resolve_ref_id(voice)
    sentences = [p.strip() for p in re.split(r"(?<=[。！？；\n])", text.strip()) if p.strip() and re.search(r"[\w\u4e00-\u9fa5]", p)]
    if not sentences:
        raise ValueError("输入文本为空")

    cues = []
    concat_parts = []
    cursor = 0.0
    with tempfile.TemporaryDirectory(prefix="short_fish_") as tmpdir:
        for idx, sent in enumerate(sentences, 1):
            raw_mp3 = os.path.join(tmpdir, f"s_{idx:03d}.mp3")
            norm_wav = os.path.join(tmpdir, f"s_{idx:03d}.wav")
            payload = json.dumps({
                "text": sent,
                "reference_id": ref_id,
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
                    "Authorization": f"Bearer {api_key.strip()}",
                    "Content-Type": "application/json",
                    "model": model,
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=90) as resp:
                audio = resp.read()
            if len(audio) < 1000:
                raise RuntimeError(f"Fish Audio 返回音频过短 ({len(audio)} bytes)")
            with open(raw_mp3, "wb") as f:
                f.write(audio)

            af = (
                "highpass=f=70,"
                "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-48dB,"
                "areverse,"
                "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-48dB,"
                "areverse,"
                "loudnorm=I=-16:TP=-1.5:LRA=11"
            )
            subprocess.run([
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-i", raw_mp3, "-af", af,
                "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", norm_wav,
            ], check=True)
            dur = float(subprocess.check_output([
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", norm_wav,
            ], text=True).strip())

            cues.append((cursor, cursor + dur, sent))
            concat_parts.append(norm_wav)
            cursor += dur
            if idx < len(sentences) and pause_after > 0:
                sil_wav = os.path.join(tmpdir, f"sil_{idx:03d}.wav")
                subprocess.run([
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                    "-t", f"{pause_after:.3f}", "-c:a", "pcm_s16le", sil_wav,
                ], check=True)
                concat_parts.append(sil_wav)
                cursor += pause_after

        concat_list = os.path.join(tmpdir, "concat.txt")
        with open(concat_list, "w", encoding="utf-8") as f:
            for p in concat_parts:
                f.write(f"file '{p.replace(chr(92), '/')}'\n")

        codec_args = ["-c:a", "pcm_s16le"] if audio_out.lower().endswith(".wav") else ["-c:a", "libmp3lame", "-b:a", "192k"]
        subprocess.run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", concat_list,
            "-ar", "44100", "-ac", "2", *codec_args, audio_out,
        ], check=True)

    with open(srt_out, "w", encoding="utf-8") as f:
        for i, (st, et, content) in enumerate(cues, 1):
            f.write(f"{i}\n{_fmt_srt_ts(st)} --> {_fmt_srt_ts(et)}\n{content}\n\n")
    print(f"Fish Audio TTS 与字幕生成完成: {audio_out}, {srt_out} ({cursor:.2f}s)")
    return True


def generate_tts_and_subtitles(text, voice="zhoutao", audio_out="旁白配音.mp3", srt_out="旁白字幕.srt", model=DEFAULT_MODEL):
    """
    使用 Fish Audio (s2.1-pro-free) 生成解说旁白，并导出音字分流对齐的单行 SRT 字幕。
    优先调用项目总库 phonetic-sub-sync/scripts/decouple_engine.py。
    """
    if os.path.exists(DECOUPLE_SCRIPT):
        spec = importlib.util.spec_from_file_location("decouple_engine", DECOUPLE_SCRIPT)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.generate_decoupled_tts_sync(
            text=text,
            voice=voice,
            audio_out=audio_out,
            srt_out=srt_out,
            model=model,
        )
    return _fallback_fish_tts(text=text, voice=voice, audio_out=audio_out, srt_out=srt_out, model=model)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        voice_arg = sys.argv[2] if len(sys.argv) > 2 else "zhoutao"
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            content = f.read()
        generate_tts_and_subtitles(content, voice=voice_arg)
    else:
        print("用法: python tts_engine.py <text_file_path> [zhoutao|yizhipian|reference_id]")
