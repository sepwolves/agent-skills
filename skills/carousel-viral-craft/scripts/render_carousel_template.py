"""
=============================================================================
爆款多页图文工业级排版渲染模板脚本 (Carousel Automated Typography Engine)
所属技能：carousel-viral-craft
核心特性：
  1. 80%~85% 超透微光毛玻璃态（杜绝笨重实心黑块，透视底图所有质感与细节）
  2. 纯代码矢量符号绘制（杜绝 Dingbats / Emoji 字符导致的 .notdef 方框打叉）
  3. 像素级字间距算法（彻底杜绝多空格导致的字库缺字方框）
  4. 移动端 1080x1440 黄金大字矩阵（正文 31~34pt，主标 40~42pt，封面 100~104pt）
=============================================================================
"""

import os
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1080, 1440

FONT_BOLD = "C:\\Windows\\Fonts\\Noto Sans SC Bold (TrueType).otf"
FONT_YAHEI = "C:\\Windows\\Fonts\\msyhbd.ttc"

def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype(FONT_YAHEI, size)

# -------------------------------------------------------------
# 1. 矢量符号绘制函数（100% 免疫字库缺字，零依赖字符集）
# -------------------------------------------------------------
def draw_vector_arrow(draw, start_x, start_y, length=24, color=(255, 225, 90), width=3):
    """绘制锐利金色导引小箭头"""
    end_x = start_x + length
    end_y = start_y
    draw.line([(start_x, start_y), (end_x, end_y)], fill=color, width=width)
    draw.polygon([
        (end_x, end_y),
        (end_x - 8, end_y - 6),
        (end_x - 6, end_y),
        (end_x - 8, end_y + 6)
    ], fill=color)

def draw_vector_cross(draw, cx, cy, r=8, color=(255, 80, 80), width=3):
    """绘制极简错误/对立红叉 ❌"""
    draw.line([(cx - r, cy - r), (cx + r, cy + r)], fill=color, width=width)
    draw.line([(cx - r, cy + r), (cx + r, cy - r)], fill=color, width=width)

def draw_vector_circle(draw, cx, cy, r=8, color=(80, 220, 100), width=3):
    """绘制正确/大义绿圈 ⭕"""
    draw.ellipse([(cx - r, cy - r), (cx + r, cy + r)], outline=color, width=width)

# -------------------------------------------------------------
# 2. 文本呼吸排布与多层暗影渲染函数
# -------------------------------------------------------------
def draw_spaced_text_centered(draw, y, text, font, spacing, fill, shadow_color=(0, 0, 0, 230), shadow_radius=5):
    """
    通过像素坐标直接计算每个汉字位置，拉开字间距。
    严禁使用空格字符拼接，彻底消灭字体对空格编码缺失引发的方框占位符！
    """
    char_boxes = [draw.textbbox((0, 0), c, font=font) for c in text]
    char_widths = [b[2] - b[0] for b in char_boxes]
    total_w = sum(char_widths) + spacing * (len(text) - 1)
    start_x = (WIDTH - total_w) // 2
    
    # 多层阴影
    curr_x = start_x
    for c, w in zip(text, char_widths):
        for dx in range(-shadow_radius, shadow_radius + 1):
            for dy in range(-shadow_radius, shadow_radius + 1):
                if dx*dx + dy*dy <= shadow_radius*shadow_radius:
                    draw.text((curr_x + dx, y + dy), c, font=font, fill=shadow_color)
        curr_x += w + spacing
        
    # 主文字
    curr_x = start_x
    for c, w in zip(text, char_widths):
        draw.text((curr_x, y), c, font=font, fill=fill)
        curr_x += w + spacing

def draw_text_glow(draw, pos, text, font, fill, glow_color=(0, 0, 0, 230), glow_radius=4):
    """绘制带柔和全向暗影发光的文字，确保在任何复杂底图上清晰浮出"""
    x, y = pos
    for dx in range(-glow_radius, glow_radius + 1):
        for dy in range(-glow_radius, glow_radius + 1):
            if dx*dx + dy*dy <= glow_radius*glow_radius:
                draw.text((x + dx, y + dy), text, font=font, fill=glow_color)
    draw.text((x, y), text, font=font, fill=fill)

