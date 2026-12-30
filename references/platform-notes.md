# Platform Notes

Everything here is **version-sensitive and moves fast**. Read this before quoting any
number to the user, and follow the verification policy at the bottom. The prompt craft in
the other reference files is version-independent; the limits are not.

## Version Timeline

| Version | Released | Status |
|---|---|---|
| pre-4.5 | — | retired |
| 4.5 / 5 / 5.5 | 2025 | retired |
| V6 (v6 / v6-wild / v6-mini) | September 2026 | available in model picker (legacy v6) |
| **V6.1 (v6.1 / v6.1-wild)** | **Late 2026** | **current flagship generation** |

V6.1 builds directly on the V6 foundation to fix muffled audio, late-track degradation, stem bleed, and loose cue adherence. Pick by job, not by prestige:

| Model | Best for | Notes |
|---|---|---|
| **v6.1** | release-quality work, precision, duets, long detailed prompts, MIDI conditioning | current flagship; cleaner/crisper start-to-finish fidelity, clearer multilingual pronunciation, tighter `[bracket]` adherence, less stem bleed |
| **v6.1-wild** | creative exploration, melodic variety, niche/fringe genres (punk grit, minimal/experimental spacing) | keeps v6.1 audio fidelity upgrades while widening creative range; niche genres often work as final takes directly without needing to re-run through standard v6.1 |
| **v6** | reproducing earlier v6 texture or legacy compatibility | still available in the model picker if you need to toggle back |
| **v6-mini** | fast drafts, volume iteration | fastest, lower detail ceiling; availability on free tier is not guaranteed — see plan note below |

All three support up to 8 minutes per generation. **Plan gating moves frequently and is
not consistent across regions — verify in-app.** Some free tiers expose only the older
v4.5-all and unlock v5/v5.5/v6 on paid plans (Pro/Premier); others report v6-mini on the
free tier. Do not promise a specific model to a free user from memory.

## Field Model (Custom Mode)

Two fields, two jobs:

| Field | Carries | Does not carry |
|---|---|---|
| **Style** | genre, mood, vocal, instruments, production, tempo — as short tags | lyrics, section tags, narrative prose |
| **Lyrics** | the words + `[Section]` metatags, one per line | mix/instrument instructions |

Simple Mode collapses both into one description box and lets the platform decide structure
and write lyrics. The five-slot tag craft in this skill assumes **Custom Mode**, because that is
where tag-level control lives.

**V6 note:** Simple Mode in V6 is no longer a degraded Custom — it is the official entry for
reference-driven work. It can hang audio / image / video / voice-memo references, combine
several references in one request, sample a riff at a timestamp, and do fenced in-place edits
(rework the chorus, swap one word throughout) without regenerating the whole song. For that
workflow read `v6-simple-mode.md`. The choice is task-based, not quality-based:
- designing from scratch, needing exact BPM / exclude-styles / section-by-section lyrics → Custom
- driving from references, or incrementally editing an existing track → Simple
Do not reflexively tell an unhappy Simple user to switch to Custom; first check whether their
prompt follows the fenced-edit / by-position-reference grammar in `v6-simple-mode.md`.

## Limits

| Version | Style field | Notes |
|---|---|---|
| pre-4.5 | ~200 characters | the origin of the "200 chars" folklore |
| 4.5 / 5 / 5.5 | ~1,000 characters | over-length is **silently truncated** |
| V6 / V6.1 | ~1,000 characters | same cap; truncation still eats the tail. v6.1 listens closer to longer, detailed section-targeted prompts, but avoid stuffing contradictions |

Some sources report the first ~200 characters of the Style field carrying extra weight.
Treat that as a working heuristic rather than a documented fact: it is consistent with the
long-standing observation that early terms dominate. Front-loading is good practice regardless.

**Practical guidance is stable across all versions:** use far less than the cap. 8–15 tags
is the precision zone; under 5 leaves everything to the model's defaults; past ~20 the
model averages rather than chooses and the mix muddies.

