# Suno Studio / DAW 工作流指南

> 本文件覆盖 **Suno Studio（浏览器内建 DAW）** 的会话规划、Chat Bar 提示词、分轨、混音与导出。
> 与 `platform-notes.md` 的关系：那份文件讲 Custom Mode 双字段生成；本文件讲生成之后在 Studio 时间线上把歌"搭"出来。

---

## 0. 先确认版本与门槛（不要凭记忆）

Suno Studio 是浏览器内建的"生成式音频工作站"（generative audio workstation），不是独立 App。以下事实随版本快速变化，**以你当前应用内实际显示为准**；下列数字来自 Studio 2.0 时期的公开资料：

| 项 | 说明 |
|---|---|
| **当前大版本** | Studio 2.0（2026-08-13 发布；随 v6.1 持续迭代：新增左侧 Clip 面板、BPM-aware Chat Bar + Undo、插件跨轨拖拽复制、波表合成器去混叠） |
| **套餐门槛** | Premier（无单独订阅、无单独免费试用）；Free / Pro 不含 Studio |
| **运行环境** | Chrome 推荐；桌面/笔记本/平板，屏幕 ≥768px；不支持手机；Safari 不支持 Web MIDI |
| **硬件** | CPU 支持 SIMD（SSE4.1 / Neon），内存 ≥4GB |
| **导出额度** | Premier 从 Studio 导出 multitrack / stems 走 32-bit/48kHz，且不计入平台 9 月 3 日后的月度下载上限（以应用内为准） |
| **明确不支持** | VST / Audio Units 第三方插件、音高修正（pitch correction，官方称在路线图上）、实时协作 |

> 硬规则：用户 UI 和本文件冲突时，**用户的 UI 赢**，并记下差异。不确定某功能在用户版本是否存在，就明说"请在应用内确认"，不要硬编。

---

## 1. Studio 和 Custom Mode 是什么关系

| | Custom Mode（普通生成） | Suno Studio（时间线） |
|---|---|---|
| 产物 | 一首整体生成的歌曲（两个字段：Style + Lyrics） | 一个多轨工程，片段（clip）可拖、切、叠色 |
| 控制粒度 | 整首歌一次成型 | 按片段、按轨道、按段落编排 |
| 改东西 | 重新生成 / 局部整段重写 | 切开、换件、加层、效果自动化，**不用整首重生成** |
| 适合 | 快速出整首 demo、找灵感 | 精修编曲、逐段搭建、混音、做 release 前的工程 |

**判断入口：**
- 用户说"我在 Studio 里 / 时间线 / 多轨 / 分轨 / chat bar 要加一段 / 导出 MIDI" → 走本文件（`Studio` 模式）。
- 用户只是要"一首歌的提示词" → 仍走 Compose，不要把他拽进 Studio。
- Studio 里做不下去（要 VST、要修音准、要高级路由）→ 导出 multitrack 到外部 DAW，参考 `post-production.md`。

---

## 2. 一次 Studio 会话的标准顺序

1. **先锁 BPM 与拍号，再动手。** 时间线上方走带栏点 BPM 读数选 Manual BPM，直接敲或打拍。此后所有片段吸附网格；先录后改 BPM 会对不齐。
2. **建轨道。** `Shift+T` 然后按 `M` 建 MIDI 轨、`A` 建音频轨。
3. **先有一个骨架片段。** 从库里打开一首歌在 Studio 里编辑，或用 chat bar 生成第一段 loop 当地基。
4. **逐段加层**（chat bar / 弹奏 / 录音，见第 3、4、5 节），不要一上来铺满。
5. **需要换件时再分轨**（Advanced Split），而不是一开始就把整首拆成 12 轨。
6. **混音**：轨上挂 7 个内置效果 + 自动化 + 侧链（第 6 节）。
7. **导出**（第 7 节）。

> 核心心法和 Custom Mode 一样：**一次只动一个变量**。chat bar 一次让它做一件事（生成一段鼓、或建一条效果链、或把桥删掉），别一条指令塞三个目标。

---

## 3. Chat Bar 提示词模板（核心交付物）

Chat Bar 没有传统 DAW 的等价物：它读当前工程状态和每条轨道的音频，按自然语言指令把结果直接生成为时间线上的可编辑片段。**现已支持 BPM-aware（可平稳处理变速/tempo shifts）与提示词编辑 Undo 撤销**。**Chat bar 的提示词用英文写**（和 Style 字段同理，英文指令执行更稳），下面模板可直接粘贴。

通用写法三原则：
- **先说动作 + 再说对象 + 最后说位置/参数**（`action → what → where/settings`）。
- **命名具体乐器**，不要"add some instruments"。
- 让生成结果对齐现有工程：attach 一条参考轨道，或写明 `match this project's tempo and key`。

### 3.1 生成一个新片段（Generate a clip）

```
Add an 8-bar {instrument}, {texture/mood}, in {register/feel}.
Match this project's tempo and key. Drop it at {bar position}.
```

