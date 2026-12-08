#!/usr/bin/env python3
"""Assemble a study guide from part files into the template.

usage: python3 build.py <guide_dir> <out.html>

<guide_dir>/meta.json     placeholder values: TITLE, KEY, SHORT_TITLE, SUBTITLE, COURSE_LINE,
                          H1, COVER_BLURB, PROF_SOURCES, SUP_SOURCES (HTML allowed)
<guide_dir>/explain/*.html  explanation-mode parts, concatenated in filename order
<guide_dir>/concise/*.html  concise-mode parts (same topics as explain, ids prefixed c-), filename order
<guide_dir>/revise/*.html   revision-mode parts, concatenated in filename order

Explain sections numbered with <span class="num">N</span> are renumbered 0, 1, 2… in order;
concise sections with <span class="num">N</span> become C1, C2, C3….
Write cross-references as §@section-id and they become §<number>.
"""
import glob, json, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
gdir, out = sys.argv[1], sys.argv[2]
meta = json.load(open(os.path.join(gdir, "meta.json")))
parts = lambda sub: "\n".join(open(f).read() for f in sorted(glob.glob(os.path.join(gdir, sub, "*.html"))))
explain, concise, revise = parts("explain"), parts("concise"), parts("revise")

num = {}
def renum(m):
    n = str(len(num)); num[m.group(2)] = n
    return m.group(1) + n + m.group(4)
explain = re.sub(r'(<section class="topic" id="([^"]+)"[^>]*>\s*<h2><span class="num">)([^<]*)(</span>)', renum, explain)

cn = iter(range(1, 10**6))
concise = re.sub(r'(<section class="topic" id="[^"]+"[^>]*>\s*<h2><span class="num">)[^<]*(</span>)', lambda m: m.group(1) + "C" + str(next(cn)) + m.group(2), concise)

html = open(os.path.join(here, "..", "assets", "template.html")).read()
meta.update(EXPLAIN=explain, CONCISE=concise, REVISE=revise)
html = re.sub(r"\{\{(\w+)\}\}", lambda m: meta[m.group(1)], html)  # KeyError = missing meta field

missing = sorted(set(re.findall(r"§@([\w-]+)", html)) - set(num))
assert not missing, f"§@ refs to unknown/unnumbered sections: {missing}"
html = re.sub(r"§@([\w-]+)", lambda m: "§" + num[m.group(1)], html)
assert "{{" not in html, "unfilled {{placeholder}}"

open(out, "w").write(html)
print(f"wrote {out}: {len(html):,} bytes, {len(num)} numbered sections")