# -------------------------------------------------------------
# 3. P1 封面渲染标准范式
# -------------------------------------------------------------
def render_cover_slide(bg_image_path, out_path, badge_text, title_line1, title_line2, sub_text, bottom_cta_text):
    base = Image.open(bg_image_path).convert("RGBA")
    base = base.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    
    txt_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(txt_layer)
    
    f_badge = get_font(FONT_BOLD, 28)
    f_title1 = get_font(FONT_BOLD, 102)
    f_title2 = get_font(FONT_BOLD, 74)
    f_sub = get_font(FONT_BOLD, 36)
    f_bottom = get_font(FONT_BOLD, 32)
    
    # 顶部小标
    bbox_b = draw.textbbox((0, 0), badge_text, font=f_badge)
    bw = bbox_b[2] - bbox_b[0]
    bx = (WIDTH - bw) // 2
    by = 90
    draw.rounded_rectangle([bx - 22, by - 8, bx + bw + 22, by + 44], radius=18, 
                           fill=(0, 0, 0, 45), outline=(235, 190, 75, 180), width=1)
    draw.text((bx, by), badge_text, font=f_badge, fill=(245, 205, 80))
    
    # 主标题第 1 行（金白撞色第一行，102pt 特大字）
    draw_spaced_text_centered(draw, y=165, text=title_line1, font=f_title1, spacing=46, 
                              fill=(255, 218, 70), shadow_radius=5)
    
    # 主标题第 2 行（纯白 74pt）
    bbox_t2 = draw.textbbox((0, 0), title_line2, font=f_title2)
    t2_x = (WIDTH - (bbox_t2[2] - bbox_t2[0])) // 2
    t2_y = 295
    draw_text_glow(draw, (t2_x, t2_y), title_line2, f_title2, fill=(255, 255, 255), glow_radius=4)
    
    # 副标题（36pt）
    bbox_s = draw.textbbox((0, 0), sub_text, font=f_sub)
    sx = (WIDTH - (bbox_s[2] - bbox_s[0])) // 2
    sy = 415
    draw_text_glow(draw, (sx, sy), sub_text, f_sub, fill=(235, 238, 245), glow_radius=3)
    
    # 底部向右引导条（带纯矢量金箭头）
    bbox_bot = draw.textbbox((0, 0), bottom_cta_text, font=f_bottom)
    bot_w = bbox_bot[2] - bbox_bot[0]
    total_w = bot_w + 54
    bot_x = (WIDTH - total_w) // 2
    bot_y = 1330
    draw.rounded_rectangle([bot_x - 28, bot_y - 12, bot_x + total_w + 28, bot_y + 50], 
                           radius=26, fill=(0, 0, 0, 50), outline=(245, 197, 66, 160), width=1)
    draw.text((bot_x, bot_y), bottom_cta_text, font=f_bottom, fill=(255, 225, 90))
    draw_vector_arrow(draw, bot_x + bot_w + 16, bot_y + 19, length=24, color=(255, 225, 90), width=3)
    
    result = Image.alpha_composite(base, txt_layer)
    result.convert("RGB").save(out_path, quality=95)
    print("Cover rendered successfully:", out_path)

