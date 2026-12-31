# -*- coding: utf-8 -*-
"""
Google Gemini / Imagen AI 水印无损去除工具 (Gemini Watermark Remover)
========================================================================
原理：数学反向 Alpha 混合 (Reverse Alpha Blending)
      Original = (Observed - Alpha * 255) / (1 - Alpha)
特性：
  - 100% 独立单文件，内置 48px / 96px 双尺寸高精度掩码（Base64 封装）
  - 零重绘模糊，完美保留高光、阴影、金属边缘与自然质感
  - 支持作为 Python 模块直接 import 调用：
      from gemini_watermark_remover import remove_gemini_watermark
      remove_gemini_watermark("path/to/image.jpg")
  - 支持命令行传参、拖拽多图/文件夹批处理
"""

import os
import sys
import argparse
import io
import shutil
import base64
from pathlib import Path
from typing import Union, List

# 兼容 Windows 终端 UTF-8 输出
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

import numpy as np
from PIL import Image
import cv2

# 内置 48px 与 96px 掩码 Base64
MASK_48_B64 = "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"
MASK_96_B64 = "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"

ALPHA_FACTOR = 0.30156  # Google Imagen / Gemini 经验最佳 Alpha 衰减系数


def decode_mask(b64_str: str) -> np.ndarray:
    """从 Base64 字符串解码掩码并归一化为 [0, 1] float32"""
    raw = base64.b64decode(b64_str)
    pil_mask = Image.open(io.BytesIO(raw)).convert("L")
    arr = np.array(pil_mask, dtype=np.float32)
    return arr / arr.max()


# 模块全局缓存掩码数组，避免重复解码
CACHED_MASK_48 = None
CACHED_MASK_96 = None


def get_cached_masks():
    global CACHED_MASK_48, CACHED_MASK_96
    if CACHED_MASK_48 is None:
        CACHED_MASK_48 = decode_mask(MASK_48_B64)
    if CACHED_MASK_96 is None:
        CACHED_MASK_96 = decode_mask(MASK_96_B64)
    return CACHED_MASK_48, CACHED_MASK_96


def find_watermark_location(img_bgr: np.ndarray, mask: np.ndarray, search_area_size: int = None):
    """在右下角自适应区域内模板匹配定位四角星水印，并进行亮度增量双重校验防止误判"""
    h, w = img_bgr.shape[:2]
    mh, mw = mask.shape[:2]
    if search_area_size is None:
        sw = max(320, int(w * 0.28))
        sh = max(320, int(h * 0.28))
    else:
        sw = sh = search_area_size

    sy1 = max(0, h - sh)
    sx1 = max(0, w - sw)
    if (h - sy1) <= mh or (w - sx1) <= mw:
        return 0, 0, -1.0, 0.0

    roi_search = img_bgr[sy1:h, sx1:w]
    gray_roi = cv2.cvtColor(roi_search, cv2.COLOR_BGR2GRAY)
    mask_u8 = (mask * 255.0).astype(np.uint8)

    res = cv2.matchTemplate(gray_roi, mask_u8, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res)

    local_x, local_y = max_loc
    x = sx1 + local_x
    y = sy1 + local_y

    # 双重物理校验：真实白色半透明水印中心一定比紧邻外圈更亮，且 alpha 估算合理
    patch = gray_roi[local_y:local_y + mh, local_x:local_x + mw].astype(np.float32)
    core_mask = mask > 0.5
    ring_mask = mask < 0.05
    if core_mask.sum() < 10 or ring_mask.sum() < 10:
        return x, y, -1.0, 0.0

    core_mean = float(patch[core_mask].mean())
    ring_mean = float(patch[ring_mask].mean())
    delta = core_mean - ring_mean
    if delta < 4.0:
        return x, y, -1.0, 0.0

    est_alpha = delta / max(255.0 - ring_mean, 20.0)
    if not (0.08 <= est_alpha <= 0.65):
        return x, y, -1.0, 0.0

    return x, y, float(max_val), float(est_alpha)


