"""Task 9: speeches fit the timing table, cover every slide, trace their numbers and name the demo fallback."""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEECH = ROOT / "speech"
TOOLS = ROOT / "presentation" / "tools"
spec = importlib.util.spec_from_file_location("render_speech", TOOLS / "render_speech.py")
rs = importlib.util.module_from_spec(spec)
sys.modules["render_speech"] = rs
spec.loader.exec_module(rs)

WPM = 130
FILES = ("anes.md", "yassine.md")


def text(name):
    return (SPEECH / name).read_text(encoding="utf-8")


def slide_ids():
    return re.findall(r'<section class="slide" id="(s\d+)"', (ROOT / "presentation" / "index.html").read_text(encoding="utf-8"))


def beats(name):
    """{slide_id: spoken_seconds} from the beats table."""
    out = {}
    for line in text(name).splitlines():
        m = re.match(r"\|\s*(s\d+)\s*\|(.+)\|\s*(\d+)\s*\|[^|]*\|[^|]*\|\s*$", line)
        if m:
            out[m.group(1)] = int(m.group(3))
    return out


def script_sections(name):
    body = text(name).split("## Script", 1)[1].split("## If you are asked", 1)[0]
    parts = re.split(r"^### (s\d+)\b.*$", body, flags=re.M)
    return {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}


def spoken_words(chunk):
    chunk = re.sub(r"\*\(.*?\)\*", " ", chunk, flags=re.S)           # stage directions are not spoken
    return len([w for w in chunk.split() if re.search(r"[A-Za-z0-9]", w)])


def ok_count(words, seconds):
    target = seconds * WPM / 60
    return abs(words - target) <= max(0.10 * target, 8)


def test_speeches_are_rendered_from_the_templates_and_up_to_date():
    rendered = rs.render_all()
    for name in FILES:
        assert name in rendered
        assert text(name) == rendered[name], f"{name} is stale: run presentation/tools/render_speech.py"
        assert "MISSING(" not in text(name)


def test_every_slide_has_a_beat_row():
    covered = set(beats("anes.md")) | set(beats("yassine.md"))
    assert covered == set(slide_ids())


def test_each_beat_row_has_a_script_section_and_the_other_way_round():
    for name in FILES:
        assert set(beats(name)) == set(script_sections(name)), name


def test_word_counts_fit_the_timing_table():
    bad = []
    for name in FILES:
        secs = beats(name)
        for sid, chunk in script_sections(name).items():
            w = spoken_words(chunk)
            if not ok_count(w, secs[sid]):
                bad.append(f"{name} {sid}: {w} words, expected about {secs[sid] * WPM / 60:.0f} for {secs[sid]} s")
    assert not bad, "\n".join(bad)


def test_slides_shared_by_both_speakers_fit_the_slide_time():
    shared = set(beats("anes.md")) & set(beats("yassine.md"))
    assert shared == {"s01", "s12"}
    for sid in shared:
        total = sum(spoken_words(script_sections(n)[sid]) for n in FILES)
        secs = sum(beats(n)[sid] for n in FILES)
        assert ok_count(total, secs), (sid, total, secs)


def test_whole_talk_is_between_12_30_and_13_30_of_speech():
    words = sum(spoken_words(c) for n in FILES for c in script_sections(n).values())
    minutes = words / WPM
    assert 12.5 <= minutes <= 13.5, f"{words} words = {minutes:.1f} min"


def test_spoken_seconds_in_the_beats_do_not_exceed_the_notes_minutes():
    notes = json.loads(__import__("subprocess").run(
        ["node", "-e", f"global.window=global;require({str(ROOT / 'presentation/data/notes.js')!r});console.log(JSON.stringify(window.NOTES))"],
        capture_output=True, text=True, check=True).stdout)
    for sid, n in notes.items():
        spoken = sum(beats(f).get(sid, 0) for f in FILES)
        assert spoken <= n["minutes"] * 60 + 1, (sid, spoken, n["minutes"])


def _allowed_corpus():
    src = (ROOT / "presentation" / "SLIDE_SOURCES.md").read_text(encoding="utf-8")
    typed = " ".join(f"{t['text']} {t['source']}" for t in json.loads((ROOT / "presentation" / "typed_numbers.json").read_text(encoding="utf-8")))
    return src + "\n" + typed


def test_every_number_in_a_speech_is_in_slide_sources():
    corpus = _allowed_corpus()
    bad = []
    for name in FILES:
        t = (SPEECH / "templates" / name.replace(".md", ".tmpl.md")).read_text(encoding="utf-8")
        t = t.split("## Script", 1)[1]
        t = rs.PLACEHOLDER.sub(" ", t)                      # numbers that come from deck_data are traced by their key
        t = re.sub(r"`[^`]*`", " ", t)                      # file paths
        t = re.sub(r"\*\(.*?\)\*", " ", t, flags=re.S)
        t = re.sub(r"\bslides? \d+( and \d+)?\b|^### .*$", " ", t, flags=re.M)
        for tok in re.findall(r"(?<![\w.])\d[\d.,]*\d%?|(?<![\w.])\d%?", t):
            tok = tok.rstrip(".,")
            if not re.search(r"(?<![\d.])" + re.escape(tok) + r"(?![\d])", corpus):
                bad.append((name, tok))
    assert not bad, bad


def test_demo_section_names_the_replay_fallback_key():
    demo = script_sections("yassine.md")["s12"]
    assert re.search(r"press F", demo) and "REPLAY" in demo


def test_each_speech_has_at_least_eight_likely_questions():
    for name in FILES:
        qs = re.findall(r"^\*\*[^*]+\?\*\*", text(name).split("## If you are asked", 1)[1], flags=re.M)
        assert len(qs) >= 8, (name, len(qs))


def test_every_answer_names_a_source_or_says_what_is_not_measured():
    for name in FILES:
        block = text(name).split("## If you are asked", 1)[1]
        for para in [p for p in block.split("\n\n") if p.startswith("**")]:
            assert "Source:" in para or re.search(r"not (yet )?(in our data|final|measured|in this deck)|neither is in our data|do not have that number", para, re.I), para[:70]


def test_a_pending_result_is_never_stated_as_a_number():
    # the council number and the French/Arabic slice are not measured: the speeches must not invent one
    for name in FILES:
        t = text(name).lower()
        assert not re.search(r"council (catches|detects|reaches|gets)[^.]*\d", t)
