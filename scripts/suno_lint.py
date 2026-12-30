#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""suno_lint.py - deterministic health check for Suno Custom Mode prompt packs.

Checks the things that are mechanically verifiable, so the human (or model) can spend
its judgement on the things that are not: field separation, tag count, front-loading,
synonym pile-ups, contradictions, blocked artist references, metatag placement.

Usage:
  python suno_lint.py --style "dark synth-pop, brooding, 96 BPM" --lyrics "[Intro]\\n[Verse]"
  python suno_lint.py --style-file style.txt --lyrics-file lyrics.txt
  python suno_lint.py --file pack.json          # {"style":..,"lyrics":..,"exclude":..}
  cat pack.json | python suno_lint.py --file -
  python suno_lint.py --demo

Options:
  --exclude TEXT        exclude-styles field content
  --instrumental        assert the track should have no vocals
  --style-limit N       hard character cap for Style   (default 1000)
  --style-warn N        soft character cap for Style   (default 950)
  --frontload N         chars that carry extra weight  (default 200)
  --artist-list PATH    extra blocked names, one per line
  --strict              escalate warnings to exit code 2 (for CI-style gates)
  --json                machine-readable output
  --out PATH            write the report to PATH as UTF-8 instead of stdout
                        (use on Windows consoles whose code page would mangle Chinese)

