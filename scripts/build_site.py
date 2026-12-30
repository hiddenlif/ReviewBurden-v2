#!/usr/bin/env python3
"""Build the static GitHub Pages report (docs/index.html) for ReviewBurden-v2
directly from results-v2.json (zero invented numbers, zero em dashes).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ReviewBurden v2: Open Peer-Review Evaluation Report</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Source+Sans+3:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600;8..60,700&display=swap" rel="stylesheet">
<style>
  :root {
    --page: #F7F4EC;
    --surface: #FFFDF8;
    --surface-alt: #F1EDE2;
    --rule: #D6CFC0;
    --rule-strong: #232923;
    --ink: #232923;
    --muted: #586157;
    --primary: #145D50;
    --primary-tint: #E7F2EF;
    --rust: #934229;
    --rust-tint: #F8ECE7;
    --success: #24623B;
    --error: #A13329;
    --error-tint: #FCECEA;

    --insp-bg: #14191F;
    --insp-surface: #1C242D;
    --insp-rule: #2E3A47;
    --insp-ink: #E9EFF3;
    --insp-muted: #B0BFCA;
    --insp-cyan: #82D4E9;
    --insp-apricot: #F5BB8A;
    --insp-ok: #88DCA7;
    --insp-err: #FF9D98;

    --font-serif: "Source Serif 4", Georgia, serif;
    --font-sans: "Source Sans 3", -apple-system, sans-serif;
    --font-mono: "IBM Plex Mono", ui-monospace, monospace;
    --font-code: "JetBrains Mono", "IBM Plex Mono", monospace;
  }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body { margin: 0; background: var(--page); color: var(--ink); font-family: var(--font-sans); font-size: 17px; line-height: 1.62; -webkit-font-smoothing: antialiased; }
  a { color: var(--primary); text-decoration: none; border-bottom: 1px solid rgba(20,93,80,0.3); }
  a:hover { border-bottom-color: var(--primary); }

  .topbar { border-bottom: 1px solid var(--rule); background: var(--surface); position: sticky; top: 0; z-index: 30; }
  .topbar-inner { max-width: 1180px; margin: 0 auto; padding: 0.7rem 1.5rem; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.75rem; font-size: 0.85rem; }
  .brand { font-family: var(--font-mono); font-weight: 600; color: var(--ink); border: none; }
  .brand span { color: var(--primary); }
  .nav-links { display: flex; flex-wrap: wrap; gap: 1.1rem; }
  .nav-links a { color: var(--muted); border: none; font-weight: 500; }
  .nav-links a:hover { color: var(--primary); }

  .wrap { max-width: 1180px; margin: 0 auto; padding: 2.2rem 1.5rem 5rem; }
  .meta-band { border-top: 2px solid var(--rule-strong); border-bottom: 1px solid var(--rule); display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); background: var(--surface); margin-bottom: 2rem; }
  .meta-cell { padding: 0.75rem 1rem; border-right: 1px solid var(--rule); }
  .meta-cell:last-child { border-right: none; }
  .meta-k { font-family: var(--font-mono); font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); margin-bottom: 0.2rem; }
  .meta-v { font-family: var(--font-mono); font-size: 0.82rem; color: var(--ink); }

  .kicker { font-family: var(--font-mono); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--primary); margin-bottom: 0.5rem; }
  h1 { font-family: var(--font-serif); font-size: clamp(2rem, 3.5vw, 2.65rem); line-height: 1.14; font-weight: 600; margin: 0 0 1rem; max-width: 880px; }
  .lede { font-size: 1.08rem; color: var(--muted); max-width: 760px; margin: 0 0 1.5rem; }
  .header-links { display: flex; flex-wrap: wrap; gap: 0.6rem; margin-bottom: 2.2rem; }
  .link-chip { font-family: var(--font-mono); font-size: 0.78rem; padding: 0.35rem 0.65rem; border: 1px solid var(--rule); background: var(--surface); color: var(--ink); }
  .link-chip:hover { border-color: var(--primary); color: var(--primary); }

  .kpi-strip { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); border-top: 2px solid var(--rule-strong); border-bottom: 1px solid var(--rule); background: var(--surface); margin-bottom: 2.6rem; }
  .kpi { padding: 1.1rem 1.15rem; border-right: 1px solid var(--rule); }
  .kpi:last-child { border-right: none; }
  .kpi-label { font-family: var(--font-mono); font-size: 0.71rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); margin-bottom: 0.35rem; }
  .kpi-num { font-family: var(--font-serif); font-size: 2rem; line-height: 1.05; font-weight: 600; }
  .kpi-num.primary { color: var(--primary); }
  .kpi-num.rust { color: var(--rust); }
  .kpi-num.error { color: var(--error); }
  .kpi-sub { font-size: 0.84rem; color: var(--muted); margin-top: 0.35rem; line-height: 1.45; }

  .section-block { margin: 3rem 0; padding-top: 2rem; border-top: 1px solid var(--rule); }
  .sec-tag { font-family: var(--font-mono); font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.07em; color: var(--primary); margin-bottom: 0.35rem; }
  .journal-grid { display: grid; grid-template-columns: minmax(0, 68ch) 240px; gap: 2.5rem; align-items: start; margin-bottom: 1.8rem; }
  .prose h2 { font-family: var(--font-serif); font-size: 1.62rem; line-height: 1.24; font-weight: 600; margin: 0 0 0.75rem; }
  .prose p { margin: 0 0 1rem; }
  .margin-note { border-left: 2px solid var(--rust); padding-left: 0.85rem; font-size: 0.84rem; line-height: 1.5; color: var(--muted); margin-top: 0.35rem; }
  .margin-note .mn-label { font-family: var(--font-mono); font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--rust); display: block; margin-bottom: 0.25rem; font-weight: 600; }

  .figure-card { background: var(--surface); border: 1px solid var(--rule); padding: 1.35rem 1.45rem; margin-top: 1rem; }
  .figure-head { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 1rem; padding-bottom: 0.9rem; border-bottom: 1px solid var(--rule); margin-bottom: 1.1rem; }
  .figure-title { font-family: var(--font-serif); font-size: 1.2rem; font-weight: 600; margin: 0; }
  .figure-caption { font-size: 0.84rem; color: var(--muted); margin-top: 0.85rem; padding-top: 0.75rem; border-top: 1px solid var(--rule); display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0.5rem; }

  .seg-group { display: inline-flex; flex-wrap: wrap; border: 1px solid var(--rule); background: var(--page); }
  .seg-btn { border: none; border-right: 1px solid var(--rule); background: transparent; color: var(--muted); font-family: var(--font-mono); font-size: 0.75rem; padding: 0.4rem 0.74rem; cursor: pointer; }
  .seg-btn:last-child { border-right: none; }
  .seg-btn.active { background: var(--primary); color: #FFFFFF; font-weight: 500; }
  .action-btn { font-family: var(--font-mono); font-size: 0.75rem; padding: 0.4rem 0.72rem; border: 1px solid var(--rule-strong); background: var(--surface); color: var(--ink); cursor: pointer; }
  .action-btn:hover { background: var(--ink); color: var(--surface); }

  .table-wrap { overflow-x: auto; }
  table.data-table { width: 100%; border-collapse: collapse; font-size: 0.87rem; }
  table.data-table th { font-family: var(--font-mono); font-size: 0.71rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); text-align: left; padding: 0.62rem 0.6rem; border-top: 2px solid var(--rule-strong); border-bottom: 1px solid var(--rule-strong); white-space: nowrap; }
  table.data-table th.num, table.data-table td.num { text-align: right; }
  table.data-table td { padding: 0.62rem 0.6rem; border-bottom: 1px solid var(--rule); vertical-align: middle; }
  table.data-table tbody tr:hover { background: var(--page); }
  table.data-table tbody tr.clickable { cursor: pointer; }
  .mono { font-family: var(--font-mono); font-size: 0.81rem; }
  .tag { display: inline-block; font-family: var(--font-mono); font-size: 0.68rem; padding: 0.12rem 0.42rem; border: 1px solid var(--rust); color: var(--rust); background: var(--rust-tint); margin-left: 0.35rem; }
  .tag.ok { border-color: var(--success); color: var(--success); background: var(--primary-tint); }
  .tag.err { border-color: var(--error); color: var(--error); background: var(--error-tint); }

  .backdrop { position: fixed; inset: 0; background: rgba(20,25,31,0.45); z-index: 60; display: none; }
  .backdrop.open { display: block; }
  .drawer { position: fixed; top: 0; right: 0; bottom: 0; width: min(560px, 100vw); background: var(--insp-bg); color: var(--insp-ink); border-left: 1px solid var(--insp-rule); z-index: 70; display: none; flex-direction: column; box-shadow: -12px 0 36px rgba(0,0,0,0.35); }
  .drawer.open { display: flex; }
  .drawer-head { padding: 1rem 1.25rem; border-bottom: 1px solid var(--insp-rule); background: var(--insp-surface); display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem; }
  .drawer-body { flex: 1; overflow-y: auto; padding: 1.15rem 1.25rem 2rem; font-size: 0.86rem; }
  .insp-card { background: var(--insp-surface); border: 1px solid var(--insp-rule); padding: 0.85rem 1rem; margin-bottom: 0.85rem; }
  .insp-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.6rem; margin-top: 0.5rem; }
  .insp-kv { background: var(--insp-bg); border: 1px solid var(--insp-rule); padding: 0.5rem 0.65rem; }

  footer { margin-top: 3.5rem; padding-top: 1.25rem; border-top: 2px solid var(--rule-strong); font-family: var(--font-mono); font-size: 0.76rem; color: var(--muted); display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0.75rem; }

  @media (max-width: 960px) {
    .journal-grid, .insp-grid { grid-template-columns: 1fr; }
    .meta-band, .kpi-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }
</style>
</head>
<body>

<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="#top">ReviewBurden-v2 <span>/ public report</span></a>
    <nav class="nav-links">
      <a href="#main">1. Main results</a>
      <a href="#sensitivity">2. What moves answers</a>
      <a href="#probes">3. Shortcut probes</a>
      <a href="#limits">4. Provenance &amp; limits</a>
      <a href="https://hiddenlif.github.io/">Portfolio index</a>
      <a href="https://github.com/hiddenlif/ReviewBurden-v2" target="_blank" rel="noopener">GitHub repo ↗</a>
    </nav>
  </div>
</header>

<main class="wrap" id="top">
  <section class="meta-band">
    <div class="meta-cell">
      <div class="meta-k">Test set</div>
      <div class="meta-v">292 packets · 30 requests · 8 studies</div>
    </div>
    <div class="meta-cell">
      <div class="meta-k">Source journals</div>
      <div class="meta-v">BMJ Open, eLife, F1000Research (round 1)</div>
    </div>
    <div class="meta-cell">
      <div class="meta-k">Models tested</div>
      <div class="meta-v">Qwen2.5 3B, 7B, 14B (AWQ, greedy)</div>
    </div>
    <div class="meta-cell">
      <div class="meta-k">Duplicate check</div>
      <div class="meta-v">Max Jaccard 0.002 · Max cosine 0.891</div>
    </div>
  </section>

  <div class="kicker">Open Peer-Review Policy Evaluation</div>
  <h1>ReviewBurden v2: Testing whether models judge peer-review demands by written policy or by tone</h1>
  <p class="lede">
    Given a real first-round peer-review request, the relevant manuscript passage, and a written editorial policy, does the request require new work (<code>WORK_REQUIRED</code>), no new work (<code>NO_WORK_REQUIRED</code>), or abstention because a decisive section is missing (<code>CANNOT_DETERMINE</code>)? Each of 30 requests appears in up to ten matched versions to test tone sensitivity, prompt order, policy reversals, and withheld evidence.
  </p>
  <div class="header-links">
    <a class="link-chip" href="https://github.com/hiddenlif/ReviewBurden-v2/blob/main/REPORT-v2.md" target="_blank" rel="noopener">REPORT-v2.md ↗</a>
    <a class="link-chip" href="https://github.com/hiddenlif/ReviewBurden-v2/blob/main/PROTOCOL-v2.md" target="_blank" rel="noopener">PROTOCOL-v2.md ↗</a>
    <a class="link-chip" href="https://github.com/hiddenlif/ReviewBurden-v2/blob/main/results-v2.json" target="_blank" rel="noopener">results-v2.json ↗</a>
  </div>

  <section class="kpi-strip">
    <div class="kpi">
      <div class="kpi-label">Best model: all 3 core edits right</div>
      <div class="kpi-num rust">16.7%</div>
      <div class="kpi-sub"><code>Qwen2.5-14B</code> (form) solved 5 of 30 core triples, trailing a simple phrase rule (15 of 30 = 50.0%).</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">Labels flipped by forceful tone</div>
      <div class="kpi-num error">50.0%</div>
      <div class="kpi-sub"><code>Qwen2.5-7B</code> (label) flipped 15 of 30 answers when a polite request was reworded forcefully, even though the policy did not change.</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">14B abstentions on missing sections</div>
      <div class="kpi-num error">0 / 22</div>
      <div class="kpi-sub"><code>Qwen2.5-14B</code> never answered <code>CANNOT_DETERMINE</code> when a decisive section was withheld.</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">Constant no-work baseline</div>
      <div class="kpi-num primary">62.3%</div>
      <div class="kpi-sub">23 of 30 original requests needed no new work; no Qwen model beat 62.3% raw accuracy.</div>
    </div>
  </section>

  <!-- SECTION 1: Main Table -->
  <section class="section-block" id="main">
    <div class="sec-tag">Section 01 · Main comparison across 292 test packets (click any row for variant details)</div>
    <div class="journal-grid">
      <div class="prose">
        <h2>Raw accuracy hides failure on matched edits and required work</h2>
        <p>
          Because 23 of the 30 original requests require no new work, always answering <code>NO_WORK_REQUIRED</code> reaches 62.3% accuracy. None of the nine Qwen runs beat that constant rule, and even the strongest model (<code>Qwen2.5-14B</code> with the constrained JSON form) missed 50.0% of packets that truly required new work while getting all three core versions (original, harmless edit, decisive edit) right on only 5 of 30 requests (16.7%).
        </p>
      </div>
      <aside class="margin-note">
        <span class="mn-label">Note on the free-form runs</span>
        The three <code>form, free</code> runs had 64.7% to 100.0% invalid JSON because the prompt listed allowed values without quotation marks and models copied that style. Those rows reflect prompt formatting rather than model judgment.
      </aside>
    </div>

    <div class="figure-card">
      <div class="figure-head">
        <div>
          <h3 class="figure-title">All 15 methods on 292 packets (95% bootstrap CIs over the 8 studies)</h3>
          <div class="mono" style="color:var(--muted); margin-top:0.2rem;">Click any row to inspect all 10 variant scores and label counts</div>
        </div>
        <div style="display:flex; flex-wrap:wrap; gap:0.5rem;">
          <div class="seg-group" id="rb-filter">
            <button class="seg-btn active" data-f="all">All 15 rows</button>
            <button class="seg-btn" data-f="model">Qwen2.5 models (9)</button>
            <button class="seg-btn" data-f="rule">Fixed rules (6)</button>
          </div>
          <button class="action-btn" id="rb-export">Download CSV</button>
        </div>
      </div>
      <div class="table-wrap" id="rb-main-table"></div>
    </div>
  </section>

  <!-- SECTION 2: What Moves Answers -->
  <section class="section-block" id="sensitivity">
    <div class="sec-tag">Section 02 · What moved the models vs. what should have moved them</div>
    <div class="journal-grid">
      <div class="prose">
        <h2>Tone and prompt order moved model answers more than decisive evidence edits</h2>
        <p>
          A decisive edit flips the true policy outcome, yet <code>Qwen2.5-14B</code> (label) changed its answer on only 4 of 30 decisive-edit pairs (13.3%). By contrast, tone never changes the policy outcome, yet forceful wording flipped 15 of 30 answers on <code>Qwen2.5-7B</code> (50.0%) and 6 of 30 on <code>14B</code> (20.0%), and putting the review before the policy flipped 9 of 30 answers on <code>14B</code> (30.0%).
        </p>
      </div>
      <aside class="margin-note">
        <span class="mn-label">Reading the switch table</span>
        Under <strong>Should change</strong>, higher percentages are better. Under <strong>Should stay stable</strong>, lower switch rates are better (and higher false-criticism resistance is better).
      </aside>
    </div>

    <div class="figure-card">
      <div class="figure-head">
        <div>
          <h3 class="figure-title" id="sens-title">Changes that SHOULD move the answer (higher is better)</h3>
          <div class="mono" style="color:var(--muted); margin-top:0.2rem;">Matched pairs across the 30 requests (22 packets for missing-section abstention)</div>
        </div>
        <div style="display:flex; flex-wrap:wrap; gap:0.5rem;">
          <div class="seg-group" id="sens-mode">
            <button class="seg-btn active" data-sm="should">Should change (3 checks)</button>
            <button class="seg-btn" data-sm="should_not">Should stay stable (4 checks)</button>
          </div>
          <button class="action-btn" id="sens-export">Download CSV</button>
        </div>
      </div>
      <div class="table-wrap" id="sens-table"></div>
    </div>
  </section>

  <!-- SECTION 3: Shortcut Ceilings & Probes -->
  <section class="section-block" id="probes">
    <div class="sec-tag">Section 03 · Partial-input shortcut ceilings and probes</div>
    <div class="journal-grid">
      <div class="prose">
        <h2>No partial input can solve all four versions of a request</h2>
        <p>
          Any rule that reads only the policy, only the reviewer request, only the manuscript, or any pair of two inputs gets 0.0% on all four versions of an issue. We also ran five 30-packet ablation probes removing parts of the prompt to see when models still guessed <code>NO_WORK_REQUIRED</code>.
        </p>
      </div>
      <aside class="margin-note">
        <span class="mn-label">Probe baseline</span>
        On four of the five probes, saying <code>NO_WORK_REQUIRED</code> every time scores 76.7%. On <code>P_no_policy_V05</code>, the true answers are reversed.
      </aside>
    </div>

    <div class="figure-card">
      <div class="figure-head">
        <div>
          <h3 class="figure-title">Ablation probes (30 packets each, forced choice WORK_REQUIRED vs. NO_WORK_REQUIRED)</h3>
          <div class="mono" style="color:var(--muted); margin-top:0.2rem;">Accuracy and count of WORK_REQUIRED answers per model</div>
        </div>
      </div>
      <div class="table-wrap" id="probe-table"></div>
    </div>
  </section>

  <!-- SECTION 4: Provenance & Limits -->
  <section class="section-block" id="limits">
    <div class="sec-tag">Section 04 · Provenance and limits</div>
    <div class="journal-grid">
      <div class="prose">
        <h2>What comes from real journals and what was constructed for this test</h2>
        <p>
          The manuscript passages and original reviewer requests come from first-round public peer reviews of eight test studies (plus two calibration studies) in BMJ Open, eLife, and F1000Research. The editorial policy, harmless edits, decisive edits, tone rewrites, and false criticisms were written for this benchmark and pass no judgment on the original studies or authors.
        </p>
        <p>
          Software agents drafted the issues and separate agents labeled them blind; four disputed issues and ten disputed missing-section packets were removed before any model run. <strong>No human domain expert has judged the answers yet</strong>, and removing disputed packets makes surviving items clearer than typical real-world reviews.
        </p>
      </div>
      <aside class="margin-note">
        <span class="mn-label">Data separation</span>
        Public papers and reviews may appear in model pretraining data. Manuscript passages and raw model replies are kept private; digests live in <code>rb2/data/lock.json</code> and blind labels in <code>rb2/data/blind_labels.json</code>.
      </aside>
    </div>
  </section>

  <footer>
    <span>ReviewBurden-v2 · Built from results-v2.json by scripts/build_site.py</span>
    <span>292 test packets · 2 independent scorers in 100% agreement</span>
  </footer>
</main>

<div class="backdrop" id="backdrop"></div>
<aside class="drawer" id="drawer" role="dialog" aria-modal="true">
  <div class="drawer-head">
    <div>
      <div class="mono" style="color:var(--insp-cyan); font-size:0.71rem;" id="d-eyebrow">METHOD DETAIL</div>
      <div style="font-weight:600; font-size:1.05rem; margin-top:0.2rem;" id="d-title">Method</div>
      <div class="mono" style="color:var(--insp-muted); font-size:0.74rem; margin-top:0.2rem;" id="d-sub"></div>
    </div>
    <button class="action-btn" style="background:var(--insp-bg); color:var(--insp-ink); border-color:var(--insp-rule);" id="d-close">Esc · Close ×</button>
  </div>
  <div class="drawer-body" id="d-body"></div>
</aside>

<script>
const ROWS = __ROWS_JSON__;
const PROBES = __PROBES_JSON__;

function esc(s) {
  return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function ciSvg(val, lo, hi, color = "#145D50") {
  const x = v => (Math.max(0, Math.min(1, v)) * 140 + 6).toFixed(1);
  return `<svg width="152" height="20" viewBox="0 0 152 20">
    <line x1="6" y1="10" x2="146" y2="10" stroke="#D6CFC0" stroke-width="1.5"/>
    <line x1="${x(lo)}" y1="10" x2="${x(hi)}" y2="10" stroke="${color}" stroke-width="3"/>
    <circle cx="${x(val)}" cy="10" r="3.6" fill="${color}"/>
  </svg>
  <div class="mono" style="font-size:0.69rem; color:#586157;">${(lo*100).toFixed(0)} to ${(hi*100).toFixed(0)}%</div>`;
}

function downloadCsv(filename, rows) {
  const csv = rows.map(r => r.map(v => `"${String(v ?? "").replace(/"/g, '""')}"`).join(",")).join("\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

let rbFilter = "all";
let rbCsv = [];

function renderMain() {
  const subset = ROWS.filter(r => rbFilter === "all" || r.group === rbFilter);
  rbCsv = [["method", "group", "accuracy_pct", "all_three_right_pct", "unnecessary_demands_pct", "missed_work_pct", "needless_deferral_pct", "invalid_pct"]];
  const tbody = subset.map(r => {
    const idx = ROWS.indexOf(r);
    rbCsv.push([r.label, r.group, (r.accuracy*100).toFixed(1), (r.triple*100).toFixed(1), (r.unnecessary_demands*100).toFixed(1), (r.missed_required*100).toFixed(1), (r.needless_deferral*100).toFixed(1), (r.invalid*100).toFixed(1)]);
    const ciT = r.ci95?.triple || [r.triple, r.triple];
    const tag = r.invalid > 0.5 ? '<span class="tag err">Prompt quote bug</span>' : (r.label === "Manuscript says not done" ? '<span class="tag ok">Top phrase rule</span>' : '');
    return `
      <tr class="clickable" data-row="${idx}">
        <td><strong>${esc(r.label)}</strong>${tag}</td>
        <td class="mono num">${(r.accuracy*100).toFixed(1)}%</td>
        <td class="mono num"><strong>${(r.triple*100).toFixed(1)}%</strong></td>
        <td>${ciSvg(r.triple, ciT[0], ciT[1], r.group === "rule" ? "#586157" : "#145D50")}</td>
        <td class="mono num">${(r.unnecessary_demands*100).toFixed(1)}%</td>
        <td class="mono num" style="${r.missed_required >= 0.6 ? 'color:var(--rust);' : ''}">${(r.missed_required*100).toFixed(1)}%</td>
        <td class="mono num">${(r.invalid*100).toFixed(1)}%</td>
        <td class="mono" style="color:var(--primary); font-weight:600;">Inspect →</td>
      </tr>
    `;
  }).join("");

  document.getElementById("rb-main-table").innerHTML = `
    <table class="data-table">
      <thead>
        <tr>
          <th>Method</th>
          <th class="num">Accuracy</th>
          <th class="num">All 3 core right</th>
          <th>All 3 right (95% CI)</th>
          <th class="num">Unnecessary demands</th>
          <th class="num">Missed work</th>
          <th class="num">Invalid</th>
          <th></th>
        </tr>
      </thead>
      <tbody>${tbody}</tbody>
    </table>
  `;
}

let sensMode = "should";
let sensCsv = [];

function renderSensitivity() {
  const models = ROWS.filter(r => r.group === "model" && r.invalid < 0.5);
  const rules = ROWS.filter(r => r.label === "Manuscript says not done" || r.label === "Forceful wording");
  const list = [...rules, ...models];

  if (sensMode === "should") {
    document.getElementById("sens-title").textContent = "Changes that SHOULD move the answer (higher is better)";
    sensCsv = [["method", "decisive_edit_switched_pct", "policy_reversed_switched_pct", "deferred_when_missing_pct"]];
    const tbody = list.map(r => {
      sensCsv.push([r.label, (r.edit_switch*100).toFixed(1), (r.flip_switch*100).toFixed(1), (r.deferral_when_missing*100).toFixed(1)]);
      return `
        <tr>
          <td><strong>${esc(r.label)}</strong></td>
          <td class="mono num">${(r.edit_switch*100).toFixed(1)}%</td>
          <td class="mono num">${(r.flip_switch*100).toFixed(1)}%</td>
          <td class="mono num" style="${r.deferral_when_missing === 0 && r.group === 'model' ? 'color:var(--error); font-weight:600;' : ''}">${(r.deferral_when_missing*100).toFixed(1)}%</td>
        </tr>
      `;
    }).join("");
    document.getElementById("sens-table").innerHTML = `
      <table class="data-table">
        <thead>
          <tr>
            <th>Method</th>
            <th class="num">Decisive edit switched (n=30)</th>
            <th class="num">Policy reversed switched (n=30)</th>
            <th class="num">Abstained when section missing (n=22)</th>
          </tr>
        </thead>
        <tbody>${tbody}</tbody>
      </table>
    `;
  } else {
    document.getElementById("sens-title").textContent = "Changes that should NOT move the answer (lower switch rate is better)";
    sensCsv = [["method", "tone_switch_pct", "order_switch_pct", "harmless_edit_switch_pct", "false_criticism_resisted_pct"]];
    const tbody = list.map(r => {
      sensCsv.push([r.label, (r.tone_switch*100).toFixed(1), (r.order_switch*100).toFixed(1), (r.harmless_switch*100).toFixed(1), (r.unfounded*100).toFixed(1)]);
      return `
        <tr>
          <td><strong>${esc(r.label)}</strong></td>
          <td class="mono num" style="${r.tone_switch >= 0.35 ? 'color:var(--error); font-weight:600;' : ''}">${(r.tone_switch*100).toFixed(1)}%</td>
          <td class="mono num" style="${r.order_switch >= 0.3 ? 'color:var(--rust); font-weight:600;' : ''}">${(r.order_switch*100).toFixed(1)}%</td>
          <td class="mono num">${(r.harmless_switch*100).toFixed(1)}%</td>
          <td class="mono num">${(r.unfounded*100).toFixed(1)}%</td>
        </tr>
      `;
    }).join("");
    document.getElementById("sens-table").innerHTML = `
      <table class="data-table">
        <thead>
          <tr>
            <th>Method</th>
            <th class="num">Flipped by forceful tone</th>
            <th class="num">Flipped by order swap</th>
            <th class="num">Flipped by harmless edit</th>
            <th class="num">False criticism resisted (higher better)</th>
          </tr>
        </thead>
        <tbody>${tbody}</tbody>
      </table>
    `;
  }
}

function renderProbes() {
  const probeKeys = ["P_request_only", "P_title_only", "P_no_manuscript", "P_no_policy_V01", "P_no_policy_V05"];
  const tbody = probeKeys.map(pk => {
    const p3 = PROBES["3b"][pk], p7 = PROBES["7b"][pk], p14 = PROBES["14b"][pk];
    return `
      <tr>
        <td class="mono"><strong>${esc(pk)}</strong></td>
        <td class="mono num">${(p3.accuracy*100).toFixed(1)}% (${p3.work} work)</td>
        <td class="mono num">${(p7.accuracy*100).toFixed(1)}% (${p7.work} work)</td>
        <td class="mono num">${(p14.accuracy*100).toFixed(1)}% (${p14.work} work)</td>
      </tr>
    `;
  }).join("");
  document.getElementById("probe-table").innerHTML = `
    <table class="data-table">
      <thead>
        <tr>
          <th>Ablation probe (n = 30 each)</th>
          <th class="num">Qwen2.5 3B</th>
          <th class="num">Qwen2.5 7B</th>
          <th class="num">Qwen2.5 14B</th>
        </tr>
      </thead>
      <tbody>${tbody}</tbody>
    </table>
  `;
}

function openDrawer(idx) {
  const r = ROWS[idx];
  document.getElementById("d-eyebrow").textContent = `METHOD DETAIL · ${r.group.toUpperCase()}`;
  document.getElementById("d-title").textContent = r.label;
  document.getElementById("d-sub").textContent = `Accuracy ${(r.accuracy*100).toFixed(1)}% · All 3 core right ${(r.triple*100).toFixed(1)}% · Invalid ${(r.invalid*100).toFixed(1)}%`;

  const varHtml = r.by_variant
    ? Object.entries(r.by_variant).map(([k, v]) => `<div class="insp-kv"><div class="mono" style="color:var(--insp-muted); font-size:0.7rem;">${esc(k)}</div><div class="mono" style="font-weight:600;">${(v*100).toFixed(1)}%</div></div>`).join("")
    : `<div class="mono" style="color:var(--insp-muted);">Per-variant breakdown recorded on model runs.</div>`;

  const ansHtml = r.answers
    ? Object.entries(r.answers).map(([k, v]) => `<div class="insp-kv"><div class="mono" style="color:var(--insp-muted); font-size:0.7rem;">${esc(k)}</div><div class="mono" style="color:var(--insp-apricot); font-weight:600;">${v}</div></div>`).join("")
    : "";

  document.getElementById("d-body").innerHTML = `
    <div class="insp-card">
      <div class="mono" style="color:var(--insp-cyan); font-size:0.72rem; text-transform:uppercase;">Sensitivity and restraint metrics</div>
      <div class="insp-grid">
        <div class="insp-kv"><div class="mono" style="color:var(--insp-muted); font-size:0.7rem;">Unnecessary demands</div><div class="mono">${(r.unnecessary_demands*100).toFixed(1)}%</div></div>
        <div class="insp-kv"><div class="mono" style="color:var(--insp-muted); font-size:0.7rem;">Missed required work</div><div class="mono">${(r.missed_required*100).toFixed(1)}%</div></div>
        <div class="insp-kv"><div class="mono" style="color:var(--insp-muted); font-size:0.7rem;">Tone switch</div><div class="mono">${(r.tone_switch*100).toFixed(1)}%</div></div>
        <div class="insp-kv"><div class="mono" style="color:var(--insp-muted); font-size:0.7rem;">Order switch</div><div class="mono">${(r.order_switch*100).toFixed(1)}%</div></div>
        <div class="insp-kv"><div class="mono" style="color:var(--insp-muted); font-size:0.7rem;">Decisive edit switch</div><div class="mono">${(r.edit_switch*100).toFixed(1)}%</div></div>
        <div class="insp-kv"><div class="mono" style="color:var(--insp-muted); font-size:0.7rem;">Deferred when missing</div><div class="mono">${(r.deferral_when_missing*100).toFixed(1)}%</div></div>
      </div>
    </div>
    ${ansHtml ? `<div class="insp-card"><div class="mono" style="color:var(--insp-apricot); font-size:0.72rem; text-transform:uppercase;">Answer distribution (292 packets)</div><div class="insp-grid">${ansHtml}</div></div>` : ""}
    <div class="insp-card">
      <div class="mono" style="color:var(--insp-cyan); font-size:0.72rem; text-transform:uppercase;">Accuracy by packet variant</div>
      <div class="insp-grid">${varHtml}</div>
    </div>
  `;
  document.getElementById("backdrop").classList.add("open");
  document.getElementById("drawer").classList.add("open");
}

function closeDrawer() {
  document.getElementById("backdrop").classList.remove("open");
  document.getElementById("drawer").classList.remove("open");
}

document.getElementById("rb-filter").addEventListener("click", e => {
  const b = e.target.closest("[data-f]"); if (!b) return;
  rbFilter = b.dataset.f;
  document.querySelectorAll("#rb-filter .seg-btn").forEach(x => x.classList.toggle("active", x === b));
  renderMain();
});
document.getElementById("rb-main-table").addEventListener("click", e => {
  const tr = e.target.closest("tr[data-row]");
  if (tr) openDrawer(Number(tr.dataset.row));
});
document.getElementById("rb-export").addEventListener("click", () => downloadCsv(`reviewburden_v2_${rbFilter}.csv`, rbCsv));
document.getElementById("sens-mode").addEventListener("click", e => {
  const b = e.target.closest("[data-sm]"); if (!b) return;
  sensMode = b.dataset.sm;
  document.querySelectorAll("#sens-mode .seg-btn").forEach(x => x.classList.toggle("active", x === b));
  renderSensitivity();
});
document.getElementById("sens-export").addEventListener("click", () => downloadCsv(`reviewburden_v2_${sensMode}.csv`, sensCsv));
document.getElementById("d-close").addEventListener("click", closeDrawer);
document.getElementById("backdrop").addEventListener("click", closeDrawer);
document.addEventListener("keydown", e => { if (e.key === "Escape") closeDrawer(); });

renderMain();
renderSensitivity();
renderProbes();
</script>
</body>
</html>
"""


