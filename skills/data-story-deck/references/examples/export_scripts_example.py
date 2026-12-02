# REFERENCE EXAMPLE from the original project. Project-specific: speaker names, demo slide, checklists, checkpoints. Copy it next to build.py and adapt the constants and the "before you go on" lists.
"""Print-ready speaker scripts: speech/yassine.pdf and speech/anes.pdf (A4, one per speaker).

Reads the generated speech/*.md (numbers already filled from results/ by build.py) and the same timing model as
build.py (130 words a minute, a breath at every [→] and every slide change, the live demo after slide 13).
Renders one tall page per speaker in headless Firefox (fresh profile, the user's Firefox is never touched), cuts it
into A4 pages at the gaps between slides, and joins them with Pillow. Run build.py first.
Usage: .venv/bin/python presentation/export_scripts.py"""
import html
import importlib.util
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

P = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("build", P / "build.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
SP = B.SP

SPEAKERS = {"yassine": "Yassine Boussoualim", "anes": "Anes Aissaoui"}
A4W, A4H, MARGIN, TOP, BOTTOM = 1240, 1754, 96, 120, 110  # A4 at 150 dpi
DEMO_AFTER_SLIDE = 13


def mmss(s):
    s = int(round(s))
    return f"{s // 60}:{s % 60:02d}"


def load():
    """Per-slide: speaker, text, words, steps, seconds; plus the start clock of every slide in the whole talk."""
    slides = {}
    for who in SPEAKERS:
        md = (SP / f"{who}.md").read_text()
        for k, v in B.speech_sections(md).items():
            w, st = B.words(v), v.count("[→]")
            slides[k] = dict(who=who, text=v.strip(), words=w, steps=st, sec=w / B.WPM * 60 + st * B.PAUSE_STEP + B.PAUSE_SLIDE)
    t = 0.0
    for k in sorted(slides):
        slides[k]["start"] = t
        t += slides[k]["sec"]
        if k == DEMO_AFTER_SLIDE:
            slides[k]["demo_start"] = t
            t += B.DEMO_SECONDS
    return slides, t


def qa(who):
    md = (SP / f"{who}.md").read_text()
    m = re.search(r"^## If you are asked\n(.*)", md, re.S | re.M)
    return [l[2:].strip() for l in m.group(1).splitlines() if l.startswith("- ")] if m else []


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", s)


def speech_html(text):
    out = []
    for i, para in enumerate(re.split(r"\n\s*\n", text)):
        para = para.strip()
        if para.startswith("[DEMO"):
            body = para.strip("[]")
            steps = re.split(r"\s(?=\d\)\s)", body)
            head, items = steps[0], steps[1:]
            lis = "".join(f"<li>{inline(re.sub(r'^\d\)\s*', '', s))}</li>" for s in items)
            out.append(f'<div class="demo"><div class="demo-h">{inline(head.replace("DEMO, ", "LIVE DEMO · "))}</div><ol>{lis}</ol></div>')
            continue
        h = inline(para).replace("[→]", '<span class="cue">press →</span>')
        out.append(("<div class='pause'>pause</div>" if i else "") + f"<p>{h}</p>")
    return "".join(out)


CSS = """
@font-face { font-family: "Bricolage Grotesque"; src: url("vendor/fonts/BricolageGrotesque-Regular.ttf"); font-weight: 400; }
@font-face { font-family: "Bricolage Grotesque"; src: url("vendor/fonts/BricolageGrotesque-Bold.ttf"); font-weight: 700; }
@font-face { font-family: "Big Shoulders"; src: url("vendor/fonts/BigShoulders-Bold.ttf"); font-weight: 700; }
@font-face { font-family: "JetBrains Mono"; src: url("vendor/fonts/JetBrainsMono-Regular.ttf"); }
:root { --ink:#111316; --muted:#555a62; --orange:#ff4f00; --orange-ink:#c43c00; --rule:#dde0e5; --paper:#f4f5f7; --teal:#0e7a56; }
* { box-sizing: border-box; }
html, body { margin: 0; background: #fff; }
body { width: 1240px; padding: 0 96px; font: 31px/1.5 "Bricolage Grotesque", sans-serif; color: var(--ink); }
h1 { font: 700 96px/0.95 "Big Shoulders", sans-serif; text-transform: uppercase; margin: 0; }
h1 em { font-style: normal; color: var(--orange-ink); }
.sub { font-size: 30px; color: var(--muted); margin: 14px 0 0; }
.stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin: 36px 0 8px; }
.stat { background: var(--paper); border-radius: 14px; padding: 18px 22px; }
.stat b { display: block; font: 700 62px/1 "Big Shoulders", sans-serif; }
.stat span { font-size: 22px; color: var(--muted); }
h2 { font: 700 40px/1.1 "Big Shoulders", sans-serif; text-transform: uppercase; letter-spacing: .02em; margin: 48px 0 12px; }
table { width: 100%; border-collapse: collapse; font-size: 23px; }
th { text-align: left; color: var(--muted); font-weight: 400; padding: 6px 8px; border-bottom: 2px solid var(--ink); }
td { padding: 3px 8px; border-bottom: 1px solid var(--rule); vertical-align: top; }
td.mine { font-weight: 700; } tr.mine td { background: #fff3ec; }
td.t { font-family: "JetBrains Mono", monospace; font-size: 20px; white-space: nowrap; }
.check { font-size: 26px; padding-left: 30px; } .check li { margin: 8px 0; }
code { font: 0.82em "JetBrains Mono", monospace; background: var(--paper); padding: 1px 6px; border-radius: 5px; }
.slide { margin: 0 0 44px; padding-top: 30px; border-top: 6px solid var(--ink); break-inside: avoid; }
.slide-h { display: flex; gap: 26px; align-items: center; margin-bottom: 16px; }
.slide-h img { flex: 0 0 270px; width: 270px; height: auto; border-radius: 8px; border: 1px solid var(--rule); }
.slide-h .no { font: 700 76px/0.9 "Big Shoulders", sans-serif; }
.slide-h .meta { font: 22px/1.35 "JetBrains Mono", monospace; color: var(--muted); }
.slide-h .meta b { color: var(--ink); }
.land { font: 700 22px "JetBrains Mono", monospace; letter-spacing: .06em; text-transform: uppercase; color: var(--teal); margin: 4px 0 10px; }
p { margin: 0 0 16px; }
.cue { display: inline-block; font: 700 19px "JetBrains Mono", monospace; letter-spacing: .04em; text-transform: uppercase; background: var(--orange); color: #000; padding: 1px 10px 2px; border-radius: 999px; vertical-align: 3px; margin: 0 4px; }
.pause { font: 18px "JetBrains Mono", monospace; text-transform: uppercase; letter-spacing: .16em; color: #8a8f96; margin: 2px 0 6px; }
.demo { background: var(--paper); border-radius: 14px; padding: 20px 26px; margin: 8px 0 16px; border-left: 10px solid var(--ink); }
.demo-h { font: 700 21px "JetBrains Mono", monospace; letter-spacing: .06em; margin-bottom: 8px; }
.demo ol { margin: 0; padding-left: 28px; font-size: 25px; } .demo li { margin: 6px 0; }
.hand { font: 700 22px "JetBrains Mono", monospace; letter-spacing: .06em; text-transform: uppercase; background: var(--ink); color: #fff; display: inline-block; padding: 4px 16px; border-radius: 999px; margin-top: 4px; }
.qa { font-size: 25px; padding-left: 26px; } .qa li { margin: 12px 0; }
"""


def build_html(who, slides, total):
    name = SPEAKERS[who]
    mine = [k for k in sorted(slides) if slides[k]["who"] == who]
    my_sec = sum(slides[k]["sec"] for k in mine)
    on_stage = my_sec + (B.DEMO_SECONDS if DEMO_AFTER_SLIDE in mine else 0)
    my_words = sum(slides[k]["words"] for k in mine)
    first, *_ = name.split()
    other = "Anes" if who == "yassine" else "Yassine"

    rows = []
    for k in sorted(slides):
        s = slides[k]
        row = f'<tr class="{"mine" if s["who"] == who else ""}"><td class="t">{mmss(s["start"])}</td><td>{k}</td>' \
              f'<td>{SPEAKERS[s["who"]].split()[0]}</td><td class="t">{mmss(s["sec"])}</td></tr>'
        rows.append(row)
        if k == DEMO_AFTER_SLIDE:
            rows.append(f'<tr class="{"mine" if who == "anes" else ""}"><td class="t">{mmss(s["demo_start"])}</td><td>13</td><td>Anes (live demo)</td><td class="t">{mmss(B.DEMO_SECONDS)}</td></tr>')

    if who == "yassine":
        before = ["Open <code>presentation/index.html</code> (double-click, works offline), press <code>p</code> for the presenter view, check the clock starts at 0:00.",
                  "<b>→</b> or space plays the next build step; <b>←</b> goes back one step. Press once at every <span class='cue'>press →</span> cue.",
                  "During the demo you watch the clock: the demo must end by <b>" + mmss(slides[DEMO_AFTER_SLIDE]["demo_start"] + B.DEMO_SECONDS) + "</b>.",
                  "If the screen freezes, <code>slides.pdf</code> has the same 15 slides.",
                  "After the talk: rotate the Gemini and Groq API keys."]
    else:
        before = ["Run <code>.venv/bin/python -m auditlab.live --port 8020</code>, open http://127.0.0.1:8020 (wait about 10 s for the classifier to load).",
                  "Run <code>.venv/bin/python scripts/preflight.py</code>: every line must say PASS.",
                  "In the app press <code>g</code> for the on-screen demo guide (6 steps, ← / → to move). Keys: <code>r</code> run, <code>y</code> approve, <code>n</code> deny.",
                  "No network or API error: pick the replay <code>live_guard_on</code> and say it is a recording. A held send is blocked after 45 s on its own: say that is a feature.",
                  "Only fake data goes to the model. The simulated agent always obeys: say so out loud."]

    body = [f'<h1>{html.escape(name.split()[0])} <em>{html.escape(name.split()[1])}</em></h1>',
            f'<p class="sub">Speaker script · Task done, data gone · live audit of AI agents · ING5 Data Visualization</p>',
            '<div class="stats">'
            f'<div class="stat"><b>{mmss(on_stage)}</b><span>your time on stage'
            f'{" (incl. the 2-min demo)" if DEMO_AFTER_SLIDE in mine else ""}</span></div>'
            f'<div class="stat"><b>{my_words}</b><span>words, read at 130 per minute</span></div>'
            f'<div class="stat"><b>{mmss(total)}</b><span>the whole talk, both speakers</span></div></div>',
            f'<h2>Your slides</h2><p>Slides {", ".join(map(str, mine))}. You hand over to {other} and take back over at the lines marked HAND OFF.</p>',
            '<h2>The talk on one clock</h2><table><tr><th>Starts</th><th>Slide</th><th>Speaker</th><th>Lasts</th></tr>' + "".join(rows) + "</table>",
            f'<p style="font-size:22px;color:var(--muted);margin-top:14px">Timing model: 130 words a minute, 1.5 s at every <b>press →</b>, 2 s at every slide change. Checkpoints: slide 8 should start at ' + mmss(slides[8]["start"]) + ', slide 13 at ' + mmss(slides[13]["start"]) + ', the talk ends at ' + mmss(total) + '. At 120 words a minute the whole talk runs about 30 seconds longer.</p>',
            '<h2>Before you go on</h2><ol class="check">' + "".join(f"<li>{x}</li>" for x in before) + "</ol>"]

    for k in mine:
        s = slides[k]
        nxt = slides.get(k + 1)
        hand = f'<div class="hand">Hand off to {SPEAKERS[nxt["who"]].split()[0]}</div>' if nxt and nxt["who"] != who else ""
        recv = ""
        prv = slides.get(k - 1)
        if prv and prv["who"] != who:
            recv = f'<div class="land">{SPEAKERS[prv["who"]].split()[0]} has just handed over to you</div>'
        demo_note = ""
        if k == DEMO_AFTER_SLIDE:
            demo_note = f'<div class="land">The live demo runs right after this text: {mmss(s["demo_start"])} to {mmss(s["demo_start"] + B.DEMO_SECONDS)}</div>'
        body.append(
            f'<section class="slide"><div class="slide-h"><img src="_script_tmp/slide-{k:02d}.png"><div class="no">{k}</div>'
            f'<div class="meta"><b>starts {mmss(s["start"])}</b><br>{s["words"]} words · about {mmss(s["sec"])}<br>{s["steps"]} × press →</div></div>'
            f'{recv}{demo_note}{speech_html(s["text"])}{hand}</section>')

    body.append('<h2>If you are asked</h2><ul class="qa">' + "".join(f"<li>{inline(x)}</li>" for x in qa(who)) + "</ul>")
    return f"<!doctype html><meta charset='utf-8'><title>{html.escape(name)} script</title><style>{CSS}</style><body>" + "".join(body)


def whole_gap_rows(img):
    """Rows that are pure white: candidates for a page cut."""
    px = img.convert("L").load()
    w, h = img.size
    white = []
    for y in range(h):
        white.append(all(px[x, y] == 255 for x in range(0, w, 3)))
    return white


def paginate(shot):
    """Cut the tall screenshot into A4 pages at gaps of pure white at least 50 px tall (between slides and sections, never inside one)."""
    white = whole_gap_rows(shot)
    h = shot.size[1]
    while h > 0 and white[h - 1]:
        h -= 1
    usable = A4H - TOP - BOTTOM
    pages, y = [], 0
    while y < h:
        end = min(y + usable, h)
        if end < h:
            cut = None
            for need in (50, 30, 18):  # prefer the big gaps between slides, accept smaller ones only if there is none
                run = 0
                for yy in range(end, y + usable // 2, -1):
                    run = run + 1 if white[yy - 1] else 0
                    if run >= need:
                        cut = yy + run // 2  # middle of the white run
                        break
                if cut:
                    break
            end = min(cut, h) if cut else end
        pages.append(shot.crop((0, y, shot.size[0], end)))
        y = end
        while y < h and white[y]:
            y += 1
    return pages


def main():
    slides, total = load()
    tmp = P / "_script_tmp"
    tmp.mkdir(exist_ok=True)
    try:
        subprocess.run(["pdftoppm", "-png", "-scale-to-x", "540", "-scale-to-y", "304", str(P / "slides.pdf"), str(tmp / "slide")], check=True)
        for p in tmp.glob("slide-*.png"):  # pdftoppm names pages slide-01.png (two digits for 15 pages)
            pass
        font = ImageFont.truetype(str(P / "vendor/fonts/BricolageGrotesque-Regular.ttf"), 26)
        for who in SPEAKERS:
            page_html = P / "_script_tmp.html"
            page_html.write_text(build_html(who, slides, total))
            with tempfile.TemporaryDirectory() as prof:
                shot_path = Path(prof) / "shot.png"
                subprocess.run(["firefox", "--headless", "--no-remote", "-profile", prof, "--window-size=1240,9000",
                                "--screenshot", str(shot_path), f"file://{page_html}"], timeout=120, capture_output=True, check=False)
                shot = Image.open(shot_path).convert("RGB")
            pages = paginate(shot)
            out = []
            for i, pg in enumerate(pages, 1):
                canvas = Image.new("RGB", (A4W, A4H), "white")
                canvas.paste(pg, (0, TOP))
                d = ImageDraw.Draw(canvas)
                d.text((MARGIN, 52), f"{SPEAKERS[who]} · Task done, data gone", fill="#555a62", font=font)
                d.text((A4W - MARGIN, 52), f"{i} / {len(pages)}", fill="#555a62", font=font, anchor="ra")
                out.append(canvas)
            out[0].save(SP / f"{who}.pdf", save_all=True, append_images=out[1:], resolution=150)
            print(f"{SP / f'{who}.pdf'}: {len(pages)} pages")
    finally:
        page_html = P / "_script_tmp.html"
        page_html.unlink(missing_ok=True)
        for p in tmp.glob("*"):
            p.unlink()
        tmp.rmdir()
    print(f"whole talk: {mmss(total)} (target 10:00)")


if __name__ == "__main__":
    main()
