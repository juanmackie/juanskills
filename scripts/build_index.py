#!/usr/bin/env python3
"""Build the juanskills index page from the repo's own frontmatter.

Scans every <skill>/SKILL.md and every prompt-phrases/<topic>/*.md file, then
regenerates:
  * index.html  -- self-contained, searchable index of skills and prompts
  * README.md   -- plain-markdown index for the GitHub landing page

Stdlib only; run from the repo root (or pass --root):
    python3 scripts/build_index.py
"""
from __future__ import annotations

import argparse
import glob
import html
import json
import os
import re

SKIP_DIRS = {".git", ".github", "scripts", "prompt-phrases", "upstream-baseline"}

TOPIC_LABELS = {
    "architecture": "Architecture",
    "code-quality": "Code quality",
    "meta": "Meta",
    "testing": "Testing",
    "misc": "Misc",
}

TOPIC_ORDER = ["architecture", "code-quality", "meta", "testing", "misc"]


def read(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def split_frontmatter(text: str) -> dict:
    """Minimal top-level YAML frontmatter reader (name/description only)."""
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    out: dict[str, str] = {}
    if not m:
        return out
    lines = m.group(1).splitlines()
    key = None
    buf: list[str] = []
    marker = ""

    def flush() -> None:
        if not key:
            return
        val = " ".join(buf).strip()
        if marker in (">", "|", ">-", "|-"):
            pass  # block scalar: continuation lines already joined
        elif len(val) >= 2 and val[0] == val[-1] == "'":
            val = val[1:-1].replace("''", "'")
        elif len(val) >= 2 and val[0] == val[-1] == '"':
            val = val[1:-1].replace('\\"', '"').replace("\\n", " ")
        out[key] = val

    for line in lines:
        mm = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if mm and not line.startswith((" ", "\t")):
            flush()
            key = mm.group(1)
            first = mm.group(2).strip()
            marker = first if first in (">", "|", ">-", "|-") else ""
            buf = [] if marker else [first]
        elif key is not None:
            buf.append(line.strip())
    flush()
    return out


def parse_skill(path: str, root: str) -> dict:
    text = read(path)
    fm = split_frontmatter(text)
    rel = os.path.relpath(path, root).replace(os.sep, "/")
    return {
        "kind": "skill",
        "topic": "skills",
        "title": fm.get("name") or os.path.basename(os.path.dirname(path)),
        "description": fm.get("description", ""),
        "tags": [],
        "path": rel,
        "body": "",
    }


def parse_prompt(path: str, root: str) -> dict:
    text = read(path)
    lines = text.splitlines()
    title = ""
    fields: dict[str, str] = {}
    body_start = len(lines)
    for i, line in enumerate(lines):
        if not title and line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("Tags:"):
            fields["tags"] = line[5:].strip()
        elif line.startswith("Description:"):
            fields["description"] = line[len("Description:"):].strip()
            body_start = i + 1
            break
        elif line.startswith("Status:"):
            fields["status"] = line[len("Status:"):].strip()
        elif line.startswith("Last reviewed:"):
            fields["reviewed"] = line[len("Last reviewed:"):].strip()
        elif line.startswith("Source:"):
            fields["source"] = line[len("Source:"):].strip()
    body = "\n".join(lines[body_start:]).strip()
    tags = re.findall(r"#([A-Za-z0-9_-]+)", fields.get("tags", ""))
    rel = os.path.relpath(path, root).replace(os.sep, "/")
    topic = os.path.basename(os.path.dirname(path))
    return {
        "kind": "prompt",
        "topic": topic,
        "title": title or os.path.basename(path).removesuffix(".md"),
        "description": fields.get("description", ""),
        "tags": tags,
        "path": rel,
        "body": body,
        "status": fields.get("status", ""),
        "reviewed": fields.get("reviewed", ""),
    }


def collect(root: str) -> list[dict]:
    items: list[dict] = []
    for entry in sorted(os.listdir(root)):
        d = os.path.join(root, entry)
        if not os.path.isdir(d) or entry in SKIP_DIRS or entry.startswith("."):
            continue
        skill = os.path.join(d, "SKILL.md")
        if os.path.isfile(skill):
            items.append(parse_skill(skill, root))
    for topic_dir in sorted(glob.glob(os.path.join(root, "prompt-phrases", "*"))):
        if not os.path.isdir(topic_dir):
            continue
        topic = os.path.basename(topic_dir)
        for p in sorted(glob.glob(os.path.join(topic_dir, "*.md"))):
            if os.path.basename(p).upper() == "README.MD":
                continue
            items.append(parse_prompt(p, root))
    return items


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def render_html(items: list[dict]) -> str:
    skills = [i for i in items if i["kind"] == "skill"]
    prompts = [i for i in items if i["kind"] == "prompt"]
    total = len(items)
    present = {i["topic"] for i in prompts}
    topics = [t for t in TOPIC_ORDER if t in present] + sorted(present - set(TOPIC_ORDER))

    def render_card(it: dict) -> str:
        rel = it["path"]
        slug = re.sub(r"[^a-z0-9]+", "-", rel.lower()).strip("-")
        kind = it["kind"]
        label = "Skill" if kind == "skill" else TOPIC_LABELS.get(it["topic"], it["topic"])
        tag_html = ""
        if it["tags"]:
            tag_html = '<div class="tags">' + "".join(
                f'<button type="button" class="tag" data-tag="{esc(t)}">#{esc(t)}</button>'
                for t in it["tags"]
            ) + "</div>"
        desc = it["description"]
        more = '<button type="button" class="more">More</button>' if len(desc) > 200 else ""
        prompt_extra = ""
        copybtn = ""
        if kind == "prompt" and it["body"]:
            copybtn = '<button type="button" class="btn copy" data-copy>Copy prompt</button>'
            prompt_extra = (
                '<details class="prompt-box"><summary>Show full prompt</summary>'
                f'<pre>{esc(it["body"])}</pre></details>'
            )
        search = " ".join([
            it["title"], it["description"], " ".join(it["tags"]),
            " ".join("#" + t for t in it["tags"]), it["body"], it["path"],
        ]).lower()
        topic = it["topic"] if kind == "prompt" else "skills"
        return (
            f'<article class="entry" id="{slug}" data-kind="{kind}" data-topic="{esc(topic)}" '
            f'data-search="{esc(search)}">'
            f'<div class="entry-head"><span class="badge">{esc(label)}</span>'
            f'<h3><a href="{esc(rel)}">{esc(it["title"])}</a></h3>{tag_html}</div>'
            f'<p class="desc">{esc(desc)}</p>'
            f'<div class="entry-meta"><a class="path" href="{esc(rel)}">{esc(rel)}</a>'
            f'{copybtn}{more}</div>'
            f'{prompt_extra}</article>'
        )

    def render_group(key: str, heading: str, entries: list[dict]) -> str:
        cards_html = "\n".join(
            render_card(it) for it in sorted(entries, key=lambda i: i["title"].lower())
        )
        return (
            f'<section class="group" data-group="{esc(key)}">\n'
            f'<h2>{esc(heading)} <span class="group-count">{len(entries)}</span></h2>\n'
            f'{cards_html}\n</section>'
        )

    groups: list[str] = [render_group("skills", f"Skills", skills)]
    for t in topics:
        entries = [i for i in prompts if i["topic"] == t]
        groups.append(render_group(f"topic:{t}", TOPIC_LABELS.get(t, t), entries))

    side = [
        '<div class="label side-title">View</div>',
        f'<button type="button" class="filter" data-filter="all" aria-pressed="true">All entries <span class="n">{total}</span></button>',
        f'<button type="button" class="filter" data-filter="skill" aria-pressed="false">Skills <span class="n">{len(skills)}</span></button>',
        f'<button type="button" class="filter" data-filter="prompt" aria-pressed="false">Prompt phrases <span class="n">{len(prompts)}</span></button>',
        '<div class="label side-title">Prompt topics</div>',
    ]
    for t in topics:
        n = sum(1 for i in prompts if i["topic"] == t)
        side.append(
            f'<button type="button" class="filter" data-filter="topic:{esc(t)}" aria-pressed="false">'
            f'{esc(TOPIC_LABELS.get(t, t))} <span class="n">{n}</span></button>'
        )

    counts = f"{len(skills)} skills · {len(prompts)} prompt phrases · {total} entries"
    html_doc = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>juanskills index</title>
<style>
:root {
  --bg:#06101A; --surface:#0C1A28; --ink:#B7D3E6; --dim:#7E9DB6;
  --info:#8FB8FF;
  --font-ui:"IBM Plex Sans",system-ui,sans-serif;
  --font-data:"IBM Plex Mono",ui-monospace,monospace;
  --font-label:"Barlow Condensed","Arial Narrow",sans-serif;
  --s1:4px; --s2:8px; --s3:16px; --s4:24px; --s5:40px;
  color-scheme:dark;
}
* { box-sizing:border-box; }
[hidden] { display:none !important; }
html,body { margin:0; background:var(--bg); color:var(--ink); }
body { font:15px/1.5 var(--font-ui); -webkit-font-smoothing:antialiased; }
.wrap { max-width:1240px; margin:0 auto; padding:var(--s4) var(--s4) var(--s5); }
.skip { position:absolute; left:-9999px; top:0; background:var(--ink); color:var(--bg); padding:8px 12px; z-index:100; }
.skip:focus { left:8px; }
.label { font:500 13px var(--font-label); letter-spacing:.12em; text-transform:uppercase; color:var(--dim); }
.masthead { display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:var(--s3); padding-bottom:var(--s3); }
h1 { font:500 30px/1.1 var(--font-label); letter-spacing:.1em; text-transform:uppercase; margin:var(--s1) 0 var(--s2); }
.count { font:13px var(--font-data); color:var(--dim); margin:0; }
.nav { display:flex; flex-wrap:wrap; gap:var(--s1) var(--s3); }
.nav a { font:500 13px var(--font-label); letter-spacing:.12em; text-transform:uppercase; color:var(--info); text-decoration:none; min-height:44px; display:inline-flex; align-items:center; }
.nav a:hover { color:var(--ink); text-decoration:underline; }
.toolbar { position:sticky; top:0; z-index:20; background:var(--bg); display:flex; flex-wrap:wrap; align-items:center; gap:var(--s2) var(--s3); padding:var(--s2) 0; border-top:1px solid color-mix(in srgb,var(--dim) 45%,transparent); border-bottom:1px solid color-mix(in srgb,var(--dim) 45%,transparent); }
.searchbox { flex:1 1 420px; display:flex; align-items:center; gap:var(--s2); min-width:0; }
input[type=search] { flex:1; min-width:0; min-height:44px; background:var(--surface); color:var(--ink); border:1px solid var(--dim); padding:0 var(--s2); font:16px var(--font-ui); }
input[type=search]::placeholder { color:var(--dim); }
kbd { font:12px var(--font-data); color:var(--dim); border:1px solid color-mix(in srgb,var(--dim) 45%,transparent); padding:2px 6px; }
.statusline { font:13px var(--font-data); color:var(--dim); margin:0; }
button { font:inherit; color:inherit; }
.btn { min-height:36px; padding:0 var(--s2); background:transparent; border:1px solid var(--dim); color:var(--ink); cursor:pointer; font-size:13px; }
.btn:hover { background:var(--ink); color:var(--bg); }
.btn.copy { font:500 11px var(--font-label); letter-spacing:.1em; text-transform:uppercase; min-height:30px; }
:focus-visible { outline:2px solid var(--info); outline-offset:2px; }
.layout { display:grid; grid-template-columns:210px minmax(0,1fr); gap:var(--s5); align-items:start; margin-top:var(--s4); }
.side { position:sticky; top:76px; display:flex; flex-direction:column; gap:2px; }
.side-title { margin:var(--s2) 0 var(--s1); padding-left:10px; }
.side-title:first-child { margin-top:0; }
.side .filter { display:flex; justify-content:space-between; align-items:center; gap:var(--s2); width:100%; min-height:38px; padding:6px 10px; background:transparent; border:0; border-left:2px solid transparent; color:var(--ink); cursor:pointer; text-align:left; font-size:14px; }
.side .filter:hover { background:var(--surface); }
.side .filter[aria-pressed="true"] { background:var(--surface); border-left-color:var(--info); color:#fff; }
.side .n { font:12px var(--font-data); color:var(--dim); }
.group { margin-bottom:var(--s5); }
.group h2 { display:flex; align-items:baseline; gap:var(--s2); margin:0; padding-bottom:var(--s1); border-bottom:1px solid var(--dim); font:500 19px var(--font-label); letter-spacing:.14em; text-transform:uppercase; }
.group-count { font:13px var(--font-data); letter-spacing:0; text-transform:none; color:var(--dim); }
.entry { padding:var(--s3) 0; border-bottom:1px solid color-mix(in srgb,var(--dim) 25%,transparent); }
.entry:last-child { border-bottom:0; }
.entry-head { display:flex; flex-wrap:wrap; align-items:baseline; gap:var(--s1) var(--s2); }
.badge { flex:none; font:600 11px var(--font-label); letter-spacing:.12em; text-transform:uppercase; color:var(--dim); border:1px solid color-mix(in srgb,var(--dim) 45%,transparent); padding:1px 6px; }
.entry h3 { flex:1 1 240px; margin:0; font:500 18px/1.3 var(--font-ui); overflow-wrap:anywhere; }
.entry h3 a { color:var(--ink); text-decoration:none; }
.entry h3 a:hover { text-decoration:underline; text-underline-offset:3px; }
.tags { display:flex; flex-wrap:wrap; gap:2px var(--s1); }
.tag { background:transparent; border:0; padding:2px 3px; font:12px var(--font-data); color:var(--info); cursor:pointer; }
.tag:hover { text-decoration:underline; color:#fff; }
.desc { margin:var(--s2) 0 0; max-width:88ch; font-size:14px; line-height:1.55; color:var(--ink); overflow-wrap:anywhere; }
.desc.clamped { display:-webkit-box; -webkit-box-orient:vertical; -webkit-line-clamp:2; overflow:hidden; }
.entry-meta { display:flex; flex-wrap:wrap; align-items:center; gap:var(--s2); margin-top:var(--s2); }
.path { font:12px var(--font-data); color:var(--dim); text-decoration:none; overflow-wrap:anywhere; }
.path:hover { color:var(--ink); text-decoration:underline; }
.more { background:transparent; border:0; padding:2px 4px; font:500 11px var(--font-label); letter-spacing:.1em; text-transform:uppercase; color:var(--info); cursor:pointer; }
.more:hover { text-decoration:underline; }
details.prompt-box { margin-top:var(--s2); }
details.prompt-box summary { display:inline-flex; align-items:center; min-height:32px; cursor:pointer; list-style:none; font:500 11px var(--font-label); letter-spacing:.12em; text-transform:uppercase; color:var(--dim); }
details.prompt-box summary::-webkit-details-marker { display:none; }
details.prompt-box summary::before { content:"+"; margin-right:6px; color:var(--info); }
details.prompt-box[open] summary::before { content:"\2212"; }
details.prompt-box summary:hover { color:var(--ink); }
details.prompt-box pre { white-space:pre-wrap; overflow-wrap:anywhere; margin:var(--s2) 0 0; padding:var(--s3); background:var(--surface); border:1px solid color-mix(in srgb,var(--dim) 45%,transparent); font:14px/1.6 var(--font-data); }
.empty { padding:var(--s5) 0; color:var(--dim); }
.hidden { display:none !important; }
@media (max-width: 820px) {
  .wrap { padding:var(--s3); }
  .layout { grid-template-columns:1fr; gap:var(--s3); }
  .side { position:static; flex-direction:row; flex-wrap:wrap; gap:var(--s1); }
  .side-title { width:100%; margin:0; padding:0; }
  .side .filter { width:auto; border:1px solid color-mix(in srgb,var(--dim) 45%,transparent); border-left-width:1px; }
  .side .filter[aria-pressed="true"] { border-color:var(--info); }
  .toolbar { gap:var(--s1) var(--s2); }
  kbd { display:none; }
}
@media (prefers-reduced-motion:reduce) { * { transition:none !important; animation:none !important; } }
</style>
</head>
<body>
<a class="skip" href="#results">Skip to results</a>
<div class="wrap">
<header class="masthead">
  <div>
    <div class="label">juanskills</div>
    <h1>Skill &amp; prompt index</h1>
    <p class="count">__COUNTS__</p>
  </div>
  <nav class="nav" aria-label="Index pages">
    <a href="README.md">Plain index</a>
    <a href="prompt-phrases/README.md">Prompt phrase index</a>
  </nav>
</header>
<div class="toolbar" id="toolbar">
  <div class="searchbox">
    <label class="label" for="q">Search</label>
    <input id="q" type="search" placeholder="Try: performance, root cause, #audit, slop" autocomplete="off" spellcheck="false">
    <kbd title="Press / to search">/</kbd>
    <button type="button" id="clear" class="btn" hidden>Clear</button>
  </div>
  <p class="statusline" id="status" role="status">Showing __TOTAL__ of __TOTAL__</p>
</div>
<main class="layout">
  <aside class="side" aria-label="Filter entries">
__SIDEBAR__
  </aside>
  <div class="results" id="results">
__GROUPS__
    <p class="empty" id="empty" hidden>No entries match that filter. <button type="button" id="reset" class="btn">Reset</button></p>
  </div>
</main>
</div>
<script>
(function () {
  var cards = Array.prototype.slice.call(document.querySelectorAll('.entry'));
  var groups = Array.prototype.slice.call(document.querySelectorAll('.group'));
  var filters = Array.prototype.slice.call(document.querySelectorAll('.filter'));
  var q = document.getElementById('q');
  var clear = document.getElementById('clear');
  var reset = document.getElementById('reset');
  var status = document.getElementById('status');
  var empty = document.getElementById('empty');
  var active = 'all';

  function parseTerms() {
    var raw = (q.value || '').trim().toLowerCase();
    var out = [], m, re = /"([^"]+)"|(\S+)/g;
    while (raw && (m = re.exec(raw))) {
      var t = (m[1] || m[2]).trim();
      if (t) out.push(t);
    }
    return out;
  }
  function hasAll(hay, ts) {
    for (var i = 0; i < ts.length; i++) { if (hay.indexOf(ts[i]) === -1) return false; }
    return true;
  }
  function filterOk(card, f) {
    if (f === 'all') return true;
    if (f === 'skill') return card.getAttribute('data-kind') === 'skill';
    if (f === 'prompt') return card.getAttribute('data-kind') === 'prompt';
    if (f.indexOf('topic:') === 0) return card.getAttribute('data-topic') === f.slice(6);
    return true;
  }
  function syncHash() {
    var parts = [];
    if (q.value.trim()) parts.push('q=' + encodeURIComponent(q.value.trim()));
    if (active !== 'all') parts.push('view=' + encodeURIComponent(active));
    var h = parts.length ? '#' + parts.join('&') : '';
    try { history.replaceState(null, '', h ? h : location.pathname + location.search); }
    catch (e) { if (h) location.hash = h; }
  }
  function apply() {
    var ts = parseTerms();
    var counts = {};
    filters.forEach(function (b) { counts[b.getAttribute('data-filter')] = 0; });
    var shown = 0;
    cards.forEach(function (card) {
      var okSearch = hasAll(card.getAttribute('data-search') || '', ts);
      filters.forEach(function (b) {
        var f = b.getAttribute('data-filter');
        if (okSearch && filterOk(card, f)) counts[f]++;
      });
      var show = okSearch && filterOk(card, active);
      card.classList.toggle('hidden', !show);
      if (show) shown++;
    });
    groups.forEach(function (g) {
      var all = g.querySelectorAll('.entry');
      var vis = g.querySelectorAll('.entry:not(.hidden)');
      g.classList.toggle('hidden', vis.length === 0);
      var label = g.querySelector('.group-count');
      if (label) label.textContent = vis.length === all.length ? String(all.length) : vis.length + ' of ' + all.length;
    });
    filters.forEach(function (b) {
      var f = b.getAttribute('data-filter');
      var n = b.querySelector('.n');
      if (n) n.textContent = String(counts[f] || 0);
      b.setAttribute('aria-pressed', String(f === active));
    });
    var msg = 'Showing ' + shown + ' of ' + cards.length;
    var term = q.value.trim();
    if (term) msg += ' for \u201c' + term + '\u201d';
    status.textContent = msg;
    empty.hidden = shown !== 0;
    clear.hidden = !term;
    syncHash();
  }
  filters.forEach(function (b) {
    b.addEventListener('click', function () {
      active = b.getAttribute('data-filter');
      apply();
      if (window.matchMedia('(max-width: 820px)').matches) {
        document.getElementById('results').scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });
  q.addEventListener('input', apply);
  clear.addEventListener('click', function () { q.value = ''; q.focus(); apply(); });
  if (reset) reset.addEventListener('click', function () { q.value = ''; active = 'all'; apply(); });
  document.addEventListener('keydown', function (e) {
    var el = e.target || {};
    var tag = (el.tagName || '').toLowerCase();
    var typing = tag === 'input' || tag === 'textarea' || tag === 'select' || el.isContentEditable;
    if (e.key === '/' && !typing) { e.preventDefault(); q.focus(); q.select(); }
    else if (e.key === 'Escape' && document.activeElement === q) {
      if (q.value) { q.value = ''; apply(); } else { q.blur(); }
    }
  });
  document.querySelectorAll('.tag').forEach(function (btn) {
    btn.addEventListener('click', function () {
      q.value = '#' + btn.getAttribute('data-tag');
      q.focus();
      apply();
    });
  });
  function fallbackCopy(text, done) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); done(); } catch (e) {}
    document.body.removeChild(ta);
  }
  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var entry = btn.closest('.entry');
      var pre = entry ? entry.querySelector('pre') : null;
      if (!pre) return;
      var text = pre.textContent;
      var old = btn.textContent;
      var done = function () {
        btn.textContent = 'Copied';
        window.setTimeout(function () { btn.textContent = old; }, 1400);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text, done); });
      } else { fallbackCopy(text, done); }
    });
  });
  document.querySelectorAll('.entry').forEach(function (entry) {
    var desc = entry.querySelector('.desc');
    var more = entry.querySelector('.more');
    if (!desc || !more) return;
    desc.classList.add('clamped');
    more.addEventListener('click', function () {
      var open = desc.classList.toggle('open');
      desc.classList.toggle('clamped', !open);
      more.textContent = open ? 'Less' : 'More';
    });
  });
  (function restore() {
    var h = location.hash.replace(/^#/, '');
    if (!h || h.indexOf('=') === -1) return;
    var state = {};
    h.split('&').forEach(function (p) {
      var i = p.indexOf('=');
      if (i > 0) state[p.slice(0, i)] = decodeURIComponent(p.slice(i + 1));
    });
    if (state.q) q.value = state.q;
    if (state.view) active = state.view;
  })();
  apply();
})();
</script>
</body>
</html>
"""
    html_doc = (
        html_doc.replace("__COUNTS__", esc(counts))
        .replace("__TOTAL__", str(total))
        .replace("__SIDEBAR__", "\n".join(side))
        .replace("__GROUPS__", "\n".join(groups))
    )
    return html_doc

def md(s: str) -> str:
    """Escape text for a Markdown table cell."""
    return s.replace("|", "\\|").replace("\n", " ")


def render_prompts_readme(prompts: list[dict]) -> str:
    """Render prompt-phrases/README.md, grouped and linked by topic."""
    by_topic: dict[str, list[dict]] = {}
    for it in prompts:
        by_topic.setdefault(it["topic"], []).append(it)
    topics = sorted(by_topic)
    out = [
        "# Prompt phrases",
        "",
        "Curated engineering prompts, directives, and quick-reference snippets. One prompt per file,",
        "grouped by topic and generated from each file's header block.",
        "",
        f"- [Interactive index](../index.html) — searchable, filterable across all {len(prompts)} prompts and the skills",
        "- [Repository index](../README.md) — all skills and prompt phrases",
        "- Rebuild every index page: `python3 scripts/build_index.py`",
        "",
        "## Topics",
        "",
    ]
    for topic in topics:
        label = TOPIC_LABELS.get(topic, topic)
        out.append(f"- [{label}](#{topic}) ({len(by_topic[topic])})")
    out.append("")
    for topic in topics:
        label = TOPIC_LABELS.get(topic, topic)
        out += [
            f"## {label}",
            "",
            "| Prompt | File | Tags | Description |",
            "|--------|------|------|-------------|",
        ]
        for it in sorted(by_topic[topic], key=lambda i: i["title"].lower()):
            tags = " ".join(f"#{t}" for t in it["tags"])
            out.append(
                f"| [{md(it['title'])}]({it['path'][len('prompt-phrases/'):]}) "
                f"| `{it['path'][len('prompt-phrases/'):]}` | {md(tags)} | {md(it['description'])} |"
            )
        out.append("")
    out += [
        "## Usage rules",
        "",
        "- One topic per file. Do not append new prompts to an existing file.",
        "- Use kebab-case file names.",
        "- Keep folder depth to 2-3 levels max.",
        "- Add a header block to every file: title, tags, status, last reviewed, source, description.",
        "- Never edit the original `Snippets` file until all replacements are verified.",
        "",
    ]
    return "\n".join(out)


def render_readme(items: list[dict]) -> str:
    skills = [i for i in items if i["kind"] == "skill"]
    prompts = [i for i in items if i["kind"] == "prompt"]
    topics = sorted({i["topic"] for i in prompts})
    out = [
        "# juanskills",
        "",
        "Skills and prompt phrases, indexed from each file's own frontmatter.",
        "",
        f"- [Interactive index](index.html) — searchable, filterable card index ({len(items)} entries)",
        "- [Prompt phrase index](prompt-phrases/README.md) — all prompts grouped by topic with tags",
        "- Rebuild this index: `python3 scripts/build_index.py`",
        "",
        f"## Skills ({len(skills)})",
        "",
        "| Skill | Description |",
        "|-------|-------------|",
    ]
    for it in skills:
        out.append(f"| [{it['title']}]({it['path']}) | {md(it['description'])} |")
    out += [
        "",
        f"## Prompt phrases ({len(prompts)})",
        "",
        "Browse by topic: "
        + " · ".join(
            f"[{TOPIC_LABELS.get(t, t)}](prompt-phrases/README.md#{t})" for t in topics
        ),
        "",
        "| Title | Topic | Path | Description |",
        "|-------|-------|------|-------------|",
    ]
    for it in prompts:
        out.append(
            f"| {md(it['title'])} | [{it['topic']}](prompt-phrases/README.md#{it['topic']}) "
            f"| [{it['path']}]({it['path']}) | {md(it['description'])} |"
        )
    out.append("")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    items = collect(root)
    if not items:
        raise SystemExit("no skills or prompts found under " + root)
    with open(os.path.join(root, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(render_html(items))
    prompts = [it for it in items if it["kind"] == "prompt"]
    with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(render_readme(items))
    with open(os.path.join(root, "prompt-phrases", "README.md"), "w", encoding="utf-8") as fh:
        fh.write(render_prompts_readme(prompts))
    kinds = {}
    for it in items:
        kinds[it["kind"]] = kinds.get(it["kind"], 0) + 1
    print(f"indexed {len(items)} entries {kinds} -> index.html, README.md, prompt-phrases/README.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())