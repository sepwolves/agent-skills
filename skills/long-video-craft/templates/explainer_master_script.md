# 📊【模式 B：知识通识与诺奖/财经解构】分镜母表模板

> **项目主题**：[填写知识科普/财经主题，例如：诺奖得主托宾Q模型：普通人如何识别资产价格泡沫？]<br/>
> **目标时长**：10 ~ 16 分钟（文案字数约 2,200 ~ 3,600 字，解说语速 220 字/分钟）<br/>
> **画幅规格**：16:9 横屏 (1920×1080 / 3840×2160)，ASS 电影级居中字幕<br/>
> **模态标识**：`mode: knowledge_explainer`

---

## 一、五步认知降维解构架构

```mermaid
flowchart LR
    Step0["00_序章：认知谬误破局<br/>(打破大众直觉误区，抛出硬核命题)"] --> Step1["01_第一步：机制隐喻降维<br/>(剥除晦涩术语，直白生活化隐喻)"]
    Step1 --> Step2["02_第二步：模型推演与实证<br/>(核心公式、变量关系链与Slide图表)"]
    Step2 --> Step3["03_第三步：现实多维场景映射<br/>(房产/股市/职业决策现实推演)"]
    Step3 --> Step4["04_第四步：失效边界与陷阱<br/>(认知局限、防割韭菜反思)"]
    Step4 --> Step99["99_终章：决策算法升维<br/>(提炼可落地的长期底层决策模型)"]
```

---

## 二、自动生成的 Slide 与知识图表索引 (Slide Asset Index)

| Slide 编号 | 生成函数与类型 | 标题与核心内容 | 输出路径 |
| :--- | :--- | :--- | :--- |
| **SLIDE_01** | `render_comparison_slide` | 传统直觉误区 vs 托宾Q资产真实估值机制 | `assets/slides/slide_01_contrast.png` |
| **SLIDE_02** | `render_formula_slide` | 托宾Q公式：$Q = \frac{\text{企业资产市场价值}}{\text{企业资产重置成本}}$ | `assets/slides/slide_02_formula.png` |
| **SLIDE_03** | `render_stat_slide` | 历史美股 Q 值与历次经济危机拐点对比 | `assets/slides/slide_03_historical_q.png` |

---

## 三、全片逐秒视听母表 (Master AV Cue Sheet)

### 00_序章：认知谬误与破局 (预估时长: 01:30)
* **章节解说配音文件**：`Voiceover_Production/Audio/00_Intro.mp3`
* **推荐配乐情感**：极简现代律动电子 ➔ 思考悬疑节奏

| 镜号 | 时长 | 景别与运镜 | 画面内容与物理资产对应 | 视觉形态 | 口播解说台词 | 声音工程与音效 (SFX) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | 4.0s | 大特写·数字跳动 | 华尔街交易所大屏上泛红的跌幅数据与慌乱人群剪影 (`assets/stock_market_crash.mp4`) | 实拍纪录切片 | “为什么大多数人越是在牛市疯狂追高，越容易成为最后买单的接盘侠？” | 心跳重音、股票收盘钟声骤停 |
| **S02** | 4.8s | 居中全屏·高清Slide | 对比卡片：直觉看市盈率 vs 托宾Q重置成本 (`assets/slides/slide_01_contrast.png`) | `[Pillow Slide]` | “我们习惯看市盈率、听各种消息，却极少有人去计算一个企业真正的‘重置成本’。” | 清脆鼠标点击音、卡片滑动音效 |

---

### 01_第一步：底层机制生活化降维 (预估时长: 03:00)
* **章节解说配音文件**：`Voiceover_Production/Audio/01_Mechanism.mp3`
* **推荐配乐情感**：轻快明朗、阐述推理

| 镜号 | 时长 | 景别与运镜 | 画面内容与物理资产对应 | 视觉形态 | 口播解说台词 | 声音工程与音效 (SFX) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **S03** | 5.2s | 中景推镜·生活场景 | 一家街边高朋满座的咖啡馆，镜头推向收银台与咖啡机 (`assets/cafe_shop.jpg`) | 真实商业摄影 | “假设你想开一家咖啡馆。如果市场上有一家现成的店转让，开价两百万，你买不买？” | 咖啡馆背景人声环境音 (Ambience) |
| **S04** | 5.0s | 全屏Slide·公式拆解 | 托宾Q公式卡片：分子分母高亮动态指示 (`assets/slides/slide_02_formula.png`) | `[Pillow Slide]` | “诺奖得主詹姆斯·托宾给出的答案极其朴素：别看它今年赚多少钱，先看买下全新设备和租金需要多少重置成本。” | 键盘敲击声、白板笔书写音效 |

---

## 四、长视频分段流水线规划 (Segment Definition)

```python
SEGMENTS_DEF = [
    {"seg_id": 1, "name": "Part 1: Myth & Mechanism", "chapters": ["00", "01"]},
    {"seg_id": 2, "name": "Part 2: Model & Math Deduction", "chapters": ["02"]},
    {"seg_id": 3, "name": "Part 3: Real-World Scenarios", "chapters": ["03", "04"]},
    {"seg_id": 4, "name": "Part 4: Boundaries & Algorithm", "chapters": ["99"]},
]
```
