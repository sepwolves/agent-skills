import os
import sys
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

FONT_PATH = "C:/Windows/Fonts/msyh.ttc"
WIDTH, HEIGHT = 1080, 1920

def create_dual_split_screen(top_img_path, bottom_img_path, output_path,
                             top_label="前线战火 · 卑微情书", bottom_label="巴黎沙龙 · 纸醉金迷"):
    """
    【模态二：双重视角分屏蒙太奇】
    将两张图片或视频帧上下组合为 9:16（1080x1920），并叠加金属质感发光分割线与时空标签。
    """
    canvas = Image.new("RGB", (WIDTH, HEIGHT), (15, 15, 18))
    split_h = HEIGHT // 2  # 960px

    # 上半屏
    top_src = Image.open(top_img_path).convert("RGB")
    tw, th = top_src.size
    scale_top = max(WIDTH / tw, split_h / th)
    top_resized = top_src.resize((int(tw * scale_top), int(th * scale_top)), Image.Resampling.LANCZOS)
    # 居中裁剪至 1080x960
    left_t = (top_resized.width - WIDTH) // 2
    top_t = (top_resized.height - split_h) // 2
    top_crop = top_resized.crop((left_t, top_t, left_t + WIDTH, top_t + split_h))
    canvas.paste(top_crop, (0, 0))

    # 下半屏
    bot_src = Image.open(bottom_img_path).convert("RGB")
    bw, bh = bot_src.size
    scale_bot = max(WIDTH / bw, split_h / bh)
    bot_resized = bot_src.resize((int(bw * scale_bot), int(bh * scale_bot)), Image.Resampling.LANCZOS)
    left_b = (bot_resized.width - WIDTH) // 2
    top_b = (bot_resized.height - split_h) // 2
    bot_crop = bot_resized.crop((left_b, top_b, left_b + WIDTH, top_b + split_h))
    canvas.paste(bot_crop, (0, split_h))

    # 黄金分割线与发光带
    draw = ImageDraw.Draw(canvas)
    line_y = split_h
    # 外层微光
    for r in range(1, 4):
        draw.line([(0, line_y - r), (WIDTH, line_y - r)], fill=(80, 60, 20), width=1)
        draw.line([(0, line_y + r), (WIDTH, line_y + r)], fill=(80, 60, 20), width=1)
    # 核心金线
    draw.line([(0, line_y), (WIDTH, line_y)], fill=(255, 220, 60), width=3)

    # 绘制两个视角的半透明胶囊标签
    font = ImageFont.truetype(FONT_PATH, 28)
    for text, y_pos in [(top_label, 70), (bottom_label, split_h + 70)]:
        bbox = font.getbbox(text)
        bw_t, bh_t = bbox[2] - bbox[0], bbox[3] - bbox[1]
        x_pos = 50
        # 胶囊底
        draw.rounded_rectangle([x_pos - 16, y_pos - 8, x_pos + bw_t + 16, y_pos + bh_t + 8],
                               radius=16, fill=(15, 15, 20, 210), outline=(218, 165, 32), width=2)
        draw.text((x_pos, y_pos - 2), text, font=font, fill=(255, 235, 160))

    canvas.save(output_path, quality=98)
    print(f"[模态二生成] 双重视角分屏已导出: {output_path}")
    return output_path

