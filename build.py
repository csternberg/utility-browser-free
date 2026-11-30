"""
Utility Browser Free - page generator

Reads everything it needs from config.py (title, categories, tile colors,
and the list of tools) and writes a single self-contained index.html next
to this script. Edit config.py, then run:

    python build.py

Requires: pip install markdown
Optional: the GitHub CLI (`gh`, already authenticated) for any tool that
uses `readme_github` instead of a local `readme_file`.
"""

import base64, html, pathlib, re, subprocess, sys
import markdown

import config

HERE = pathlib.Path(__file__).resolve().parent
README_DIR = HERE / "readmes"
OUT_PATH = HERE / "index.html"

md = markdown.Markdown(extensions=["tables", "fenced_code"])


def tag_slug(tag):
    """Turn a category tag like "Image" or "Audio Tools" into a stable
    CSS class suffix, e.g. "tile-image" / "tile-audio-tools"."""
    slug = re.sub(r"[^a-z0-9]+", "-", tag.lower()).strip("-")
    return f"tile-{slug}"


def tile_html(tag, tool_name):
    if tag not in config.TILE_COLORS:
        sys.exit(f"config error: tool '{tool_name}' uses tile '{tag}', which has "
                  f"no color in config.TILE_COLORS")
    return f'<span class="tile {tag_slug(tag)}">{html.escape(tag)}</span>'


