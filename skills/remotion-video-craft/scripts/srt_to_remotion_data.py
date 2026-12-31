#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SRT 字幕转 Remotion 强类型数据与工程校验工具 (SRT to Remotion Data & Validator)
用法:
    python srt_to_remotion_data.py --srt "path/to/subtitles.srt" --output "src/data.ts" [--script "path/to/script.md"] [--fps 30]
"""

import re
import argparse
from pathlib import Path

def parse_srt_time_to_seconds(time_str: str) -> float:
    """解析 00:01:23,456 格式为浮点秒数"""
    parts = time_str.strip().replace(',', '.').split(':')
    hours = float(parts[0])
    minutes = float(parts[1])
    seconds = float(parts[2])
    return hours * 3600 + minutes * 60 + seconds

def parse_srt(srt_path: Path, fps: int = 30):
    with open(srt_path, 'r', encoding='utf-8-sig') as f:
        content = f.read()

    # 正则提取 SRT 条目
    pattern = re.compile(
        r'(\d+)\s*\n'
        r'(\d{2}:\d{2}:\d{2}[,\.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,\.]\d{3})\s*\n'
        r'([\s\S]*?)(?=\n\s*\n|\Z)'
    )
    
    entries = []
    last_end = 0
    warnings = []

    for match in pattern.finditer(content):
        idx = int(match.group(1))
        start_str = match.group(2)
        end_str = match.group(3)
        raw_text = match.group(4).strip()
        text = " ".join([line.strip() for line in raw_text.splitlines() if line.strip()])
        
        start_sec = parse_srt_time_to_seconds(start_str)
        end_sec = parse_srt_time_to_seconds(end_str)
        
        start_frame = round(start_sec * fps)
        end_frame = round(end_sec * fps)
        
        # 1. 基础时序合法性校验 (来自 Remotion 工业级规范)
        if start_frame < 0:
            warnings.append(f"❌ 字幕 #{idx}: 起始帧小于 0 ({start_frame})")
        if end_frame <= start_frame:
            warnings.append(f"❌ 字幕 #{idx}: 结束帧 ({end_frame}) 未能大于起始帧 ({start_frame})")
        if start_frame < last_end:
            warnings.append(f"⚠️ 字幕 #{idx}: 与上一条字幕发生时间轴重叠 ({start_frame} < {last_end})")
            
        # 2. 单行字数防溢出审查 (GEMINI.md 红线: 汉字 <= 13 字)
        char_count = len(re.sub(r'\s+', '', text))
        if char_count > 13:
            warnings.append(f"⚠️ 字幕 #{idx} 超长预警 ({char_count}字 > 13字红线): \"{text}\"")

        last_end = end_frame
        
        entries.append({
            "id": f"sub-{idx:03d}",
            "startFrame": start_frame,
            "endFrame": end_frame,
            "text": text,
        })
        
    if warnings:
        print("\n🔍 --- 字幕时序与规范审查报告 ---")
        for w in warnings:
            print(f"  {w}")
        print("--------------------------------\n")
    else:
        print("✅ 字幕时序严格校验通过：无反向区间、无未预期重叠、单行长度均合规！")

    return entries

def assert_verbatim(subtitles, script_path: Path):
    with open(script_path, 'r', encoding='utf-8') as f:
        raw_script = f.read()
        
    sub_combined = "".join([s["text"] for s in subtitles])
    clean_sub = re.sub(r'[^\w\u4e00-\u9fa5]', '', sub_combined)
    clean_raw = re.sub(r'[^\w\u4e00-\u9fa5]', '', raw_script)
    
    if clean_sub != clean_raw:
        diff = len(clean_raw) - len(clean_sub)
        print(f"⚠️ [警告] 原稿与字幕文字存在差异 (原稿 {len(clean_raw)} 字 vs 字幕 {len(clean_sub)} 字，相差 {diff} 字)")
    else:
        print("✅ [断言通过] 口播原稿与 SRT 字幕 100% 字字对应！")

def generate_data_ts(subtitles, output_path: Path, fps: int = 30):
    total_frames = max([s["endFrame"] for s in subtitles]) + 30 if subtitles else 300
    
    lines = []
    lines.append("// 自动化生成的 Remotion 强类型数据文件")
    lines.append("import { SubtitleItem } from './types';")
    lines.append("")
    lines.append(f"export const TOTAL_DURATION_FRAMES = {total_frames};")
    lines.append(f"export const VIDEO_FPS = {fps};")
    lines.append("")
    lines.append("export const SUBTITLES: SubtitleItem[] = [")
    for s in subtitles:
        escaped_text = s['text'].replace('"', '\\"')
        lines.append(f"  {{ id: '{s['id']}', startFrame: {s['startFrame']}, endFrame: {s['endFrame']}, text: \"{escaped_text}\" }},")
    lines.append("];")
    lines.append("")
    lines.append("// 默认分镜镜头骨架（可根据实际素材路径扩展）")
    lines.append("export const SHOTS = [")
    lines.append("  { id: 'shot-01', startFrame: 0, endFrame: TOTAL_DURATION_FRAMES, image: 'images/shot_01.jpg', motion: 'zoom_in', chapter: '核心悬念' },")
    lines.append("];")
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))
        
    print(f"✅ 成功生成 Remotion 数据: {output_path} (共 {len(subtitles)} 行字幕，总长 {total_frames} 帧)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SRT to Remotion Data & Validator")
    parser.add_argument("--srt", "-s", required=True, help="SRT 字幕文件路径")
    parser.add_argument("--output", "-o", default="src/data.ts", help="输出 data.ts 路径")
    parser.add_argument("--script", help="可选口播原稿用于 100%% 字字对应断言校验")
    parser.add_argument("--fps", "-f", type=int, default=30, help="渲染帧率")
    
    args = parser.parse_args()
    srt_p = Path(args.srt)
    out_p = Path(args.output)
    
    subs = parse_srt(srt_p, args.fps)
    if args.script:
        assert_verbatim(subs, Path(args.script))
    generate_data_ts(subs, out_p, args.fps)
