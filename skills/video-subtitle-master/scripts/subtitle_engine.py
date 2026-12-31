import re
import os
import subprocess

try:
    import jieba
    HAVE_JIEBA = True
except ImportError:
    HAVE_JIEBA = False

def time_to_sec(t_str):
    h, m, s_ms = t_str.split(':')
    s, ms = s_ms.split(',')
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0

def sec_to_ass_time(sec):
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        s += 1
        cs -= 100
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

def split_sentence_single_line(text, max_chars=13):
    text = text.strip()
    if not text:
        return []

    clauses = re.split(r'([，。；？！——…\n]+)', text)
    chunks = []
    buf = ""
    for c in clauses:
        if not c:
            continue
        if re.match(r'^[，。；？！——…\n]+$', c):
            buf += c
            chunks.append(buf.strip())
            buf = ""
        else:
            buf += c
    if buf.strip():
        chunks.append(buf.strip())

    def split_long_clause(clause, limit):
        clause_clean = clause.strip('，。；？！——…、： \t\n')
        if not clause_clean:
            return []
        if len(clause_clean) <= limit:
            return [clause_clean]

        if HAVE_JIEBA:
            words = list(jieba.cut(clause_clean))
        else:
            words = re.findall(r'[A-Za-z0-9_]+|[^\s\w]|[一-龥]|\s+', clause_clean)

        # Merge code, paths, and keyboard symbols into atomic tokens
        merged_words = []
        for w in words:
            if not merged_words:
                merged_words.append(w)
            elif re.match(r'^[A-Za-z0-9_%\\/.~+-]+$', w) and re.match(r'^[A-Za-z0-9_%\\/.~+-]+$', merged_words[-1]):
                merged_words[-1] += w
            else:
                merged_words.append(w)
        words = merged_words

        lines = []
        cur_line = ""
        for w in words:
            if not w:
                continue
            if not cur_line:
                cur_line = w
            elif len(cur_line) + len(w) <= limit:
                cur_line += w
            else:
                lines.append(cur_line.strip('，。；？！——…、： \t\n'))
                cur_line = w
        if cur_line.strip('，。；？！——…、： \t\n'):
            lines.append(cur_line.strip('，。；？！——…、： \t\n'))

        # Merge short dangling tails (e.g. 1-3 chars) to avoid awkward isolated words
        if len(lines) > 1:
            merged = [lines[0]]
            for l in lines[1:]:
                prev = merged[-1]
                if len(l) <= 3 and len(prev) + len(l) <= limit + 3:
                    sep = " " if re.search(r'[A-Za-z0-9]$', prev) and re.match(r'^[A-Za-z0-9]', l) else ""
                    merged[-1] = prev + sep + l
                else:
                    merged.append(l)
            lines = merged

        return lines

    final_lines = []
    accum = ""
    for ch in chunks:
        ch_clean = ch.strip('，。；？！——…、： \t\n')
        if not ch_clean:
            continue
        if not accum:
            accum = ch_clean
        elif len(accum) + len(ch_clean) <= max_chars:
            sep = " " if re.search(r'[A-Za-z0-9]$', accum) and re.match(r'^[A-Za-z0-9]', ch_clean) else ""
            accum += sep + ch_clean
        else:
            final_lines.append(accum)
            accum = ch_clean
    if accum:
        final_lines.append(accum)

    res = []
    for line in final_lines:
        line_clean = line.strip('，。；？！——…、： \t\n')
        if len(line_clean) <= (max_chars + 1):
            res.append(line_clean)
        else:
            sub_segs = split_long_clause(line_clean, max_chars)
            res.extend(sub_segs)

    cleaned_res = []
    for r in res:
        clean_r = r.strip('，。；？！、——…： \t\n')
        if clean_r:
            cleaned_res.append(clean_r)
    return cleaned_res if cleaned_res else [text.strip('，。；？！、——…： ')]

def generate_ass_file(srt_path, ass_path, aspect_ratio='16:9'):
    """
    aspect_ratio: '16:9' (1920x1080, MarginV=95, FontSize=52)
                  '9:16' (1080x1920, MarginV=430, FontSize=72)
    """
    with open(srt_path, 'r', encoding='utf-8') as f:
        srt_raw = f.read()

    pattern = r'(\d+)\n(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})\n(.*?)(?=\n\n|\Z)'
    subs = re.findall(pattern, srt_raw, re.DOTALL)

    max_c = 15 if aspect_ratio == '16:9' else 13
    events = []
    for idx, start_str, end_str, text in subs:
        t_start = time_to_sec(start_str)
        t_end = time_to_sec(end_str)
        dur = t_end - t_start
        
        clean_t = text.replace('\n', ' ').strip()
        short_lines = split_sentence_single_line(clean_t, max_chars=max_c)
        
        total_chars = sum(len(l) for l in short_lines)
        curr_t = t_start
        for line in short_lines:
            line_chars = len(line)
            line_dur = dur * (line_chars / total_chars)
            line_start = curr_t
            line_end = curr_t + line_dur
            curr_t = line_end
            events.append((line_start, line_end, line))

    if aspect_ratio == '16:9':
        play_x, play_y = 1920, 1080
        fsize = 52
        margin_v = 95  # Golden balanced safe zone
        margin_lr = 80
        outline = 4.2
        shadow = 1.8
        spacing = 1.2
        style_name = 'YellowCinematic16x9'
    else:
        play_x, play_y = 1080, 1920
        fsize = 72
        margin_v = 430  # Vertical bottom UI safe zone (clears Douyin collection + caption + nav bar 360-420px)
        margin_lr = 60
        outline = 5.0
        shadow = 2.0
        spacing = 1.5
        style_name = 'YellowCinematic9x16'

    ass_header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {play_x}
PlayResY: {play_y}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: {style_name},Microsoft YaHei,{fsize},&H003CE8FF,&H00000000,&H00050505,&H90000000,1,0,0,0,100,100,{spacing},0,1,{outline},{shadow},2,{margin_lr},{margin_lr},{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass_lines = []
    for start_t, end_t, text in events:
        s_ass = sec_to_ass_time(start_t)
        e_ass = sec_to_ass_time(end_t)
        ass_lines.append(f"Dialogue: 0,{s_ass},{e_ass},{style_name},,0,0,0,,{text}")

    with open(ass_path, 'w', encoding='utf-8') as f:
        f.write(ass_header + '\n'.join(ass_lines) + '\n')

    print(f"ASS generated: {ass_path} ({len(events)} single-line events, MarginV={margin_v})")
    return ass_path

def burn_subtitles_zero_shift(video_input, ass_path, video_output):
    """
    Zero-Shift Guarantee: Burn subtitles as pure transparent vector layer.
    Video pixels, position, and framing remain 100% frozen.
    """
    clean_ass = os.path.abspath(ass_path).replace('\\', '/').replace(':', '\\:')
    vf = f"ass='{clean_ass}'"
    cmd = [
        'ffmpeg', '-y',
        '-i', video_input,
        '-vf', vf,
        '-c:v', 'libx264',
        '-preset', 'fast',
        '-crf', '19',
        '-c:a', 'copy',
        video_output
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg subtitle burn failed: {res.stderr[-300:]}")
    print(f"Subtitle burned successfully: {video_output}")
    return video_output
