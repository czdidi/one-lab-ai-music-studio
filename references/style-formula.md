# Style Formula

The Style field describes **the record**. Five slots, filled in order. Order is not
cosmetic — the model weights early terms more heavily, and truncation (if it happens)
always eats the end.

## The Five Slots

| # | Slot | What it answers | Good | Weak |
|---|---|---|---|---|
| 1 | Genre + subgenre | What shelf is this on? | `alt-r&b, neo-soul` / `garage rock revival` | `rock` / `music` |
| 2 | Mood / energy | What does it feel like? | `quietly devastated`, `restless`, `ancient + electric` | `sad` / `happy` / `beautiful` |
| 3 | Vocal direction | Who is singing, and how? | `weathered baritone, close-mic'd, barely above a whisper` | `good vocals` |
| 4 | Instruments + production | What do we actually hear, and how was it captured? | `felt piano, bowed cello, brushed snare, dry intimate mix with room tone` | `guitar and drums` |
| 5 | Tempo | How fast? | `68 BPM` | omitting it entirely |

Aim for **8–15 tags total**. Two or three lead voices is plenty in slot 4; more and the
mix crowds.

### Slot 1 discipline

Be two levels deep. `rock` is a cloud; `garage rock revival` is a sound. When blending,
put the dominant genre first — it wins ties.

**Genre stacking limits** (practical, from what coherent output tolerates):

| Dimension | Ceiling | Past the ceiling |
|---|---|---|
| Genres | 3 | generic blur of all of them |
| Moods | 4 | tonal contradiction; model picks one arbitrarily |
| Instruments | ~6 | specific instruments get buried |
| Voice descriptors | 2 | singer switches mid-song |
| Production descriptors | 2 | mixing instructions cancel each other |
| Era tags | 2 | loses period character |

### Slot 2 discipline

Emotional words beat technical ones. `desperate` outperforms `minor key with reverb`,
because the model has heard far more music *described* that way than *analysed* that way.

Weak / strong mood pairs:

| Weak | Strong |
|---|---|
| happy | sunlit, unguarded, wide-eyed |
| sad | quietly devastated, hollow, resigned |
| chill | unhurried, late-night, low-stakes |
| epic | anthemic, wide-screen, building |
| dark | brooding, corroded, claustrophobic |

### Slot 3 discipline

Three layers, not one adjective: **character → delivery → treatment**.

- Character: `raspy female`, `weathered baritone`, `androgynous tenor`
- Delivery: `breathy`, `belted`, `close-mic'd`, `conversational`, `spoken`
- Treatment: `doubled`, `harmonised`, `tape-slapped`, `heavily reverbed`, `dry`

`Female soprano with a breathy whisper and powerful belting range` asks for two different
singers. Pick one and commit.

If it is an instrumental, say so once, clearly: `instrumental, no vocals`.

### Slot 4 discipline

Name the things you would actually *hear in the room*, not the category they belong to.
`clean jangly Telecaster` and `brushed drums` carry tone; `guitar` and `drums` carry none.

**Priority & attenuation words (within Slot 4):** When combining lead and supporting textures in Style, separate foreground from background instead of listing instruments flat:
- **Foreground / Lead**: `led by`, `dominated by` (e.g., `led by felt piano, mournful cello`)
- **Background / Texture**: `with`, `subtle`, `a hint of`, `in the background` (e.g., `subtle vinyl crackle in the background`, `a hint of distant choir`)
- **Hard constraint vs creative room**: lock must-have elements concretely (`male rap vocals`, `solo bowed cello`), and broaden elements where you want Suno to improvise (`warm keyboard melody` instead of `upright piano`).

Production descriptors convey the mix, and only ~2 survive before they fight:

| Descriptor family | Examples |
|---|---|
| Warmth / degradation | `tape saturation`, `vinyl crackle`, `analog warmth`, `lo-fi tape` |
| Space | `dry intimate mix with room tone`, `cathedral reverb`, `wide stereo field` |
| Polish | `crisp modern mix`, `polished radio mix`, `punchy master` |
| Weight | `deep sub-bass`, `sparse low end`, `dense mid-range` |

