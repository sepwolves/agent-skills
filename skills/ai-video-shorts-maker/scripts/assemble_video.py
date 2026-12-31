import os
import re
import json
import subprocess
import urllib.error
import urllib.request

DEFAULT_MODEL = "s2.1-pro-free"
FISH_TTS_URL = "https://api.fish.audio/v1/tts"

FISH_VOICE_MAP = {
    "zhoutao": "5d07e8c1a1654268882ed75c81cbcd83",    # 周涛-纪录片中国
    "yizhipian": "9ec97d84b4d24902bf30d8259ceac1a1",  # 译制片女声
    "female": "9ec97d84b4d24902bf30d8259ceac1a1",
    "nv": "9ec97d84b4d24902bf30d8259ceac1a1",
    # 旧音色别名向后兼容映射
    "yunxi": "5d07e8c1a1654268882ed75c81cbcd83",
    "yunjian": "5d07e8c1a1654268882ed75c81cbcd83",
    "yunyang": "5d07e8c1a1654268882ed75c81cbcd83",
    "zh-cn-yunxineural": "5d07e8c1a1654268882ed75c81cbcd83",
    "zh-cn-yunjianneural": "5d07e8c1a1654268882ed75c81cbcd83",
    "xiaoxiao": "9ec97d84b4d24902bf30d8259ceac1a1",
    "xiaoyi": "9ec97d84b4d24902bf30d8259ceac1a1",
    "zh-cn-xiaoxiaoneural": "9ec97d84b4d24902bf30d8259ceac1a1",
}


def resolve_reference_id(voice: str) -> str:
    raw = (voice or "zhoutao").strip()
    low = raw.lower()
    if low in FISH_VOICE_MAP:
        return FISH_VOICE_MAP[low]
    if re.fullmatch(r"[0-9a-fA-F]{32}", raw):
        return raw
    return FISH_VOICE_MAP["zhoutao"]


def synthesize_fish_audio(text: str, reference_id: str, out_mp3: str, model: str = DEFAULT_MODEL) -> str:
    api_key = os.environ.get("FISH_AUDIO_API_KEY") or os.environ.get("FISH_API_KEY")
    if not api_key or not api_key.strip():
        raise RuntimeError("未检测到 FISH_AUDIO_API_KEY 环境变量（兼容 FISH_API_KEY）。")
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
            "Authorization": f"Bearer {api_key.strip()}",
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