Exit codes: 0 clean · 1 warnings only · 2 errors present (or warnings with --strict)
"""

from __future__ import annotations

import argparse
import json
import re
import sys

ERROR, WARN, INFO = "ERROR", "WARN", "INFO"

# --------------------------------------------------------------------------------------
# Lexicons
# --------------------------------------------------------------------------------------

STRUCTURE_TAGS = {
    "intro", "verse", "verse 1", "verse 2", "verse 3", "pre-chorus", "prechorus",
    "chorus", "post-chorus", "postchorus", "bridge", "instrumental",
    "instrumental break", "break", "breakdown", "build", "build up", "build-up",
    "drop", "outro", "end", "refrain", "hook", "interlude", "solo", "final chorus",
}

PERFORMANCE_TAGS = {
    "whispered", "belted", "falsetto", "spoken", "choir", "harmonized", "harmonised",
    "ad-lib", "adlib", "ad lib", "auto-tuned", "autotuned", "big finish", "fade out",
    "silence", "key change", "tempo change", "soft", "loud", "powerful", "gentle",
    "raspy", "breathy", "layered", "doubled", "echo", "vocal run", "scat", "humming",
    "duet", "male vocal", "female vocal", "backing vocals", "guitar solo", "piano solo",
}

ALL_METATAGS = STRUCTURE_TAGS | PERFORMANCE_TAGS

GENRE_LEXICON = {
    "pop", "alt-pop", "indie pop", "synth-pop", "synthpop", "dark synth-pop", "dream pop",
    "k-pop", "j-pop", "c-pop", "bedroom pop", "chamber pop", "electropop", "hyperpop",
    "rock", "alt-rock", "indie rock", "garage rock", "post-punk", "punk", "hardcore",
    "shoegaze", "grunge", "classic rock", "progressive rock", "math rock",
    "metal", "doom metal", "black metal", "death metal", "metalcore", "djent",
    "folk", "indie folk", "chamber folk", "celtic", "celtic folk", "appalachian",
    "appalachian folk", "nordic folk", "slavic folk", "andean", "sea shanty",
    "americana", "country", "bluegrass", "cajun", "zydeco", "gospel", "old-time",
    "singer-songwriter",
    "jazz", "smooth jazz", "spiritual jazz", "bebop", "swing", "nu-jazz", "jazz fusion",
    "blues", "soul", "neo-soul", "r&b", "alt-r&b", "funk", "motown", "gospel",
    "hip-hop", "hip hop", "trap", "drill", "boom-bap", "boom bap", "lo-fi", "lofi",
    "chillhop", "downtempo", "trip-hop", "trip hop", "grime",
    "house", "deep house", "tech house", "techno", "trance", "edm", "dubstep",
    "drum and bass", "dnb", "garage", "uk garage", "ambient", "drone", "dark ambient",
    "new age", "cinematic", "orchestral", "trailer", "epic orchestral", "soundtrack",
    "synthwave", "darkwave", "vaporwave", "chiptune", "industrial", "ebm",
    "reggae", "dub", "dancehall", "ska", "afrobeats", "afrobeat", "amapiano",
    "bossa nova", "samba", "salsa", "cumbia", "reggaeton", "latin trap", "flamenco",
    "city pop", "cantopop", "mandopop", "guofeng", "chinese traditional",
    "world", "tribal", "krautrock", "post-rock", "math pop", "opera", "classical",
    "bluegrass", "ballad",
}

SYNONYM_GROUPS = [
    {"sad", "melancholic", "melancholy", "sorrowful", "downbeat", "miserable", "mournful"},
    {"happy", "joyful", "cheerful", "upbeat", "sunny", "uplifting"},
    {"dark", "moody", "brooding", "gloomy", "somber", "sombre"},
    {"calm", "peaceful", "serene", "tranquil", "relaxing", "soothing"},
    {"energetic", "driving", "powerful", "intense", "high energy", "aggressive"},
    {"beautiful", "gorgeous", "pretty", "lovely", "stunning"},
    {"retro", "vintage", "old-school", "oldschool", "nostalgic", "throwback"},
    {"fast", "uptempo", "quick", "rapid"},
    {"slow", "sluggish", "sleepy", "dirge-like"},
    {"epic", "cinematic", "grand", "majestic", "sweeping"},
    {"minimal", "sparse", "stripped", "simple", "bare"},
    {"loud", "heavy", "crushing", "thunderous"},
]

# (tag_a, tag_b, human label for the conflict)
CONTRADICTION_PAIRS = [
    ("sparse", "wall of sound", "sparse arrangement vs wall of sound"),
    ("sparse", "dense arrangement", "sparse vs dense arrangement"),
    ("minimal", "layered wall of guitars", "minimal vs stacked guitars"),
    ("acoustic", "distorted synth", "acoustic vs distorted synth"),
    ("lo-fi", "crisp modern mix", "lo-fi vs crisp modern mix"),
    ("lofi", "crisp modern mix", "lo-fi vs crisp modern mix"),
    ("lo-fi", "polished radio mix", "lo-fi vs polished radio mix"),
    ("lofi", "polished radio mix", "lo-fi vs polished radio mix"),
    ("tape saturation", "pristine digital clarity", "tape degradation vs pristine clarity"),
    ("ambient", "aggressive drop", "ambient vs aggressive drop"),
    ("no drums", "four-on-the-floor", "no drums vs four-on-the-floor"),
    ("instrumental", "male vocal", "instrumental vs lead vocal"),
    ("instrumental", "female vocal", "instrumental vs lead vocal"),
    ("no vocals", "male vocal", "no vocals vs lead vocal"),
    ("no vocals", "female vocal", "no vocals vs lead vocal"),
    ("no vocals", "belting vocal", "no vocals vs belting vocal"),
    ("ballad tempo", "fast tempo", "ballad tempo vs fast tempo"),
    ("half-time", "four-on-the-floor", "half-time feel vs four-on-the-floor"),
]

VOCAL_HINTS = {
    "vocal", "vocals", "voice", "voiced", "singer", "singing", "sung", "male", "female",
    "tenor", "baritone", "soprano", "alto", "falsetto", "choir", "choral", "chorus vocal",
    "rap", "rapping", "rapped", "croon", "crooner", "spoken", "whisper", "whispered",
    "belted", "ad-lib", "instrumental", "no vocals", "vocoder", "duet", "duo vocals",
    "harmonies", "harmony vocals", "gang vocals", "humming", "wordless",
}

ARTIST_TRIGGER_PHRASES = [
    "in the style of", "sounds like", "sound like", "à la ", "style of ",
    "similar to the band", "inspired by the band", "imitating ", "mimic ",
]

BUILTIN_ARTIST_NAMES = [
    "taylor swift", "drake", "beyonce", "beyoncé", "billie eilish", "the weeknd",
    "kanye west", "eminem", "adele", "ed sheeran", "bad bunny", "bts", "blackpink",
    "the beatles", "radiohead", "pink floyd", "nirvana", "metallica", "coldplay",
    "rihanna", "ariana grande", "post malone", "travis scott", "kendrick lamar",
    "frank ocean", "sza", "dua lipa", "the 1975", "tame impala", "daft punk",
    "aphex twin", "frank sinatra", "miles davis", "bob dylan", "david bowie",
    "jay chou", "周杰伦", "林俊杰", "邓紫棋", "五月天", "陈奕迅", "李宗盛",
]

PRODUCTION_LEAK_WORDS = [
    "bpm", "reverb", "tape saturation", "sidechain", "compression", "mixdown",
    "mixing", "mastering", "distorted guitar", "synth pad", "808 bass", "hi-hat pattern",
    "vinyl crackle", "stereo field", "low end", "high end", "punchy kick",
]

# Clichéd / AI-flavored Chinese words — advisory signal for default machine clichés
AI_FLAVOR_WORDS_CN = [
    "无尽的", "无限的", "永恒的", "永远的", "深深的", "无尽地",
    "流星", "风筝", "花朵", "枯萎", "凋零", "彩虹",
    "勇往直前", "永不放弃", "追逐梦想", "时光荏苒",
    "霓虹闪烁", "星河滚烫", "碎了一地", "风吹散回忆", "体温线条", "引擎低语",
]

# Clichéd / AI-flavored English words
AI_FLAVOR_WORDS_EN = [
    "endless", "eternal", "forever", "soul", "destiny",
    "shooting star", "fade away", "hold on", "never give up",
    "chase dreams", "light in the dark",
]

# Structural sections: required vs recommended
REQUIRED_SECTIONS = ["verse", "chorus"]
RECOMMENDED_SECTIONS = ["intro", "outro"]

# Chinese lyric line length: 4-12 characters is the alignment sweet spot (4-char phrases like 4-4-5 are valid)
CN_LINE_MIN, CN_LINE_MAX = 4, 14

BPM_RE = re.compile(r"\b(\d{2,3})\s*(?:bpm|beats per minute)\b", re.IGNORECASE)
BRACKET_TAG_RE = re.compile(r"\[([^\[\]]{0,40})\]")
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")

# Instruments the model can actually hear. Kept deliberately broad, because a narrow list
# silently passes folk/world prompts (fiddle, whistle, dulcimer) as "no instruments".
INSTRUMENT_HINTS = (
    # guitar / bass family
    "guitar", "acoustic guitar", "electric guitar", "bass", "upright bass", "double bass",
    "contrabass", "standup bass", "banjo", "mandolin", "ukulele", "lute", "sitar", "koto",
    "shamisen", "pipa", "guzheng", "erhu", "dizi", "harp", "hammered dulcimer",
    "mountain dulcimer", "dulcimer", "bouzouki", "cittern",
    # keys
    "piano", "felt piano", "rhodes", "organ", "harmonium", "accordion", "mellotron",
    "wurlitzer", "clavinet", "harpsichord", "celesta",
    # bowed / wind
    "fiddle", "violin", "viola", "cello", "strings", "string quartet", "sax",
    "saxophone", "trumpet", "flugelhorn", "trombone", "tuba", "clarinet", "oboe",
    "bassoon", "flute", "whistle", "low whistle", "tin whistle", "recorder", "fife",
    "uilleann pipes", "bagpipes", "pipes", "harmonica", "pan flute", "shakuhachi",
    "duduk", "ney", "bansuri", "xiao", "sheng", "suona",
    # percussion
    "drum", "drum kit", "kick", "snare", "hi-hat", "hat", "cymbal", "tom", "percussion",
    "bodhran", "bodhrán", "frame drum", "tambourine", "shaker", "cajon", "cajón",
    "timpani", "marimba", "vibraphone", "glockenspiel", "bells", "bell", "woodblock",
    "tabla", "djembe", "congas", "bongo", "taiko", "washboard", "spoons",
    # electronic / texture
    "synth", "synthesizer", "pad", "arp", "arpeggio", "808", "moog", "theremin",
    "vocoder", "sampler", "field recording", "drone", "tape loop",
)


# --------------------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------------------

def split_tags(style: str) -> list:
    """Split a Style field into tags on the usual separators."""
    if not style:
        return []
    parts = re.split(r"[,;\n|]| / ", style)
    return [p.strip() for p in parts if p.strip()]


def word_count(text: str) -> int:
    return len([w for w in re.split(r"\s+", text.strip()) if w])


def contains_tag(haystack_lower: str, needle: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(needle) + r"(?![a-z0-9])", haystack_lower) is not None


def finding(code, severity, message, fix=""):
    return {"code": code, "severity": severity, "message": message, "fix": fix}


# --------------------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------------------

def check_style(style, opts, findings):
    tags = split_tags(style)
    low = (style or "").lower()
    n_chars = len(style or "")

    # length
    if n_chars > opts.style_limit:
        findings.append(finding(
            "style_over_limit", ERROR,
            "Style 字段 %d 字符，超出上限 %d（超出部分会被静默截断）。" % (n_chars, opts.style_limit),
            "把最重要的标签前置，删掉尾部冗余；目标 8-15 个标签。",
        ))
    elif n_chars > opts.style_warn:
        findings.append(finding(
            "style_near_limit", WARN,
            "Style 字段 %d 字符，接近上限 %d，有被截断的风险。" % (n_chars, opts.style_warn),
            "砍掉同义重复和装饰性形容词。",
        ))
    elif n_chars == 0:
        findings.append(finding("style_empty", ERROR, "Style 字段为空。", "至少填满五个槽位。"))
        return tags, low, n_chars

    # tag count — SUNO precision zone: 8–15 tags
    tag_low = 5
    tag_warn = 20
    tag_error = 30
    n = len(tags)
    if n < tag_low:
        findings.append(finding(
            "tag_count_low", WARN,
            "只有 %d 个标签，低于 %d 个的精度下限。" % (n, tag_low),
            "补齐情绪、人声、乐器/制作、BPM 四个槽位。",
        ))
    elif n > tag_error:
        findings.append(finding(
            "tag_count_high", ERROR,
            "%d 个标签，远超 %d 个的稀释阈值，模型会取平均而不是做选择。" % (n, tag_error),
            "砍到精度区间（Suno 8-15），只保留真正影响混音的标签。",
        ))
    elif n > tag_warn:
        findings.append(finding(
            "tag_count_high", WARN,
            "%d 个标签，超过约 %d 个后意图会被稀释。" % (n, tag_warn),
            "删掉最弱的三到五个标签，尤其是同义形容词。",
        ))

    # synonym pile-ups
    for group in SYNONYM_GROUPS:
        hits = sorted(g for g in group if contains_tag(low, g))
        if len(hits) >= 2:
            findings.append(finding(
                "synonym_pileup", WARN,
                "同义堆叠：%s（%d 个词表达同一件事）。" % ("、".join(hits), len(hits)),
                "只留一个，把腾出的位置给速度或具体乐器。",
            ))

    # contradictions
    for a, b, label in CONTRADICTION_PAIRS:
        if contains_tag(low, a) and contains_tag(low, b):
            findings.append(finding(
                "contradiction", WARN,
                "内部冲突：%s。模型会任意选一边，另一边被静默丢弃。" % label,
                "删掉其中一边，只保留你真正要的那个。",
            ))

    # BPM
    if not BPM_RE.search(style or ""):
        findings.append(finding(
            "no_explicit_bpm", WARN,
            "没有显式 BPM 数字。缺少时模型会回落到该流派的平均值。",
            "补一个数字，例如 96 BPM。",
        ))

    # vocal direction
    if not any(contains_tag(low, h) for h in VOCAL_HINTS):
        findings.append(finding(
            "no_vocal_direction", WARN,
            "没有声明人声方向。沉默会被随机分配一个主唱。",
            "加一个声线描述（如 breathy female lead），或明确写 instrumental, no vocals。",
        ))

    # instrumentation
    has_instrument = any(contains_tag(low, w) for w in INSTRUMENT_HINTS)
    if not has_instrument:
        findings.append(finding(
            "no_instruments", WARN,
            "没有点名任何乐器。类别词不带音色信息。",
            "点名 2-3 件会真实听到的乐器，如 brushed snare、low whistle、pedal steel。",
        ))

    # genre stacking. Collapse overlapping matches first: "celtic" and "folk" are both
    # inside "celtic folk" and must count once, or every folk prompt false-positives.
    raw_hits = [g for g in GENRE_LEXICON if contains_tag(low, g)]
    genre_hits = []
    for cand in sorted(raw_hits, key=len, reverse=True):
        if not any(contains_tag(kept, cand) for kept in genre_hits):
            genre_hits.append(cand)
    genre_hits.sort()
    if len(genre_hits) > 7:
        findings.append(finding(
            "genre_overload", ERROR,
            "检出 %d 个流派词（%s），模型会取平均而不是做选择。" % (
                len(genre_hits), "、".join(genre_hits[:10])),
            "保留 1 个主流派 + 至多 2 个修饰；其余删掉。",
        ))
    elif len(genre_hits) > 4:
        findings.append(finding(
            "genre_overload", WARN,
            "检出 %d 个流派词（%s），超过 3 个后意图开始被稀释。" % (
                len(genre_hits), "、".join(genre_hits)),
            "收敛到一个主流派加一两个修饰。",
        ))

    # structure tags leaking into Style
    for m in BRACKET_TAG_RE.finditer(style or ""):
        inner = m.group(1).strip().lower()
        if inner in STRUCTURE_TAGS:
            findings.append(finding(
                "structure_tag_in_style", ERROR,
                "结构标签 [%s] 出现在 Style 字段，它属于 Lyrics 字段。" % m.group(1).strip(),
                "把该标签移到 Lyrics 字段并独占一行；Style 只留声音描述。",
            ))
        elif inner in PERFORMANCE_TAGS:
            findings.append(finding(
                "performance_tag_in_style", WARN,
                "表演标签 [%s] 出现在 Style 字段。" % m.group(1).strip(),
                "表演标签应放在 Lyrics 字段对应段落上方。",
            ))
        else:
            findings.append(finding(
                "bracket_in_style", WARN,
                "Style 字段出现方括号内容 [%s]，可能被当作结构标签处理。" % m.group(1).strip(),
                "Style 用逗号分隔的标签，不用方括号。",
            ))

    # prose
    long_tags = [t for t in tags if word_count(t) > 9]
    for t in long_tags[:3]:
        findings.append(finding(
            "prose_in_style", WARN,
            "疑似叙事句（%d 个词）：%s" % (word_count(t), t[:60]),
            "改成逗号分隔的关键词标签。Style 是关键词字段，不是描述字段。",
        ))
    if re.search(r"[.!?。！？]", style or "") and not BRACKET_TAG_RE.search(style or ""):
        findings.append(finding(
            "sentence_punctuation", WARN,
            "Style 字段出现句末标点，读起来像句子而不是标签串。",
            "删掉标点，用逗号分隔。",
        ))

    # non-english tags — SUNO recognizes them far less reliably than English
    if CJK_RE.search(style or ""):
        findings.append(finding(
            "non_english_style", WARN,
            "Style 字段含中文/日文等非英文标签，识别率明显低于英文。",
            "Style 标签改英文；歌词语言是独立设置，可以继续用中文写词。",
        ))

    # artist references
    for phrase in ARTIST_TRIGGER_PHRASES:
        if phrase in low:
            findings.append(finding(
                "artist_reference", ERROR,
                "出现风格模仿措辞「%s」，平台会过滤这类输入。" % phrase.strip(),
                "拆解成年代 + 地域 + 声线 + 制作标签，例如 ethereal female vocal, dream-pop, spacious reverb。",
            ))
            break
    for name in opts.artist_names:
        if contains_tag(low, name):
            findings.append(finding(
                "artist_name", ERROR,
                "出现艺人名「%s」，平台会过滤这类输入。" % name,
                "拆解成技术标签：年代、地域、声线特征、制作手法。",
            ))

    # negation in Style (other than "no vocals" for instrumentals) — V6/V6.1 may activate the named token
    for t in tags:
        tl = t.strip().lower()
        if re.match(r"^no\s+[a-z]", tl) and tl not in ("no vocals", "no vocal", "no singing"):
            findings.append(finding(
                "negation_in_style", WARN,
                "Style 字段出现否定标签「%s」，V6/V6.1 正向框写 no X 反而容易激活该元素。" % t.strip(),
                "删掉该否定词，把对应元素（不含 no）移入 Exclude Styles 字段。",
            ))

    # front-load visibility
    if n_chars > opts.frontload:
        findings.append(finding(
            "frontload_note", INFO,
            "前 %d 字符：%s" % (opts.frontload, (style or "")[:opts.frontload].strip()),
            "这段权重最高，确认核心流派与情绪都在里面；被截断的永远是尾部。",
        ))

    return tags, low, n_chars


def check_lyrics(lyrics, style_low, opts, findings):
    if not lyrics or not lyrics.strip():
        if not opts.instrumental:
            findings.append(finding(
                "lyrics_empty", INFO,
                "Lyrics 字段为空。",
                "如果是有词歌曲，补上 [Intro]/[Verse]/[Chorus] 结构骨架；纯器乐可忽略。",
            ))
        return

    lines = lyrics.split("\n")
    low = lyrics.lower()
    real_lyric_lines = 0
    opener = 0
    # --- lyric-craft collection (variance / duplicates / breath / rhyme / particles) ---
    cn_len_lines = []
    seen_text = {}
    consecutive_lyric = 0
    breath_warned = False
    section_tails = []
    particle_run = 0
    particle_best = 0
    mixed_lines = 0
    MIXED_LINE_RE = re.compile(r"[a-zA-Z]{3,}")
    SENTENCE_PARTICLES = ("啊", "吧", "呢", "呀", "呦", "哦", "啦", "嘛", "呗")

    def _eval_tails(tails, out):
        if len(tails) >= 4 and len(set(tails)) == len(tails):
            out.append(finding(
                "no_obvious_rhyme", INFO,
                "本段 %d 行歌词尾字完全不同，未见明显韵脚。" % len(tails),
                "主歌可像说话；副歌建议偶数句尾押同一韵，参考 lyric-craft.md A2。",
            ))

    for idx, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            consecutive_lyric = 0
            particle_run = 0
            continue
        ob, cb = line.count("["), line.count("]")
        opener += ob - cb
        if ob != cb:
            findings.append(finding(
                "unbalanced_bracket", WARN,
                "第 %d 行方括号不闭合：%s" % (idx, line[:60]),
                "补上 ]，否则整段会被当成歌词唱出来。",
            ))
        if ob and line.index("[") > 0:
            findings.append(finding(
                "tag_inline_with_lyric", WARN,
                "第 %d 行标签与歌词同行：%s" % (idx, line[:60]),
                "标签独占一行，放在它所修饰的歌词上一行。",
            ))
        if line.startswith("[") and line.endswith("]"):
            inner = line[1:-1].strip().lower()
            head = inner.split(":", 1)[0].strip() if ":" in inner else inner
            if head and head not in ALL_METATAGS and not re.match(r"^[a-z ]+(?:,\s*\d+\s*bars?)?$", head):
                findings.append(finding(
                    "unknown_metatag", INFO,
                    "第 %d 行标签 [%s] 不在常用标签表内，可能不被识别。" % (idx, line[1:-1].strip()),
                    "不确定的标签会被忽略或当歌词处理；先用常用标签或 [Section: 描述] 写法。",
                ))
            _eval_tails(section_tails, findings)
            section_tails = []
            consecutive_lyric = 0
            particle_run = 0
        elif not line.startswith("["):
            real_lyric_lines += 1
            # Chinese lyric line length check
            if CJK_RE.search(line):
                cn_chars = len(CJK_RE.findall(line))
                if cn_chars < CN_LINE_MIN:
                    findings.append(finding(
                        "cn_line_too_short", INFO,
                        "第 %d 行只有 %d 个汉字（%s），慢歌里独立超短行易被拖长音。" % (idx, cn_chars, line[:40]),
                        "可并入邻行并用句内空格造顿点；快歌/喊麦/Drop 段落可忽略。",
                    ))
                elif cn_chars > CN_LINE_MAX:
                    findings.append(finding(
                        "cn_line_too_long", WARN,
                        "第 %d 行有 %d 个汉字（%s），过长会导致咬字拥挤、旋律对不上。" % (idx, cn_chars, line[:40]),
                        "拆成两行，或精简到 12 个汉字以内。",
                    ))
            for w in PRODUCTION_LEAK_WORDS:
                if contains_tag(line.lower(), w):
                    findings.append(finding(
                        "production_in_lyrics", INFO,
                        "第 %d 行疑似把制作/混音词写进歌词：%s" % (idx, line[:60]),
                        "乐器与混音描述属于 Style 字段，不属于歌词。",
                    ))
                    break
            consecutive_lyric += 1
            if consecutive_lyric >= 6 and not breath_warned:
                breath_warned = True
                findings.append(finding(
                    "no_breath_break", INFO,
                    "连续 %d 行歌词之间没有空行，唱起来一口气太长。" % consecutive_lyric,
                    "在换气点空一整行；空行就是呼吸和停顿。参考 lyric-craft.md A3。",
                ))
            if CJK_RE.search(line):
                cn_len_lines.append((idx, len(CJK_RE.findall(line))))
            norm = re.sub(r"[^\w]", "", line.lower())
            if norm:
                seen_text[norm] = seen_text.get(norm, 0) + 1
            if CJK_RE.search(line) and MIXED_LINE_RE.search(line):
                mixed_lines += 1
            tails_here = CJK_RE.findall(line)
            if tails_here:
                section_tails.append(tails_here[-1])
            stripped_end = line.rstrip("，。！？、,.!?…;；：: ")
            if stripped_end and stripped_end[-1] in SENTENCE_PARTICLES:
                particle_run += 1
                if particle_run > particle_best:
                    particle_best = particle_run
            else:
                particle_run = 0

    _eval_tails(section_tails, findings)

    if len(cn_len_lines) >= 6:
        counts = [c for _, c in cn_len_lines]
        spread = max(counts) - min(counts)
        if spread <= 1:
            findings.append(finding(
                "line_length_too_uniform", WARN,
                "中文歌词每行字数几乎相同（%d–%d 字，%d 行），结构过于工整，像填空题。"
                % (min(counts), max(counts), len(counts)),
                "让句子长短不一，留 2–4 字差距；长短交错更像真人说话。",
            ))

    dup_lines = [t for t, c in seen_text.items() if c >= 2 and len(t) >= 4]
    if dup_lines:
        findings.append(finding(
            "duplicate_lyric_line", INFO,
            "有歌词行被原样重复：%s" % ("、".join(dup_lines[:3])),
            "副歌重复是正常的；主歌/桥段里重复同一句就考虑换词或加变化。",
        ))

    if mixed_lines >= 2:
        findings.append(finding(
            "mixed_language_lines", INFO,
            "有 %d 行歌词中英混排，Suno 对混唱的咬字偶尔不稳。" % mixed_lines,
            "一句里尽量只用一种语言；非混不可时英文词写简单。参考 lyric-craft.md A4。",
        ))

    if particle_best >= 3:
        findings.append(finding(
            "particle_stacking", INFO,
            "检测到连续 %d 行以语气词（啊/吧/呢/呀…）结尾，容易显得娃、刻意。" % particle_best,
            "保留 1 个最自然的，其余换成实义动词或具体画面。",
        ))

    if opener != 0:
        findings.append(finding(
            "bracket_imbalance_total", WARN,
            "全文方括号计数不平衡（差 %d 个）。" % opener,
            "逐行检查，补齐所有 ]。",
        ))

    if real_lyric_lines and not re.search(r"\[(intro|verse|chorus|pre-chorus|bridge|outro)",
                                          low):
        findings.append(finding(
            "no_structure_tags", WARN,
            "有歌词但没有任何结构标签，段落边界交给模型猜。",
            "加上 [Intro]/[Verse]/[Chorus]/[Outro] 骨架。",
        ))

    # Structural completeness: required sections
    if real_lyric_lines:
        found_sections = set()
        for m in BRACKET_TAG_RE.finditer(low):
            inner = m.group(1).strip()
            head = inner.split(":", 1)[0].strip() if ":" in inner else inner
            for req in REQUIRED_SECTIONS + RECOMMENDED_SECTIONS:
                if head == req or head.startswith(req + " "):
                    found_sections.add(req)
        missing_required = [s for s in REQUIRED_SECTIONS if s not in found_sections]
        if missing_required:
            findings.append(finding(
                "missing_required_section", WARN,
                "缺少必要结构段落：%s。" % "、".join(missing_required),
                "补上对应段落，完整歌曲至少要有 Verse 和 Chorus。",
            ))
        missing_recommended = [s for s in RECOMMENDED_SECTIONS if s not in found_sections]
        if missing_recommended and not missing_required:
            findings.append(finding(
                "missing_recommended_section", INFO,
                "缺少建议段落：%s（不影响生成，但有头有尾更完整）。" % "、".join(missing_recommended),
                "可以加上 [Intro] 和 [Outro] 让歌曲结构更完整。",
            ))

    # AI flavor detection
    if real_lyric_lines:
        ai_hits_cn = [w for w in AI_FLAVOR_WORDS_CN if w in lyrics]
        ai_hits_en = [w for w in AI_FLAVOR_WORDS_EN if contains_tag(low, w)]
        all_ai_hits = ai_hits_cn + ai_hits_en
        if len(all_ai_hits) >= 3:
            findings.append(finding(
                "ai_flavor_heavy", WARN,
                "检测到 %d 个高频机械套话词（%s），若非刻意为之可能显得模板化。" % (
                    len(all_ai_hits), "、".join(all_ai_hits[:8])),
                "若符合创作者指定文风（如燃曲/古风/写意）可保留；否则可按需替换为更贴合主题的表达（参考 lyric-naturalness.md）。",
            ))
        elif all_ai_hits:
            findings.append(finding(
                "ai_flavor_light", INFO,
                "检测到少量高频套话词：%s（仅供顾问参考）。" % "、".join(all_ai_hits),
                "若符合创作者意图直接保留即可；想更独特时可微调。",
            ))

    for phrase in ARTIST_TRIGGER_PHRASES:
        if phrase in low:
            findings.append(finding(
                "artist_reference_lyrics", ERROR,
                "歌词中出现风格模仿措辞「%s」。" % phrase.strip(),
                "改写成具体的声音特征描述。",
            ))
            break
    for name in opts.artist_names:
        if contains_tag(low, name):
            findings.append(finding(
                "artist_name_lyrics", ERROR,
                "歌词中出现艺人名「%s」。" % name,
                "歌词里提艺人名同样会被过滤。",
            ))

    if opts.instrumental and real_lyric_lines:
        findings.append(finding(
            "instrumental_but_lyrics", WARN,
            "声明了 instrumental，但 Lyrics 字段里仍有 %d 行歌词正文。" % real_lyric_lines,
            "清空歌词，或只保留 [Instrumental] 段落标签。",
        ))

    # Only a conflict when the Lyrics field is *entirely* instrumental markers while Style
    # asks for a singer. An [Instrumental] intro on a vocal song is normal and must not fire.
    if (not opts.instrumental and not real_lyric_lines
            and style_low and re.search(r"\[(instrumental|no vocals)\]", low)
            and any(contains_tag(style_low, h)
                    for h in ("male vocal", "female vocal", "lead vocal", "vocals"))):
        findings.append(finding(
            "instrumental_only_in_lyrics", WARN,
            "Style 要求人声，但 Lyrics 字段全是器乐段落标记、没有歌词正文。",
            "二选一：要么补上歌词正文，要么把 Style 改成 instrumental, no vocals。",
        ))


def check_exclude(exclude, style_low, opts, findings):
    if exclude is None:
        return
    low = (exclude or "").lower()
    items = [i.strip() for i in re.split(r"[,;\n]", exclude or "") if i.strip()]
    if not items:
        findings.append(finding(
            "exclude_empty", INFO,
            "exclude 字段为空。",
            "只排除真正会破坏成品的元素；V6 的 Exclude Styles 字段有 1,000 字符额度，不必像 v5 时代那样挤在 Style 里。",
        ))
    elif len(items) > 20:
        findings.append(finding(
            "exclude_too_long", WARN,
            "exclude 有 %d 项，过多会稀释排除意图。" % len(items),
            "收敛到真正会破坏成品的元素；V6 独立 Exclude 字段上限 1,000 字符，与 Style 对称。",
        ))

    # direct overlap between Style tags and Exclude items
    if style_low and items:
        style_tag_set = {t.strip().lower() for t in split_tags(style_low) if t.strip()}
        for it in items:
            itl = it.strip().lower()
            if itl and itl in style_tag_set:
                findings.append(finding(
                    "exclude_contradicts_style", ERROR,
                    "「%s」同时出现在 Style 与 Exclude 中，正负向直接冲突。" % it.strip(),
                    "决定保留哪一侧，从另一侧删除。",
                ))

    # 只认「裸」vocal 排除：带 male/female/choir/rap/falsetto 等限定词的排除项
    # 是针对特定声线/唱法的排除，不是关闭整个人声通道，不算冲突。
    vocal_qualifiers = (
        "male", "female", "choir", "choral", "rap", "falsetto", "belted", "spoken",
        "whispered", "harmonized", "harmonised", "tenor", "baritone", "bass", "soprano",
        "alto", "lead", "backing", "background", "featured", "guest", "duet", "solo",
        "gang", "group", "crowd", "children", "kids", "shout", "chant",
    )
    bare_vocal_excludes = [
        it for it in items
        if re.search(r"\b(vocals?|singing|voice|voiced|singer|sung)\b", it)
        and not any(contains_tag(it.lower(), q) for q in vocal_qualifiers)
    ]
    excludes_vocals = bool(bare_vocal_excludes)
    style_asks_vocals = any(contains_tag(style_low, h) for h in
                            ("male vocal", "female vocal", "lead vocal", "vocal", "vocals"))
    if excludes_vocals and style_asks_vocals and "instrumental" not in style_low:
        findings.append(finding(
            "exclude_conflicts_vocal", WARN,
            "exclude 裸排除了 vocals，但 Style 里又要求了人声。",
            "二选一：要么删掉人声描述，要么去掉这条 exclude（male/female vocals 这类带限定词的排除不算冲突）。",
        ))


# --------------------------------------------------------------------------------------
# Reporting
# --------------------------------------------------------------------------------------

def report(findings, opts, meta, out):
    errs = [f for f in findings if f["severity"] == ERROR]
    warns = [f for f in findings if f["severity"] == WARN]
    infos = [f for f in findings if f["severity"] == INFO]

    if opts.json_output:
        payload = {
            "ok": not errs and not warns,
            "counts": {"error": len(errs), "warn": len(warns), "info": len(infos)},
            "style_chars": meta.get("style_chars"),
            "style_limit": opts.style_limit,
            "tag_count": meta.get("tag_count"),
            "findings": findings,
        }
        json.dump(payload, out, ensure_ascii=False, indent=2)
        out.write("\n")
        return

    out.write("=" * 72 + "\n")
    out.write("SUNO prompt lint\n")
    out.write("  Style: %s 字符 / 上限 %d | 标签 %s 个\n"
              % (meta.get("style_chars"), opts.style_limit, meta.get("tag_count")))
    out.write("  Platform: SUNO | ERROR %d · WARN %d · INFO %d\n"
              % (len(errs), len(warns), len(infos)))
    out.write("=" * 72 + "\n\n")

    if not findings:
        out.write("干净通过，没有发现问题。\n")
        return

    for sev, group in ((ERROR, errs), (WARN, warns), (INFO, infos)):
        if not group:
            continue
        out.write("--- %s (%d) ---\n" % (sev, len(group)))
        for f in group:
            out.write("[%s] %s\n" % (f["code"], f["message"]))
            if f["fix"]:
                out.write("      → %s\n" % f["fix"])
        out.write("\n")

    if errs:
        out.write("结论：先修 ERROR（平台会过滤或明确会降低质量），再决定 WARN 里哪些值得改。\n")
    elif warns:
        out.write("结论：无硬错误，但 WARN 项会实质影响成品，逐条给出取舍理由再发。\n")
    else:
        out.write("结论：只剩提示性 INFO，可以发出。\n")


# --------------------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------------------

DEMO_STYLE = (
    "dark synth-pop, brooding and cinematic, melancholic, sad, sorrowful, "
    "breathy female vocal, [Chorus], pulsing analog synth, gated drums, deep sub-bass, "
    "sparse arrangement, wall of sound, polished radio mix, lofi degradation, "
    "in the style of Aphex Twin, wide stereo reverb, deep sub-bass, 96 BPM"
)
DEMO_LYRICS = "[Intro]\n[Chorus] neon runs down the glass\n[Verse 1]\nI drive the same ring road\n[Bridge]\n[Outro"
DEMO_EXCLUDE = "vocals, trap hi-hats"


def main(argv=None):
    p = argparse.ArgumentParser(description="Deterministic health check for Suno prompts.")
    p.add_argument("--style", default=None)
    p.add_argument("--style-file", default=None)
    p.add_argument("--lyrics", default=None)
    p.add_argument("--lyrics-file", default=None)
    p.add_argument("--exclude", default=None)
    p.add_argument("--file", default=None, help='JSON pack: {"style":..,"lyrics":..,"exclude":..}, or - for stdin')
    p.add_argument("--instrumental", action="store_true")
    p.add_argument("--style-limit", type=int, default=1000)
    p.add_argument("--style-warn", type=int, default=950)
    p.add_argument("--frontload", type=int, default=200)
    p.add_argument("--artist-list", default=None, help="extra blocked names, one per line")
    p.add_argument("--strict", action="store_true")
    p.add_argument("--json", dest="json_output", action="store_true")
    p.add_argument("--out", default=None, help="write the report to this path as UTF-8")
    p.add_argument("--demo", action="store_true")
    opts = p.parse_args(argv)

    style, lyrics, exclude = opts.style, opts.lyrics, opts.exclude

    if opts.demo:
        style, lyrics, exclude = DEMO_STYLE, DEMO_LYRICS, DEMO_EXCLUDE

    if opts.file:
        try:
            raw = sys.stdin.read() if opts.file == "-" else open(opts.file, "r", encoding="utf-8-sig").read()
            pack = json.loads(raw)
        except Exception as exc:  # noqa: BLE001
            sys.stderr.write("cannot read pack: %s\n" % exc)
            return 2
        style = pack.get("style", style)
        lyrics = pack.get("lyrics", lyrics)
        exclude = pack.get("exclude", exclude)
        opts.instrumental = bool(pack.get("instrumental", opts.instrumental))

    def read_file(path):
        with open(path, "r", encoding="utf-8-sig") as fh:
            return fh.read()

    if opts.style_file:
        style = read_file(opts.style_file)
    if opts.lyrics_file:
        lyrics = read_file(opts.lyrics_file)

    if not style and not lyrics:
        sys.stderr.write("nothing to check: pass --style/--style-file/--file, or --demo\n")
        return 2

    names = list(BUILTIN_ARTIST_NAMES)
    if opts.artist_list:
        try:
            names += [ln.strip().lower() for ln in read_file(opts.artist_list).splitlines()
                      if ln.strip()]
        except Exception as exc:  # noqa: BLE001
            sys.stderr.write("cannot read artist list: %s\n" % exc)
    opts.artist_names = [n.lower() for n in names if n.strip()]

    findings = []
    tags, low, n_chars = check_style(style or "", opts, findings)
    check_lyrics(lyrics or "", low, opts, findings)
    check_exclude(exclude, low, opts, findings)

    # de-duplicate identical findings, preserving order
    seen, unique = set(), []
    for f in findings:
        key = (f["code"], f["message"])
        if key not in seen:
            seen.add(key)
            unique.append(f)

    meta = {"style_chars": n_chars, "tag_count": len(tags)}

    if opts.out:
        with open(opts.out, "w", encoding="utf-8", newline="\n") as fh:
            report(unique, opts, meta, fh)
        sys.stderr.write("report written to %s\n" % opts.out)
    else:
        out = sys.stdout
        try:
            out.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except Exception:  # noqa: BLE001
            pass
        report(unique, opts, meta, out)

    has_error = any(f["severity"] == ERROR for f in unique)
    has_warn = any(f["severity"] == WARN for f in unique)
    if has_error or (has_warn and opts.strict):
        return 2
    if has_warn:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