### Slot 5 discipline

Give a number. Without one, the model falls back on the genre's average and a "dreamy"
brief at 140 BPM fights itself. Match mood to a plausible range, then name it.

## Text → Tag Translation

The most common failure is pasting a scene description into Style. Translate it.

| User says | Do not write | Write |
|---|---|---|
| 「東京雨夜想念一个人」 | a long narrative sentence | `melancholic, rainy-night pads, neon-lit lo-fi, 75 BPM` |
| 「适合睡觉前听」 | `bedtime song` | `intimate, unhurried, felt piano, soft female vocal, 62 BPM` |
| 「像王菲那种感觉」 | the artist's name (filtered) | `ethereal female vocal, breathy head voice, dream-pop, spacious reverb, mid-90s Cantopop balladry` |
| 「很燃的运动歌」 | `motivational` | `driving, anthemic, distorted guitars, four-on-the-floor, 128 BPM` |
| 「有点复古但不要太老」 | `retro-ish` | `late-70s soul warmth, modern clean mix, 96 BPM` |

Rule of thumb: if a phrase cannot be heard by an engineer, it is not a tag.

## Anti-Patterns

1. **The tag dump.** Ten genre words (`pop rock electronic ambient jazz lo-fi`) →
   the model averages them into nothing. One primary style, then modifiers.
2. **Synonym pile-up.** `melancholic, sad, sorrowful, downbeat` is one instruction
   occupying four slots. Keep one, spend the rest on tempo and instrumentation.
3. **Narrative in Style.** Style is keyword-driven. Long sentences waste the field.
4. **Decorative jargon.** `epic cinematic powerful` is not descriptive, it is loud.
   It triggers generic output.
5. **Contradictions.** `sparse minimal production` + `wall of sound`, or
   `no vocals` + `male lead vocal`, resolve arbitrarily — the model picks one and
   silently discards the other.
6. **Structure tags in Style.** They belong in the Lyrics field. See `metatag-reference.md`.
7. **Non-English tags.** Style tags in Chinese/Japanese are recognised far less
   reliably than English ones. Lyrics language is a *separate* setting — you can have
   English style tags and Chinese lyrics. Do not confuse the two. **V5/V6 提升了对中文
   提示词直出（含中文 Style 描述）的支持**：快速试创意可用中文；正式作品、要精确命中
   流派/乐器/制作细节时，仍以英文音乐术语标签为最稳。
8. **Copy-pasting someone else's prompt unadapted.** Use it as a shape, then re-tune
   mood and production to what you actually want to hear.
9. **Negation in Style.** `no blast beats` gets read as the thing it names — on V6,
   `no X` can be understood as *wanting* X. Put every negation in the Exclude Styles
   field instead, never in Style.
10. **Line breaks inside a tag.** Style is split on commas, semicolons, pipes, *and*
   line breaks. Wrapping for layout is fine, but only ever after a comma — breaking
   between `palm-muted` and `djent chugs` silently turns one tag into two and wastes a
   slot. ` / ` is also a separator: `pop / rock` counts as two tags.

## Worked Example

Input: 「想要一首深夜开车、有点孤独但不悲伤的歌，男女对唱最好。」

Five-slot brief:
`dark synth-pop / late-night drive → melancholic but not sad, spacious → male low tenor + female breathy, alternating → pulsing analog synth, gated drums, deep sub-bass, wide reverb → 96 BPM`

Style field:

```text
dark synth-pop, late-night drive, melancholic but hopeful, spacious and cinematic,
male low tenor and breathy female alternating vocals, pulsing analog synth, gated
drums, deep sub-bass, wide stereo reverb, 96 BPM
```

Twelve tags. Front-loaded with genre and mood, one production descriptor, explicit BPM.
This is the shape to imitate.
