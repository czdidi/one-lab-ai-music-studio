# oNe Lab · AI Music Studio (v3.0.0)

> **Creative Intent Edition** — 面向原创歌曲创作、Suno 提示词工程、参考曲风格分析、五维音频诊断与混音母带的 AI Agent Skill。

## 核心能力

- **自主创作与写词**：从一句话灵感直出完整歌名、概念、Style of Music、Lyrics 与 Exclude Styles，按需调节控制粒度，不强制套死模板。
- **Suno 提示词与排障体系**：覆盖 Custom / Simple / Studio / Persona / Cover / Extend 工作流，内置确定性校验工具 `scripts/suno_lint.py`。
- **参考曲分析与原创转译（Reference Analysis）**：从 8 个制作维度分析参考曲的能量弧线、律动与配器频段分工，遵循「4 留 4 换」原则产出独立原创作品。
- **五维音频诊断**：覆盖人声、歌词、鼓组、贝斯、旋律 5 套专项审查规范（`references/audio/`），严格区分测量（`M`）/ 听感（`L`）/ 推论（`I`）/ 未知（`U`），配套保守物理特征提取脚本 `scripts/audio_feature_audit.py`。
- **混音、母带与发行参考**：提供分轨诊断、母带链思路与流媒体发行规格参考。

## 安装方式

### 方式 1：作为 Agent Skill 直接安装（Antigravity / Claude Code / Codex）

将本仓库文件夹 `one-lab-ai-music-studio` 放入你的 Agent Skills 目录：

- **通用 `.agents/skills`**：`~/.agents/skills/one-lab-ai-music-studio`（或项目内 `.agents/skills/one-lab-ai-music-studio`）
- **Claude Code**：`~/.claude/skills/one-lab-ai-music-studio`

新开会话后直接提出写歌、改词、Suno 提示词、参考曲风格分析或五维音频诊断需求即可自动触发（或显式调用 `$one-lab-ai-music-studio`）。

### 方式 2：可选 Python 工具依赖

普通写歌与提示词创作**不需要安装任何 Python 依赖**。仅在需要使用以下可选脚本时配置：

- **提示词静态校验**（Python 3.10+ 标准库，零依赖）：
  ```bash
  python scripts/suno_lint.py --help
  ```
- **音频物理特征测量**（需 `numpy`、`soundfile`，可选 `librosa` 用于节拍/调性候选与频谱重心估算）：
  ```bash
  pip install numpy soundfile librosa
  python scripts/audio_feature_audit.py "path/to/audio.wav"
  ```

## 目录结构

```text
one-lab-ai-music-studio/
├── SKILL.md                      # 主入口（极简核心创作与按需路由规则）
├── LICENSE                       # MIT License
├── README.md
├── CHANGELOG.md
├── agents/openai.yaml            # Agent 元数据配置
├── evals/acceptance.md           # 人工创作验收场景
├── references/
│   ├── audio/                    # 五维音频专项审查（人声/歌词/鼓组/贝斯/旋律）
│   ├── platform-notes.md         # Suno 平台能力与字段参考（版本快照）
│   ├── style-formula.md          # Style 描述结构与控制原则
│   ├── tag-library.md            # 风格与配器标签词库
│   ├── metatag-reference.md      # 段落与表演元标签参考
│   ├── lyric-craft.md            # 歌词工艺与句式押韵
│   ├── lyric-naturalness.md      # 歌词自然度与去 AI 味
│   ├── lyric-review.md           # 歌词复核清单
│   ├── diagnosis-playbook.md     # 生成偏差排查手册
│   ├── reference-analysis.md     # 参考曲风格分析与原创转译模式
│   ├── post-production.md        # 混音与母带处理参考
│   ├── distribution.md           # 流媒体发行规格参考
│   ├── studio-workflow.md        # Studio 多轨工作流
│   ├── transform-modes.md        # Cover / Extend / Remaster 改编模式
│   ├── persona-and-iteration.md  # Persona 与系列人声迭代
│   └── v6-simple-mode.md         # Simple Mode 参考
├── scripts/
│   ├── suno_lint.py              # Suno 提示词确定性检查脚本
│   └── audio_feature_audit.py    # 音频基础物理特征提取脚本
└── tests/                        # 回归测试（Python 标准库）
```

## 运行测试

```bash
python -B -m unittest discover -s tests -v
```

## 开源协议与致谢

本项目基于 **MIT License** 开源，完整保留上游协议与版权声明（详见 [LICENSE](./LICENSE)）：

- 平台参考文档与 `suno_lint.py` 衍生自 **SUNO Prompt Workbench**（MIT License，Copyright (c) 2026 SUNO Prompt Workbench contributors）及 Personal AI Music Studio 系列；
- 平台资料为阶段性版本快照，不承诺覆盖各音乐平台最新在线变更；音频分轨、LUFS / True Peak 精测与母带处理请配合专业音频工具完成。
