# V6 / V6.1 Simple Mode 工作流

> 来源：Suno 官方 v6（2026-09）及 v6.1 / v6.1-wild（2026 年底）更新。
> 本文件只讲 **Simple 模式与参考/MIDI 驱动打法**；Custom 模式的五槽位标签法仍见 `style-formula.md`。
> 版本敏感：滑杆名称、套餐门槛、Pro 专属功能以用户应用内为准（见 `platform-notes.md` 末尾验证原则）。

## 什么时候走 Simple 这条路

V6 的 Simple 模式不再是"懒人模式"，它是官方演示里的主流入口。和 Custom 模式的分工：

| 任务 | 走哪条路 |
|---|---|
| 从零写一首风格明确、结构自己掌控的歌 | **Custom 模式**（五槽位 Style + Lyrics，本 Skill 默认打法） |
| 挂参考曲/图片/视频/语音备忘录，让素材之间组合 | **Simple 模式**（本文件） |
| 在已有歌上做局部修改（改副歌、换一个词、加一段） | **Simple 模式挂原曲**（本文件） |
| 采样某首歌某一秒的 riff 重组成 beat | **Simple 模式**（本文件） |
| 想要标签级精确控制（排除风格、BPM、声部全指定） | **Custom 模式** |

判断口诀：**"素材驱动 / 增量修改" → Simple；"从零构建设计" → Custom。**
不要在用户抱怨 Simple 结果不好时，第一反应是让他切 Custom——先按本文件排查是不是提示词写法不对（没挂素材、没写围栏、没说清位置）。

## 三个素材挂槽

Create 页提示框上方三个按钮，对应三类输入：

| 挂槽 | 放什么 | 模型怎么用 |
|---|---|---|
| **+ Audio** | 已有 Suno 歌曲、上传的音频、语音备忘录 | 抽人声、抽鼓、抽律动、抽氛围、采样 riff、做 Cover/Remix |
| **+ Voice** | 上传一段人声样本 | 复刻音色（Pro 专属） |
| **+ Image** | 一张图片 | 按画面氛围/场景生成整首歌 |
| **MIDI 条件化（v6.1 强化）** | 上传 MIDI 旋律/乐谱（或在 Studio 中用 MIDI 轨转音频） | **精确锁死旋律线、和弦走向与段落结构**（比纯音频参考跟得更准） |

选路速记：**锁氛围/音色/律动质感 → 挂 Audio 参考；锁精确主旋律/和弦进行 → 用 MIDI 条件化**。视频也走 Audio 槽（或直接拖入），模型会顺着剪辑能量走。

## 句式模板库

以下都是官方演示原句式，可直接改词复用。**用大白话写，不要堆标签**——这是 Simple 和 Custom 最大的区别。

### 1. 两首参考，按位分工

> "Take the vocals from the first song and the drums from the second. Add new lyrics about [主题]. Make it 80s synthwave."

- 素材胶囊按挂载顺序就是"第一首、第二首"，**不用写歌名**。
- 一句话里能同时塞：取材分工 + 新歌词主题 + 新风格——旧模型时代这是 Cover / 混音 / Remix 三条工作流，v6 当一份简报读。

### 2. 三首参考，一件素材要一样东西

> "Use the driving rhythm from the first song, the atmosphere from the second song, and the vocal energy from the third song to create a new track."

- 对每首参考说得越具体（律动 / 氛围 / 人声能量 / 质感），模型可用信息越多。
- 不要三首都写"the vibe from the first song"——等于没说。

### 3. 时间戳直采某一秒

> "Sample the guitar riff at 0:45, isolate the guitar, and build a new beat around it."

- 写清时间戳 + 抽哪个乐器 + 拿来干嘛（isolate / 保留为主旋律 / 垫新 beat）。
- 旧模型时代这是找段落 → 分离乐器 → 重构三件事，现在一行话。

### 4. 从一张图片/一段视频起意

> "Make a full produced song based on this image. Give it an atmospheric, cinematic sound with warm electric piano, restrained drums, and a slow build into a bigger chorus."

- 图片只是素材，**风格简报仍然要自己写**：氛围 + 标志性乐器 + 段落走向（slow build → bigger chorus）。
- 视频素材：顺着剪辑能量走，副歌处推起来。
- 语音备忘录：围着这段旋律做完整编曲，保留主旋律。

### 5. 定点局部修改（围栏句式）

> "Make the chorus more energetic. Add bigger layered vocals and heavier drums, **but keep the verses the same**."

这是 v6 最有用的句式，三段式缺一不可：

1. **改什么**（make the chorus more energetic）
2. **怎么改**（add bigger layered vocals and heavier drums）
3. **什么不许动**（but keep the verses the same）——不写这句，你只会得到一首整体更响的歌。

