# -*- coding: utf-8 -*-
"""
long-video-craft: High-Density 1080P Knowledge Slide Generator
--------------------------------------------------------------
Mode B (knowledge_explainer) asset generator.
Renders clean, cinematic, dark-themed 1920x1080 slides:
1. Comparison Slide (A vs B contrast)
2. Formula / Model Slide (Formula callout + parameter breakdown)
3. 3-Card Multi-Factor Slide (Horizontal step/factor analysis)
4. Key Takeaway Big Stat Slide (Prominent metric + insight bullets)
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

WIDTH, HEIGHT = 1920, 1080
FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"
FONT_REG = "C:/Windows/Fonts/msyh.ttc"

def get_fonts():
    return {
        "header_title": ImageFont.truetype(FONT_BOLD, 46),
        "header_sub": ImageFont.truetype(FONT_REG, 26),
        "header_tag": ImageFont.truetype(FONT_BOLD, 22),
        "card_h": ImageFont.truetype(FONT_BOLD, 30),
        "card_p": ImageFont.truetype(FONT_REG, 22),
        "card_bold": ImageFont.truetype(FONT_BOLD, 24),
        "formula_big": ImageFont.truetype(FONT_BOLD, 64),
        "num_big": ImageFont.truetype(FONT_BOLD, 52),
    }

def create_base_canvas(tag="理论拆解", title="核心模型推演", desc=""):
    img = Image.new("RGB", (WIDTH, HEIGHT), (14, 18, 26))
    draw = ImageDraw.Draw(img)
    
    # Subtle vertical gradient
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(14 + (22 - 14) * ratio)
        g = int(18 + (26 - 18) * ratio)
        b = int(26 + (36 - 26) * ratio)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))
        
    # Top accent line
    draw.rectangle([0, 0, WIDTH, 5], fill=(50, 120, 240))
    
    fonts = get_fonts()
    # Badge
    tag_bbox = draw.textbbox((0, 0), tag, font=fonts["header_tag"])
    tw = tag_bbox[2] - tag_bbox[0] + 28
    th = tag_bbox[3] - tag_bbox[1] + 14
    draw.rounded_rectangle([80, 44, 80 + tw, 44 + th], radius=6, fill=(28, 44, 72), outline=(60, 130, 240), width=1)
    draw.text((94, 50), tag, font=fonts["header_tag"], fill=(130, 205, 255))
    
    # Title
    draw.text((80 + tw + 24, 42), title, font=fonts["header_title"], fill=(255, 255, 255))
    
    # Subtitle
    if desc:
        draw.text((80, 106), desc, font=fonts["header_sub"], fill=(165, 185, 210))
        
    draw.line([(80, 150), (WIDTH - 80, 150)], fill=(36, 48, 70), width=1)
    return img, draw, fonts

def render_comparison_slide(output_path, tag, title, desc, left_title, left_items, right_title, right_items):
    """Render a dual-card comparison slide (e.g. 传统认知 vs 底层真相)."""
    img, draw, fonts = create_base_canvas(tag, title, desc)
    
    card_w = 840
    card_h = 780
    y_start = 200
    
    # Left Card (Traditional / Myth)
    lx = 80
    draw.rounded_rectangle([lx, y_start, lx + card_w, y_start + card_h], radius=16, fill=(20, 24, 34), outline=(48, 56, 75), width=2)
    draw.rounded_rectangle([lx, y_start, lx + card_w, y_start + 68], radius=16, fill=(30, 36, 52))
    draw.rectangle([lx, y_start + 45, lx + card_w, y_start + 68], fill=(30, 36, 52))
    draw.text((lx + 32, y_start + 18), left_title, font=fonts["card_h"], fill=(230, 100, 100))
    
    cy = y_start + 100
    for item in left_items:
        draw.ellipse([lx + 36, cy + 8, lx + 48, cy + 20], fill=(210, 80, 80))
        draw.text((lx + 64, cy), item, font=fonts["card_p"], fill=(190, 200, 215))
        cy += 70
        
    # Right Card (Truth / Deconstruction)
    rx = WIDTH - 80 - card_w
    draw.rounded_rectangle([rx, y_start, rx + card_w, y_start + card_h], radius=16, fill=(22, 30, 46), outline=(60, 120, 220), width=2)
    draw.rounded_rectangle([rx, y_start, rx + card_w, y_start + 68], radius=16, fill=(35, 52, 85))
    draw.rectangle([rx, y_start + 45, rx + card_w, y_start + 68], fill=(35, 52, 85))
    draw.text((rx + 32, y_start + 18), right_title, font=fonts["card_h"], fill=(255, 215, 60))
    
    cy = y_start + 100
    for item in right_items:
        draw.ellipse([rx + 36, cy + 8, rx + 48, cy + 20], fill=(255, 215, 60))
        draw.text((rx + 64, cy), item, font=fonts["card_p"], fill=(255, 255, 255))
        cy += 70
        
    img.save(output_path, quality=98)
    print(f"[+] Comparison slide saved: {output_path}")

def render_formula_slide(output_path, tag, title, desc, formula_str, params):
    """Render a formula/model explainer slide."""
    img, draw, fonts = create_base_canvas(tag, title, desc)
    
    # Formula Box
    fx, fy, fw, fh = 120, 200, WIDTH - 240, 180
    draw.rounded_rectangle([fx, fy, fx + fw, fy + fh], radius=16, fill=(25, 35, 56), outline=(65, 130, 240), width=2)
    
    # Centered formula
    fbox = draw.textbbox((0, 0), formula_str, font=fonts["formula_big"])
    fw_text = fbox[2] - fbox[0]
    draw.text((fx + (fw - fw_text) // 2, fy + 50), formula_str, font=fonts["formula_big"], fill=(255, 215, 60))
    
    # Parameter breakdown cards
    py = 430
    for i, (param_name, param_desc) in enumerate(params):
        draw.rounded_rectangle([fx, py, fx + fw, py + 90], radius=12, fill=(20, 26, 38), outline=(45, 55, 75), width=1)
        draw.text((fx + 35, py + 26), param_name, font=fonts["card_h"], fill=(120, 200, 255))
        draw.text((fx + 240, py + 30), param_desc, font=fonts["card_p"], fill=(210, 220, 235))
        py += 115
        
    img.save(output_path, quality=98)
    print(f"[+] Formula slide saved: {output_path}")

if __name__ == '__main__':
    print("rich_slide_generator module ready.")
