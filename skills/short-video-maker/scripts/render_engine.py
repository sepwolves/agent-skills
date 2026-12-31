import os
import sys
import time
import math
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_BOLD = "C:/Windows/Fonts/msyh.ttc"
WIDTH, HEIGHT = 1080, 1920
FPS = 30

PRESET_BADGES = {
    "female_legend": "传奇女性 · 独立风骨",
    "history_culture": "华夏文华 · 历史印象",
    "finance_macro": "财富风云 · 财经深度",
    "knowledge_explainer": "认知重塑 · 深度通识",
    "story_suspense": "绝密档案 · 历史揭秘",
}

def render_short_video(shots_config, subtitles_config, audio_path, bgm_path, output_mp4, badge_title=None, genre_preset="female_legend"):
    """
    通用工业化短视频极速渲染引擎 (纯 Pillow 内存安全加速 + FFmpeg 硬件级流式合成)：
    - shots_config: [(start_sec, end_sec, image_path, motion_type)]
    - subtitles_config: [(start_sec, end_sec, text)]
    - audio_path: 旁白人声音频
    - bgm_path: 背景配乐（可选）
    - output_mp4: 导出目标路径
    - badge_title: 顶部徽标标题（未指定时根据 genre_preset 自动配置）
    - genre_preset: female_legend / history_culture / finance_macro / knowledge_explainer / story_suspense
    """
    t0 = time.time()
    
    if badge_title is None:
        badge_title = PRESET_BADGES.get(genre_preset, "深度探索 · 传奇时刻")
    
    # 1. 混合人声与背景音乐
    mixed_audio = "temp_mixed_audio.aac"
    if bgm_path and os.path.exists(bgm_path):
        mix_cmd = [
            "ffmpeg", "-y",
            "-i", audio_path,
            "-i", bgm_path,
            "-filter_complex", "[1:a]volume=0.07,afade=t=in:st=0:d=1.5,afade=t=out:st=80:d=3.5[bgm];[0:a][bgm]amix=inputs=2:duration=first:normalize=0[aout]",
            "-map", "[aout]",
            "-c:a", "aac",
            "-b:a", "192k",
            mixed_audio
        ]
        subprocess.run(mix_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        final_audio = mixed_audio
    else:
        final_audio = audio_path

    # 2. 预渲染顶部徽标
    badge_img = Image.new("RGBA", (WIDTH, 250), (0, 0, 0, 0))
    draw = ImageDraw.Draw(badge_img)
    b_font = ImageFont.truetype(FONT_BOLD, 32)
    bbox = b_font.getbbox(badge_title)
    bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    bx = (WIDTH - bw) // 2
    by = 120
    draw.rounded_rectangle([bx - 28, by - 14, bx + bw + 28, by + bh + 14], radius=24, fill=(20, 20, 25, 210), outline=(212, 175, 55, 255), width=2)
    draw.text((bx, by - 2), badge_title, font=b_font, fill=(255, 223, 128, 255))

    # 3. 预缓存镜头背景与原图 (将徽标直接固化在背景上)
    cache = {}
    for st, et, path, motion in shots_config:
        if path in cache:
            continue
        src = Image.open(path).convert("RGB")
        sw, sh = src.size
        
        scale_bg = max(WIDTH / sw, HEIGHT / sh)
        bw, bh = int(sw * scale_bg), int(sh * scale_bg)
        bg = src.resize((bw, bh), Image.Resampling.BILINEAR)
        left = (bw - WIDTH) // 2
        top = (bh - HEIGHT) // 2
        bg = bg.crop((left, top, left + WIDTH, top + HEIGHT))
        bg = bg.filter(ImageFilter.GaussianBlur(radius=28))
        dark = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 145))
        bg.paste(dark, (0, 0), dark)
        bg.paste(badge_img, (0, 0), badge_img)
        
        base_scale = min(1000 / sw, 1250 / sh)
        cache[path] = {
            "bg": bg,
            "src": src,
            "sw": sw,
            "sh": sh,
            "base_scale": base_scale
        }

    # 4. 预渲染字幕
    sub_font = ImageFont.truetype(FONT_BOLD, 46)
    sub_cache = []
    for st, et, text in subtitles_config:
        s_img = Image.new("RGBA", (WIDTH, 300), (0, 0, 0, 0))
        s_draw = ImageDraw.Draw(s_img)
        lines = [text[:18], text[18:]] if len(text) > 20 else [text]
        line_h = 66
        tot_h = len(lines) * line_h
        start_y = (300 - tot_h) // 2
        for l_idx, line in enumerate(lines):
            l_box = sub_font.getbbox(line)
            lw = l_box[2] - l_box[0]
            lx = (WIDTH - lw) // 2
            ly = start_y + l_idx * line_h
            for ox in (-3, 0, 3):
                for oy in (-3, 0, 3):
                    if ox or oy:
                        s_draw.text((lx + ox, ly + oy), line, font=sub_font, fill=(0, 0, 0, 255))
            s_draw.text((lx, ly), line, font=sub_font, fill=(255, 245, 170, 255))
        sub_cache.append((st, et, s_img))

    # 5. FFmpeg 管道编码
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-pix_fmt", "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-i", final_audio,
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-shortest",
        output_mp4
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    total_duration = shots_config[-1][1]
    total_frames = int(total_duration * FPS)

    for f_idx in range(total_frames):
        t = f_idx / FPS
        for st, et, path, motion in shots_config:
            if st <= t < et:
                break
        else:
            st, et, path, motion = shots_config[-1]

        dur = max(0.01, et - st)
        progress = min(1.0, max(0.0, (t - st) / dur))
        # 余弦平滑缓动 (Cosine Ease-in-out) 消除机械生硬感
        ease = (1.0 - math.cos(progress * math.pi)) / 2.0
        
        data = cache[path]
        frame = data["bg"].copy()
        
        base_s = data["base_scale"]
        offset_y = 0
        
        # 丰富的动效矩阵：微推、微拉、平移、垂直推移与复合运镜，杜绝任何镜头长时间静止
        if motion == "zoom_in":
            scale = base_s * (1.0 + 0.08 * ease)
            offset_x = 0
        elif motion == "zoom_out":
            scale = base_s * (1.08 - 0.08 * ease)
            offset_x = 0
        elif motion == "pan_left":
            scale = base_s * 1.05
            offset_x = int(45 * (0.5 - ease))
        elif motion == "pan_right":
            scale = base_s * 1.05
            offset_x = int(45 * (ease - 0.5))
        elif motion == "pan_up":
            scale = base_s * 1.05
            offset_x = 0
            offset_y = int(40 * (0.5 - ease))
        elif motion == "pan_down":
            scale = base_s * 1.05
            offset_x = 0
            offset_y = int(40 * (ease - 0.5))
        elif motion == "zoom_in_pan_right":
            scale = base_s * (1.0 + 0.07 * ease)
            offset_x = int(35 * (ease - 0.5))
        elif motion == "zoom_in_pan_left":
            scale = base_s * (1.0 + 0.07 * ease)
            offset_x = int(35 * (0.5 - ease))
        else:
            # 严格防死板保底：若未显式指定，默认赋予生命呼吸感微推 (Slow Breathing Zoom)
            scale = base_s * (1.0 + 0.05 * ease)
            offset_x = 0

        fw = int(data["sw"] * scale)
        fh = int(data["sh"] * scale)
        fg_resized = data["src"].resize((fw, fh), Image.Resampling.BILINEAR)
        fx = (WIDTH - fw) // 2 + offset_x
        fy = 290 + (1250 - fh) // 2 + offset_y

        frame.paste(fg_resized, (fx, fy))
        draw = ImageDraw.Draw(frame)
        draw.rectangle([fx, fy, fx + fw, fy + fh], outline=(220, 220, 220), width=2)

        for s_st, s_et, sub_img in sub_cache:
            if s_st <= t <= s_et:
                frame.paste(sub_img, (0, 1330), sub_img)
                break

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    proc.wait()
    
    if os.path.exists(mixed_audio):
        os.remove(mixed_audio)
        
    print(f"视频合成成功: {output_mp4} (耗时: {time.time()-t0:.1f}s)")
    return True

# 向后兼容别名
render_history_video = render_short_video