def detect_best_star(img_bgr: np.ndarray, mask_size: int = None, min_confidence: float = 0.65):
    """多尺度自动搜索最佳四角星水印"""
    h, w = img_bgr.shape[:2]
    mask48, mask96 = get_cached_masks()

    if mask_size == 48:
        sizes = [48]
    elif mask_size == 96:
        sizes = [96]
    else:
        sizes = [48, 96]
        if min(h, w) >= 1200:
            sizes.extend([112, 128, 136, 144, 160])

    candidates = []
    for sz in sizes:
        if sz == 48:
            m = mask48
        elif sz == 96:
            m = mask96
        else:
            m = cv2.resize(mask96, (sz, sz), interpolation=cv2.INTER_CUBIC)
            m = np.clip(m / max(float(m.max()), 1e-6), 0.0, 1.0)
        x, y, score, est_alpha = find_watermark_location(img_bgr, m)
        if score >= min_confidence:
            candidates.append((score, m, x, y, sz, est_alpha))

    if not candidates:
        return None
    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates[0]


def remove_ai_corner_badge(img_bgr: np.ndarray) -> tuple:
    """检测并无痕修补右下角常见小圆/胶囊形 'AI' 角标"""
    h, w = img_bgr.shape[:2]
    box = max(100, int(min(h, w) * 0.06))
    y1, x1 = max(0, h - box), max(0, w - box)
    sub = img_bgr[y1:h, x1:w]
    gray = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY)

    # 在暗色或中等背景右下角寻找孤立亮色小圆/胶囊块
    bg_med = float(np.median(gray))
    if bg_med > 160:
        return img_bgr, False

    thresh_val = min(230, max(65, int(bg_med + 42)))
    bw = (gray > thresh_val).astype(np.uint8) * 255
    # 闭运算填满胶囊内部的 "AI" 深色字迹
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
    bw_closed = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, k_close)
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(bw_closed, connectivity=8)

    badge_mask = np.zeros_like(bw)
    found = False
    for lbl in range(1, num_labels):
        bx, by, bw_w, bw_h, area = stats[lbl]
        # 典型 AI 胶囊角标：宽 28~85px，高 18~65px，不贴最上/最左边界，宽高比 0.8~2.4
        if 24 <= bw_w <= 95 and 16 <= bw_h <= 75 and 350 <= area <= 5500:
            aspect = bw_w / max(bw_h, 1)
            if 0.8 <= aspect <= 2.5 and bx > 4 and by > 4:
                # 检查内部确实存在高对比度文字像素（非纯白光斑）
                comp_pixels = gray[labels == lbl]
                if float(np.percentile(comp_pixels, 90) - np.percentile(comp_pixels, 10)) >= 20.0:
                    badge_mask[labels == lbl] = 255
                    found = True

    if not found:
        return img_bgr, False

    k_dil = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    badge_mask = cv2.dilate(badge_mask, k_dil, iterations=1)
    full_mask = np.zeros((h, w), dtype=np.uint8)
    full_mask[y1:h, x1:w] = badge_mask
    out_bgr = cv2.inpaint(img_bgr, full_mask, 5, cv2.INPAINT_TELEA)
    return out_bgr, True