def create_historical_receipt(items, title="法兰西帝国皇后·年度败家账单", output_path="历史账单卡.png"):
    """
    【模态三：历史显微镜吃瓜账单体】
    生成长条热敏小票/帝国审计账单卡，带现代物价折算与红色核销印章。
    """
    card_w, card_h = 760, 1080
    receipt = Image.new("RGBA", (card_w, card_h), (250, 248, 240, 255))
    draw = ImageDraw.Draw(receipt)

    font_title = ImageFont.truetype(FONT_PATH, 34)
    font_sub = ImageFont.truetype(FONT_PATH, 22)
    font_item = ImageFont.truetype(FONT_PATH, 26)
    font_price = ImageFont.truetype(FONT_PATH, 26)

    # 虚线撕纸边缘效果（顶部与底部锯齿）
    for x in range(0, card_w, 20):
        draw.polygon([(x, 0), (x + 10, 12), (x + 20, 0)], fill=(0, 0, 0, 0))
        draw.polygon([(x, card_h), (x + 10, card_h - 12), (x + 20, card_h)], fill=(0, 0, 0, 0))

    # 账单标题
    t_box = font_title.getbbox(title)
    draw.text(((card_w - (t_box[2] - t_box[0])) // 2, 45), title, font=font_title, fill=(30, 30, 35))
    draw.text((card_w // 2 - 120, 95), "审计机构：法兰西第一帝国国库署", font=font_sub, fill=(100, 100, 110))

    # 分割线
    draw.line([(40, 135), (card_w - 40, 135)], fill=(180, 180, 185), width=2)

    # 项目逐行打印
    cur_y = 160
    total_modern_cny = 0
    for name, qty, price_historical, price_modern in items:
        draw.text((50, cur_y), name, font=font_item, fill=(20, 20, 25))
        draw.text((50, cur_y + 36), f"数量: {qty} | 当时估值: {price_historical}", font=font_sub, fill=(120, 120, 130))
        
        # 现代折算高亮
        m_text = f"折合今天约 ¥{price_modern}"
        m_box = font_price.getbbox(m_text)
        draw.text((card_w - 50 - (m_box[2] - m_box[0]), cur_y + 12), m_text, font=font_price, fill=(200, 30, 30))
        
        draw.line([(50, cur_y + 75), (card_w - 50, cur_y + 75)], fill=(230, 230, 230), width=1)
        cur_y += 95

    # 底部汇总
    draw.line([(40, cur_y + 20), (card_w - 40, cur_y + 20)], fill=(180, 180, 185), width=2)
    font_summary = ImageFont.truetype(FONT_PATH, 28)
    draw.text((50, cur_y + 40), "年度累计负债总额：", font=font_summary, fill=(30, 30, 35))
    s_status = "严重超标 (濒临破产)"
    s_sbox = font_summary.getbbox(s_status)
    draw.text((card_w - 50 - (s_sbox[2] - s_sbox[0]), cur_y + 40), s_status, font=font_summary, fill=(210, 30, 30))

    # 红色已核销/已过目印章
    stamp_text = "【 拿破仑亲自买单 】"
    s_font = ImageFont.truetype(FONT_PATH, 32)
    s_box = s_font.getbbox(stamp_text)
    sw, sh = s_box[2] - s_box[0], s_box[3] - s_box[1]
    stamp_x, stamp_y = card_w - sw - 70, card_h - 180
    draw.rounded_rectangle([stamp_x - 14, stamp_y - 10, stamp_x + sw + 14, stamp_y + sh + 10],
                           radius=12, outline=(220, 40, 40, 230), width=4)
    draw.text((stamp_x, stamp_y - 2), stamp_text, font=s_font, fill=(220, 40, 40, 230))

    receipt.save(output_path)
    print(f"[模态三生成] 历史吃瓜账单卡已导出: {output_path}")
    return output_path

if __name__ == "__main__":
    top_p = os.path.join("名画素材", "06_阿尔科莱桥上的年轻波拿巴_格罗.jpg")
    bot_p = os.path.join("名画素材", "01_约瑟芬肖像_沙龙局部_热拉尔.jpg")
    if os.path.exists(top_p) and os.path.exists(bot_p):
        create_dual_split_screen(top_p, bot_p, "测试_双重视角分屏.jpg")
        
    # 测试模态三：账单
    items = [
        ("克什米尔高定羊绒披肩", "38条", "12,000 法郎", "820,000"),
        ("全欧洲稀有月季引种育苗", "250个品种", "45,000 法郎", "3,150,000"),
        ("巴黎凡登广场奢华珠宝订购", "14件项链", "120,000 法郎", "8,900,000"),
        ("马尔迈松宫殿恒温温室扩建", "全玻璃穹顶", "80,000 法郎", "5,600,000")
    ]
    create_historical_receipt(items, output_path="测试_皇后消费账单.png")
