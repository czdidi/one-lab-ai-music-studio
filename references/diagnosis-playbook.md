# Diagnosis Playbook

For mode `Diagnose` (something already went wrong) and mode `Variants` (want options).

Diagnosis is not rewriting. It is finding the **one** input responsible, changing it, and
keeping everything else fixed so the result is learnable. If you change five things and
the next take is better, you have learned nothing you can reuse.

## Step 0 — Get the evidence

Ask for, or infer from what the user described:

1. The exact prompt used (Style string, Lyrics, exclude list, slider values).
2. What they *expected* (the five-slot brief).
3. What they *got* — as concretely as possible. "It sounds wrong" is not enough; push for
   "the singer is male and generic", "the chorus never lifts", "the intro is 40 seconds
   of nothing", "it sounds like a stock lo-fi loop".

If the user cannot describe the gap, ask them to describe **the first three seconds** and
**the chorus**. Those two answers localise the cause most of the time.

## Step 1 — Match symptom to cause

| Symptom | Most likely cause | Test / fix |
|---|---|---|
| Overall audio sounds muffled, or quality degrades / picks up errors toward the end of the song | generated on legacy `v6` instead of `v6.1`, or chained too many Extends | **check model version first**: switch to **`v6.1`** (or run Remaster on `v6.1`) before rewriting tags; for 4+ min tracks, generate full structure in one `v6.1` pass |
| Everything sounds generic, "stock" | vague descriptors; only a genre named, no job | add 2 concrete instruments + explicit BPM; replace abstractions with `brushed snare`-class nouns |
| Mix is muddy, instruments buried | too many tags (>20) or too many instruments (7+) | cut to 8–12 tags, 2–3 lead voices |
| Genre came out as something else entirely | genre stacking (3+), or a contradictory pair | keep 1 primary genre + one modifier |
| Elements get ignored, "it ignores my prompt" | instruction buried late (truncation / later terms weighted lightly) | move it into the first ~200 characters |
| Prompt seems half-followed, contradictory behaviour | internal conflict (sparse + wall of sound, no vocals + male lead) | resolve the conflict; keep one side |
| Vocal is the wrong gender/persona every take | no vocal direction declared, or two conflicting voice descriptors | declare exactly one vocal character; if you need consistency across takes, use a Persona |
| Singer changes mid-song | multiple voice descriptors, or conflicting delivery tags | collapse to one character + one delivery + one treatment |
| Vocals appear in an instrumental | no instrumental declaration | add `instrumental, no vocals` to Style **and** the exclude field |
| Structure is ignored, sections run together | structure tags in the Style field, or tags inline with lyrics | move all `[Section]` tags to the Lyrics field, own lines |
| Chorus never lifts | no `[Pre-Chorus]`, same energy everywhere, or one mood stack | add `[Pre-Chorus]`, add a performance tag (`[Belted]`, `[Big Finish]`), raise chorus instrument density |
| Song feels short / gets cut off | prompt length hitting the field cap, or too few sections | trim to front-loaded core; write more sections explicitly |
| Intro too long / no vocal for 30s+ | `[Intro]` followed by non-lyric content | shorten intro, or move the hook up front |
| Tempo feels wrong for the mood | no explicit BPM | state a number within the mood's plausible range |
| Sounds dated / not the era wanted | era tag missing or conflicting | one era tag maximum; remove the second |
| Everything is loud and flat | production descriptors conflicting, or ask for a loud master | pick one production family; consider excluding `overcompressed` |
| Lyrics are pronounced oddly (non-English) | legacy model articulation or awkward phrasing / tongue-twisters | verify you are on **`v6.1`** first (much cleaner multilingual pronunciation); then fix specific characters via Single-Line Lyric Edit rather than rewriting Style |
| It resembles a specific artist too closely | (you probably named the artist) | artist names are filtered; decompose into era + region + vocal + production |

## Step 2 — Rank, then prescribe one change

Give the user a ranked list (most likely first), then prescribe **the single change** for
the next take, with the reason. Format:

```text
症状：副歌和主歌能量一样，没有起伏
最可能原因：Style 只给了单一情绪栈，且 Lyrics 缺少 [Pre-Chorus]
本轮只改这一处：在 Lyrics 的 [Verse 2] 之后插入 [Pre-Chorus]，并在该行上方加 [Belted]
保持不变：Style 全文、BPM、人声描述、exclude、滑块值
如何判断有效：新一轮副歌应有可听的响度和音高提升；若无变化，下一轮改为在 Style 末尾加 higher energy chorus
```

The "如何判断有效" line matters. Without a falsifiable success criterion, the next
iteration is another guess.

## Step 3 — Keep a log

Maintain a short table across a session. It turns a guessing game into an experiment.

| # | Style 变更 | BPM | 人声 | 滑块 | 结果 | 学到的 |
|---|---|---|---|---|---|---|
| 1 | baseline | 96 | male tenor | style 80 / weird 30 | 副歌平 | baseline |
| 2 | + `higher energy chorus` | 96 | male tenor | style 80 / weird 30 | 副歌起来了 | 能量描述有效 |
| 3 | baseline again | 96 | female breathy | style 80 / weird 30 | 声线更合适 | 人声描述独立有效 |

One row per generation. Never rewrite a row.

## Variant Matrix

When the user wants options rather than a fix, deliver **three packs that differ
deliberately**, not three random drafts. Anchor on the same five-slot brief, then vary
along one axis.

| Variant | Strategy | Varies |
|---|---|---|
| **A — 保守** | same brief, tightened tags, front-loaded | only removes ambiguity; no new concept |
| **B — 正交** | same mood, different genre family | genre + instrumentation + era |
| **C — 冒险** | same genre, unexpected treatment | production + vocal treatment + structure |

Rules:

- All three share the same **job** (the use case) — that is the control.
- Name what each variant trades off, in one line. The user should be able to pick without
  generating all three.
- Each variant gets its own one-line iteration plan.
- Cap at three. Four-plus stops being a comparison and becomes a menu.

Example line-up for brief 「深夜城市、孤独但不悲伤」:

- **A**: dark synth-pop, 96 BPM — safest read of the brief
- **B**: 正交 → `sparse jazz trio, late-night lounge, upright bass, brushed drums, 72 BPM` — same feeling, different world
- **C**: 冒险 → `dark synth-pop but with a 40-second ambient intro and spoken-word verse, 96 BPM` — same genre, unconventional delivery

## When To Abandon And Restart

Restart rather than iterate when:

- the brief itself was wrong (the user now wants a different feeling entirely)
- three consecutive single-variable iterations moved nothing — a structural assumption is
  wrong; rebuild from the five slots
- the user's reference is a specific artist and every attempt drifts — the decomposition
  into tags was too coarse; go finer on production and vocal treatment

Say this out loud when it happens. "Three takes moved nothing, so the problem is not the
tags — let's rebuild the brief" is far more useful than a fourth cosmetic tweak.
