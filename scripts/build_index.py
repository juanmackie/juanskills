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
    topics = sorted({i["topic"] for i in prompts})
    total = len(items)

    cards: list[str] = []
    for it in items:
        kind = it["kind"]
        label = "Skill" if kind == "skill" else TOPIC_LABELS.get(it["topic"], it["topic"])
        search = " ".join([it["title"], it["description"], " ".join(it["tags"]), it["body"], it["path"]]).lower()
        tags_html = ""
        if it["tags"]:
            tags_html = '<div class="tags">' + "".join(
                f'<span class="tag">#{esc(t)}</span>' for t in it["tags"]
            ) + "</div>"
        extra = ""
        if kind == "prompt" and it["body"]:
            extra = (
                '<details class="prompt"><summary>Show prompt</summary>'
                f'<pre>{esc(it["body"])}</pre>'
                '<button type="button" class="copy" data-copy>Copy</button>'
                "</details>"
            )
        cards.append(
            f'<article class="card" data-kind="{kind}" data-topic="{esc(it["topic"])}" '
            f'data-search="{esc(search)}">'
            f'<div class="card-head"><span class="label">{esc(label)}</span>'
            f'<a class="path" href="{esc(it["path"])}">{esc(it["path"])}</a></div>'
            f'<h2>{esc(it["title"])}</h2>'
            f'<p class="desc">{esc(it["description"])}</p>'
            f"{tags_html}{extra}</article>"
        )
    cards_html = "\n".join(cards)

    filter_buttons = ['<button type="button" class="chip" data-filter="all" aria-pressed="true">All</button>',
                      f'<button type="button" class="chip" data-filter="skill" aria-pressed="false">Skills ({len(skills)})</button>',
                      f'<button type="button" class="chip" data-filter="prompt" aria-pressed="false">Prompt phrases ({len(prompts)})</button>']
    topic_buttons = "".join(
        f'<button type="button" class="chip" data-filter="topic:{esc(t)}" aria-pressed="false">'
        f"{esc(TOPIC_LABELS.get(t, t))}</button>"
        for t in topics
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>juanskills index</title>
<style>
:root {{
  --bg:#06101A; --surface:#0C1A28; --ink:#B7D3E6; --dim:#7E9DB6;
  --info:#8FB8FF;
  --font-ui:"IBM Plex Sans",system-ui,sans-serif;
  --font-data:"IBM Plex Mono",ui-monospace,monospace;
  --font-label:"Barlow Condensed","Arial Narrow",sans-serif;
  --s1:4px; --s2:8px; --s3:16px; --s4:24px; --s5:40px;
  --fast:100ms;
  color-scheme:dark;
}}
* {{ box-sizing:border-box; }}
html,body {{ margin:0; background:var(--bg); color:var(--ink); }}
body {{ font:15px/1.5 var(--font-ui); }}
.wrap {{ max-width:1200px; margin:0 auto; padding:var(--s4); }}
.label {{ font:500 13px var(--font-label); letter-spacing:.12em; text-transform:uppercase; color:var(--dim); }}
header {{ border-bottom:1px solid var(--dim); padding-bottom:var(--s4); margin-bottom:var(--s3); }}
.nav {{ display:flex; flex-wrap:wrap; gap:var(--s1) var(--s3); margin-top:var(--s3); }}
.nav a {{ font:500 13px var(--font-label); letter-spacing:.12em; text-transform:uppercase; color:var(--info); text-decoration:none; min-height:44px; display:inline-flex; align-items:center; }}
.nav a:hover {{ color:var(--ink); text-decoration:underline; }}
h1 {{ font:500 26px var(--font-label); letter-spacing:.12em; text-transform:uppercase; margin:0 0 var(--s2); }}
.count {{ font:14px var(--font-data); color:var(--dim); margin:0; }}
.controls {{ display:flex; flex-wrap:wrap; gap:var(--s2); align-items:center; padding:var(--s3) 0; border-bottom:1px solid color-mix(in srgb,var(--dim) 40%,transparent); }}
.controls input {{ flex:1 1 260px; min-width:0; }}
input {{ min-height:44px; background:var(--surface); color:var(--ink); border:1px solid var(--dim); padding:0 var(--s2); font:16px var(--font-ui); }}
input::placeholder {{ color:var(--dim); }}
button {{ min-height:44px; border-radius:0; font:16px var(--font-ui); padding:0 var(--s3); cursor:pointer; background:transparent; color:var(--ink); border:1px solid var(--dim); }}
button:hover {{ background:var(--ink); color:var(--bg); }}
button[aria-pressed="true"] {{ background:var(--ink); color:var(--bg); font-weight:600; }}
.chips {{ display:flex; flex-wrap:wrap; gap:var(--s2); }}
:focus-visible {{ outline:2px solid var(--ink); outline-offset:2px; }}
.statusline {{ font:14px var(--font-data); color:var(--dim); margin:var(--s3) 0 0; }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(min(320px,100%),1fr)); gap:var(--s3); margin-top:var(--s3); }}
.card {{ background:var(--surface); border:1px solid color-mix(in srgb,var(--dim) 40%,transparent); padding:var(--s3); min-width:0; }}
.card-head {{ display:flex; flex-wrap:wrap; justify-content:space-between; gap:var(--s1) var(--s3); align-items:baseline; }}
.path {{ font:13px var(--font-data); color:var(--dim); text-decoration:none; overflow-wrap:anywhere; }}
.path:hover {{ color:var(--ink); text-decoration:underline; }}
.card h2 {{ font:500 20px var(--font-ui); margin:var(--s2) 0; overflow-wrap:anywhere; }}
.desc {{ margin:0; color:var(--ink); }}
.tags {{ display:flex; flex-wrap:wrap; gap:var(--s1) var(--s2); margin-top:var(--s2); }}
.tag {{ font:13px var(--font-data); color:var(--info); }}
details.prompt {{ margin-top:var(--s3); }}
details.prompt summary {{ min-height:44px; display:flex; align-items:center; cursor:pointer; font:500 13px var(--font-label); letter-spacing:.12em; text-transform:uppercase; color:var(--dim); }}
details.prompt summary:hover {{ color:var(--ink); }}
details.prompt pre {{ white-space:pre-wrap; overflow-wrap:anywhere; font:14px/1.6 var(--font-data); background:var(--bg); border:1px solid color-mix(in srgb,var(--dim) 40%,transparent); padding:var(--s3); margin:var(--s2) 0; }}
.copy {{ font-size:14px; min-height:44px; }}
.hidden {{ display:none; }}
.empty {{ display:none; padding:var(--s5) 0; color:var(--dim); font:16px var(--font-ui); }}
@media (max-width:420px) {{
  .wrap {{ padding:var(--s2); }}
  .grid {{ grid-template-columns:minmax(0,1fr); }}
}}
@media (prefers-reduced-motion:reduce) {{ * {{ transition:none !important; animation:none !important; }} }}
</style>
</head>
<body>
<div class="wrap">
<header>
  <div class="label">juanskills</div>
  <h1>Skill and prompt index</h1>
  <p class="count">{len(skills)} skills · {len(prompts)} prompt phrases · {total} entries</p>
  <nav class="nav" aria-label="Index pages">
    <a href="README.md">Plain index</a>
    <a href="prompt-phrases/README.md">Prompt phrase index</a>
  </nav>