示例：
- `Add an 8-bar brushed-kit drum loop, warm and loose, human swing. Match this project's tempo and key. Drop it at bar 1.`
- `Add a lush ambient pad, detuned saws through a lowpass, slow attack. Match tempo/key. Drop it under the chorus only.`
- `Generate a 4-bar picked acoustic-guitar riff, fingerstyle, major-7 color. Match tempo/key.`

### 3.2 生成 MIDI / 转 MIDI（MIDI in both directions）

- 让 chat bar 直接生成 MIDI：
  `Generate a 4-bar bassline as MIDI, eighth-note pulse, root notes with a passing fifth. Put it on a new MIDI track.`
- 把已有音频旋律转成可编辑 MIDI：
  `Convert this melody clip to MIDI.`
- 把一段 MIDI 当作真实乐器音色"演奏"成音频（chat bar cover）：
  `Cover this MIDI clip as a {real instrument}, e.g. upright bass, and keep the notes exactly.`

> 提示：钢琴卷帘里开 scale mode（音阶模式）再量化，音不会跑出调；`Shift+Tab` 开钢琴卷帘。

### 3.3 换人声 / 重唱（Cover a vocal）

```
Cover this rough vocal clip in a {vocal direction — e.g. breathy alto, close-mic'd}.
Keep the lyrics unchanged. Keep it in the same tempo and key.
```

要点：**歌词不变、音高速度不变**要写死，否则它会顺手把词也改了。

### 3.4 分轨后"留一件、换其余"（Split and rebuild）

```
Right-click clip → Advanced Split, then name exactly the stems you want.
```

- **底稿优先用 `v6.1` 生成**：v6.1 显著降低了分轨串音（stem bleed），在 Studio 做 Advanced Split 或导出外部 DAW 混音时人声与乐器更干净。
- **命名式分轨比自动识别保真度更高**（官方 walkthrough 的说法）：不要点自动检测，而是在 Advanced Split 里写出你要的乐器名，例如：
  `Split into: lead vocal, backing vocal, kick, snare, hi-hat, bass, electric guitar, synth pad.`
- 重建：`Keep only the drums. Replace everything else with a {new texture} that matches tempo and key.`

### 3.5 建一条效果链（Build an effect chain）

Chat bar 可以直接把参数设好的效果链建到某条轨上。参数写具体：

```
Build a {reverb} chain on the {vocal} track: {plate, 1.8s decay, 30ms pre-delay,
high-pass the reverb return at 1.2kHz, wet level 18%}.
```

其他示例：
- `Build a delay on the lead vocal: dotted-eighth, feedback 22%, low-pass the repeats at 3kHz, send level low.`
- `Add a sidechain compressor on the pad track ducked by the kick: ratio 4:1, attack 10ms, release 120ms, gain reduction 6dB.`
- `Add a gentle tape-saturation / distortion on the master bus: soft clipping, 10% drive.`

### 3.6 编排 / 整理工程（Arrange & cleanup）

- 调整段落对比：`Arrange these clips: thin out verse 1 to guitar + vocal only; build up the chorus by bringing in the drums and pad. Remove the bridge.`
- 整理会话：`Rename and color-code every track by stem type.` / `Rename all my clips to track names.`（chat bar 也支持批量重命名片段，也可右键单个 clip → Rename）
- 处理变速：`Gradually shift the tempo from 92 BPM to 104 BPM entering the final chorus.`（Chat Bar 现已 BPM-aware）

### 3.7 用文字做一个自定义插件（Custom plugin）

```
Design an effect plugin called "{name}". It should sound like {characteristic}.
Knobs: {knob1 (range)}, {knob2 (range)}, {knob3 (range)}.
```

例如：`Design a plugin called "Cassette Crush": dark, lo-fi, tape wobble. Knobs: Wobble (0-100%), Warble (0-100%), Saturation (0-100%).`
做好后存进自己的库；创建插件在上线初期不计积分（以应用内为准）。

---

## 4. 录制（Record）

- 新建音频轨，选输入源，**先做延迟校准**（录音按钮下方下拉会放点击声测往返延迟）。
- `Shift+C` 开节拍器，设 count-in（预备拍），`Shift+R` 录。
- 一次最多 2 路输入；重复录的 take 会叠成 take lanes，在里面 comp（挑最好的片段拼起来）——不要一遍录完就完事。

---

## 5. 内置 7 效果与自动化

Studio 2.0 内置 7 个效果，可在任意轨上串联：**compressor（压缩）、EQ、reverb（混响）、convolution（卷积）、delay（延迟）、gate（噪声门）、distortion（失真）**。

- 任意旋钮都能打自动化（automation）随时间变化；波形左侧设有独立的 **Clip Settings & Info 侧边栏**，集中调整音量、音高、循环、倒放与时间拉伸。
- **插件跨轨复制**：按住 `Option/Alt` 拖拽插件或使用 `Cmd/Ctrl+D` 快速复制插件到其他轨道。
- **波表合成器升级**：内置 Wavetable 合成器已消除高频混叠（aliasing），MIDI 轨直挂内置合成器音色更干净。
- **侧链压缩（sidechain）**可用：让一个元素被另一个元素"压住"（最典型：Pad/Bass 被底鼓压，做出 EDM 的呼吸感）。
- `Option-click` 任意旋钮直接敲精确数值。

