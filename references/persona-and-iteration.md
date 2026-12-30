# Persona & Iteration

For mode `Identity`: the user wants a coherent body of work — an EP, a channel, a
character's soundtrack, a series — not one good song.

The core problem: a prompt alone returns a **different voice every time**. Same Style
string, new vocal. That makes a coherent catalogue effectively impossible. Two mechanisms
solve it, and they solve different halves of the problem.

## Mechanism 1 — Persona (vocal identity)

A Persona stores a vocal identity extracted from a generation you liked, and applies it to
future generations. This is the answer to "why does every take sound like a different
singer".

Workflow:

1. Generate the track. Do not chase the instrumental first — chase the **voice**.
2. When a take produces a voice worth keeping, build a Persona from it.
3. Apply that Persona to subsequent generations. Style tags then shape the arrangement and
   production; the Persona holds the singer steady.
4. Keep a short naming convention so the set stays manageable:
   `persona_<name>_<gender>_<timbre>` — e.g. `persona_lin_female_breathy`.

What a Persona does **not** fix: genre, tempo, arrangement, structure. Those stay prompt work.

## Mechanism 2 — Style anchor

A style anchor is a frozen Style string you reuse verbatim, only appending per-track
differences. This keeps production and instrumentation consistent across a series.

```text
ANCHOR (never edited mid-series):
cinematic indie folk, autumnal and unhurried, weathered baritone vocal, fingerpicked
acoustic guitar, felt piano, bowed cello, dry intimate mix with room tone

TRACK 1: [ANCHOR] + 68 BPM
TRACK 2: [ANCHOR] + brushed snare, 74 BPM
TRACK 3: [ANCHOR] + muted trumpet, 66 BPM
```

The anchor carries identity; the appended fragment carries the individual song. If you
find yourself editing the anchor, you are starting a new series — name it and start fresh,
otherwise the catalogue slowly loses coherence with no decision point.

## What To Fix, What To Vary

Series discipline comes from knowing which dimension carries identity.

| Dimension | In a series | In a one-off |
|---|---|---|
| Vocal identity | **fixed** (Persona) | free |
| Genre + subgenre | **fixed** | free |
| Production family | **fixed** | free |
| Mood register | **fixed** (e.g. always nocturnal) | free |
| Instrumentation | partially varied (add 1 per track) | free |
| Tempo | **varied** (that is the song's pulse) | free |
| Structure | **varied** | free |
| Lyric themes | **varied** | free |
| Key / mode | **varied** | free |
| Performance tags | **varied** | free |

Spread the varied dimensions deliberately. A series where only the lyrics change is a
playlist, not an EP — and one where nothing is fixed is a compilation.

## Series Design Template

Produce this before generating anything. It is cheap and it prevents a scattered catalogue.

```text
系列名：
统一身份（anchor 一句话）：
  · 声线：
  · 流派与制作：
  · 情绪底色：
每首的差异化维度（至少 4 项，且各不相同）：
  #1 — 速度 + 结构
  #2 — 主奏乐器 + 调式
  #3 — 人声演奏方式 + 段落密度
  #4 — 节奏骨架 + 收尾方式
配器递进规则：每首只新增一个乐器，不叠加
Persona 命名：
```

## Consistency Checks

Before shipping a series, verify:

1. **Blind test** — shuffle the tracks. Can you tell they belong together? If not, the
   anchor is too thin.
2. **Sameness test** — shuffle the tracks. Can you tell them apart? If not, the varied
   dimensions are too few.
3. **Vocal test** — is it recognisably the same singer throughout? If not, the Persona was
   not applied uniformly, or per-track vocal tags are fighting it.
4. **Prompt drift test** — diff the Style strings. Are the anchor lines byte-identical? Any
   accidental edits there are the usual cause of a catalogue losing cohesion.

Both blind test and sameness test failing at once means the anchor is fine but the
variation axis is lazy: you are varying adjectives instead of structure and tempo.

## Cross-Track Working Notes

- Changing tempo between tracks is the cheapest way to differentiate; changing genre is
  the most expensive.
- If track 2 must feel like a sequel rather than a sibling, keep tempo *and* structure,
  and change only instrumentation and lyric theme.
- Personas are per-account assets. When sharing a prompt pack with someone else, state
  that the Persona cannot be transferred — give them the voice descriptor instead so they
  can approximate it.
- Do not describe a Persona as a guarantee. It is a strong bias with the same
  "signal, not switch" caveat that applies to every metatag.

## Version Caveat

Personas and slider behaviour change between platform versions. If the user's UI does not
show what you are describing, stop and have them tell you what their version exposes —
then write the prompt work that is version-independent (anchor, variation axes, metatags)
and let them handle the identity mechanism with whatever their UI offers. See
`platform-notes.md`.