Lyrics field reference points put it around 5,000 characters — enough for a full song with
metatags. Do not pad it; more words is not more song.

## V6 / V6.1-Specific Features

### V6.1 Fidelity & Control Upgrades
- **Start-to-Finish Clarity**: Fixes v6's tendency toward muffled mixes and end-of-track quality degradation; long full-structure tracks hold fidelity from first second to last.
- **Improved Multilingual Pronunciation**: Cleaner articulation across languages (including Chinese and bilingual tracks).
- **Less Stem Bleed**: Cleaner separation between vocals and instruments, making Studio Advanced Split and external DAW mixing significantly cleaner.
- **Tighter `[Brackets]` & Duet Handoffs**: Production cues (`[Guitar Solo]`, `[Drop]`, `[Duet]`) and multi-voice vocalist handoffs trigger much more reliably.
- **Stronger MIDI Conditioning**: Uploaded MIDI melodies/scores guide pitch, harmony, and structure much more accurately than audio-only vibe references.

### Local Editing (plain-language section edit)
Ask for a changed verse in your own words and get exactly that — no full-song regeneration.
This is the biggest workflow upgrade in V6.

### Single-Line Lyric Edit
Fix one wrong lyric line without touching the rest of the track.

### Multimodal Input
V6 accepts text + audio + images + video as input. Upload a reference track for vocal feel,
a photo for mood, or a video for scene scoring. Use `Audio Influence` slider to control how
much the reference pulls.

### Mashups & Sampling
Combine material from existing tracks. Sample a clip and build a beat around it.

### Sounds Mode (new tab)
Generate short audio assets — loops, one-shots, sound effects — instead of full songs.
Useful for game audio, video production, and beat-making.

### Max Mode
Spend more credits for longer tracks, close covers, style transfers, and consistency across
full arrangements. Not a default switch — it's a job-specific investment.

### Suno Studio (browser DAW, Premier tier)
Suno Studio is Suno's built-in multitrack timeline — a "generative audio workstation."
It is **not** a second Style field; it is where a song goes after generation. See
`studio-workflow.md` for the full playbook. Version-sensitive highlights (Studio 2.0 era;
verify in-app):

- **Plan/browser**: Premier only; runs in Chrome on desktop/laptop/tablet (≥768px), not phones; Safari has no Web MIDI.
- **Timeline**: drag/split/duplicate/color clips, take-lane comping, transport with manual BPM and time signature.
- **Chat bar (beta)**: reads the session and generates audio *and* MIDI clips onto the timeline, is **BPM-aware** (handles tempo shifts cleanly), supports **Undo** for prompt edits, builds preset effect chains with parameters set, arranges sections, and batch-renames clips/tracks. Prompt it in English, one action per request.
- **Clip & Plugin ergonomics**: dedicated left-side Clip Settings & Info panel (volume, pitch, loop, reverse, time-stretch); drag-and-drop (`Option/Alt`) or `Cmd/Ctrl+D` plugin copying across tracks; upgraded wavetable synth with high-frequency aliasing eliminated.
- **MIDI**: record over a USB controller or musical typing; piano roll with scale mode; audio→MIDI conversion; MIDI clip covered as real instrument via a built-in wavetable synth.
- **Advanced Split**: right-click a clip and name the exact stems you want — naming instruments returns higher-fidelity stems than auto-detection.
- **7 built-in effects**: compressor, EQ, reverb, convolution, delay, gate, distortion; per-track chains, per-knob automation, sidechain compression. **No VST/AU, no pitch correction yet.**
- **Export**: Full Song bounce, Selected Range, Multitrack zip (Premier: 32-bit/48kHz), or clip right-click → WAV/MIDI.

Do not treat Studio as a replacement for a host DAW: it has no third-party plugins and no
tuning. For VST chains, pitch correction, or advanced routing, export the multitrack and
finish in your own DAW (see `post-production.md`).

## Inputs That Are Filtered Or Ignored