</header>
<div class="controls">
  <label class="label" for="q">Search</label>
  <input id="q" type="search" placeholder="Filter by title, description, tag or text" autocomplete="off">
  <div class="chips" role="group" aria-label="Filter by type">
    {''.join(filter_buttons)}
  </div>
  <div class="chips" role="group" aria-label="Filter prompt phrases by topic">
    {topic_buttons}
  </div>
</div>
<p class="statusline" id="status" role="status">Showing {total} of {total}</p>
<section class="grid" id="grid" aria-label="Index entries">
{cards_html}
</section>
<p class="empty" id="empty">No entries match that filter.</p>
</div>
<script>
(function () {{
  var cards = Array.prototype.slice.call(document.querySelectorAll('.card'));
  var chips = Array.prototype.slice.call(document.querySelectorAll('.chip'));
  var q = document.getElementById('q');
  var status = document.getElementById('status');
  var empty = document.getElementById('empty');
  var active = 'all';
  function apply() {{
    var term = (q.value || '').trim().toLowerCase();
    var shown = 0;
    cards.forEach(function (card) {{
      var kind = card.getAttribute('data-kind');
      var topic = card.getAttribute('data-topic');
      var typeOk = active === 'all' || (active === 'skill' ? kind === 'skill' : active === 'prompt' ? kind === 'prompt' : active.indexOf('topic:') === 0 && topic === active.slice(6));
      var searchOk = !term || (card.getAttribute('data-search') || '').indexOf(term) !== -1;
      var ok = typeOk && searchOk;
      card.classList.toggle('hidden', !ok);
      if (ok) shown++;
    }});
    status.textContent = 'Showing ' + shown + ' of ' + cards.length;
    empty.style.display = shown ? 'none' : 'block';
  }}
  chips.forEach(function (chip) {{
    chip.addEventListener('click', function () {{
      active = chip.getAttribute('data-filter');
      chips.forEach(function (c) {{ c.setAttribute('aria-pressed', String(c === chip)); }});
      apply();
    }});
  }});
  q.addEventListener('input', apply);
  document.querySelectorAll('[data-copy]').forEach(function (btn) {{
    btn.addEventListener('click', function () {{
      var pre = btn.parentNode.querySelector('pre');
      if (!pre) return;
      var text = pre.textContent;
      var done = function () {{ btn.textContent = 'Copied'; window.setTimeout(function () {{ btn.textContent = 'Copy'; }}, 1500); }};
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(text).then(done, function () {{}});
      }}
    }});
  }});
  apply();
}})();
</script>
</body>
</html>
"""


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
