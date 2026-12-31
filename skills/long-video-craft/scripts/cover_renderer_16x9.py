# -*- coding: utf-8 -*-
"""
long-video-craft: Dual-Format Cover Generator (Bilibili 16:9 & 4:3 + YouTube 16:9)
----------------------------------------------------------------------------------
Strict Constraints:
1. Bilibili: NEVER produce 3:4! Only generate 16:9 (1920x1080) and 4:3 (1440x1080).
2. YouTube: Generate 16:9 (1920x1080) high-CTR thumbnail.
3. Typography:
   - Header Badge: 30pt~36pt theme capsule with border.
   - Main Title: 90pt~110pt high-impact bold font, dual-color split (Gold + White) with thick black outline.
   - Subtitle: 40pt~48pt clear descriptive hook.
   - Compliance: No sensitive words, no "最" or "顶级".
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"
FONT_REG = "C:/Windows/Fonts/msyh.ttc"

def get_fonts(scale=1.0):
    return {
        "title": ImageFont.truetype(FONT_BOLD, int(104 * scale)),
        "sub": ImageFont.truetype(FONT_BOLD, int(44 * scale)),
        "badge": ImageFont.truetype(FONT_BOLD, int(30 * scale)),
        "card_title": ImageFont.truetype(FONT_BOLD, int(28 * scale)),
        "card_num": ImageFont.truetype(FONT_BOLD, int(48 * scale)),
        "card_text": ImageFont.truetype(FONT_REG, int(22 * scale)),
    }

def draw_dual_color_title(draw, text_part1, text_part2, pos, font, color1=(255, 255, 255), color2=(255, 215, 60), stroke_w=7):
    """Draw a two-color split title with a heavy black outline and 3D shadow."""
    x, y = pos
    full_text = text_part1 + text_part2
    
    # 1. 3D shadow & heavy black stroke
    for ox in range(-stroke_w, stroke_w + 1):
        for oy in range(-stroke_w, stroke_w + 1):
            if ox*ox + oy*oy <= stroke_w*stroke_w:
                draw.text((x + ox, y + oy + 4), full_text, font=font, fill=(0, 0, 0))
                draw.text((x + ox, y + oy), full_text, font=font, fill=(10, 12, 18))
                
    # 2. Text Fill
    draw.text((x, y), text_part1, font=font, fill=color1)
    bbox1 = draw.textbbox((0, 0), text_part1, font=font)
    w1 = bbox1[2] - bbox1[0]
    draw.text((x + w1, y), text_part2, font=font, fill=color2)

def render_16x9_cover(
    bg_image_path=None,
    badge_text="【 深度拆解 · 重磅特辑 】",
    title_p1="认知",
    title_p2="破局法？",
    subtitle_text="颠覆常识的底层机制与全景复盘",
    output_path="视频封面_16比9_1920x1080.jpg",
    theme="knowledge", # 'knowledge' (dark blue/tech) or 'history' (deep warm amber/ink)
    card_info=None
):
    width, height = 1920, 1080
    fonts = get_fonts(1.0)
    
    if bg_image_path and os.path.exists(bg_image_path):
        base = Image.open(bg_image_path).convert("RGBA")
        base = base.resize((width, height), Image.Resampling.LANCZOS)
        # Apply gentle dark overlay
        overlay = Image.new("RGBA", (width, height), (12, 16, 24, 160))
        base = Image.alpha_composite(base, overlay).convert("RGB")
    else:
        # Default gradient background
        base = Image.new("RGB", (width, height), (14, 18, 26))
        draw_tmp = ImageDraw.Draw(base)
        for y in range(height):
            ratio = y / height
            if theme == 'history':
                r = int(22 + (38 - 22) * ratio)
                g = int(18 + (28 - 18) * ratio)
                b = int(14 + (20 - 14) * ratio)
            else:
                r = int(14 + (22 - 14) * ratio)
                g = int(18 + (28 - 18) * ratio)
                b = int(28 + (44 - 28) * ratio)
            draw_tmp.line([(0, y), (width, y)], fill=(r, g, b))
            
    # Add ambient glow
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    if theme == 'history':
        glow_draw.ellipse([width - 800, -200, width + 300, 700], fill=(180, 100, 30, 45))
        glow_draw.ellipse([-200, height - 500, 600, height + 200], fill=(140, 40, 20, 35))
    else:
        glow_draw.ellipse([width - 800, -200, width + 300, 700], fill=(24, 76, 160, 50))
        glow_draw.ellipse([-200, height - 500, 600, height + 200], fill=(212, 120, 30, 35))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    base.paste(Image.alpha_composite(base.convert("RGBA"), glow).convert("RGB"))
    
    draw = ImageDraw.Draw(base)
    
    # 1. Top Badge
    bx, by = 120, 180
    tag_bbox = draw.textbbox((0, 0), badge_text, font=fonts["badge"])
    tw = tag_bbox[2] - tag_bbox[0] + 36
    th = tag_bbox[3] - tag_bbox[1] + 18
    if theme == 'history':
        draw.rounded_rectangle([bx, by, bx + tw, by + th], radius=8, fill=(45, 32, 22), outline=(210, 150, 60), width=2)
        draw.text((bx + 18, by + 8), badge_text, font=fonts["badge"], fill=(255, 215, 120))
    else:
        draw.rounded_rectangle([bx, by, bx + tw, by + th], radius=8, fill=(28, 42, 68), outline=(60, 120, 220), width=2)
        draw.text((bx + 18, by + 8), badge_text, font=fonts["badge"], fill=(120, 200, 255))
        
    # 2. Main Title (Gold + White)
    tx, ty = 120, 260
    draw_dual_color_title(draw, title_p1, title_p2, (tx, ty), fonts["title"], stroke_w=8)
    
    # 3. Subtitle
    sx, sy = 124, 420
    draw.text((sx, sy), subtitle_text, font=fonts["sub"], fill=(210, 220, 235))
    
    # 4. Optional right side info card
    if card_info:
        cx, cy, cw, ch = 1100, 200, 700, 360
        draw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=16, fill=(24, 30, 46, 220), outline=(55, 75, 110), width=2)
        draw.rounded_rectangle([cx, cy, cx + cw, cy + 60], radius=16, fill=(35, 45, 70))
        draw.rectangle([cx, cy + 40, cx + cw, cy + 60], fill=(35, 45, 70))
        draw.text((cx + 25, cy + 16), card_info.get("header", "核心指标解析"), font=fonts["card_title"], fill=(255, 255, 255))
        draw.text((cx + 35, cy + 100), card_info.get("highlight", "TOP 1"), font=fonts["card_num"], fill=(255, 215, 60))
        draw.text((cx + 35, cy + 180), card_info.get("desc", "详细说明..."), font=fonts["card_text"], fill=(180, 195, 215))

    base.save(output_path, quality=98)
    print(f"[+] 16:9 Cover generated: {output_path}")
    return output_path

def render_4x3_cover(
    bg_image_path=None,
    badge_text="【 深度拆解 】",
    title_p1="认知",
    title_p2="破局法？",
    subtitle_text="颠覆常识的底层机制与全景复盘",
    output_path="视频封面_4比3_1440x1080.jpg",
    theme="knowledge"
):
    """Render 4:3 (1440x1080) cover specially tailored for Bilibili mobile app two-column feed."""
    width, height = 1440, 1080
    fonts = get_fonts(0.95)
    
    base = Image.new("RGB", (width, height), (14, 18, 26))
    draw_tmp = ImageDraw.Draw(base)
    for y in range(height):
        ratio = y / height
        r = int(14 + (22 - 14) * ratio)
        g = int(18 + (28 - 18) * ratio)
        b = int(28 + (44 - 28) * ratio)
        draw_tmp.line([(0, y), (width, y)], fill=(r, g, b))
        
    draw = ImageDraw.Draw(base)
    
    # 1. Badge
    bx, by = 90, 220
    tag_bbox = draw.textbbox((0, 0), badge_text, font=fonts["badge"])
    tw = tag_bbox[2] - tag_bbox[0] + 32
    th = tag_bbox[3] - tag_bbox[1] + 16
    draw.rounded_rectangle([bx, by, bx + tw, by + th], radius=8, fill=(28, 42, 68), outline=(60, 120, 220), width=2)
    draw.text((bx + 16, by + 8), badge_text, font=fonts["badge"], fill=(120, 200, 255))
    
    # 2. Main Title
    tx, ty = 90, 300
    draw_dual_color_title(draw, title_p1, title_p2, (tx, ty), fonts["title"], stroke_w=8)
    
    # 3. Subtitle
    sx, sy = 94, 450
    draw.text((sx, sy), subtitle_text, font=fonts["sub"], fill=(210, 220, 235))
    
    base.save(output_path, quality=98)
    print(f"[+] 4:3 Cover generated: {output_path}")
    return output_path

if __name__ == '__main__':
    print("Testing cover rendering...")
    render_16x9_cover(output_path="test_cover_16x9.jpg")
    render_4x3_cover(output_path="test_cover_4x3.jpg")
    if os.path.exists("test_cover_16x9.jpg"):
        os.remove("test_cover_16x9.jpg")
    if os.path.exists("test_cover_4x3.jpg"):
        os.remove("test_cover_4x3.jpg")
    print("Cover generator verified.")
