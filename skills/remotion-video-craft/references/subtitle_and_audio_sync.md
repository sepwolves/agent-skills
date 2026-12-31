# 字幕与音频毫秒级锁死规范 (Subtitle & Audio Synchronization Protocol)

在短视频制作中，音画不同步、字幕吞字改字、两张皮是导致跳出率激增的首要死穴。本规程无条件遵守 `GEMINI.md` 核心硬性宪法。

---

## 📌 核心红线硬性宪法 (Hard Constraints)

1. 🎙️ **口播与字幕 100% 字字对应 (Verbatim Lock)**：
   - 作者口播原稿为**唯一绝对真理源**。配音读何字，字幕显何字；
   - 严禁为了排版方便擅自精简定语、合并句子或缩写词汇。
2. 📏 **单行防溢出与自然断句 (Natural Chunking ≤13字)**：
   - 同一瞬间屏幕上**仅允许显示一行单行字幕**，严禁双行堆叠；
   - 单行汉字严格锁死在 **8 ~ 13 个字**以内。长句必须按照标点符号和语义呼吸气口物理切分为顺延单行。
3. 🛡️ **交互安全区基准线 (MarginV)**：
   - **9:16 竖屏（1080×1920）**：严格定为 **`bottom: 430px`**，两侧预留 `padding: 0 60px`，彻底越过抖音/小红书底部合集条、双行文案描述、胶片唱片及右侧竖排互动按钮；
   - **16:9 横屏（1920×1080）**：严格定为 **`bottom: 95px`**。
4. 🎨 **视觉标准与高对比度**：
   - 竖屏字号 **52pt ~ 72pt 粗黑体**；
   - 主色玉润纯白，重点词动态点亮为**耀金流光（`#FFDE59` / `#FFE83C`）**；
   - 必须配置 4~5px 实心纯黑描边与立体阴影，在浅色/深色背景上均极度清晰；
   - 背后配置半透明磨砂圆角背板（`background: rgba(10, 10, 16, 0.42)`, `backdrop-filter: blur(8px)`）。

---

## 2. 毫秒级时序换算公式 (Milliseconds to Frames)

Remotion 的时序驱动是帧（Frame），音频和 SRT 是秒或毫秒。必须使用**四舍五入对齐**避免累积漂移：

```typescript
// 毫秒转帧编号
export const msToFrame = (ms: number, fps: number = 30): number => {
  return Math.round((ms / 1000) * fps);
};

// 秒转帧编号
export const secToFrame = (sec: number, fps: number = 30): number => {
  return Math.round(sec * fps);
};
```

### 帧边界锁定：
每一个字幕项的生命周期在数组中必须定义明确：
```typescript
export interface SubtitleItem {
  id: string;
  startFrame: number;
  endFrame: number;
  text: string;
  keywords?: string[]; // 触发耀金高亮的词汇
}
```

---

## 3. 分镜时长与音频真实时长绑定 (Shot-Audio Lock)

严禁对全片时长进行粗暴等分！每一个分镜（Shot）的时长必须由其对应的音频毫秒数决定：

```bash
# 获取单个音频文件的高精度物理时长
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 shot01.mp3
```

在 Python 编排脚本或自动化工具中：
```python
import subprocess
import json

def get_audio_duration_seconds(audio_path):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        audio_path
    ]
    res = subprocess.check_output(cmd, text=True).strip()
    return float(res)

duration_sec = get_audio_duration_seconds("public/audio/shot_01.mp3")
duration_frames = round(duration_sec * 30)
```

---

## 4. 自动化断言校验锁 (Verbatim Assertion Lock)

在生成 Remotion `data.ts` 或启动 CLI 渲染前，必须执行文字防窜改断言：

```python
import re

def assert_verbatim(subtitles_list, raw_script_text):
    sub_combined = "".join([s["text"] for s in subtitles_list])
    # 过滤掉所有标点符号与空白字符
    clean_sub = re.sub(r'[^\w\u4e00-\u9fa5]', '', sub_combined)
    clean_raw = re.sub(r'[^\w\u4e00-\u9fa5]', '', raw_script_text)
    
    if clean_sub != clean_raw:
        diff_len = len(clean_raw) - len(clean_sub)
        raise ValueError(
            f"❌ [字字对应断言熔断] 字幕与口播原稿不一致！\n"
            f"原稿字数: {len(clean_raw)}, 字幕字数: {len(clean_sub)}, 差异: {diff_len}\n"
            f"请检查是否存在擅自缩写或漏切行！"
        )
    print("✅ [字字对应断言通过] 口播与字幕 100% 逐字对应！")
```
