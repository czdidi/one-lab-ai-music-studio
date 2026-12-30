# Transform Modes — Cover / Extend / Remaster

Workflows for transforming an existing song rather than starting from zero. Each mode
answers a different question and uses a different prompt shape.

---

## Cover Mode（翻唱/换风格）

**When to use:** You have a song you like, but you want it in a different style, with
different vocals, or both.

### What to gather

1. The original song (its genre, mood, tempo, vocal type)
2. What you want to change:
   - Style only (same vocal type, different genre)
   - Voice only (same arrangement, different singer)
   - Both (full reimagining)
3. What must stay the same:
   - Lyrics (usually)
   - Melody (partially — a cover reinterprets, not copies)
   - Song structure

### Prompt construction

**Style transformation only:**
```
[new genre], [new subgenre], [mood that fits], [same vocal gender but new texture],
[new signature instruments], [new production style], [adjusted BPM]
```

**Voice transformation only:**
```
[same genre], [same mood], [new vocal description — character + delivery + treatment],
[same instruments], [same production], [same BPM]
```

**Full reimagining:**
```
[new genre], [new subgenre], [new mood], [new vocal], [new instruments],
[new production], [new BPM]
```

### Common cover directions

| Original → Cover | Key changes |
|---|---|
| Pop → Rock | add distorted guitars, heavier drums, raspy vocal, raise BPM slightly |
| Rock → Acoustic | remove distortion, acoustic guitar, softer vocal, minimal drums, lower BPM |
| Male → Female | keep arrangement, change vocal description, may adjust key |
| English → Chinese | keep style, change lyric language, adjust phrasing |
| Modern → Vintage | add era tags (80s/70s), analog warmth, vintage instruments |
| Slow → Dance | raise BPM significantly, add four-on-the-floor, synth elements |

### Cover output contract

1. Original vs target comparison (what changes, what stays)
2. New Style field (paste-ready)
3. Lyrics (unchanged, or notes on adaptation)
4. Exclude (elements from original style to avoid)
5. Slider suggestions (Audio Influence if uploading reference)
6. Linter results
7. Next step (one variable to adjust if cover drifts too far/not far enough)

### Key slider: Audio Influence

When uploading the original as a reference:
- **High (70-80):** cover stays very close to original melody/structure
- **Medium (40-50):** balanced reinterpretation (recommended starting point)
- **Low (20-30):** only lyrics/concept carry over, music is fully new

---

## Extend Mode（延长/续写）

**When to use:** A generated song ends too abruptly, or you want to add more sections
(another verse, extended outro, additional chorus).

### What to gather

1. Where the song currently ends
2. What you want to add:
   - Another verse + chorus
   - Extended bridge
   - Longer outro / fade
   - A specific new section
3. What must remain consistent:
   - Vocal identity
   - Instrumentation
   - Tempo
   - Overall vibe

### Callback tags (critical for consistency)

Place these in the extension prompt to prevent drift:

```
[Callback: continue with same vibe as chorus]
[Callback: maintain energy from verse]
[Callback: same vocal style and instrumentation]
```

### Extension prompt templates

**Add another verse + chorus:**
```
[Verse 3]
[Callback: same vibe as Verse 1, same vocal style]
[new lyric lines]

[Chorus]
[Callback: same melody and energy as previous chorus]
[repeat chorus lyrics]

[Outro]
[Fade Out]
```

**Extend an abrupt ending:**
```
[Callback: continue with same vibe as chorus, same instruments, same BPM]

[Outro]
[Instrumental Break]
[Fade Out]
[repeat a key line softly]
```

**Add a bridge + final chorus:**
```
[Bridge]
[Callback: strip back like earlier sections, then build]
[new bridge lyrics]

[Build]

[Final Chorus]
[Big Finish]
[Callback: same chorus melody, maximum energy]
[repeat chorus lyrics]

[Outro]
[Fade Out]
```

### Extend rules

1. **Always include a callback** — without it, the extension drifts into a different song
2. **Don't chain too many Extends** — each one adds drift risk; 2-3 max. Note: on **`v6.1`**, full-song start-to-finish fidelity is much more stable — for 4+ minute songs, prefer writing the full structure in one `v6.1` generation rather than stitching multiple Extends.
3. **Match the ending** — if the original ends on a specific line/instrument, start the
   extension from that point
4. **Keep BPM consistent** — restate it if the extension is long

### Extend output contract

1. Current ending → target extension (what's being added)
2. Extension prompt with callbacks (paste-ready)
3. Where/how to apply it in SUNO (Extend button vs Custom Mode)
4. Consistency notes (what must not drift)
5. If drift happens: how to re-anchor (add stronger callback, re-state genre/instruments)

---

## Remaster Mode（重制/提升音质）

**When to use:** The song's composition is good but the sound quality needs work — muddy
mix, buried vocals, harsh tones, inconsistent levels, or an older `v6` track that sounds
muffled / degrades toward the end (or has heavy stem bleed before splitting). Running
Remaster on **`v6.1`** fixes muddiness, late-track degradation, and stem isolation while
keeping the composition intact.

### What to gather

1. What's wrong with the current mix:
   - Muddy / instruments blend together
   - Vocals buried or too quiet
   - Harsh / distorted in a bad way
   - Too thin / lacks weight
   - Inconsistent quality across sections
2. What must stay the same:
   - Composition and arrangement
   - Vocal identity
   - Melody and lyrics
   - Tempo

### Remaster levels

| Level | What it does | When to use |
|---|---|---|
| **Subtle** | uniform quality, minimal change | minor inconsistencies, playlist cohesion |
| **Medium** | noticeable polish, clearer separation | muddy mix, buried elements |
| **Wide** | significant variation, may change character | major quality issues, experimental |

**Start with Subtle.** Wide can alter the song's character unpredictably.

### Remaster prompt templates

**Muddy mix → cleaner separation:**
```
[same genre and BPM], crisp modern mix, clear instrument separation,
defined low end, vocal forward and clear, wide stereo field, no mud
```

**Buried vocals → bring them forward:**
```
[same genre and BPM], vocal-forward mix, lead vocal clear and present,
instruments balanced underneath, dry intimate vocal, no reverb burying the voice
```

**Too thin → add weight:**
```
[same genre and BPM], full-bodied mix, deep defined bass, warm low end,
rich instrumentation, analog warmth, solid drum weight
```

**Harsh → soften:**
```
[same genre and BPM], warm smooth mix, soft highs, tape saturation,
gentle compression, no harsh frequencies, warm analog feel
```

### Remaster rules

1. **Composition doesn't change** — only mix and production
2. **Start Subtle** — you can always remaster again, but you can't undo
3. **Address one issue at a time** — muddy AND harsh? Fix the bigger problem first
4. **Keep genre/vocal tags** — restate them so the remaster doesn't drift stylistically

### Remaster output contract

1. Problem diagnosis (what's wrong, ranked by impact)
2. Remaster level recommendation (Subtle/Medium/Wide)
3. Remaster prompt (paste-ready, restating genre + fixing the issue)
4. What to hold fixed (composition, vocal, melody)
5. Linter results
6. Next step (if still wrong: which one variable to adjust)

---

## Mode Selection Guide

| Problem | Mode |
|---|---|
| Want this song but [different style/voice] | **Cover** |
| Song ends too soon / want more sections | **Extend** |
| Song is good but sounds bad/muddy/quiet | **Remaster** |
| Don't like the song at all | **Compose** (start over) |
| One specific thing is wrong | **Diagnose** first, then pick the right transform |
