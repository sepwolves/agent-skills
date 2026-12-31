#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Multi-Ratio Extreme Hook Cover Renderer (xhs-extreme-hook-cover).

Generates crisp covers across Xiaohongshu / Douyin / Bilibili / YouTube:
  - 3:4  -> 1080x1440 (default: Xiaohongshu / Douyin vertical / Video Channel)
  - 4:3  -> 1440x1080 (Douyin horizontal / Bilibili mobile dual-column feed)
  - 16:9 -> 1920x1080 (Bilibili main card / YouTube)

Uses actual ink bounding-box metrics (not loose font ascent/descent), subtle
2-3px strokes with soft layered shadows, pre-measured pills, and inline
[keyword] enlargement/color highlighting with automatic safe-width scaling.
"""

import argparse
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

CN_SANS_BOLD = [
    "Noto Sans SC Bold (TrueType).otf",
    "msyhbd.ttc",
    "simhei.ttf",
    "msyh.ttc",
]

RATIOS: Dict[str, Dict[str, object]] = {
    "3:4": {
        "w": 1080,
        "h": 1440,
        "side_margin": 60,
        "safe_max_w": 960,
        "base_size": 108,
        "hook_font": 36,
        "sub_font": 30,
        "hook_gap": 28,
        "line_gap": 22,
        "sub_gap": 32,
        "top_pad": 135,
        "bottom_pad": 130,
        "default_out": "封面_3比4版_1080x1440.jpg",
    },
    "16:9": {
        "w": 1920,
        "h": 1080,
        "side_margin": 110,
        "safe_max_w": 1700,
        "base_size": 118,
        "hook_font": 38,
        "sub_font": 31,
        "hook_gap": 24,
        "line_gap": 20,
        "sub_gap": 26,
        "top_pad": 90,
        "bottom_pad": 88,
        "default_out": "封面_16比9版_1920x1080.jpg",
    },
    "4:3": {
        "w": 1440,
        "h": 1080,
        "side_margin": 85,
        "safe_max_w": 1270,
        "base_size": 112,
        "hook_font": 36,
        "sub_font": 30,
        "hook_gap": 24,
        "line_gap": 20,
        "sub_gap": 26,
        "top_pad": 90,
        "bottom_pad": 88,
        "default_out": "封面_4比3版_1440x1080.jpg",
    },
}

PRESETS: Dict[str, Dict[str, Tuple[int, int, int]]] = {
    "lifestyle": {
        "main_text": (255, 255, 255),
        "accent_text": (255, 224, 75),    # #FFE04B 活力亮黄
        "hook_bg": (28, 28, 32),          # 深炭黑底贴片
        "hook_border": (255, 224, 75),    # 亮黄细边
        "hook_text": (255, 224, 75),
        "sub_bg": (255, 255, 255),        # 轻盈白底背书条
        "sub_text": (28, 28, 32),
        "stroke": (16, 16, 20),
    },
    "travel": {
        "main_text": (255, 255, 255),
        "accent_text": (255, 213, 79),    # #FFD54F 琥珀金
        "hook_bg": (255, 77, 61),         # #FF4D3D 珊瑚红贴片
        "hook_border": (255, 255, 255),
        "hook_text": (255, 255, 255),
        "sub_bg": (22, 24, 30),
        "sub_text": (255, 245, 225),
        "stroke": (14, 18, 26),
    },
    "budget": {
        "main_text": (255, 255, 255),
        "accent_text": (255, 224, 102),   # #FFE066 暖金
        "hook_bg": (229, 57, 53),         # #E53935 价格红贴片
        "hook_border": (255, 224, 102),
        "hook_text": (255, 255, 255),
        "sub_bg": (20, 20, 24),
        "sub_text": (255, 224, 102),
        "stroke": (16, 14, 16),
    },
    "wellness": {
        "main_text": (255, 253, 247),     # #FFFDF7 象牙白
        "accent_text": (255, 200, 87),    # #FFC857 朱砂暖金
        "hook_bg": (46, 125, 50),         # #2E7D32 草本翠绿
        "hook_border": (255, 253, 247),
        "hook_text": (255, 253, 247),
        "sub_bg": (255, 253, 247),
        "sub_text": (35, 88, 40),
        "stroke": (18, 28, 20),
    },
}


def find_font(candidates: List[str], size: int) -> ImageFont.FreeTypeFont:
    font_dirs = [
        r"C:\Windows\Fonts",
        os.path.expanduser(r"~\AppData\Local\Microsoft\Windows\Fonts"),
        "/usr/share/fonts",
        "/System/Library/Fonts",
    ]
    for name in candidates:
        if os.path.isabs(name) and os.path.exists(name):
            return ImageFont.truetype(name, size)
        for d in font_dirs:
            path = os.path.join(d, name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def parse_highlight_spans(text: str) -> List[Tuple[str, bool]]:
    """Split 'foo [bar] baz' into [('foo ', False), ('bar', True), (' baz', False)]."""
    spans: List[Tuple[str, bool]] = []
    idx = 0
    for m in re.finditer(r"\[([^\]]+)\]", text):
        if m.start() > idx:
            spans.append((text[idx:m.start()], False))
        spans.append((m.group(1), True))
        idx = m.end()
    if idx < len(text):
        spans.append((text[idx:], False))
    return [(s, h) for s, h in spans if s]


def build_directional_scrim(
    canvas_w: int,
    canvas_h: int,
    text_pos: str,
    strength: float,
) -> Image.Image:
    """Create a smooth RGBA dark vignette scrim tuned to the text zone."""
    strength = max(0.0, min(1.0, strength))
    alpha_strip = Image.new("L", (1, canvas_h), 0)
    px = alpha_strip.load()

    for y in range(canvas_h):
        t = y / (canvas_h - 1)
        if text_pos == "bottom":
            if t < 0.34:
                a = 0.0
            else:
                k = (t - 0.34) / 0.66
                a = (k ** 1.35) * 205.0 * strength
        elif text_pos == "top":
            if t > 0.64:
                a = 0.0
            else:
                k = (0.64 - t) / 0.64
                a = (k ** 1.35) * 205.0 * strength
        else:  # center
            dist = abs(t - 0.50)
            if dist > 0.38:
                a = 0.0
            else:
                k = 1.0 - (dist / 0.38)
                a = (k ** 1.15) * 185.0 * strength
        px[0, y] = int(max(0, min(255, round(a))))

    alpha_full = alpha_strip.resize((canvas_w, canvas_h), Image.BILINEAR)
    scrim = Image.new("RGBA", (canvas_w, canvas_h), (10, 12, 16, 0))
    scrim.putalpha(alpha_full)
    return scrim


def compute_stroke_w(font_size: int) -> int:
    """Subtle, crisp 2-3px ink stroke (never heavy cartoon outlines)."""
    return max(2, min(3, int(round(font_size * 0.025))))


def measure_rich_line(
    spans: List[Tuple[str, bool]],
    base_size: int,
    accent_scale: float,
    dummy_draw: ImageDraw.ImageDraw,
) -> Tuple[int, int, int, int, List[Tuple[str, bool, ImageFont.FreeTypeFont, float, int]]]:
    """
    Measure total advance width and ACTUAL ink ascent/descent relative to baseline
    (anchor='ls') including stroke_width so vertical rhythm is tight and accurate.
    """
    stroke_w = compute_stroke_w(base_size)
    total_w = 0.0
    max_ink_asc = 0
    max_ink_desc = 0
    items = []
    f_norm = find_font(CN_SANS_BOLD, base_size)
    f_acc = find_font(CN_SANS_BOLD, int(round(base_size * accent_scale)))

    for i, (text, is_hl) in enumerate(spans):
        font = f_acc if is_hl else f_norm
        bbox = dummy_draw.textbbox(
            (0, 0), text, font=font, anchor="ls", stroke_width=stroke_w
        )
        adv = max(float(font.getlength(text)), float(bbox[2] - bbox[0]))
        # Subtle breathing space around highlighted segments only when adjacent
        pad_l = 4 if (is_hl and i > 0) else 0
        pad_r = 4 if (is_hl and i < len(spans) - 1) else 0
        items.append((text, is_hl, font, adv + pad_r, pad_l))
        total_w += pad_l + adv + pad_r
        max_ink_asc = max(max_ink_asc, -bbox[1])
        max_ink_desc = max(max_ink_desc, bbox[3])

    # Include outer stroke margin on right edge
    return int(round(total_w)) + stroke_w, max_ink_asc, max_ink_desc, stroke_w, items


def fit_rich_line(
    text: str,
    target_size: int,
    accent_scale: float,
    max_width: int,
    dummy_draw: ImageDraw.ImageDraw,
):
    """Auto-scale down font size so the line never overflows max_width."""
    spans = parse_highlight_spans(text)
    size = target_size
    while size >= 44:
        w, asc, desc, sw, items = measure_rich_line(spans, size, accent_scale, dummy_draw)
        if w <= max_width:
            return size, w, asc, desc, sw, items
        size -= 3
    w, asc, desc, sw, items = measure_rich_line(spans, size, accent_scale, dummy_draw)
    return size, w, asc, desc, sw, items


def draw_rich_line_with_shadow(
    base_rgba: Image.Image,
    items,
    total_w: int,
    baseline_y: int,
    align: str,
    side_margin: int,
    palette: Dict[str, Tuple[int, int, int]],
    stroke_w: int,
) -> None:
    """Render rich headline line with soft drop shadow and subtle 2-3px ink stroke."""
    canvas_w = base_rgba.size[0]
    start_x = side_margin if align == "left" else (canvas_w - total_w) // 2

    # Soft shadow layer
    shadow = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    cx = float(start_x)
    for text, is_hl, font, adv, pad_l in items:
        cx += pad_l
        sd.text(
            (cx, baseline_y + 6),
            text,
            font=font,
            fill=(0, 0, 0, 185),
            anchor="ls",
            stroke_width=stroke_w + 2,
            stroke_fill=(0, 0, 0, 160),
        )
        cx += adv
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=8))
    base_rgba.alpha_composite(shadow)

    # Crisp foreground layer
    draw = ImageDraw.Draw(base_rgba)
    cx = float(start_x)
    stroke_rgb = palette["stroke"]
    for text, is_hl, font, adv, pad_l in items:
        cx += pad_l
        color = palette["accent_text"] if is_hl else palette["main_text"]
        draw.text(
            (cx, baseline_y),
            text,
            font=font,
            fill=color + (255,),
            anchor="ls",
            stroke_width=stroke_w,
            stroke_fill=stroke_rgb + (235,),
        )
        cx += adv


def measure_pill(
    text: str,
    font_size: int,
    max_width: int,
    pad_x: int,
    pad_y: int,
    dummy_draw: ImageDraw.ImageDraw,
) -> Tuple[ImageFont.FreeTypeFont, Tuple[int, int, int, int], int, int]:
    """Measure exact pill geometry so vertical stack gaps match actual rendered height."""
    size = font_size
    while size >= 22:
        font = find_font(CN_SANS_BOLD, size)
        bbox = dummy_draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        if tw + pad_x * 2 <= max_width:
            th = bbox[3] - bbox[1]
            return font, bbox, tw + pad_x * 2, th + pad_y * 2
        size -= 2
    font = find_font(CN_SANS_BOLD, size)
    bbox = dummy_draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    return font, bbox, tw + pad_x * 2, th + pad_y * 2


def draw_pill(
    base_rgba: Image.Image,
    text: str,
    font: ImageFont.FreeTypeFont,
    bbox: Tuple[int, int, int, int],
    pw: int,
    ph: int,
    top_y: int,
    align: str,
    side_margin: int,
    bg_rgb: Tuple[int, int, int],
    text_rgb: Tuple[int, int, int],
    border_rgb: Optional[Tuple[int, int, int]] = None,
    border_w: int = 0,
    alpha: int = 244,
) -> None:
    """Draw a crisp rounded pill badge using pre-measured dimensions."""
    canvas_w = base_rgba.size[0]
    x1 = side_margin if align == "left" else (canvas_w - pw) // 2
    y1 = top_y
    x2 = x1 + pw
    y2 = y1 + ph
    radius = ph // 2

    shadow = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle(
        (x1, y1 + 4, x2, y2 + 4),
        radius=radius,
        fill=(0, 0, 0, 110),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=6))
    base_rgba.alpha_composite(shadow)

    draw = ImageDraw.Draw(base_rgba)
    draw.rounded_rectangle(
        (x1, y1, x2, y2),
        radius=radius,
        fill=bg_rgb + (alpha,),
        outline=(border_rgb + (255,)) if (border_rgb and border_w > 0) else None,
        width=border_w,
    )

    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = x1 + (pw - tw) // 2 - bbox[0]
    ty = y1 + (ph - th) // 2 - bbox[1]
    draw.text((tx, ty), text, font=font, fill=text_rgb + (255,))


def render_cover(args: argparse.Namespace) -> Tuple[Path, int, int]:
    cfg = RATIOS[args.ratio]
    canvas_w = int(cfg["w"])
    canvas_h = int(cfg["h"])
    side_margin = int(cfg["side_margin"])
    safe_max_w = int(cfg["safe_max_w"])
    base_size = args.base_size if args.base_size is not None else int(cfg["base_size"])

    palette = PRESETS[args.preset]
    src_img = Image.open(args.image).convert("RGB")
    canvas = ImageOps.fit(
        src_img,
        (canvas_w, canvas_h),
        method=Image.Resampling.LANCZOS,
        centering=(0.5, args.crop_y),
    ).convert("RGBA")

    scrim = build_directional_scrim(canvas_w, canvas_h, args.text_pos, args.scrim_strength)
    canvas.alpha_composite(scrim)

    dummy_draw = ImageDraw.Draw(canvas)
    accent_scale = 1.15

    # Pre-measure all elements using real ink bounds
    hook_meta = None
    if args.hook_pill:
        hook_meta = measure_pill(
            args.hook_pill, int(cfg["hook_font"]), safe_max_w, pad_x=34, pad_y=14, dummy_draw=dummy_draw
        )

    l1_size, l1_w, l1_asc, l1_desc, l1_sw, l1_items = fit_rich_line(
        args.line1, base_size, accent_scale, safe_max_w, dummy_draw
    )
    l1_ink_h = l1_asc + l1_desc

    l2_block = None
    if args.line2:
        l2_block = fit_rich_line(
            args.line2, base_size, accent_scale, safe_max_w, dummy_draw
        )

    sub_meta = None
    if args.sub_pill:
        sub_meta = measure_pill(
            args.sub_pill, int(cfg["sub_font"]), safe_max_w, pad_x=30, pad_y=12, dummy_draw=dummy_draw
        )

    hook_gap = int(cfg["hook_gap"]) if hook_meta else 0
    line_gap = int(cfg["line_gap"]) if l2_block else 0
    sub_gap = int(cfg["sub_gap"]) if sub_meta else 0

    total_block_h = (
        (hook_meta[3] if hook_meta else 0)
        + hook_gap
        + l1_ink_h
        + (line_gap + (l2_block[2] + l2_block[3]) if l2_block else 0)
        + sub_gap
        + (sub_meta[3] if sub_meta else 0)
    )

    if args.text_pos == "top":
        block_top = int(cfg["top_pad"])
    elif args.text_pos == "center":
        block_top = (canvas_h - total_block_h) // 2
    else:
        block_top = canvas_h - int(cfg["bottom_pad"]) - total_block_h

    cursor_y = block_top

    # 1. Top hook pill
    if hook_meta:
        hf, hb, hpw, hph = hook_meta
        draw_pill(
            canvas,
            args.hook_pill,
            hf,
            hb,
            hpw,
            hph,
            top_y=cursor_y,
            align=args.align,
            side_margin=side_margin,
            bg_rgb=palette["hook_bg"],
            text_rgb=palette["hook_text"],
            border_rgb=palette["hook_border"],
            border_w=3,
            alpha=246,
        )
        cursor_y += hph + hook_gap

    # 2. Headline line 1
    draw_rich_line_with_shadow(
        canvas,
        l1_items,
        l1_w,
        baseline_y=cursor_y + l1_asc,
        align=args.align,
        side_margin=side_margin,
        palette=palette,
        stroke_w=l1_sw,
    )
    cursor_y += l1_ink_h

    # 3. Headline line 2
    if l2_block:
        _, l2_w, l2_asc, l2_desc, l2_sw, l2_items = l2_block
        cursor_y += line_gap
        draw_rich_line_with_shadow(
            canvas,
            l2_items,
            l2_w,
            baseline_y=cursor_y + l2_asc,
            align=args.align,
            side_margin=side_margin,
            palette=palette,
            stroke_w=l2_sw,
        )
        cursor_y += l2_asc + l2_desc

    # 4. Bottom proof / CTA pill
    if sub_meta:
        sf, sb, spw, sph = sub_meta
        cursor_y += sub_gap
        draw_pill(
            canvas,
            args.sub_pill,
            sf,
            sb,
            spw,
            sph,
            top_y=cursor_y,
            align=args.align,
            side_margin=side_margin,
            bg_rgb=palette["sub_bg"],
            text_rgb=palette["sub_text"],
            alpha=238,
        )

    out_str = args.output if args.output else str(cfg["default_out"])
    out_path = Path(out_str)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(str(out_path), quality=98, subsampling=0)
    return out_path, canvas_w, canvas_h


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render multi-ratio (3:4 / 16:9 / 4:3) Extreme Hook covers."
    )
    parser.add_argument("--image", required=True, help="Background photo path")
    parser.add_argument(
        "--ratio",
        choices=list(RATIOS.keys()),
        default="3:4",
        help="Target aspect ratio: 3:4 (XHS/DY vertical/Video Channel), 4:3 (DY horizontal/Bilibili feed), 16:9 (Bilibili/YT)",
    )
    parser.add_argument(
        "--preset",
        choices=list(PRESETS.keys()),
        default="lifestyle",
        help="Color preset matching the Extreme Hook formula",
    )
    parser.add_argument("--hook-pill", default="", help="Top complementary hook pill text")
    parser.add_argument(
        "--line1",
        required=True,
        help="Main headline line 1 (wrap [keywords] to enlarge & highlight)",
    )
    parser.add_argument(
        "--line2",
        default="",
        help="Main headline line 2 (wrap [keywords] to enlarge & highlight)",
    )
    parser.add_argument("--sub-pill", default="", help="Bottom light proof/CTA pill text")
    parser.add_argument(
        "--text-pos",
        choices=["top", "center", "bottom"],
        default="bottom",
        help="Vertical anchor for the typography stack",
    )
    parser.add_argument(
        "--align",
        choices=["center", "left"],
        default="center",
        help="Horizontal alignment for text and pills",
    )
    parser.add_argument(
        "--base-size",
        type=int,
        default=None,
        help="Optional override for base font size before auto-fitting",
    )
    parser.add_argument(
        "--crop-y",
        type=float,
        default=0.35,
        help="Vertical crop anchor for background photo (0.0 top .. 1.0 bottom)",
    )
    parser.add_argument(
        "--scrim-strength",
        type=float,
        default=0.78,
        help="Directional dark gradient scrim strength (0.0 .. 1.0)",
    )
    parser.add_argument(
        "--output",
        default="",
        help="Output JPEG path (auto-named by ratio when omitted)",
    )

    args = parser.parse_args()
    out_path, cw, ch = render_cover(args)
    print(f"Rendered {args.ratio} Extreme Hook cover -> {out_path} ({cw}x{ch})")


if __name__ == "__main__":
    main()
