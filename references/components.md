# Markup vocabulary for the template

The template's CSS and JS already handle all of these. Use only these classes. The JS finds `section.topic` elements to build the TOC, search index, done-buttons and progress, so you add no JS for navigation.

## Section skeleton (explain pane)

```html
<div class="unit-head"><div class="eyebrow">Unit 1</div><h2>Intelligent Agents</h2></div>

<section class="topic" id="u1-agents" data-unit="Unit 1 · Intelligent agents">
<h2><span class="num">N</span> Agents and environment; rationality <span class="src prof">PROFESSOR</span></h2>
<!-- teaching progression, each stage starts with a .step label -->
<span class="step">What is it?</span>
<h3>…</h3><p>…</p>
<span class="step">Why do we need it?</span> …
<span class="step">How does it work?</span> …
<span class="step">Technical explanation</span> …
<span class="step">Worked example</span> …
<div class="box exam"><span class="lbl">Exam-ready answer: "Question text" (QB Q6)</span>…</div>
<div class="box warn"><span class="lbl">Common mistakes</span><ul><li>…</li></ul></div>
<div class="check"><h3>Check your understanding</h3>
<details><summary>Q1. …?</summary><div class="ans"><p>…</p></div></details>
</div>
</section>
```

- `data-unit` sets the TOC group heading. Consecutive sections with the same value are grouped together.
- Use `<span class="num">N</span>` as written. build.py numbers the explain sections 0, 1, 2…. Revision sections have no `.num`; title them `R1 · …` by hand.
- Source tags: `<span class="src prof">PROFESSOR</span>` or `<span class="src sup">SUPPLEMENTARY</span>`. They can go in an h2, an h3, or inline.
- Cross-references: use `<a href="#u1-pl">propositional logic</a>`. Clicking it switches mode automatically when the target is in the other pane. Write `§@u1-pl` in prose to get the section number.

## Boxes

| Markup | Use for |
|---|---|
| `<div class="box exam"><span class="lbl">…</span>…</div>` | ready-to-write exam answers |
| `<div class="box warn"><span class="lbl">…</span>…</div>` | common mistakes, errata in the source material, traps |
| `<div class="box prof"><span class="lbl">…</span>…</div>` | verbatim professor definitions or examples |
| `<div class="box sup"><span class="lbl">…</span>…</div>` | supplementary explanations |
| `<div class="box"><span class="lbl">…</span>…</div>` | neutral note |

## Content blocks

```html
<div class="formula">h<sup>(t)</sup> = tanh(W h<sup>(t−1)</sup> + U x<sup>(t)</sup> + b)<span class="note">what each symbol means</span></div>
<span class="m">inline math, monospaced</span>   <code>code</code>   <pre>pseudocode block</pre>

<div class="kv"><b>Term</b><span>definition</span><b>Term 2</b><span>definition</span></div>

<div class="tbl"><table><tr><th>…</th></tr><tr><td>…</td></tr></table></div>   <!-- always wrap tables: mobile scroll -->
<th class="c"> / <td class="c">   centred cells (truth tables)

<table class="mat"><tr><td>1</td><td class="hl">2</td></tr></table>   <!-- matrix; .hl highlights a cell -->
<div class="mats"><figure><table class="mat">…</table><figcaption>I</figcaption></figure><span class="op">∗</span>…</div>
<span class="im" style="grid-template-columns:repeat(2,auto)"><span>1</span><span>−1</span><span>−1</span><span>1</span></span>   <!-- small matrix inside a sentence or table cell; repeat(N) = column count -->

<div class="two"><div>left</div><div>right</div></div>   <!-- 2 columns, stacks on mobile -->
<span class="pill">tag</span>
```

**Matrices are never written as text.** No `[[1, −1],[−1, 1]]` or `[p; q]` anywhere a reader sees it (prose, table cells, questions, revision cards): use `.im` inline, or a `.mats` figure when it is a worked example's input. When prose names cells by letter (a·p + b·q + e·r + f·s), first show the lettered grid in a `.mats` figure with the involved cells `.hl`, then the formula in a `.formula` line. Only `<option>` text and JS data may keep bracket notation.

## Diagrams (inline SVG, themed automatically)

```html
<figure class="dia">
<svg viewBox="0 0 640 230" width="640" role="img" aria-label="Agent and environment loop">
<rect class="bx" x="55" y="80" width="80" height="34" rx="6"/>   <!-- box -->
<rect class="bxa" …/>                                            <!-- accent box -->
<text x="95" y="102" text-anchor="middle" font-size="13">Sensors</text>
<text class="acc">accent label</text> <text class="muted">muted</text>
<path class="ln" d="M135 97 H185"/>                               <!-- plain line -->
<path class="lna" d="M400 80 H140" marker-end="url(#ah)"/>        <!-- accent arrow -->
<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--accent)"/></marker></defs>
</svg>
<figcaption>Explain what the diagram shows. Never use a diagram as decoration.</figcaption>
</figure>
```

Give each SVG's marker its own id, because ids must be unique across the whole page. Leave about 8px between text labels and keep them inside the viewBox; overlapping labels were a real bug in an earlier guide.

## Concise pane

```html
<section class="topic" id="c-u1-agents" data-unit="Concise · Unit 1 · Intelligent agents">
<h2><span class="num">N</span> Agents and environment; rationality <span class="src prof">PROFESSOR</span></h2>
<div class="box key"><span class="lbl">Key idea</span><p>The concept in 1–2 plain sentences.</p></div>
<h3>What is an agent? (QB Q10)</h3>
<p>One-sentence definition or purpose.</p>
<ul><li><b>Term</b>: one fact per bullet.<ul><li>sub-point</li></ul></li></ul>
<ol><li>ordered things (steps, algorithms) as numbered lists</li></ol>
<div class="tbl"><table>…</table></div>   <!-- comparisons (X vs Y) as small tables -->
<figure class="dia">…same SVG as explain, ids prefixed c-…</figure>
<h3>Worked example: …</h3>
<ol><li>Step 1 …</li><li>Step 2 …</li></ol><p><b>Result: …</b></p>
<div class="box exam"><span class="lbl">Exam-ready answer: "…"</span><p>Lead sentence.</p><ol><li>point</li></ol></div>
<div class="box warn"><span class="lbl">Common mistakes</span><ul><li>…</li></ul></div>
</section>
```

- One concise section per numbered explain topic, same order, id `c-<explain id>`. build.py numbers them C1, C2….
- Every id inside, including SVG markers, needs the `c-` prefix, because the explain copy of the diagram is on the same page.
- No `.step` labels, no check/quiz blocks, no paragraph over about three short sentences. Bold only the term being defined.


```html
<section class="topic" id="r-agents" data-unit="Revision · Unit 1">
<h2>R1 · Agents, environments</h2>
<div class="rev-card"><h3>Definitions</h3><ul><li><b>Agent:</b> …</li></ul></div>
<details><summary>Recall: …?</summary><div class="ans"><p>…</p></div></details>
</section>
```

The revision pane must stand on its own: definitions, formulas, comparison tables, proof and answer skeletons, and quick-recall questions, with no teaching prose.

## Subject-specific widgets

If an interactive widget helps (for example, a convolution stepper), put its CSS in a `<style>` block and its JS in a `<script>` block inside the part file that uses it. Guard the code with `if (document.getElementById("myWidget"))`. Keep the widget offline and dependency-free.
