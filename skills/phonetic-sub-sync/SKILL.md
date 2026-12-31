---
name: phonetic-sub-sync
description: >-
  Specialist skill for Chinese polyphone correction and audio-text decoupling (音字分流与多音字纠偏同步).
  Decouples the phonetic audio track (TTS homophone replacement) from the visual subtitle track (SRT orthodox Chinese characters),
  ensuring 100% accurate pronunciation for historical, literary, and classical Chinese heteronyms while maintaining flawless on-screen typography and single-line timing.
---

# 音字分流与多音字纠偏 Skill (Phonetic-Sub Sync)

专为**短视频解说、历史纪录片及 AI 视频配音**打造的专业级“音字分流”双轨解决方案。

彻底解决神经网络 TTS 引擎在遇到**文言多音字、生僻地名、古代官职称谓、历史专有名词**时的机读误判问题（如：“行 xíng/háng”、“单 shàn/chán/dān”、“创 chuāng/chuàng”、“咽 yàn/yān/yè”）。

---

## 📌 核心底层原理：音字分流双轨架构 (Dual-Track Decoupling)

```mermaid
flowchart TD
    Raw["原始解说文案 (包含多音字，如：无法再行生育)"] --> Scanner["1. 多音字智能雷达扫描 (匹配 polyphone_dict.json)"]
    Scanner --> Fork{"2. 音字分流分叉处理"}
    
    Fork -->|音频读音轨 (Phonetic Track)| AudioText["借音替换：无法再【形】生育<br/>（送入神经网络 TTS 引擎，100% 锁死第二声 xíng）"]
    Fork -->|视觉字幕轨 (Visual Track)| SubText["正字保全：无法再【行】生育<br/>（提取时间戳后反向还原，保持严谨历史正字）"]
    
    AudioText --> TTS["Fish Audio (s2.1-pro-free) 语音合成"]
    TTS --> SubMaker["ffprobe 句级实测时间轴提取 + loudnorm 标准化"]
    SubText --> SrtSplit["3. 8~13字单行顺延切分 (严格防溢出)"]
    SubMaker --> SrtSplit
    
    SrtSplit --> Output["🎯 终极成片体验：<br/>观众听到的绝对是标准 xíng，看到的绝对是正字【行】！"]
```

---

## 📖 高频历史人文多音字纠偏速查字典 (Polyphone Mapping Matrix)

以下为短视频文案中极易被 TTS 引擎读错的典型词汇映射（完整字典位于 `resources/polyphone_dict.json`，已融合古诗词押韵古音如 `石径斜 xiá`、`鬓毛衰 cuī`、`一骑红尘 jì` 与文言/人名地名正音如 `冯虚御风 píng`、`冒顿单于 mò dú`、`郦食其 lì yì jī`、`便宜行事 biàn yí`、`数见不鲜 shuò`）：

| 原始正字 (字幕轨呈现) | 常见错误读音 | 正确读音 | 读音轨置换字 (音频轨输入) | 典型应用语境 |
| :--- | :--- | :--- | :--- | :--- |
| **再行** | zài háng ❌ | **zài xíng ✅** | **再形** | 无法再行生育、再行商议 |
| **单于** | dān yú ❌ | **chán yú ✅** | **蝉于** | 匈奴大单于、呼韩邪单于 |
| **龟兹** | guī zī ❌ | **qiū cí ✅** | **丘慈** | 西域三十六国之龟兹 |
| **吐蕃** | tǔ fān ❌ | **tǔ bō ✅** | **土播** | 唐朝时期的吐蕃赞普 |
| **大月氏** | dà yuè shì ❌ | **dà ròu zhī ✅** | **大肉知** | 张骞出使大月氏 |
| **阿房宫** | ā fáng gōng ❌ | **ē páng gōng ✅** | **婀旁宫** | 覆压三百余里之阿房宫 |
| **可汗** | kě hàn ❌ | **kè hán ✅** | **克寒** | 突厥可汗、唐太宗天可汗 |
| **重创** | zhòng chuàng ❌ | **zhòng chuāng ✅** | **重疮** | 给予敌人重创 |
| **创伤** | chuàng shāng ❌ | **chuāng shāng ✅** | **疮伤** | 战争留下的身体创伤 |
| **咽气** | yān/yè qì ❌ | **yàn qì ✅** | **验气** | 临终咽气前的喃喃呓语 |
| **降服** | jiàng fú ❌ | **xiáng fú ✅** | **详服** | 降服四海、被迫投降 |
| **血洗** | xiě xǐ ❌ | **xuè xǐ ✅** | **雪洗** | 战火血洗城池、血债累累 |
| **鲜见** | xiān jiàn ❌ | **xiǎn jiàn ✅** | **险见** | 历史上屡见不鲜、极为鲜见 |
| **殷红** | yīn hóng ❌ | **yān hóng ✅** | **烟红** | 鲜血殷红染透战甲 |
| **自怨自艾** | zì yuàn zì ài ❌ | **zì yuàn zì yì ✅** | **自怨自益** | 悔恨痛苦自怨自艾 |
| **长歌当哭** | dāng kū ❌ | **dàng kū ✅** | **长歌荡哭** | 悲壮沉痛长歌当哭 |
| **裨益** | bēi yì ❌ | **bì yì ✅** | **必益** | 大有裨益、无裨于事 |
| **冠冕** | guàn miǎn ❌ | **guān miǎn ✅** | **关冕** | 亲授冠冕、加冠之年 |

---

## 🛠️ 工业级自动化调用指南

### 1. 命令行独立一键运行
任何项目目录下，只需一行命令即可生成“音字分流配音与完美字幕”：

```bash
# 需预先设置环境变量 FISH_AUDIO_API_KEY（兼容 FISH_API_KEY）
# 预设音色：zhoutao (周涛-纪录片中国 5d07e8c1a1654268882ed75c81cbcd83) / yizhipian (译制片女声 9ec97d84b4d24902bf30d8259ceac1a1)
python "scripts/decouple_engine.py" 解说词.txt --voice zhoutao -a 旁白配音.mp3 -s 旁白字幕.srt
```

### 2. Python 模块化调用 (嵌入任何制作管线)
```python
import sys
sys.path.append("<path-to-phonetic-sub-sync>/scripts")
from decouple_engine import generate_decoupled_tts_sync

text = "庞大的帝国急需合法的血脉继承人。无法再行生育的约瑟芬，让这场爱情撞上了冰冷高墙。"

generate_decoupled_tts_sync(
    text=text,
    voice="yizhipian",  # 支持 "zhoutao" / "yizhipian" 或任意 32 位 Fish Audio reference_id
    model="s2.1-pro-free",
    audio_out="旁白配音.mp3",
    srt_out="旁白字幕.srt",
    custom_dict={"特定专有名词": "特订同音词"}  # 可选动态扩充字典
)
```

---

## ⚡ 双重保障铁律 (Non-Negotiable Constraints)

1. **绝对禁止字幕泄露借音字**：屏幕上出现的 SRT 字幕与画面渲染，必须 100% 还原为正式汉字，绝不允许在字幕上把“再行”显示为“再形”或把“单于”显示为“蝉于”！
2. **强制时间轴顺延拆段（单行 ≤13 字）**：切分字幕时，必须按气口顺延拆分，严控单行 8~13 字，保证在 9:16 竖屏（1080×1920）中绝不左右出框、绝不多行重叠堆积。