def estimate_exact_batch_alpha(img_paths: List[Path], cx: int, cy: int, sz: int):
    """对同分辨率批次图片，通过局部二次曲面背景拟合联合反演像素级精确 Alpha 蒙版"""
    pad = max(14, sz // 6)
    x1 = max(0, cx - pad)
    y1 = max(0, cy - pad)
    x2 = cx + sz + pad
    y2 = cy + sz + pad

    alphas = []
    for p in img_paths:
        im = cv2.imread(str(p), cv2.IMREAD_COLOR)
        if im is None:
            continue
        h, w = im.shape[:2]
        if x2 > w or y2 > h:
            continue
        roi = im[y1:y2, x1:x2].astype(np.float32)
        rh, rw = roi.shape[:2]
        # 检查边缘平滑度，优先选背景相对均匀的图来反演蒙版
        border_mask = ((np.arange(rh)[:, None] < 8) | (np.arange(rh)[:, None] >= rh - 8) |
                       (np.arange(rw)[None, :] < 8) | (np.arange(rw)[None, :] >= rw - 8))
        if float(roi[border_mask].std()) > 45.0:
            continue
        by, bx = np.where(border_mask)
        yy, xx = np.mgrid[0:rh, 0:rw]
        bg = np.zeros_like(roi)
        A = np.column_stack([np.ones_like(bx), bx, by, bx**2, bx * by, by**2])
        for c in range(3):
            coef, _, _, _ = np.linalg.lstsq(A, roi[by, bx, c], rcond=None)
            bg[:, :, c] = (coef[0] + coef[1]*xx + coef[2]*yy +
                           coef[3]*(xx**2) + coef[4]*xx*yy + coef[5]*(yy**2))
        denom = np.maximum(255.0 - bg, 20.0)
        a = np.mean((roi - bg) / denom, axis=2)
        if 0.15 <= float(np.percentile(a, 98)) <= 0.55:
            alphas.append(a)

    if not alphas:
        return None
    alpha_med = np.median(np.stack(alphas, axis=0), axis=0)
    alpha_clean = np.clip(alpha_med, 0.0, 0.85)
    alpha_clean[alpha_clean < 0.025] = 0.0
    if int((alpha_clean > 0.05).sum()) < (sz * sz * 0.15):
        return None
    return x1, y1, x2, y2, alpha_clean.astype(np.float32)


def _save_image_preserve_mode(pil_orig: Image.Image, clean_rgb: np.ndarray, output_path: Path, save_quality: int):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if pil_orig.mode == "RGBA" and output_path.suffix.lower() == ".png":
        alpha_ch = np.array(pil_orig)[:, :, 3:4]
        rgba = np.concatenate([clean_rgb.astype(np.uint8), alpha_ch], axis=2)
        Image.fromarray(rgba, mode="RGBA").save(str(output_path))
    else:
        clean_pil = Image.fromarray(clean_rgb.astype(np.uint8), mode="RGB")
        if output_path.suffix.lower() in [".jpg", ".jpeg"]:
            clean_pil.save(str(output_path), quality=save_quality, subsampling=0)
        else:
            clean_pil.save(str(output_path))


def remove_gemini_watermark(
    img_path: Union[str, Path],
    output_path: Union[str, Path] = None,
    alpha_scale: float = None,
    mask_size: int = None,
    min_confidence: float = 0.65,
    save_quality: int = 98,
    remove_ai_badge: bool = True,
    batch_alpha_override: tuple = None
) -> bool:
    """
    核心去水印函数：支持标准 48/96px 与高清大图多尺度四角星数学逆向还原 + 右下角 AI 角标修补。
    """
    img_path = Path(img_path)
    if not img_path.exists():
        print(f"[错误] 图片不存在: {img_path}")
        return False

    try:
        pil_orig = Image.open(str(img_path))
        pil_rgb = pil_orig.convert("RGB")
    except Exception as e:
        print(f"[错误] 无法读取图片 {img_path.name}: {e}")
        return False

    img_rgb = np.array(pil_rgb, dtype=np.float32)
    img_bgr = cv2.cvtColor(img_rgb.astype(np.uint8), cv2.COLOR_RGB2BGR)

    modified = False
    logs = []

    # 1. 优先尝试同批次精确联合反演蒙版
    if batch_alpha_override is not None:
        bx1, by1, bx2, by2, alpha_exact = batch_alpha_override
        h, w = img_rgb.shape[:2]
        if bx2 <= w and by2 <= h:
            # 验证当前图该位置确实存在增亮四角星（避免在无四角星图如 3.png 上误扣）
            gray_patch = cv2.cvtColor(img_bgr[by1:by2, bx1:bx2], cv2.COLOR_BGR2GRAY).astype(np.float32)
            core = alpha_exact > 0.15
            ring = alpha_exact < 0.01
            if core.sum() > 20 and ring.sum() > 20:
                delta = float(gray_patch[core].mean() - gray_patch[ring].mean())
                if delta > 4.0:
                    roi = img_rgb[by1:by2, bx1:bx2]
                    a3 = alpha_exact[:, :, np.newaxis]
                    recovered = (roi - a3 * 255.0) / np.maximum(1.0 - a3, 0.1)
                    img_rgb[by1:by2, bx1:bx2] = np.where(a3 > 0.005, np.clip(recovered, 0.0, 255.0), roi)
                    img_bgr = cv2.cvtColor(img_rgb.astype(np.uint8), cv2.COLOR_RGB2BGR)
                    modified = True
                    logs.append("批次精确反演去四角星")

    # 2. 若未触发批次蒙版，则进行单图多尺度模板检测
    if not modified:
        det = detect_best_star(img_bgr, mask_size=mask_size, min_confidence=min_confidence)
        if det is not None:
            best_score, best_mask, best_x, best_y, best_sz, est_alpha = det
            use_alpha = alpha_scale if alpha_scale is not None else float(np.clip(est_alpha, 0.24, 0.42))
            x1, x2 = best_x, best_x + best_sz
            y1, y2 = best_y, best_y + best_sz
            roi = img_rgb[y1:y2, x1:x2]
            alpha = (use_alpha * best_mask)[:, :, np.newaxis]
            alpha_safe = np.minimum(alpha, 0.95)
            recovered = (roi - alpha_safe * 255.0) / (1.0 - alpha_safe)
            img_rgb[y1:y2, x1:x2] = np.where(alpha > 0.005, np.clip(recovered, 0.0, 255.0), roi)
            img_bgr = cv2.cvtColor(img_rgb.astype(np.uint8), cv2.COLOR_RGB2BGR)
            modified = True
            logs.append(f"{best_sz}px四角星(置信度{best_score:.2f},α={use_alpha:.2f})")

    # 3. 检测并修补右下角小圆/胶囊形 'AI' 角标
    if remove_ai_badge:
        inpainted_bgr, badge_removed = remove_ai_corner_badge(img_bgr)
        if badge_removed:
            img_rgb = cv2.cvtColor(inpainted_bgr, cv2.COLOR_BGR2RGB).astype(np.float32)
            modified = True
            logs.append("右下角AI角标修补")

    if not modified:
        print(f"[-] {img_path.name}: 未检测到明显水印，跳过")
        return False

    if output_path is None:
        output_path = img_path.with_stem(img_path.stem + "_clean")
    else:
        output_path = Path(output_path)

    _save_image_preserve_mode(pil_orig, img_rgb, output_path, save_quality)
    print(f"[✓] {img_path.name} ({' + '.join(logs)}) -> {output_path.name}")
    return True


def collect_images_from_path(p: Path) -> List[Path]:
    """收集指定路径或目录下的所有支持格式图片"""
    valid_exts = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
    if p.is_file():
        if p.suffix.lower() in valid_exts and not p.stem.endswith("_clean"):
            return [p]
        return []
    elif p.is_dir():
        files = []
        for root, _, filenames in os.walk(p):
            if "_watermarked_backup" in root:
                continue
            for f in sorted(filenames):
                fp = Path(root) / f
                if fp.suffix.lower() in valid_exts and not fp.stem.endswith("_clean"):
                    files.append(fp)
        return files
    return []


def build_batch_consensus_masks(targets: List[Path], mask_size: int = None):
    """按同分辨率分组，预先检测共性四角星位置并联合反演像素级精确 Alpha 蒙版"""
    groups = {}
    for p in targets:
        try:
            with Image.open(str(p)) as im:
                groups.setdefault(im.size, []).append(p)
        except Exception:
            continue

    consensus = {}
    for size_key, paths in groups.items():
        if len(paths) < 2:
            continue
        dets = []
        for p in paths:
            im = cv2.imread(str(p), cv2.IMREAD_COLOR)
            if im is None:
                continue
            det = detect_best_star(im, mask_size=mask_size, min_confidence=0.65)
            if det is not None:
                dets.append(det)
        if len(dets) >= 2:
            xs = [d[2] for d in dets]
            ys = [d[3] for d in dets]
            szs = [d[4] for d in dets]
            med_x, med_y, med_sz = int(np.median(xs)), int(np.median(ys)), int(np.median(szs))
            exact = estimate_exact_batch_alpha(paths, med_x, med_y, med_sz)
            if exact is not None:
                consensus[size_key] = exact
    return consensus


def main():
    parser = argparse.ArgumentParser(description="Google Gemini / Imagen AI 图片水印无损去除工具 v2.0")
    parser.add_argument("paths", nargs="*", help="要处理的图片或文件夹路径")
    parser.add_argument("-o", "--output", help="输出目录或输出文件路径")
    parser.add_argument("--inplace", action="store_true", help="原地覆盖更新（会自动备份至 _watermarked_backup/）")
    parser.add_argument("--size", type=int, choices=[48, 96], help="强制指定水印尺寸 (48 或 96)")
    parser.add_argument("--no-ai-badge", action="store_true", help="禁用右下角 AI 小角标自动修补")
    parser.add_argument("--quiet", action="store_true", help="静默模式，运行结束不暂停命令行")
    args = parser.parse_args()

    args_paths = args.paths
    is_interactive = False

    if not args_paths:
        is_interactive = True
        print("=" * 60)
        print("  Google Gemini / Imagen AI 水印无损去除器 v2.0")
        print("  技术：多尺度反向 Alpha 混合 + 同批精确反演 + AI角标修补")
        print("=" * 60)
        print("\n提示：您可以直接将【单张图片】或【图片文件夹】拖拽到本程序运行。")
        user_input = input("\n请输入或拖入图片文件/文件夹路径（直接按回车则处理当前目录）：").strip()
        user_input = user_input.strip('"').strip("'")
        if not user_input:
            args_paths = [Path(".")]
        else:
            args_paths = [Path(user_input)]

    all_targets = []
    for item in args_paths:
        p = Path(item)
        all_targets.extend(collect_images_from_path(p))

    if not all_targets:
        print("\n[提示] 未找到任何有效的待处理图片文件！")
        if is_interactive and not args.quiet:
            input("\n按回车键退出...")
        return

    print(f"\n找到 {len(all_targets)} 张待处理图片，开始执行无损去水印...\n")

    consensus_masks = build_batch_consensus_masks(all_targets, mask_size=args.size)
    success_count = 0
    backup_done = set()

    for target in all_targets:
        if args.inplace or is_interactive:
            parent_dir = target.parent
            backup_dir = parent_dir / "_watermarked_backup"
            if parent_dir not in backup_done:
                backup_dir.mkdir(exist_ok=True)
                backup_done.add(parent_dir)
            backup_file = backup_dir / target.name
            if not backup_file.exists():
                shutil.copy2(target, backup_file)
            out_path = target
        elif args.output:
            out_p = Path(args.output)
            if out_p.is_dir() or len(all_targets) > 1:
                out_path = out_p / target.name
            else:
                out_path = out_p
        else:
            out_path = target.with_stem(target.stem + "_clean")

        size_key = None
        try:
            with Image.open(str(target)) as im:
                size_key = im.size
        except Exception:
            pass

        if remove_gemini_watermark(
            target,
            output_path=out_path,
            mask_size=args.size,
            remove_ai_badge=not args.no_ai_badge,
            batch_alpha_override=consensus_masks.get(size_key)
        ):
            success_count += 1

    print("\n" + "=" * 60)
    print(f" 处理完成！成功处理: {success_count} / {len(all_targets)} 张图片")
    print("=" * 60)

    if (is_interactive or len(sys.argv) > 1) and not args.quiet:
        input("\n按回车键退出...")


if __name__ == "__main__":
    main()