改完必须验证：主歌逐句一致、目标段落焕然一新、整体结构没动。

### 6. 整首换一个词

> "Change the word 'love' to 'light' throughout."

- 模型会把这个词在整首歌出现的位置全替换，旋律、结构、演唱原样保留。
- 适用：哪里都好、就一个词硌牙；小修改不再意味着整首重建。

### 7. 想要旧模型的"糙感人味"

> "Make an unconventional indie track with imperfect vocals, distorted textures, unusual instrumentation, and an unexpected melodic hook."

退役模型的糙感不会自动回来，**得开口要**：

- 不完美人声 → `imperfect vocals`
- 粗粝制作 → `distorted textures`, `lo-fi tape saturation`, `roomy live recording`
- 老味道 → 直接描述配器、录音质感、演唱方式，不要写"like the old Suno"

要稳定命中 → v6；要推得更野 → v6 Wild。

## 滑杆策略（More Options 抽屉）

| 滑杆 | 档位 | 什么时候用 |
|---|---|---|
| **Variety** | **Off** = "Exact style" | 提示词是精心搭好的风格描述，想让两个结果都落在里面 |
| | **Normal**（默认） | 官方演示的默认档，开箱即用 |
| | **Max** = "Unreasonably varied" | 怀念旧模型惊喜感；想一次拿两个大幅分叉的方向做 A/B |
| **Max Mode** | On | 长于 2 分钟的歌、带音频参考的活（Cover / 指定音色）；花算力换不跑偏 |
| **Weirdness / Style Influence** | 见 `platform-notes.md` | 别一次动两根 |
| **Personalize / My Taste** | On | 想让探索方向偏向你的听歌画像，而不是随机乱撞 |

**组合建议**：找惊喜/小众边缘质感 = `v6.1-wild` + Variety Max；锁风格 = `v6.1` + Variety Off（Exact style）；长歌/Cover = Max Mode On。

## 模型选择速查

| 模型 | 用在哪 |
|---|---|
| **v6.1**（当前旗舰，付费） | 要首尾清晰不发闷、多语种咬字准、对唱/`[方括号]` 准、MIDI 跟得紧、出 release-quality 成品 |
| **v6.1-wild**（探索与小众流派，付费） | 保留 6.1 清晰音质底子，同时拓宽旋律变化；**小众/边缘流派（如粗粝朋克、极简实验）可直接出成品**，不必强行回标准版洗音质 |
| **v6**（旧版保留） | 仅在想复现早期 v6 听感时在模型选择器中切回 |
| **v6 Mini**（轻量草稿） | 快速草稿、大量迭代试方向，细节天花板低 |

## 老歌迁移（三点菜单）

旧模型（含早期发闷或尾段劣化的 v6 作品）两个出口：

| 选哪个 | 适合 | 效果 |
|---|---|---|
| **Remaster（升至 v6.1）** | 喜欢这首歌，只是嫌闷/糊/后半段音质掉档或准备拆轨 | 保留原曲，直接升级清晰度、尾段稳定性与分轨纯净度（降低 stem bleed） |
| **Cover** | 想听 v6.1 会怎么重新唱它 | 在跟随原旋律的前提下重新演绎 |

菜单里还有：Reuse Prompt（把提示词拿回来改）、Mashup、Sample this song、Use as Inspiration（Pro）、Voice（Pro）。

## 回执阅读法（生成完别急着重跑）

每次请求出**一对**歌，生成一次评判两次。结果页要读三处：

1. **Remix of 署名**——这是"这一版用了什么素材"的完整痕迹，点进去能回到源歌换写法再跑。
2. **自动生成的风格描述行**（如 "sample-based folk hip-hop, dusty boom-bap drums…"）——如果再生成跑偏了，这行就是 v6 理解的"你要的"，**改提示词，别硬改结果**。
3. **歌词区结构**——局部修改后滚一遍，确认主歌没动、目标段落变了、段落标记齐全。

## 和其他参考文件的边界

- Custom 模式五槽位标签、标签密度、BPM 前置 → `style-formula.md` / `tag-library.md`
- 局部修改后歌词唱错/漏字的逐句校词 → `lyric-review.md`
- Cover / Extend / Remaster 作为"提示词包"的写法（而非 Simple 挂曲操作） → `transform-modes.md`
- Suno Studio 浏览器多轨 DAW（时间线、chat bar、分轨混音） → `studio-workflow.md`
- 滑杆完整列表、字段上限、过滤规则 → `platform-notes.md`

**不要把本文件的大白话句式搬到 Custom 模式的 Style 字段里**——Simple 的自然语言和 Custom 的标签字段是两套语法，混着写两边都不讨好。
