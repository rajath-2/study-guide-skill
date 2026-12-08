#!/usr/bin/env python3
"""Static checks on a built study guide. usage: python3 check.py <guide.html>
Exits 1 on errors; prints warnings for teaching-structure gaps."""
import re, sys
from collections import Counter
from html.parser import HTMLParser

t = open(sys.argv[1]).read()
err, warn = [], []

ids = re.findall(r'\sid="([^"]+)"', t)
err += [f"duplicate id: {i}" for i, c in Counter(ids).items() if c > 1]
err += [f"broken link: #{h}" for h in sorted(set(re.findall(r'href="#([^"]+)"', t)) - set(ids))]
for pat, what in [(r"\{\{", "unfilled {{placeholder}}"), (r"§@", "unresolved §@ref"),
                  (r'<span class="num">N</span>', "unnumbered section"),
                  (r"\b(TODO|TBD|lorem ipsum|FIXME)\b", "placeholder text")]:
    if re.search(pat, t, re.I): err.append(what)
visible = re.sub(r"<(script|style|option)\b.*?</\1>", lambda m: "\n" * m.group(0).count("\n"), t, flags=re.S)  # keep line numbers
for ln in sorted({visible[:m.start()].count("\n") for m in re.finditer(r"\[\[[^\]]*\]\s*,", visible)}):
    err.append(f"text-form matrix on line {ln + 1}: use .im or a .mats figure")
if re.search(r'<(script|link)[^>]+(src|href)="https?://', t): err.append("external dependency (must work offline)")

class Bal(HTMLParser):  # tags whose imbalance breaks layout
    TRACK = {"section", "div", "details", "table", "figure", "svg"}
    def __init__(s): super().__init__(); s.stack = []
    def handle_starttag(s, tag, a):
        if tag in s.TRACK: s.stack.append((tag, s.getpos()[0]))
    def handle_endtag(s, tag):
        if tag not in s.TRACK: return
        if not s.stack or s.stack[-1][0] != tag:
            err.append(f"line {s.getpos()[0]}: </{tag}> but open is {s.stack[-1] if s.stack else None}")
            if any(x[0] == tag for x in s.stack):
                while s.stack.pop()[0] != tag: pass
        else: s.stack.pop()
b = Bal(); b.feed(t)
err += [f"unclosed <{tag}> from line {ln}" for tag, ln in b.stack]

explain = t.split('id="explain"')[1].split("<!-- /explain -->")[0]
revise = t.split('id="revise"')[1].split("<!-- /revise -->")[0]
secs = re.findall(r'<section class="topic" id="([^"]+)".*?</section>', explain, re.S)
bodies = re.findall(r'<section class="topic" id="[^"]+".*?</section>', explain, re.S)
for sid, body in zip(secs, bodies):
    if 'class="num"' not in body: continue
    if sid in ("map",) or "exam" in sid or "qb" in sid: continue
    if 'class="check"' not in body: warn.append(f"{sid}: no 'Check your understanding' block")
    if 'class="box exam"' not in body: warn.append(f"{sid}: no exam-ready answer box")
    if 'class="src ' not in body: warn.append(f"{sid}: no PROFESSOR/SUPPLEMENTARY tag")
if not re.search(r'<section class="topic"', revise): err.append("revision pane is empty")

# concise pane: every numbered explain topic needs a c-<id> twin, laid out for quick reading
concise = t.split('id="concise"')[1].split("<!-- /concise -->")[0] if 'id="concise"' in t else ""
csecs = dict(re.findall(r'<section class="topic" id="([^"]+)"(.*?)(?=<section class="topic"|$)', concise, re.S))
if not csecs: err.append("concise pane is empty")
for sid, body in zip(secs, bodies):
    if 'class="num"' in body and sid != "map" and "exam" not in sid and "qb" not in sid and "c-" + sid not in csecs:
        warn.append(f"{sid}: no concise twin c-{sid} (concise must cover every topic)")
for sid, body in csecs.items():
    if 'class="num"' not in body: continue
    if 'class="box key"' not in body: warn.append(f"{sid}: no Key idea box")
    if 'class="box exam"' not in body: warn.append(f"{sid}: no exam-ready answer box")
    if 'class="step"' in body: warn.append(f"{sid}: uses .step labels; concise uses h3 sub-topics")
    longp = [p for p in re.findall(r"<p>(.*?)</p>", body, re.S) if len(re.sub(r"<[^>]+>", "", p)) > 350]
    if longp: warn.append(f"{sid}: {len(longp)} paragraph(s) over 350 chars; split into bullets")

print(f"{len(secs)} explain sections, {len(csecs)} concise sections, {len(re.findall(r'<section class=.topic', revise))} revise sections, {len(t):,} chars")
for w in warn: print("WARN ", w)
for e in err: print("ERROR", e)
sys.exit(1 if err else 0)