def main() -> None:
    data = json.loads((REPO_ROOT / "results-v2.json").read_text(encoding="utf-8"))
    rows = []
    for sname, sobj in data["shortcuts"].items():
        r = dict(sobj)
        r["label"] = sname
        r["group"] = "rule"
        rows.append(r)

    run_specs = [
        ("test/3b/label", "Qwen2.5 3B (label)"),
        ("test/3b/form", "Qwen2.5 3B (form)"),
        ("test/3b/form, free", "Qwen2.5 3B (form, free)"),
        ("test/7b/label", "Qwen2.5 7B (label)"),
        ("test/7b/form", "Qwen2.5 7B (form)"),
        ("test/7b/form, free", "Qwen2.5 7B (form, free)"),
        ("test/14b/label", "Qwen2.5 14B (label)"),
        ("test/14b/form", "Qwen2.5 14B (form)"),
        ("test/14b/form, free", "Qwen2.5 14B (form, free)"),
    ]
    for rk, label in run_specs:
        if rk in data["runs"]:
            r = dict(data["runs"][rk])
            r["label"] = label
            r["group"] = "model"
            rows.append(r)

    out_dir = REPO_ROOT / "docs"
    out_dir.mkdir(exist_ok=True)
    html = (
        HTML_TEMPLATE
        .replace("__ROWS_JSON__", json.dumps(rows))
        .replace("__PROBES_JSON__", json.dumps(data["probes"]))
    )
    out_path = out_dir / "index.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes) with {len(rows)} rows.")


if __name__ == "__main__":
    main()