# -------------------------------------------------------------
# 4. P2~P9 内页超透微光毛玻璃排版标准范式
# -------------------------------------------------------------
def render_inner_slide(bg_image_path, out_path, num_tag, title_text, rows, is_contrast=False, is_finale=False):
    base = Image.open(bg_image_path).convert("RGBA")
    base = base.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    
    card_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card_layer)
    
    f_num = get_font(FONT_BOLD, 30)
    f_head = get_font(FONT_BOLD, 40)
    f_tag = get_font(FONT_BOLD, 27)
    f_body = get_font(FONT_BOLD, 31)
    f_gold = get_font(FONT_BOLD, 31)
    f_bold = get_font(FONT_BOLD, 32)
    
    # 顶部超透导航条
    hx, hy, hw, hh = 40, 48, 1000, 86
    draw.rounded_rectangle([hx, hy, hx + hw, hy + hh], radius=18, 
                           fill=(18, 20, 26, 55), outline=(218, 165, 32, 130), width=1)
    draw.text((hx + 28, hy + 23), num_tag, font=f_num, fill=(255, 218, 70))
    
    div_x = hx + 28 + draw.textbbox((0, 0), num_tag, font=f_num)[2] - draw.textbbox((0, 0), num_tag, font=f_num)[0] + 20
    draw.line([(div_x, hy + 20), (div_x, hy + hh - 20)], fill=(255, 255, 255, 80), width=1)
    draw.text((div_x + 22, hy + 19), title_text, font=f_head, fill=(255, 255, 255))
    
    # 底部超透信息卡片 (80%~85% 极高通透，让底图细节完美呼吸)
    card_h = 530 if is_finale else 485
    card_y = HEIGHT - card_h - 45
    cx, cy, cw, ch = 40, card_y, 1000, card_h
    draw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=24, 
                           fill=(15, 18, 24, 60), outline=(218, 165, 32, 140), width=1)
    
    tag_colors = {
        'red': (220, 53, 69, 165),
        'gold': (218, 165, 32, 165),
        'green': (40, 167, 69, 165),
        'blue': (30, 120, 210, 165),
        'purple': (120, 60, 200, 165),
        'cyan': (20, 160, 180, 165),
    }
    
    row_count = len(rows)
    spacing_h = ch / row_count
    
    for i, r in enumerate(rows):
        r_y = cy + int(i * spacing_h) + 16
        tag_type = r.get('tag_color', 'gold')
        tag_fill = tag_colors.get(tag_type, (218, 165, 32, 165))
        tag_text = r['tag']
        
        t_box = draw.textbbox((0, 0), tag_text, font=f_tag)
        t_w = t_box[2] - t_box[0] + 28
        pill_x = cx + 24
        pill_h = 42
        
        # 对比卡矢量形状渲染
        if is_contrast and i == 0:
            draw.rounded_rectangle([pill_x, r_y, pill_x + t_w + 24, r_y + pill_h], radius=8, fill=tag_fill)
            draw_vector_cross(draw, pill_x + 18, r_y + 21, r=8, color=(255, 255, 255), width=2)
            draw.text((pill_x + 36, r_y + 6), tag_text, font=f_tag, fill=(255, 255, 255))
            text_start_x = pill_x + t_w + 42
        elif is_contrast and i == 1:
            draw.rounded_rectangle([pill_x, r_y, pill_x + t_w + 24, r_y + pill_h], radius=8, fill=tag_fill)
            draw_vector_circle(draw, pill_x + 18, r_y + 21, r=8, color=(255, 255, 255), width=2)
            draw.text((pill_x + 36, r_y + 6), tag_text, font=f_tag, fill=(255, 255, 255))
            text_start_x = pill_x + t_w + 42
        else:
            draw.rounded_rectangle([pill_x, r_y, pill_x + t_w, r_y + pill_h], radius=8, fill=tag_fill)
            draw.text((pill_x + 14, r_y + 6), tag_text, font=f_tag, fill=(255, 255, 255) if tag_type != 'gold' else (20, 20, 20))
            text_start_x = pill_x + t_w + 22
            
        content = r['text']
        c_fill = r.get('text_fill', (255, 255, 255))
        c_font = f_gold if tag_type == 'gold' and not is_finale else f_body
        if r.get('highlight'):
            c_fill = (255, 225, 90)
            c_font = f_bold
            
        draw.text((text_start_x, r_y + 4), content, font=c_font, fill=c_fill, spacing=8)
        
        if i < row_count - 1:
            div_y = cy + int((i + 1) * spacing_h)
            draw.line([(cx + 24, div_y), (cx + cw - 24, div_y)], fill=(255, 255, 255, 35), width=1)
            
    result = Image.alpha_composite(base, card_layer)
    result.convert("RGB").save(out_path, quality=95)
    print("Inner slide rendered successfully:", out_path)
