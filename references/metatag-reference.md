# Metatag Reference

Metatags are bracketed stage directions that live in the **Lyrics field only**. They steer
section identity, energy, and arrangement density.

**Critical framing: they are signal weights, not 100% hard switches — though v6.1 significantly tightened adherence.** Structural tags and v6.1 production/duet cues (`[Guitar Solo]`, `[Drop]`, `[Duet]`) now trigger much more reliably at exact moments. Still, if an element absolutely must happen, reinforce it with lyric phrasing and section ordering too.

## Placement Rules

1. Each tag goes on **its own line**, no leading or trailing space.
2. Tags must be closed: `[Chorus]`, not `[Chorus`.
3. Inline tags inside a lyric line are usually ignored. Put the tag on the line above the
   lyric it governs.
4. Structure tags in the **Style** field are ignored at best and confusing at worst. The
   linter flags them as an error.
5. Repeating a tag (`[Chorus]` twice) reuses the same melodic phrase — that is the standard
   pop pattern, not a mistake.
6. Use square brackets. Parentheses such as `(whispered)` are sometimes honoured but are
   less reliable than `[Whispered]` on its own line.

## Structural Tags

Reliability tier: **high**.

| Tag | Purpose |
|---|---|
| `[Intro]` | opening; often instrumental or a hook tease |
| `[Verse]` / `[Verse 1]` / `[Verse 2]` | narrative section |
| `[Pre-Chorus]` | lift before the hook |
| `[Chorus]` | refrain / hook |
| `[Post-Chorus]` | hook tail, often instrumental or wordless |
| `[Bridge]` | contrasting mid-late section; frequently a key change or strip-back |
| `[Instrumental]` | no vocals in this section |
| `[Instrumental Break]` | solo / passage without vocals |
| `[Break]` | pause, dropout, silence |
| `[Build]` / `[Build Up]` | rising tension |
| `[Drop]` | electronic release of the build |
| `[Outro]` | closing, often a fade |
| `[End]` | hard stop |

## Performance Tags

Reliability tier: **moderate** — treat as a bias, not a command.

| Tag | Effect |
|---|---|
| `[Whispered]` | hushed delivery |
| `[Belted]` | full-power chest voice |
| `[Falsetto]` | high, light register |
| `[Spoken]` | spoken, not sung |
| `[Choir]` | group / choral entry |
| `[Harmonized]` | stacked harmony vocals |
| `[Ad-lib]` | loose background interjections |
| `[Auto-Tuned]` | pitch-correction effect as a texture |
| `[Big Finish]` | maximal final section |
| `[Fade Out]` | gradual ending |
| `[Silence]` | literal gap |
| `[Key Change]` | modulates upward |
| `[Tempo Change]` | shifts tempo |

## Voice & Delivery Tags

Place just above the lyric line they govern:

```text
[Verse]
[Whispered]
I keep your photo in my coat

[Chorus]
[Belted]
But you don't know me anymore
```

Long emotional descriptions (`[sing this like you're crying in a parking lot]`) are far
less effective than letting the lyric carry the emotion. The model reads the *words*
better than it reads instructions about the words.

## Inline Descriptor Tags（带冒号的进阶写法 — v6.1 双层分工）

官方教程与实战案例（v5/v6/v6.1）**大量使用**「标签 + 冒号描述」的形式，在段落标签同一行
直接描述该段怎么做，比只写裸标签更精确：

```text
[Intro: 轻柔钢琴独奏]
[Chorus] [Full Band, Soaring, Backing Vocals]
[Instrumental: 古筝与电吉他对话]
[Guitar Solo]
```

- **v6.1 双层分工策略**：Style 字段继续保持 8–15 个标签锁死全局底色（防混音打架），把**段落级的配器进出、能量递进、独奏与声部切换**大方地下沉到 Lyrics 的 `[Section: ...]` 方括号内。v6.1 对更细致的段落级指令遵循度明显更高。
- 冒号后中英文均可（v6/v6.1 中文提示词直出能力提升），但**禁止用圆括号 `(...)` 连写编曲指令**（如 `(Solo piano)(Cello)`）——圆括号在 Lyrics 框里容易被模型当成伴唱和声直接唱出来。
- 仍属高权重信号：关键情绪与节拍仍需歌词本身承载。

## 多声部与对唱交接（Duet & Multi-Voice Handoffs — v6.1 强化）

v6.1 显著改善了男女对唱与多声部的无缝交接。要写出不串声的对唱：

1. **Style 框**：明确声明双人声角色（例：`duet, warm male baritone and airy female vocal, alternating and harmonizing`），不要在单人歌里混写矛盾声线，但对唱必须显式声明 `duet`。
2. **Lyrics 框**：每段用方括号明确标出接力者与合声点：

```text
[Verse 1: Male Vocal, restrained]
（男声主歌）

[Verse 2: Female Vocal, intimate]
（女声接唱）

[Pre-Chorus: Alternating, Male then Female]
（两句交替递进）

[Chorus: Duet, Harmonized, Full Band]
（男女合唱与和声）

[Bridge: Female Lead, Male Backing Harmonies]
（女声主唱，男声和声垫底）
```

## Instrumental Sections

- 想精确指定某段间奏乐器，用内联写法 `[Instrumental: 古筝与电吉他对话]`，或
  `[Instrumental Break]` 单独一行 + 乐器写进 Style 两法皆可。
- 不要把大段混音描述堆在 `[Instrumental]` 后（如 `guitar solo with warm tape delay`）——
  一句简短的内联描述 + Style 里的乐器标签最稳。

## Bar / Length Hints

Some workflows use hints like `[Solo, 8 bars]`. These are weakly honoured. Use them only
for instrumental work where you genuinely need a set duration, and do not rely on them for
song-form control — structure comes from how many sections you write and how they repeat.

## Templates

### Standard pop

```text
[Intro]

[Verse 1]

[Pre-Chorus]

[Chorus]

[Verse 2]

[Pre-Chorus]

[Chorus]

[Bridge]

[Chorus]

[Outro]
```

### Ballad, restrained

```text
[Intro]

[Verse 1]

[Chorus]

[Verse 2]

[Chorus]

[Bridge]
[Instrumental Break]

[Chorus]
[Big Finish]

[Outro]
[Fade Out]
```

### Electronic / club

```text
[Intro]
[Instrumental]

[Build]

[Drop]

[Verse]

[Build]

[Drop]

[Break]

[Drop]

[Outro]
```

### Instrumental (leave lyrics otherwise empty)

```text
[Intro]
[Instrumental]

[Instrumental Break]

[Outro]
[Fade Out]
```

If the track has no lyrics at all, the cleanest route is the instrumental toggle plus an
empty Lyrics field. The skeleton above is for when you want section-level energy shaping.

## Common Metatag Mistakes

1. **Tags in the Style field.** Most frequent mistake of all. Different field, different job.
2. **Tags sharing a line with lyrics.** Usually ignored.
3. **Unclosed brackets.** Silently becomes lyric text and gets sung.
4. **Expecting hard compliance.** `[Drop]` biases toward a drop; it does not guarantee one.
5. **Tag soup.** Fifteen performance tags on one section dilute each other.
6. **Writing the arrangement into lyrics.** Mix and instrument instructions go in Style.
