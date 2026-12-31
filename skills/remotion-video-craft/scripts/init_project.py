#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Remotion 工程一键脚手架工具 (Remotion Project Initializer)
用法:
    python init_project.py --target "D:/path/to/project/remotion_app" --aspect 9:16 --fps 30
"""

import os
import sys
import argparse
import shutil
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent

def init_remotion_project(target_dir: Path, aspect: str = "9:16", fps: int = 30):
    target_dir = Path(target_dir).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)
    
    is_vertical = (aspect == "9:16")
    template_name = "vertical_9_16" if is_vertical else "widescreen_16_9"
    template_dir = SKILL_DIR / "templates" / template_name
    components_dir = SKILL_DIR / "components"
    
    print(f"🚀 正在初始化 Remotion 工程: {target_dir}")
    print(f"📐 画幅模式: {aspect} ({'1080x1920' if is_vertical else '1920x1080'}), 帧率: {fps} fps")
    
    # 1. 复制模板根文件
    for f in ["package.json", "tsconfig.json", "remotion.config.ts"]:
        src_file = template_dir / f
        if src_file.exists():
            shutil.copy2(src_file, target_dir / f)
            print(f"  + 复制配置文件: {f}")
            
    # 2. 复制 src 目录及核心入口
    src_target = target_dir / "src"
    src_target.mkdir(exist_ok=True)
    
    src_template = template_dir / "src"
    if src_template.exists():
        for f in src_template.glob("*.ts*"):
            shutil.copy2(f, src_target / f.name)
            print(f"  + 复制入口源码: src/{f.name}")
            
    # 3. 复制公共核心动效组件库到 src/components/
    components_target = src_target / "components"
    components_target.mkdir(exist_ok=True)
    if components_dir.exists():
        for comp in components_dir.glob("*.tsx"):
            shutil.copy2(comp, components_target / comp.name)
        print(f"  + 注入通用动效组件库: {len(list(components_dir.glob('*.tsx')))} 个组件至 src/components/")
        
    # 4. 创建 public 静态资源目录
    public_dir = target_dir / "public"
    (public_dir / "audio").mkdir(parents=True, exist_ok=True)
    (public_dir / "images").mkdir(parents=True, exist_ok=True)
    (public_dir / "fonts").mkdir(parents=True, exist_ok=True)
    print(f"  + 创建静态资产目录: public/audio, public/images, public/fonts")
    
    # 5. 创建 out 输出目录
    (target_dir / "out").mkdir(exist_ok=True)
    
    print("\n✅ Remotion 工程初始化成功！")
    print(f"📁 目标目录: {target_dir}")
    print("\n👉 下一步指引：")
    print("  1. 运行: cd \"" + str(target_dir) + "\" && npm install")
    print("  2. 将配音放入 public/audio/，将素材放入 public/images/")
    print("  3. 运行 python srt_to_remotion_data.py 解析字幕与镜头")
    print("  4. 启动实时预览: npx remotion preview src/index.ts")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Remotion Project Initializer")
    parser.add_argument("--target", "-t", required=True, help="目标工程根目录")
    parser.add_argument("--aspect", "-a", choices=["9:16", "16:9"], default="9:16", help="视频画幅 (9:16 竖屏 或 16:9 横屏)")
    parser.add_argument("--fps", "-f", type=int, default=30, help="渲染帧率 (默认 30)")
    
    args = parser.parse_args()
    init_remotion_project(Path(args.target), args.aspect, args.fps)
