#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站「暖白纸媒杂志风」双画幅封面渲染引擎 (bilibili-editorial-cover)
输出规范：
  - 封面_16比9_横屏主封面.jpg (1920x1080)
  - 封面_4比3_移动端卡片.jpg  (1440x1080)
  - 坚决不做 3:4 竖屏封面
"""

import argparse
import os
import re
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# Color System & Fonts
# ---------------------------------------------------------------------------
PAPER_RGB = (244, 241, 234)      # #F4F1EA Warm Editorial Ivory
INK_RGB = (20, 20, 20)           # #141414 Rich Charcoal Ink
SLATE_RGB = (78, 76, 71)         # #4E4C47 Secondary Print Slate
MUTED_RGB = (120, 117, 110)      # #78756E Hairline / Issue label
FRAME_MAT_RGB = (252, 250, 246)  # #FCFAF6 Crisp print mat white

TRACKS = {
    "tech": {
        "name": "科技/AI/热点争议",
        "top_bar": (214, 40, 40),          # #D62828 International News Red
        "top_pinstripe": None,
        "tag_bg": (214, 40, 40),
        "tag_fg": (255, 255, 255),
        "accent": (214, 40, 40),
        "highlight_bar": None,
        "stamp_rgb": (214, 40, 40),
        "sub_bar": (214, 40, 40),
    },
    "think": {
        "name": "思辨/商业/认知方法",
        "top_bar": (181, 110, 8),          # #B56E08 Editorial Amber-Gold
        "top_pinstripe": (242, 183, 5),    # #F2B705 Highlighter Gold
        "tag_bg": (26, 26, 26),
        "tag_fg": (242, 183, 5),
        "accent": (20, 20, 20),
        "highlight_bar": (242, 183, 5),
        "stamp_rgb": (181, 110, 8),
        "sub_bar": (181, 110, 8),
    },
    "history": {
        "name": "历史/人物志/深度档案",
        "top_bar": (28, 25, 23),           # #1C1917 Obsidian Ink
        "top_pinstripe": (196, 147, 40),   # #C49328 Antique Gold
        "tag_bg": (28, 25, 23),
        "tag_fg": (232, 195, 90),          # #E8C35A Warm Gold
        "accent": (155, 34, 38),           # #9B2226 Seal Red
        "highlight_bar": None,
        "stamp_rgb": (155, 34, 38),
        "sub_bar": (196, 147, 40),
    },
}

FONT_CJK_SERIF = [
    r"C:\Windows\Fonts\Source Han Serif SC Heavy (TrueType).ttf",
    r"C:\Windows\Fonts\NotoSerifSC-VF.ttf",
    r"C:\Windows\Fonts\Noto Sans SC Bold (TrueType).otf",
    r"C:\Windows\Fonts\msyhbd.ttc",
]
FONT_SANS_BOLD = [
    r"C:\Windows\Fonts\Noto Sans SC Bold (TrueType).otf",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]
FONT_SANS_MED = [
    r"C:\Windows\Fonts\Noto Sans SC Medium (TrueType).otf",
    r"C:\Windows\Fonts\msyh.ttc",
]
FONT_LATIN_EDITORIAL = [
    r"C:\Windows\Fonts\georgiab.ttf",
    r"C:\Windows\Fonts\timesbd.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
]


def pick_font(candidates):
    for p in candidates:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"No font found among: {candidates}")


PATH_SERIF_HEAVY = pick_font(FONT_CJK_SERIF)
PATH_SANS_BOLD = pick_font(FONT_SANS_BOLD)
PATH_SANS_MED = pick_font(FONT_SANS_MED)
PATH_LATIN_ED = pick_font(FONT_LATIN_EDITORIAL)


def _load_cmap(font_path):
    """Load Unicode cmap for per-glyph fallback so missing punctuation never renders as tofu."""
    try:
        from fontTools.ttLib import TTFont
        tt = TTFont(font_path, fontNumber=0)
        return tt.getBestCmap() or None
    except Exception:
        return None


SERIF_CMAP = _load_cmap(PATH_SERIF_HEAVY)


def load_font(path, size):
    return ImageFont.truetype(path, int(round(size)))


# ---------------------------------------------------------------------------
# Procedural Warm Archival Paper Canvas
# ---------------------------------------------------------------------------
def build_paper_canvas(w, h, track_cfg, seed=42):
    rng = np.random.default_rng(seed)
    base = np.zeros((h, w, 3), dtype=np.float32)
    base[:, :, 0] = PAPER_RGB[0]
    base[:, :, 1] = PAPER_RGB[1]
    base[:, :, 2] = PAPER_RGB[2]

    # Subtle paper fiber grain (~3% amplitude, warm organic feel)
    noise_fine = rng.normal(0.0, 2.8, (h, w, 1)).astype(np.float32)
    # Soft low-frequency paper mottling
    sh, sw = max(1, h // 16), max(1, w // 16)
    coarse = rng.normal(0.0, 2.6, (sh, sw)).astype(np.float32)
    coarse_img = Image.fromarray(np.clip(coarse + 128, 0, 255).astype(np.uint8), mode="L")
    coarse_up = np.array(coarse_img.resize((w, h), Image.Resampling.BICUBIC), dtype=np.float32) - 128.0
    arr = np.clip(base + noise_fine + coarse_up[:, :, None] * 0.65, 0, 255).astype(np.uint8)

    img = Image.fromarray(arr, mode="RGB").convert("RGBA")

    # Very subtle edge warmth vignette
    vig = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.rectangle((0, 0, w, h), outline=(160, 150, 134, 28), width=40)
    vig = vig.filter(ImageFilter.GaussianBlur(48))
    img = Image.alpha_composite(img, vig)

    # Flush top accent masthead bar
    draw = ImageDraw.Draw(img)
    bar_h = 14 if w >= 1900 else 12
    draw.rectangle((0, 0, w, bar_h), fill=track_cfg["top_bar"] + (255,))
    if track_cfg["top_pinstripe"]:
        draw.rectangle((0, bar_h, w, bar_h + 4), fill=track_cfg["top_pinstripe"] + (255,))
    return img


# ---------------------------------------------------------------------------
# Mixed-script text measurement & drawing (CJK Heavy Serif + Latin Bold Sans)
# ---------------------------------------------------------------------------
def parse_highlighted_segments(line: str):
    """Parse '【48小时】炸锅' -> [('48小时', True), ('炸锅', False)]."""
    segs = []
    pos = 0
    for m in re.finditer(r"【(.*?)】", line):
        if m.start() > pos:
            segs.append((line[pos:m.start()], False))
        if m.group(1):
            segs.append((m.group(1), True))
        pos = m.end()
    if pos < len(line):
        segs.append((line[pos:], False))
    return segs


def split_script_runs(text: str):
    """Split text into ('cjk' | 'latin', substring) runs.

    ASCII/digits use crisp bold sans; any character missing from PATH_SERIF_HEAVY's
    cmap (e.g., full-width CJK punctuation '？：；，。、“”‘’《》（）【】—·') also
    falls back cleanly to PATH_SANS_BOLD to prevent tofu boxes.
    """
    runs = []
    cur_script = None
    buf = []
    for ch in text:
        is_ascii_latin = bool(re.fullmatch(r"[A-Za-z0-9#+\-_.%:/&'\"!?]", ch))
        missing_in_serif = (SERIF_CMAP is not None) and (ord(ch) not in SERIF_CMAP)
        script = "latin" if (is_ascii_latin or missing_in_serif) else "cjk"
        if script != cur_script:
            if buf:
                runs.append((cur_script, "".join(buf)))
            cur_script = script
            buf = [ch]
        else:
            buf.append(ch)
    if buf:
        runs.append((cur_script, "".join(buf)))
    return runs


def build_headline_runs(line: str, base_size: int, cjk_path=PATH_SERIF_HEAVY, latin_path=PATH_SANS_BOLD):
    """Return list of dicts with font, text, is_hl, script, advance, bbox."""
    f_cjk = load_font(cjk_path, base_size)
    # Slightly tighten Latin sans size so cap-height visually matches CJK serif ideographs
    f_lat = load_font(latin_path, int(round(base_size * 0.94)))
    ascent_cjk, _ = f_cjk.getmetrics()
    ascent_lat, _ = f_lat.getmetrics()

    dummy = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    items = []
    for seg_text, is_hl in parse_highlighted_segments(line):
        for script, chunk in split_script_runs(seg_text):
            font = f_lat if script == "latin" else f_cjk
            asc = ascent_lat if script == "latin" else ascent_cjk
            # Baseline alignment offset relative to CJK serif baseline
            y_off = ascent_cjk - asc
            adv = dummy.textlength(chunk, font=font)
            bb = dummy.textbbox((0, 0), chunk, font=font)
            items.append({
                "text": chunk,
                "font": font,
                "script": script,
                "is_hl": is_hl,
                "advance": adv,
                "y_off": y_off,
                "bbox": bb,
            })
    # Add small micro-kern spacing between adjacent cjk and latin runs for print quality
    total_w = 0.0
    for i, it in enumerate(items):
        gap = 0.0
        if i > 0 and items[i - 1]["script"] != it["script"]:
            # No extra gap before trailing CJK or fallback punctuation
            if not (it["text"] and it["text"][0] in "？！。，：；、”》）!?"):
                gap = base_size * 0.045
        it["gap_before"] = gap
        total_w += gap + it["advance"]
    return items, total_w, ascent_cjk


def fit_headline_size(lines, max_w, start_size, min_size=56):
    size = start_size
    while size >= min_size:
        ok = True
        for ln in lines:
            _, tw, _ = build_headline_runs(ln, size)
            if tw > max_w:
                ok = False
                break
        if ok:
            return size
        size -= 4
    return min_size


def draw_headline_line(canvas, line, x, y, size, track_cfg, align="left", max_w=None):
    """Draw a single mixed-script headline line with inline highlight support."""
    items, tw, ascent_cjk = build_headline_runs(line, size)
    if align == "center" and max_w is not None:
        cur_x = x + (max_w - tw) / 2.0
    else:
        cur_x = float(x)

    # First pass: optional paper-highlighter bar for 'think' track
    hl_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl_layer)
    if track_cfg["highlight_bar"]:
        px = cur_x
        hl_col = track_cfg["highlight_bar"] + (215,)
        for it in items:
            px += it["gap_before"]
            if it["is_hl"]:
                hd.rectangle(
                    (px - 6, y + int(size * 0.56), px + it["advance"] + 6, y + int(size * 1.02)),
                    fill=hl_col,
                )
            px += it["advance"]
        canvas = Image.alpha_composite(canvas, hl_layer)

    draw = ImageDraw.Draw(canvas)
    px = cur_x
    for it in items:
        px += it["gap_before"]
        if it["is_hl"] and not track_cfg["highlight_bar"]:
            color = track_cfg["accent"] + (255,)
        else:
            color = INK_RGB + (255,)
        draw.text((px, y + it["y_off"]), it["text"], font=it["font"], fill=color)
        px += it["advance"]
    return canvas, tw


# ---------------------------------------------------------------------------
# Hero Plate Framing (Print Mat + Ink Border + Crisp Offset Drop Shadow)
# ---------------------------------------------------------------------------
def crop_fill(img_path, target_w, target_h, zoom=1.0, crop_x=0.5, crop_y=0.5, grayscale=False, allow_contain=False):
    im = Image.open(img_path).convert("RGB")
    if grayscale:
        g = ImageOps.grayscale(im)
        g = ImageEnhance.Contrast(g).enhance(1.18)
        im = ImageOps.colorize(g, black=(22, 20, 18), white=(242, 238, 228))

    target_ratio = target_w / target_h
    im_ratio = im.width / im.height

    # Auto-contain when cropping would slice off >30% of the vertical or horizontal composition (e.g. 4:3 art in wide plate)
    if allow_contain and zoom <= 1.01 and (target_ratio / im_ratio > 1.38 or im_ratio / target_ratio > 1.38):
        # Sample border median color so side padding blends seamlessly into archival paper art
        arr = np.array(im)
        border = np.concatenate([arr[0, :, :], arr[-1, :, :], arr[:, 0, :], arr[:, -1, :]], axis=0)
        bg = tuple(int(round(v)) for v in np.median(border, axis=0))
        scale = min(target_w / im.width, target_h / im.height)
        nw = int(round(im.width * scale))
        nh = int(round(im.height * scale))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        resized = ImageEnhance.Contrast(resized).enhance(1.05)
        canvas = Image.new("RGB", (target_w, target_h), bg)
        paste_x = int(round((target_w - nw) * max(0.0, min(1.0, crop_x))))
        paste_y = int(round((target_h - nh) * max(0.0, min(1.0, crop_y))))
        canvas.paste(resized, (paste_x, paste_y))
        return canvas

    if im_ratio > target_ratio:
        new_h = int(round(target_h * zoom))
        new_w = int(round(new_h * im_ratio))
    else:
        new_w = int(round(target_w * zoom))
        new_h = int(round(new_w / im_ratio))
    im = im.resize((new_w, new_h), Image.Resampling.LANCZOS)

    mx = max(0, new_w - target_w)
    my = max(0, new_h - target_h)
    left = int(round(mx * max(0.0, min(1.0, crop_x))))
    top = int(round(my * max(0.0, min(1.0, crop_y))))
    im = im.crop((left, top, left + target_w, top + target_h))
    im = ImageEnhance.Contrast(im).enhance(1.05)
    return im


def place_framed_plate(canvas, img_path, box, zoom=1.0, crop_x=0.5, crop_y=0.5, grayscale=False, mat=14, allow_contain=False):
    """Place hero visual inside a sharp white-matted print frame with crisp offset ink shadow."""
    x0, y0, x1, y1 = box
    fw = x1 - x0
    fh = y1 - y0

    draw = ImageDraw.Draw(canvas)
    # Crisp offset editorial ink shadow (classic print collage depth)
    draw.rectangle((x0 + 10, y0 + 10, x1 + 10, y1 + 10), fill=INK_RGB + (235,))
    # White print mat frame
    draw.rectangle((x0, y0, x1, y1), fill=FRAME_MAT_RGB + (255,), outline=INK_RGB + (255,), width=3)

    inner_w = fw - 2 * mat
    inner_h = fh - 2 * mat
    cropped = crop_fill(
        img_path, inner_w, inner_h,
        zoom=zoom, crop_x=crop_x, crop_y=crop_y,
        grayscale=grayscale, allow_contain=allow_contain,
    )
    canvas.paste(cropped, (x0 + mat, y0 + mat))
    # Subtle inner hairline border around artwork
    draw.rectangle((x0 + mat, y0 + mat, x1 - mat, y1 - mat), outline=(20, 20, 20, 90), width=1)
    return canvas


# ---------------------------------------------------------------------------
# Tilted Editorial Stamp (Supersampled 3x for razor-sharp anti-aliasing)
# ---------------------------------------------------------------------------
def place_editorial_stamp(canvas, text, cx, cy, color_rgb, angle=-8.0, size=34):
    if not text:
        return canvas
    S = 3
    font = load_font(PATH_SANS_BOLD, size * S)
    dummy = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    bb = dummy.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    pad_x, pad_y = 26 * S, 12 * S
    bw = tw + pad_x * 2
    bh = th + pad_y * 2
    pad_outer = 16 * S

    stamp = Image.new("RGBA", (bw + pad_outer * 2, bh + pad_outer * 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    ox, oy = pad_outer, pad_outer
    # Opaque warm-white inner fill so it reads crisply over any ink lines
    sd.rectangle((ox, oy, ox + bw, oy + bh), fill=PAPER_RGB + (242,), outline=color_rgb + (255,), width=5 * S)
    sd.rectangle((ox + 7 * S, oy + 7 * S, ox + bw - 7 * S, oy + bh - 7 * S), outline=color_rgb + (210,), width=2 * S)
    sd.text((ox + pad_x - bb[0], oy + pad_y - bb[1]), text, font=font, fill=color_rgb + (255,))

    rot = stamp.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    final = rot.resize((rot.width // S, rot.height // S), Image.Resampling.LANCZOS)
    canvas.alpha_composite(final, (int(cx - final.width / 2), int(cy - final.height / 2)))
    return canvas


# ---------------------------------------------------------------------------
# Masthead Header (Element 1)
# ---------------------------------------------------------------------------
def draw_masthead(canvas, x0, x1, y, kicker, issue, track_cfg, kicker_size=30, issue_size=22):
    draw = ImageDraw.Draw(canvas)
    fk = load_font(PATH_SANS_BOLD, kicker_size)
    fi = load_font(PATH_LATIN_ED, issue_size)

    # Sharp-cornered editorial category tag
    kb = draw.textbbox((0, 0), kicker, font=fk)
    kw = kb[2] - kb[0]
    kh = kb[3] - kb[1]
    pad_x, pad_y = 22, 10
    tag_h = kh + pad_y * 2
    tag_w = kw + pad_x * 2
    draw.rectangle((x0, y, x0 + tag_w, y + tag_h), fill=track_cfg["tag_bg"] + (255,))
    draw.text((x0 + pad_x - kb[0], y + pad_y - kb[1]), kicker, font=fk, fill=track_cfg["tag_fg"] + (255,))

    # Right minimal uppercase issue label
    if issue:
        ib = draw.textbbox((0, 0), issue.upper(), font=fi)
        iw = ib[2] - ib[0]
        ih = ib[3] - ib[1]
        draw.text((x1 - iw, y + (tag_h - ih) // 2 - ib[1]), issue.upper(), font=fi, fill=MUTED_RGB + (255,))

    # Crisp masthead rule below tag
    rule_y = y + tag_h + 18
    draw.line([(x0, rule_y), (x1, rule_y)], fill=INK_RGB + (235,), width=3)
    draw.line([(x0, rule_y + 6), (x1, rule_y + 6)], fill=INK_RGB + (70,), width=1)
    return rule_y + 6


# ---------------------------------------------------------------------------
# Sub-hook (Element 3)
# ---------------------------------------------------------------------------
def draw_subtitle(canvas, x, y, text, track_cfg, size=40, align="left", max_w=None):
    if not text:
        return
    draw = ImageDraw.Draw(canvas)
    font = load_font(PATH_SANS_MED, size)
    bb = draw.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    bar_w = 8
    gap = 18
    if align == "center" and max_w is not None:
        sx = x + (max_w - (tw + bar_w + gap)) / 2.0
    else:
        sx = float(x)
    draw.rectangle((sx, y + 6, sx + bar_w, y + th + 6), fill=track_cfg["sub_bar"] + (255,))
    draw.text((sx + bar_w + gap - bb[0], y + 6 - bb[1]), text, font=font, fill=SLATE_RGB + (255,))


# ---------------------------------------------------------------------------
# Render 16:9 (1920x1080) & 4:3 (1440x1080)
# ---------------------------------------------------------------------------
def render_16x9(args, track_cfg, out_path):
    W, H = 1920, 1080
    canvas = build_paper_canvas(W, H, track_cfg, seed=42)

    # Full-width editorial masthead
    margin_x = 84
    after_masthead = draw_masthead(canvas, margin_x, W - margin_x, 54, args.kicker, args.issue, track_cfg, kicker_size=30, issue_size=24)

    # Right hero visual plate (strictly clears Bilibili bottom-right duration zone X:1620~1920, Y:960~1080)
    plate_box = (1030, after_masthead + 46, W - margin_x, 916)
    canvas = place_framed_plate(
        canvas, args.image, plate_box,
        zoom=args.zoom, crop_x=args.crop_x, crop_y=args.crop_y,
        grayscale=args.grayscale_bg, mat=14,
    )

    # Left typography column
    left_x = margin_x
    left_max_w = 890
    lines = [ln.strip() for ln in args.title.split("|") if ln.strip()]
    hl_size = fit_headline_size(lines, max_w=left_max_w, start_size=142, min_size=76)
    line_step = int(round(hl_size * 1.28))

    block_h = line_step * len(lines) + (86 if args.subtitle else 0)
    avail_top = after_masthead + 46
    avail_bot = 916
    start_y = avail_top + max(18, (avail_bot - avail_top - block_h) // 2) - 24

    for idx, ln in enumerate(lines):
        canvas, _ = draw_headline_line(canvas, ln, left_x, start_y + idx * line_step, hl_size, track_cfg, align="left")

    # Accent divider rule under headline
    rule_y = start_y + len(lines) * line_step + 14
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((left_x, rule_y, left_x + 168, rule_y + 7), fill=track_cfg["sub_bar"] + (255,))

    if args.subtitle:
        draw_subtitle(canvas, left_x, rule_y + 34, args.subtitle, track_cfg, size=40, align="left")

    # Editorial stamp anchored gracefully at top-right corner of the framed plate (never touching bottom-right safe zone)
    if args.stamp:
        canvas = place_editorial_stamp(
            canvas, args.stamp,
            cx=plate_box[0] + 108,
            cy=plate_box[1] + 54,
            color_rgb=track_cfg["stamp_rgb"],
            angle=args.stamp_angle,
            size=34,
        )

    # Bottom subtle hairline bar (leaves right 320px corner clean & minimal)
    draw = ImageDraw.Draw(canvas)
    draw.line([(margin_x, H - 56), (1560, H - 56)], fill=INK_RGB + (55,), width=2)

    out_rgb = canvas.convert("RGB")
    save_jpeg_under_limit(out_rgb, out_path, max_bytes=2_000_000)
    print(f"✔ 16:9 横屏主封面已生成: {out_path} ({os.path.getsize(out_path)//1024} KB, headline={hl_size}px)")
    return out_rgb


def render_4x3(args, track_cfg, out_path):
    W, H = 1440, 1080
    canvas = build_paper_canvas(W, H, track_cfg, seed=77)

    margin_x = 76
    after_masthead = draw_masthead(canvas, margin_x, W - margin_x, 42, args.kicker, args.issue, track_cfg, kicker_size=28, issue_size=22)

    # Top centered bold 2-line headline for instant mobile dual-column legibility
    lines = [ln.strip() for ln in args.title.split("|") if ln.strip()]
    max_w = W - margin_x * 2
    hl_size = fit_headline_size(lines, max_w=max_w, start_size=122, min_size=76)
    line_step = int(round(hl_size * 1.18))
    start_y = after_masthead + 14

    for idx, ln in enumerate(lines):
        canvas, _ = draw_headline_line(canvas, ln, margin_x, start_y + idx * line_step, hl_size, track_cfg, align="center", max_w=max_w)

    sub_y = start_y + len(lines) * line_step + 10
    if args.subtitle:
        draw_subtitle(canvas, margin_x, sub_y, args.subtitle, track_cfg, size=34, align="center", max_w=max_w)
        plate_top = sub_y + 64
    else:
        plate_top = sub_y + 18

    # Bottom wide framed hero plate (auto-contain prevents cropping tower tops / feet on 4:3 illustrations)
    plate_box = (margin_x, plate_top, W - margin_x, H - 48)
    canvas = place_framed_plate(
        canvas, args.image, plate_box,
        zoom=args.zoom, crop_x=args.crop_x, crop_y=args.crop_y,
        grayscale=args.grayscale_bg, mat=12, allow_contain=True,
    )

    if args.stamp:
        canvas = place_editorial_stamp(
            canvas, args.stamp,
            cx=plate_box[0] + 150,
            cy=plate_box[1] + 68,
            color_rgb=track_cfg["stamp_rgb"],
            angle=args.stamp_angle,
            size=34,
        )

    out_rgb = canvas.convert("RGB")
    save_jpeg_under_limit(out_rgb, out_path, max_bytes=2_000_000)
    print(f"✔ 4:3 移动端卡片封面已生成: {out_path} ({os.path.getsize(out_path)//1024} KB, headline={hl_size}px)")
    return out_rgb


def save_jpeg_under_limit(im, path, max_bytes=2_000_000):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    for q in (95, 92, 88, 84, 80):
        im.save(path, format="JPEG", quality=q, optimize=True)
        if os.path.getsize(path) <= max_bytes:
            return
    im.save(path, format="JPEG", quality=75, optimize=True)


# ---------------------------------------------------------------------------
# Desktop + Mobile Dual-Column Showcase Preview (with Bilibili duration badge)
# ---------------------------------------------------------------------------
def build_showcase(img_16x9, img_4x3, out_path, duration="08:21", title_text=""):
    sw, sh = 1480, 940
    sheet = Image.new("RGB", (sw, sh), (24, 25, 28))
    d = ImageDraw.Draw(sheet)
    f_hdr = load_font(PATH_SANS_BOLD, 28)
    f_lbl = load_font(PATH_SANS_MED, 20)
    f_dur = load_font(PATH_SANS_BOLD, 16)

    d.text((48, 30), "B站「暖白纸媒杂志风」双画幅 & 移动端缩略图验收板", font=f_hdr, fill=(244, 241, 234))

    def paste_with_badge(dst, src, x, y, w, h, badge_txt, label):
        thumb = src.resize((w, h), Image.Resampling.LANCZOS)
        td = ImageDraw.Draw(thumb)
        if badge_txt:
            bb = td.textbbox((0, 0), badge_txt, font=f_dur)
            bw = bb[2] - bb[0] + 14
            bh = bb[3] - bb[1] + 8
            td.rounded_rectangle((w - bw - 8, h - bh - 8, w - 8, h - 8), radius=4, fill=(0, 0, 0))
            td.text((w - bw - 1 - bb[0], h - bh - 4 - bb[1]), badge_txt, font=f_dur, fill=(255, 255, 255))
        dst.paste(thumb, (x, y))
        d.text((x, y + h + 10), label, font=f_lbl, fill=(195, 195, 200))

    # Left: 16:9 desktop card preview (960x540)
    paste_with_badge(sheet, img_16x9, 48, 92, 864, 486, duration, "16:9 横屏主封面（桌面播放器/推荐位 · 模拟右下角时长角标）")
    # Right: 4:3 mobile card preview (460x345)
    paste_with_badge(sheet, img_4x3, 956, 92, 476, 357, duration, "4:3 移动端卡片封面（App 推荐位）")

    # Bottom row: real-scale mobile thumbnails (dark Bilibili feed vs light feed)
    # 16:9 at 360x203
    d.rounded_rectangle((48, 650, 912, 905), radius=14, fill=(18, 19, 22))
    paste_with_badge(sheet, img_16x9, 76, 678, 360, 203, duration, "16:9 暗色信息流 360×203")
    # 4:3 at 320x240 in light feed
    d.rounded_rectangle((480, 650, 880, 905), radius=14, fill=(246, 247, 249))
    thumb_43_sm = img_4x3.resize((276, 207), Image.Resampling.LANCZOS)
    td2 = ImageDraw.Draw(thumb_43_sm)
    bb = td2.textbbox((0, 0), duration, font=f_dur)
    bw = bb[2] - bb[0] + 12
    bh = bb[3] - bb[1] + 6
    td2.rounded_rectangle((276 - bw - 6, 207 - bh - 6, 276 - 6, 207 - 6), radius=4, fill=(0, 0, 0))
    td2.text((276 - bw - bb[0], 207 - bh - 3 - bb[1]), duration, font=f_dur, fill=(255, 255, 255))
    sheet.paste(thumb_43_sm, (502, 668))
    d.text((502, 880), "4:3 浅色双列卡片 276×207", font=load_font(PATH_SANS_MED, 16), fill=(60, 60, 65))

    if title_text:
        d.text((956, 520), "标题可读性对照：", font=f_lbl, fill=(150, 150, 155))
        d.text((956, 558), title_text, font=load_font(PATH_SANS_BOLD, 24), fill=(244, 241, 234))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sheet.save(out_path, format="JPEG", quality=92)
    print(f"✔ 双画幅 & 移动端验收板已生成: {out_path}")


def main():
    parser = argparse.ArgumentParser(description="B站「暖白纸媒杂志风」双画幅封面生成器")
    parser.add_argument("--track", choices=list(TRACKS.keys()), default="tech", help="内容战线配色 (tech / think / history)")
    parser.add_argument("--image", required=True, help="主视觉图片路径")
    parser.add_argument("--kicker", required=True, help="顶部左侧栏目签 (2~6字)")
    parser.add_argument("--issue", default="EDITORIAL", help="顶部右侧极简英文栏目码")
    parser.add_argument("--title", required=True, help="核心双行大字，用 | 分行，用 【...】 高亮关键词")
    parser.add_argument("--subtitle", default="", help="可选 1 行短副钩 (<=14字)")
    parser.add_argument("--stamp", default="", help="可选倾斜编辑印章 (2~4字)")
    parser.add_argument("--stamp-angle", type=float, default=-8.0, help="印章倾斜角度")
    parser.add_argument("--zoom", type=float, default=1.0, help="主图缩放倍率")
    parser.add_argument("--crop-x", type=float, default=0.5, help="主图水平裁切锚点 0~1")
    parser.add_argument("--crop-y", type=float, default=0.5, help="主图垂直裁切锚点 0~1")
    parser.add_argument("--grayscale-bg", action="store_true", help="主图转为报刊黑白网点影调")
    parser.add_argument("--out-dir", default=".", help="输出目录")
    parser.add_argument("--showcase", default="", help="可选：输出桌面+移动端验收预览板 JPG 路径")
    parser.add_argument("--duration", default="08:21", help="仅用于 showcase 模拟时长角标")
    args = parser.parse_args()

    # Hard-block extreme marketing words; warn (non-blocking) on Bilibili throttle-risk words
    combined = f"{args.kicker}{args.title}{args.subtitle}{args.stamp}"
    for bad in ("最", "顶级"):
        if bad in combined:
            raise ValueError(f"❌ 封面文案触发违禁/极限词拦截: '{bad}' in '{combined}'")
    for risky in ("爆头", "私刑", "虐杀", "血腥"):
        if risky in combined:
            print(f"⚠ B站降权风险提示: 封面文案包含高危词 '{risky}'，建议替换为更克制的悬念表达")

    track_cfg = TRACKS[args.track]
    out_16x9 = os.path.join(args.out_dir, "封面_16比9_横屏主封面.jpg")
    out_4x3 = os.path.join(args.out_dir, "封面_4比3_移动端卡片.jpg")

    im16 = render_16x9(args, track_cfg, out_16x9)
    im43 = render_4x3(args, track_cfg, out_4x3)

    if args.showcase:
        build_showcase(im16, im43, args.showcase, duration=args.duration, title_text=args.title.replace("|", " ").replace("【", "").replace("】", ""))


if __name__ == "__main__":
    main()