def load_readme(tool):
    """Return (markdown_text, source_description) for a tool, or (None, None)
    if it has neither readme_file nor readme_github configured, or the
    fetch failed."""
    name = tool["name"]

    if tool.get("readme_file"):
        path = HERE / tool["readme_file"]
        if not path.exists():
            print(f"warning: {name}: readme_file {path} not found, skipping", file=sys.stderr)
            return None, None
        return path.read_text(encoding="utf-8"), str(tool["readme_file"])

    if tool.get("readme_github"):
        owner_repo = tool["readme_github"]
        cached = README_DIR / f"{name}.md"
        if cached.exists():
            return cached.read_text(encoding="utf-8"), f"github:{owner_repo} (cached)"
        result = subprocess.run(
            ["gh", "api", f"repos/{owner_repo}/readme", "-q", ".content"],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            print(f"warning: {name}: could not fetch README for {owner_repo}: "
                  f"{result.stderr.strip()}", file=sys.stderr)
            return None, None
        text = base64.b64decode(result.stdout.strip()).decode("utf-8")
        README_DIR.mkdir(exist_ok=True)
        cached.write_text(text, encoding="utf-8")
        return text, f"github:{owner_repo}"

    return None, None


def render_markdown(text):
    md.reset()
    return md.convert(text)


cards_by_section = {s: [] for s in config.SECTIONS}
readme_templates = []

for t in config.TOOLS:
    name = t["name"]
    section = t["section"]
    if section not in cards_by_section:
        sys.exit(f"config error: tool '{name}' uses unknown section '{section}' "
                  f"(not in config.SECTIONS)")

    tiles_html = "".join(tile_html(tag, name) for tag in t["tiles"])
    private_badge = '<span class="private-badge">private</span>' if t.get("private") else ""
    url = t.get("url") or f"https://github.com/{config.GITHUB_USER}/{name}"

    readme_text, _src = load_readme(t)
    readme_button = ""
    if readme_text is not None:
        readme_html = render_markdown(readme_text)
        readme_templates.append(
            f'<template id="readme-{name}">\n<div class="readme-body">{readme_html}</div>\n</template>'
        )
        readme_button = (
            f'<button class="btn-readme" type="button" data-target="readme-{name}">'
            f'View full README</button>'
        )

    card = f"""
      <article class="card" data-name="{html.escape(name)}">
        <button class="card-head" type="button" aria-expanded="false">
          <span class="card-title">
            <span class="repo-name">{html.escape(name)}</span>
            {private_badge}
            <span class="tiles">{tiles_html}</span>
          </span>
          <span class="chev">&#9656;</span>
        </button>
        <p class="card-desc">{html.escape(t['desc'])}</p>
        <div class="card-body">
          <div class="body-actions">
            <a class="link-ext" href="{html.escape(url)}" target="_blank" rel="noopener">View on GitHub &#8599;</a>
            {readme_button}
          </div>
          <pre class="help-text">{html.escape(t['help'])}</pre>
        </div>
      </article>"""
    cards_by_section[section].append(card)

sections_html = []
for s in config.SECTIONS:
    items = cards_by_section[s]
    if not items:
        continue
    sections_html.append(f"""
    <section class="category" id="cat-{s.lower()}">
      <h2>{html.escape(config.SECTION_LABELS.get(s, s))}</h2>
      <div class="cards">{"".join(items)}</div>
    </section>""")

legend_html = "".join(
    f'<span class="tile {tag_slug(tag)}">{html.escape(tag)}</span>'
    for tag in config.TILE_COLORS
)
tile_css = "\n".join(
    f".{tag_slug(tag)} {{ background: {color}; }}"
    for tag, color in config.TILE_COLORS.items()
)

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(config.TITLE)}</title>
<script>
(function () {{
  try {{
    var saved = localStorage.getItem('utility-browser-theme') || 'dark';
    document.documentElement.setAttribute('data-theme', saved);
  }} catch (e) {{}}
}})();
</script>
<style>
:root, html[data-theme="dark"] {{
  --bg: #0f1115;
  --panel: #171a21;
  --panel-2: #1e222b;
  --text: #e7e9ee;
  --muted: #9aa3b2;
  --border: #2a2f3a;
  --accent: #6ea8fe;
  --accent-contrast: #0b0d11;
  --code-bg: #0b0d11;
  --code-text: #d7dce5;
  --overlay-bg: rgba(0,0,0,0.6);
  --mono: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
}}
html[data-theme="light"] {{
  --bg: #f5f6f8;
  --panel: #ffffff;
  --panel-2: #eef0f3;
  --text: #16181d;
  --muted: #5b6372;
  --border: #d7dbe2;
  --accent: #1a56db;
  --accent-contrast: #ffffff;
  --code-bg: #eef0f3;
  --code-text: #1c1f26;
  --overlay-bg: rgba(0,0,0,0.3);
}}
html, body {{
  transition: background-color 0.15s ease, color 0.15s ease;
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif;
  line-height: 1.5;
}}
header {{
  padding: 2.5rem 1.5rem 1.5rem;
  max-width: 980px;
  margin: 0 auto;
}}
header h1 {{
  margin: 0 0 0.25rem;
  font-size: 1.9rem;
}}
header p.sub {{
  color: var(--muted);
  margin: 0 0 1rem;
}}
.legend {{
  display: flex;
  gap: 0.5rem;
  align-items: center;
  flex-wrap: wrap;
  color: var(--muted);
  font-size: 0.85rem;
}}
.theme-toggle {{
  display: inline-flex;
  gap: 0.3rem;
  margin-bottom: 1rem;
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 0.2rem;
}}
.theme-btn {{
  background: transparent;
  border: none;
  color: var(--muted);
  padding: 0.35rem 0.9rem;
  border-radius: 999px;
  cursor: pointer;
  font-size: 0.82rem;
  font-weight: 600;
}}
.theme-btn.active {{
  background: var(--accent);
  color: var(--accent-contrast);
}}
main {{
  max-width: 980px;
  margin: 0 auto;
  padding: 0 1.5rem 4rem;
}}
.category {{
  margin-top: 2.25rem;
}}
.category h2 {{
  font-size: 1.1rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--muted);
  border-bottom: 1px solid var(--border);
  padding-bottom: 0.5rem;
  margin-bottom: 1rem;
}}
.cards {{
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}}
.card {{
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  overflow: hidden;
}}
.card-head {{
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  background: none;
  border: none;
  color: var(--text);
  padding: 0.9rem 1.1rem 0.4rem;
  cursor: pointer;
  text-align: left;
  font-size: 1.05rem;
}}
.card-title {{
  display: flex;
  align-items: center;
  gap: 0.6rem;
  flex-wrap: wrap;
}}
.repo-name {{
  font-weight: 600;
  font-family: var(--mono);
}}
.tiles {{
  display: inline-flex;
  gap: 0.3rem;
}}
.tile {{
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  padding: 0.12rem 0.45rem;
  border-radius: 999px;
  color: #0b0d11;
}}
{tile_css}
.private-badge {{
  font-size: 0.68rem;
  color: var(--muted);
  border: 1px solid var(--border);
  padding: 0.1rem 0.4rem;
  border-radius: 999px;
}}
.chev {{
  color: var(--muted);
  transition: transform 0.15s ease;
  flex-shrink: 0;
}}
.card.open .chev {{
  transform: rotate(90deg);
}}
.card-desc {{
  margin: 0;
  padding: 0 1.1rem 0.9rem;
  color: var(--muted);
  font-size: 0.92rem;
}}
.card-body {{
  display: none;
  border-top: 1px solid var(--border);
  padding: 1rem 1.1rem 1.1rem;
  background: var(--panel-2);
}}
.card.open .card-body {{
  display: block;
}}
.body-actions {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
  flex-wrap: wrap;
  gap: 0.5rem;
}}
.link-ext {{
  color: var(--accent);
  text-decoration: none;
  font-size: 0.85rem;
}}
.link-ext:hover {{ text-decoration: underline; }}
.btn-readme {{
  background: transparent;
  border: 1px solid var(--border);
  color: var(--text);
  padding: 0.35rem 0.75rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.82rem;
}}
.btn-readme:hover {{
  border-color: var(--accent);
  color: var(--accent);
}}
.help-text {{
  font-family: var(--mono);
  font-size: 0.82rem;
  white-space: pre-wrap;
  background: var(--code-bg);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 1rem;
  margin: 0;
  color: var(--code-text);
  overflow-x: auto;
}}