**够用边界判断：**
- 想要"人声清楚、低频不糊、段落有起伏"这种基础混音 → Studio 内 7 效果 + 自动化 + 侧链足够，参考 `post-production.md` 的混音问题诊断（浑浊/埋人声/声场窄/动态差/齿音）在 Studio 内对号入座。
- 想要你熟悉的第三方插件链、要修音准、要复杂总线路由 / 全景声 → 导出 multitrack 到外部 DAW（Reaper / Logic / Ableton 等，见 post-production.md 的 DAW 表）。

---

## 6. 导出（Export）

右上角 Export，四种出口：

| 选项 | 用途 |
|---|---|
| **Full Song** | 把当前编排混成一首完整歌（最终 bounce） |
| **Selected Time Range** | 只导出选中片段（截一段做 remix / 预告） |
| **Multitrack** | 每条轨单独导出，打成 zip（Premier 走 32-bit/48kHz） |
| **单个片段右键 → WAV / MIDI** | 导出某一段，或把旋律导出 MIDI 拿去外部 DAW |

决策：
- 自己在 Studio 内混音完成 → **Full Song**。
- 要去外部 DAW 精修 → **Multitrack zip**（再叠上你手动转出的 MIDI）。
- 只要某段采样 / loop → 右键该片段导出 WAV/MIDI。

> Share Project 可以生成链接让别人查看、复制、remix 你的工程，但**不是实时协作**——别期待多人同时看到改动。

---

## 7. 必记快捷键（Studio 重度依赖快捷键）

| 快捷键 | 作用 |
|---|---|
| `1`–`4` | 切换面板（1 chat / 2 设备 / 3 自动化与 take lanes / 4 库） |
| `Shift+Tab` | 打开钢琴卷帘 |
| `Cmd+E`（Win: `Ctrl+E`） | 切开片段 |
| `Shift+F` | 加 fade |
| `Shift+T` 再按 `M` / `A` | 建 MIDI / 音频轨 |
| `Cmd+K`（Win: `Ctrl+K`） | 键盘当琴（musical typing），Z/X 移八度 |
| `Shift+C` | 节拍器 |
| `Shift+R` | 录音 |
| `Option-click` 旋钮 | 敲精确数值 |
| `Option/Alt` + 拖拽插件 / `Cmd/Ctrl+D` | 跨轨复制或移动效果插件 |

---

## 8. Studio 模式的输出契约

当用户要在 Studio 里规划/操作时，交付以下八项（顺序固定）：

1. **会话定调** — BPM、拍号、是否 Manual BPM 锁网格；一句话中文。
2. **轨道与分轨清单** — 哪些轨已存在、哪段需要 Advanced Split、split 时要**点名的乐器列表**。
3. **Chat Bar 提示词包** — 每条约一句英文、可直接粘贴；标明它作用在哪条轨/哪个位置。
4. **效果链 / 自动化 / 侧链方案** — 用哪几个内置效果、旋钮参数、哪段上自动化。
5. **混音决策** — 在 Studio 内完成 vs 导出 multitrack 到外部 DAW，给出判断理由。
6. **导出格式建议** — Full Song / Multitrack / 单片段 WAV/MIDI。
7. **限制与避坑** — 套餐要求、浏览器、无 VST、无修音准、命名式 split 更高保真、一次一个变量。
8. **下一步单变量** — 下一条 chat bar 指令只改一个什么，其余保持不变。

---

## 9. 和第三方宿主 DAW 插件怎么区分（重要修正）

旧版本文件曾写"SUNO 不支持 MIDI、DAW 集成就得换平台"。**Studio 2.0 之后这话已过时**，现在按这个分：

| 需求 | 选谁 |
|---|---|
| 在**浏览器里**做多轨、用 chat bar 生成片段、时间线编排、内置效果混音、导出 MIDI | **Suno Studio（Premier）** |
| 在 **Ableton / Logic / FL / Studio One 里直接调用**模型（DAW 插件、工作流不离开宿主） | 第三方宿主 DAW 插件（本 skill 不覆盖，需另寻工具） |
| 中文人声为主 | Studio 也能生成中文人声 |
| 要 MIDI 导出到外部宿主重做音色 | Suno Studio 走 clip 右键转 MIDI |

---

## 10. 验证原则（和全 skill 一致）

1. **提示词方法论**（具体命名、一次一变量、英文 chat bar、点名乐器 split）是行为层规律，可笃定讲。
2. **功能清单、套餐价、快捷键、导出规格**是版本敏感的，讲时挂上"Studio 2.0 时期，以你应用内为准"。
3. 用户 UI 与本文件冲突 → 用户 UI 赢。
4. 不确定的功能（比如音高修正是否已上线）→ 明说"请在应用内确认"，不要替它宣布已支持。