| Input | Behaviour | Workaround |
|---|---|---|
| Named artists (`in the style of X`, `sounds like X`) | filtered for rights reasons | decompose into era + region + vocal character + production tags. The description also produces better output than the name would |
| Structure tags in Style | ignored, or actively confusing | move to Lyrics field, own lines |
| Inline metatags inside lyric lines | usually ignored | put the tag on its own line above the lyric |
| Unclosed bracket tags | silently become sung lyric text | always close brackets |
| Explicit key/mode notation (`F minor`, `D# minor`) | often recognised, less reliably than BPM | state it; do not rely on it |
| Modal theory terms (`Dorian mode`) | hit-or-miss | describe the sound instead: `dark minor feel, suspended chords` |
| Non-English Style tags | recognised far less reliably | keep Style tags English; lyric language is a separate setting. **V5/V6 提升了对中文提示词直出（含中文 Style 描述）的支持**，但英文音乐术语标签仍是识别率最稳的选择；快速试创意可用中文，正式作品建议英文标签 |
| Performance & production tags (`[Belted]`, `[Guitar Solo]`, `[Duet]`, `[Drop]`) | **Significantly improved in v6.1** (much more reliable trigger timing and duet handoffs), though still a strong bias rather than a 100% hard switch | reinforce with lyric content and section ordering |

## Sliders And Controls

V6 Advanced Mode exposes more controls than earlier versions. Names and ranges differ by
plan; give the direction and the reason, not a numeric constant.

| Control | What it does | When to use |
|---|---|---|
| **Exclude Styles** | tell the model what territory to avoid | a recurring unwanted trait keeps appearing |
| **Style Influence** | how tightly the model follows your Style text | output ignores the prompt (raise) / sounds stiff (lower) |
| **Vocal Gender** | guide toward male or female vocals | the singer type matters to the concept |
| **Duration** | guide track length | you have a format target |
| **Weirdness** | move from safe toward chaotic | result is too predictable / too strange |
| **Audio Influence** | pull of an uploaded audio reference | reference matters but shouldn't overwhelm |
| **Variety** | `Off` = Exact style / `Normal` (default) / `Max` = Unreasonably varied | a three-way semantic switch, not a 0–100 slider |
| **My Taste** | personalize around your listening history | you want the personalization layer involved |
| **Instrumental toggle** | clean no-vocals | use *in addition to* `instrumental` in Style, not instead of |
| **Persona selection** | saved vocal identity | series consistency; see `persona-and-iteration.md` |

Slider rule of thumb: **change one at a time.** If you can't name the exact problem you're
correcting, leave the slider alone.

## Rights, Distribution, And Realism

- Commercial rights depend on the plan. Free-tier output is generally personal use only.
  Do not advise on terms of service from memory — point the user at the current terms.
- V6 was built in partnership with Warner Music Group, BMG, and Believe/TuneCore. Tracks
  made on V6 become eligible for distribution through those partners.
- Every major distributor applies AI screening at ingest. Important consequence: a
  beautifully prompted track is **no more likely to clear screening than a poorly prompted
  one**, because the screening reads the file's statistical fingerprint, not the music.
  Never promise that good prompting solves distribution.
- Platform exports are typically unmastered. Release-grade loudness and tonal balance are a
  separate step — that is not this skill's job.

## Verification Policy

This file will age. Follow this rule:

1. **Prompt craft** (five slots, front-loading, one-variable iteration, field separation,
   tag discipline) — state confidently. It is behavioural, not version-bound.
2. **Limits and controls** (character caps, slider names, feature availability) — state
   with the version attached, and say "以你当前版本的应用内显示为准".
3. **If the user's UI contradicts this file, the user's UI wins.** Update the answer, and
   note the discrepancy rather than arguing from the document.
4. **Never invent a feature.** If unsure whether something exists in the user's version,
   say so plainly and have them check. A confidently wrong feature name costs more trust
   than an admitted gap.