/* Modal */
.modal-overlay {{
  display: none;
  position: fixed;
  inset: 0;
  background: var(--overlay-bg);
  align-items: center;
  justify-content: center;
  padding: 2rem;
  z-index: 50;
}}
.modal-overlay.open {{
  display: flex;
}}
.modal {{
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  max-width: 820px;
  width: 100%;
  max-height: 85vh;
  overflow-y: auto;
  padding: 1.5rem 2rem 2rem;
  position: relative;
}}
.modal-close {{
  position: sticky;
  float: right;
  top: 0;
  background: var(--panel-2);
  border: 1px solid var(--border);
  color: var(--text);
  border-radius: 6px;
  padding: 0.3rem 0.7rem;
  cursor: pointer;
}}
.readme-body h1 {{ font-size: 1.4rem; }}
.readme-body h2 {{ font-size: 1.15rem; margin-top: 1.5rem; }}
.readme-body h3 {{ font-size: 1rem; }}
.readme-body table {{
  width: 100%;
  border-collapse: collapse;
  margin: 0.75rem 0;
  font-size: 0.88rem;
}}
.readme-body th, .readme-body td {{
  border: 1px solid var(--border);
  padding: 0.4rem 0.6rem;
  text-align: left;
  vertical-align: top;
}}
.readme-body th {{
  background: var(--panel-2);
}}
.readme-body code {{
  background: var(--code-bg);
  color: var(--code-text);
  padding: 0.1rem 0.35rem;
  border-radius: 4px;
  font-size: 0.88em;
}}
.readme-body pre {{
  background: var(--code-bg);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 1rem;
  overflow-x: auto;
}}
.readme-body pre code {{
  background: none;
  padding: 0;
}}
.readme-body a {{ color: var(--accent); }}
footer {{
  text-align: center;
  color: var(--muted);
  font-size: 0.8rem;
  padding: 1rem 0 3rem;
}}
</style>
</head>
<body>
<header>
  <div class="theme-toggle" role="group" aria-label="Theme">
    <button type="button" class="theme-btn" id="theme-dark-btn">Dark mode</button>
    <button type="button" class="theme-btn" id="theme-light-btn">Light mode</button>
  </div>
  <h1>{html.escape(config.TITLE)}</h1>
  <p class="sub">{html.escape(config.SUBTITLE)}</p>
  <div class="legend">Tags:{legend_html}</div>
</header>
<main>
  {''.join(sections_html)}
</main>
<footer>{html.escape(config.FOOTER)}</footer>

<div class="modal-overlay" id="modal-overlay">
  <div class="modal" id="modal">
    <button class="modal-close" id="modal-close" type="button">Close</button>
    <div id="modal-content"></div>
  </div>
</div>

{''.join(readme_templates)}

<script>
function setTheme(theme) {{
  document.documentElement.setAttribute('data-theme', theme);
  try {{ localStorage.setItem('utility-browser-theme', theme); }} catch (e) {{}}
  document.getElementById('theme-dark-btn').classList.toggle('active', theme === 'dark');
  document.getElementById('theme-light-btn').classList.toggle('active', theme === 'light');
}}
setTheme(document.documentElement.getAttribute('data-theme') || 'dark');
document.getElementById('theme-dark-btn').addEventListener('click', function () {{ setTheme('dark'); }});
document.getElementById('theme-light-btn').addEventListener('click', function () {{ setTheme('light'); }});

document.querySelectorAll('.card-head').forEach(function (btn) {{
  btn.addEventListener('click', function () {{
    var card = btn.closest('.card');
    var isOpen = card.classList.toggle('open');
    btn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
  }});
}});

var overlay = document.getElementById('modal-overlay');
var modalContent = document.getElementById('modal-content');

document.querySelectorAll('.btn-readme').forEach(function (btn) {{
  btn.addEventListener('click', function (e) {{
    e.stopPropagation();
    var tpl = document.getElementById(btn.dataset.target);
    modalContent.innerHTML = '';
    modalContent.appendChild(tpl.content.cloneNode(true));
    overlay.classList.add('open');
  }});
}});

document.getElementById('modal-close').addEventListener('click', function () {{
  overlay.classList.remove('open');
}});
overlay.addEventListener('click', function (e) {{
  if (e.target === overlay) overlay.classList.remove('open');
}});
document.addEventListener('keydown', function (e) {{
  if (e.key === 'Escape') overlay.classList.remove('open');
}});
</script>
</body>
</html>
"""

OUT_PATH.write_text(HTML, encoding="utf-8")
print("Wrote", OUT_PATH, len(HTML), "bytes")
