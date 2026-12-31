#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Remotion 工业级 CLI 自动化渲染与质检工具 (Remotion CLI Render Engine)
用法:
    python render_video.py --entry src/index.ts --composition MainVideo --out out/final.mp4 [--concurrency 4] [--crf 18]
"""

import sys
import argparse
import subprocess
import time
from pathlib import Path

def render_remotion_video(
    entry: str = "src/index.ts",
    composition: str = "MainVideo",
    output_mp4: str = "out/final_video.mp4",
    concurrency: int = 4,
    crf: int = 18,
    gl: str = "angle",
):
    out_path = Path(output_mp4).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    cmd = [
        "npx", "remotion", "render",
        entry,
        composition,
        str(out_path),
        f"--concurrency={concurrency}",
        f"--crf={crf}",
        "--codec=h264",
        "--pixel-format=yuv420p",
        f"--gl={gl}",
    ]
    
    print("🎬 [Remotion CLI Render] 启动渲染流水线...")
    print(f"  + 入口: {entry}")
    print(f"  + Composition: {composition}")
    print(f"  + 输出目标: {out_path}")
    print(f"  + 并发线程: {concurrency}, CRF: {crf}, GL: {gl}")
    print(f"  + 命令: {' '.join(cmd)}\n")
    
    start_time = time.time()
    try:
        # 在 Windows 环境下通过 shell 运行
        process = subprocess.Popen(
            cmd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding='utf-8',
            errors='replace'
        )
        
        for line in process.stdout:
            sys.stdout.write(line)
            sys.stdout.flush()
            
        process.wait()
        
        if process.returncode != 0:
            print(f"\n❌ [渲染失败] 进程退出码: {process.returncode}")
            sys.exit(process.returncode)
            
    except Exception as e:
        print(f"\n❌ [异常中止] {e}")
        sys.exit(1)
        
    elapsed = time.time() - start_time
    if out_path.exists() and out_path.stat().st_size > 0:
        size_mb = out_path.stat().st_size / (1024 * 1024)
        print(f"\n✨ [渲染成功] 耗时: {elapsed:.2f} 秒, 文件大小: {size_mb:.2f} MB")
        print(f"📁 最终产物: {out_path}")
    else:
        print("\n❌ [文件检验失败] 未能找到有效输出文件！")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Remotion Render Engine")
    parser.add_argument("--entry", "-e", default="src/index.ts", help="入口文件")
    parser.add_argument("--composition", "-c", default="MainVideo", help="Composition ID")
    parser.add_argument("--out", "-o", default="out/final_video.mp4", help="输出 MP4 路径")
    parser.add_argument("--concurrency", type=int, default=4, help="并发 Chromium 实例数")
    parser.add_argument("--crf", type=int, default=18, help="CRF 画面质量 (18~23)")
    parser.add_argument("--gl", default="angle", choices=["angle", "swangle", "vulkan"], help="OpenGL 驱动")
    
    args = parser.parse_args()
    render_remotion_video(
        entry=args.entry,
        composition=args.composition,
        output_mp4=args.out,
        concurrency=args.concurrency,
        crf=args.crf,
        gl=args.gl,
    )