def assemble_ai_video(shot_data, bgm_path, output_mp4, voice="zhoutao", font_size=80, model=DEFAULT_MODEL):
    """
    通用 AI 短视频一键装配引擎（Fish Audio 配音版）
    :param shot_data: 包含每个分镜的 dict 列表:
           [{"clip": "xxx.mp4", "duration": 8.5, "text": "第一句话\\N第二句话"}]
    :param bgm_path: 背景音乐文件路径（传 None 或空则输出纯人声）
    :param output_mp4: 输出最终成品视频路径
    :param voice: Fish Audio 音色预设 ("zhoutao"/"yizhipian") 或 32 位 reference_id
    :param font_size: 字幕字号 (默认 80pt 超大醒目版)
    :param model: Fish Audio 模型 (默认 s2.1-pro-free)
    """
    ref_id = resolve_reference_id(voice)
    print("=== 开始执行 AI 视频工业级一键合成流水线 (Fish Audio) ===")
    total_dur = sum(s["duration"] for s in shot_data)
    print(f"成片总时长: {total_dur:.2f} 秒 | 模型: {model} | reference_id: {ref_id}")

    os.makedirs("temp_build", exist_ok=True)

    # 1. 生成各分镜 Fish Audio 配音 + 标准后处理（去静音 + loudnorm + 44.1kHz 立体声）
    offsets = []
    curr = 0.0
    for s in shot_data:
        offsets.append(curr)
        curr += s["duration"]

    inputs = []
    filter_parts = []
    lead_in = 0.20

    for i, s in enumerate(shot_data):
        clean_text = s["text"].replace("\\N", "，")
        mp3_path = f"temp_build/voice_{i+1:02d}.mp3"
        wav_path = f"temp_build/voice_{i+1:02d}.wav"
        synthesize_fish_audio(clean_text, ref_id, mp3_path, model=model)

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
            "-i", mp3_path, "-af", af,
            "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", wav_path,
        ], check=True)

        delay_ms = int((offsets[i] + lead_in) * 1000)
        inputs.extend(["-i", wav_path])
        filter_parts.append(
            f"[{i}:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,"
            f"adelay={delay_ms}|{delay_ms}[a{i}]"
        )

    mix_inputs = "".join(f"[a{i}]" for i in range(len(shot_data)))
    filter_parts.append(
        f"{mix_inputs}amix=inputs={len(shot_data)}:duration=longest:dropout_transition=0:normalize=0,"
        f"apad=whole_dur={total_dur}[voice]"
    )

    voice_track = "temp_build/voice_track.wav"
    subprocess.run([
        "ffmpeg", "-y", *inputs,
        "-filter_complex", ";".join(filter_parts),
        "-map", "[voice]", "-t", str(total_dur),
        "-c:a", "pcm_s16le", voice_track
    ], check=True)

    # 2. 混音 BGM（可选：传 None 或空则输出纯人声干音；有 BGM 时严格压低至 0.07 防干扰人声）
    master_audio = "temp_build/master_soundtrack.m4a"
    if bgm_path and os.path.exists(bgm_path):
        subprocess.run([
            "ffmpeg", "-y",
            "-i", voice_track,
            "-ss", "0", "-t", str(total_dur), "-i", bgm_path,
            "-filter_complex",
            f"[1:a]aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,volume=0.07,"
            f"afade=t=in:ss=0:d=1.5,afade=t=out:st={max(0, total_dur-3.0)}:d=3.0[bgm];"
            f"[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[master_audio]",
            "-map", "[master_audio]", "-t", str(total_dur),
            "-c:a", "aac", "-b:a", "256k", master_audio
        ], check=True)
    else:
        subprocess.run([
            "ffmpeg", "-y", "-i", voice_track,
            "-t", str(total_dur), "-c:a", "aac", "-b:a", "256k", master_audio
        ], check=True)

    # 3. 截取各视频片段
    trimmed_clips = []
    for i, s in enumerate(shot_data):
        out_clip = f"temp_build/cut_{i+1:02d}.mp4"
        cmd = [
            "ffmpeg", "-y", "-ss", "0", "-t", str(s["duration"]),
            "-i", s["clip"],
            "-c:v", "libx264", "-preset", "fast", "-crf", "18",
            "-r", "24", "-pix_fmt", "yuv420p", "-an", out_clip
        ]
        subprocess.run(cmd, check=True)
        trimmed_clips.append(out_clip)

    # 4. 生成 ASS 大字幕文件
    ass_path = "temp_build/subtitles.ass"

    def fmt_ts(s):
        h = int(s // 3600)
        m = int((s % 3600) // 60)
        sec = s % 60
        return f"{h:01d}:{m:02d}:{sec:05.2f}"

    events = []
    for i, s in enumerate(shot_data):
        start = offsets[i] + lead_in
        end = offsets[i] + s["duration"] - 0.4
        events.append(f"Dialogue: 1,{fmt_ts(start)},{fmt_ts(end)},Default,,0,0,0,,{s['text']}")

    ass_content = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Microsoft YaHei,{font_size},&H0037F5FF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,2.0,0,1,6.5,2.5,2,60,60,430,1
Style: Badge,Microsoft YaHei,34,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,2.0,0,1,2.5,1.0,8,40,40,160,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,{fmt_ts(total_dur)},Badge,,0,0,0,,【 大宋风雅 · 清凉美学 】
""" + "\n".join(events) + "\n"

    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(ass_content)

    # 5. 合成成片
    concat_inputs = []
    for f in trimmed_clips:
        concat_inputs.extend(["-i", f])

    concat_filter = "".join(f"[{i}:v]" for i in range(len(trimmed_clips))) + f"concat=n={len(trimmed_clips)}:v=1:a=0[vconcat];"
    concat_filter += f"[vconcat]ass={ass_path}[vout]"

    # 防占用安全改名
    target_out = output_mp4
    try:
        if os.path.exists(target_out):
            with open(target_out, "ab"):
                pass
    except (IOError, PermissionError):
        base, ext = os.path.splitext(target_out)
        target_out = f"{base}_v2{ext}"

    final_cmd = [
        "ffmpeg", "-y",
        *concat_inputs,
        "-i", master_audio,
        "-filter_complex", concat_filter,
        "-map", "[vout]", "-map", f"{len(trimmed_clips)}:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-c:a", "copy", "-movflags", "+faststart", target_out
    ]
    subprocess.run(final_cmd, check=True)
    print(f"\n🎉 工业级短视频合成大功告成！文件保存在: {target_out}")
    return target_out
