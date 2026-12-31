---
name: gemini-watermark-remover
description: >-
  Google Gemini / Imagen AI 图片水印无损去除大师 (Mathematical Reverse Alpha Blending).
  Automatically detects and restores 48px/96px Google AI star watermarks in the bottom-right corner of generated images without inpainting blur, edge distortion, or loss of detail.
---

# Google Gemini / Imagen AI 图片水印无损去除大师 (Gemini Watermark Remover)

专为 **Google Gemini / Imagen AI 生成图片（历史插画、图文、分镜、海报）** 打造的高精度数学逆向无损去水印技能。

---

## 🔬 一、核心去除原理 (Reverse Alpha Blending)

Google Imagen 与 Gemini 在生成的图片右下角压入的水印并非破坏性遮挡，而是标准的**线性半透明 Alpha 叠加**：
$$\text{Observed} = (1 - \alpha) \times \text{Original} + \alpha \times 255$$

通过精确还原的 48px 与 96px 双尺寸 Alpha 蒙版及衰减系数（$\alpha \approx 0.30156$），可以反解出原始像素真实颜色：
$$\text{Original} = \frac{\text{Observed} - \alpha \times 255}{1 - \alpha}$$

> [!TIP]
> **绝对优势**：
> - **零模糊、零变形、零涂抹**：彻底抛弃传统 OpenCV Inpainting（Navier-Stokes/Telea）或 AI 重绘造成的局部模糊、边缘晕染与花纹断裂。
> - **100% 还原复杂底纹**：即使水印压在复杂的欧式复古花边、油画笔触、人物衣褶或网点纹理上，逆运算也能近乎 100% 还原底层原始细节。
> - **全自动双尺寸检测与自适应**：自动在图像右下角搜索匹配 48px 或 96px 水印，智能计算置信度。

---

## 🛠️ 二、工具与脚本路径 (v2.0 工业级多尺度版)

- **核心独立脚本**：
  - `scripts/gemini_watermark_remover.py`

> [!NOTE]
> **v2.0 升级特性**：
> - **自适应搜索区 + 多尺度四角星检测**：自动适配标准 `48px/96px` 及高清大图（如 `1792×2400`、`2K/4K`）的 `112px~160px` 四角星，并增加物理亮度增量双重校验，彻底杜绝无水印角落误扣黑星；
> - **同批次多图联合精确反演 Alpha 蒙版**：批处理同一目录多张同分辨率图片时，自动联合拟合背景提取像素级真实 Alpha 蒙版，连压在复杂边框/细墨线上的水印也能 100% 无损还原；
> - **右下角 `AI` 胶囊角标自动修补**：自动检测并无痕修补右下角常见小圆/胶囊形 `AI` 角标（可用 `--no-ai-badge` 关闭）。

---

## 💻 三、命令行与 Python 调用规范

### 1. 命令行调用 (CLI)

```bash
# 1. 处理单张图片，生成 原文件名_clean.jpg（不破坏原文件）
python scripts/gemini_watermark_remover.py --quiet "path/to/image.jpg"

# 2. 原地覆盖去水印（会自动在同级目录创建 _watermarked_backup/ 备份原图）
python scripts/gemini_watermark_remover.py --inplace --quiet "1.jpg" "2.jpg" "3.jpg"

# 3. 处理整个目录下的所有图片
python scripts/gemini_watermark_remover.py --inplace --quiet "path/to/folder"
```

### 2. Python 模块化调用 (Import API)

```python
from gemini_watermark_remover import remove_gemini_watermark

# 基础调用
success = remove_gemini_watermark("1.jpg", output_path="1_clean.jpg")

# 原地更新
remove_gemini_watermark("1.jpg", output_path="1.jpg")
```
