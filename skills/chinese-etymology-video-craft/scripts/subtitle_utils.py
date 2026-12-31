# -*- coding: utf-8 -*-
"""
chinese-etymology-video-craft: 汉语言纠错与成语变迁视频专用字幕渲染核心引擎
包含：
1. 智能自适应折行算法 (wrap_subtitle_text):
   - 支持 9:16 (默认 16 字) 与 16:9 宽屏 (默认 24 字) 自动切换
   - 标点优先切分（逗号、句号、分号、问号、顿号），无标点居中对称截断
   - 坚决不修改口播文案原词
2. 真实物理边界绝对对称底衬绘制 (draw_symmetric_subtitles):
   - 利用 font.getbbox 真实像素坐标 actual_top / actual_bottom
   - 上下等距向外拓展 pad_y (14~16px)，彻底消除“字抵下边缘”的视觉不对称
   - 动态行距防重叠 (line_height=84~86px)
"""
from PIL import Image, ImageDraw, ImageFont

def wrap_subtitle_text(text, max_chars=None, width=1080):
    """
    智能折行算法（不修改口播稿）：
    1. 根据画幅自动判定字数上限：宽屏(>=1920)为 24 字，竖屏(<=1080)为 16 字；
    2. 字符数 <= max_chars，保持单行居中；
    3. 超过上限，优先寻找中央附近的逗号、句号、分号、问号等自然标点折行；
    4. 无标点长句，则在正中央对称截断为两行。
    """
    if max_chars is None:
        max_chars = 24 if width >= 1920 else 16
        
    if len(text) <= max_chars:
        return [text]
    
    puncts = ['，', '。', '；', '？', '！', '、', ' ']
    best_split = -1
    min_diff = 999
    
    allow_limit = max_chars + 2
    for idx, char in enumerate(text):
        if char in puncts and 3 <= idx + 1 <= len(text) - 3:
            l1 = idx + 1
            l2 = len(text) - l1
            if l1 <= allow_limit and l2 <= allow_limit:
                diff = abs(l1 - l2)
                if diff < min_diff:
                    min_diff = diff
                    best_split = l1
                    
    if best_split != -1:
        return [text[:best_split].strip(), text[best_split:].strip()]
        
    # 安全防断词中点截断 (Safe Split Point Protection)
    import re
    def is_inside_token(s, idx):
        return (0 < idx < len(s) and 
                bool(re.match(r'[A-Za-z0-9_]', s[idx-1]) and re.match(r'[A-Za-z0-9_]', s[idx])))
    
    mid = len(text) // 2
    safe_mid = mid
    if is_inside_token(text, safe_mid):
        left, right = safe_mid, safe_mid
        while left > 0 and is_inside_token(text, left): left -= 1
        while right < len(text) and is_inside_token(text, right): right += 1
        safe_mid = left if (left > 0 and (safe_mid - left <= right - safe_mid)) else right

    return [text[:safe_mid].strip(), text[safe_mid:].strip()]

def draw_symmetric_subtitles(frame, text, font, base_y=None, width=None, max_chars=None, line_height=86, pad_x=32, pad_y=15):
    """
    像素级严格对称的字幕底垫与防重叠渲染
    - 自动适配 9:16 (base_y=1455, 距底 465px 彻底越过抖音底部合集与文案盲区) 与 16:9 (base_y=940)
    - 绝无上下行粘连重叠，绝无“字抵底部”视觉缺陷
    """
    if width is None:
        width = frame.size[0]
    if base_y is None:
        base_y = 940 if width >= 1920 else 1455
        
    lines = wrap_subtitle_text(text, max_chars=max_chars, width=width)
    draw = ImageDraw.Draw(frame)
    
    total_text_h = len(lines) * line_height
    start_y = base_y - (total_text_h - line_height) // 2
    
    for idx, line in enumerate(lines):
        curr_y = start_y + idx * line_height
        bbox = font.getbbox(line)
        sw = bbox[2] - bbox[0]
        tx = width // 2 - bbox[0] - sw // 2
        
        # 物理边界绝对上下对称外扩
        actual_top = curr_y + bbox[1]
        actual_bottom = curr_y + bbox[3]
        
        box_bg = (
            width // 2 - sw // 2 - pad_x,
            actual_top - pad_y,
            width // 2 + sw // 2 + pad_x,
            actual_bottom + pad_y
        )
        
        overlay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        d_o = ImageDraw.Draw(overlay)
        d_o.rounded_rectangle(box_bg, radius=12, fill=(20, 20, 20, 195))
        frame.paste(overlay, (0, 0), overlay)
        
        # 黑色描边 + 象牙金字身
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if dx*dx + dy*dy <= 4:
                    draw.text((tx + dx, curr_y + dy), line, font=font, fill=(0, 0, 0))
        draw.text((tx, curr_y), line, font=font, fill=(255, 246, 222))
        
    return frame
