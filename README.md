# Utility Browser Free

A single-file, local HTML page that lists your GitHub (or any) repos,
grouped into categories you define, with a dark/light mode toggle, an
expandable `--help`-style switch summary per tool, and an optional
full-README modal view.

This is the open, generic, "bring your own repos" template version —
public domain / do what you like with it (see [LICENSE](LICENSE)).

![Utility Browser Free screenshot — category headings, colored tiles, and an expanded switch summary](screenshot.jpg)

## Quick start

1. Install the one dependency:

   ```bash
   pip install markdown
   ```

2. Edit [`config.py`](config.py) — replace the four `example-*` entries
   under `TOOLS` with your own repos (see field reference below), and
   adjust `TITLE`, `SUBTITLE`, `GITHUB_USER` as you like.

3. Build the page:

   ```bash
   python build.py
   ```

4. Open the generated `index.html` directly in a browser. No server,
   no build step beyond that one script.

## Categories: add, remove, or rename freely

Categories aren't hardcoded — they're plain data in `config.py`. A
category is three things kept in sync by name:

| Where | What |
|---|---|
| `SECTIONS` | The list of category ids, in display order. A category with no tools is simply left off the page. |
| `SECTION_LABELS` | The heading text shown for each category id. |
| `TILE_COLORS` | A CSS color for each category's tile/pill. |

To **add** a category (say, "Audio"): add `"Audio"` to `SECTIONS`, add
`"Audio": "Audio utilities"` to `SECTION_LABELS`, and add
`"Audio": "#c792ea"` (any CSS color) to `TILE_COLORS`. Then use
`"Audio"` as a tool's `section` and/or in its `tiles` list.

To **remove** one, delete it from all three and reassign any tools that
used it.

To **rename** one, just change its text in `SECTION_LABELS` — the short
id used everywhere else can stay the same.

A tool's `tiles` are independent of its `section`: `section` decides
which heading the card is listed under, while `tiles` are the colored
pills shown on the card for *every* category that tool actually
touches. A tool can be filed under one heading but carry several tiles
(see `example-multi-tool` in `config.py`). Every tag used in `tiles` or
`section` must exist in `TILE_COLORS` / `SECTIONS`, or `build.py` stops
with a clear error naming the tool and the missing tag.

## Tool fields (`config.py`)

Each entry in `TOOLS` is a dict:

| Field | Required | Meaning |
|---|---|---|
| `name` | yes | Repo/tool name. Used as the card title and (by default) the GitHub link. |
| `section` | yes | Which category heading this card is listed under. Must be one of `SECTIONS`. |
| `tiles` | yes | List of category tags shown as colored pills on the card. Each must exist in `TILE_COLORS`. |
| `desc` | yes | One or two lines shown under the title. |
| `help` | yes | Plain text shown when the card is expanded — a `--help`-style usage/switches summary. |
| `private` | no | `True` shows a small "private" badge. |
| `url` | no | Overrides the auto-built `https://github.com/<GITHUB_USER>/<name>` link. |
| `readme_file` | no | Path to a local Markdown file (e.g. `readmes/mytool.md`) rendered in a "View full README" modal. |
| `readme_github` | no | `"owner/repo"` — fetched once via `gh api repos/<owner>/<repo>/readme` and cached under `readmes/<name>.md`. Requires the [GitHub CLI](https://cli.github.com/), authenticated (`gh auth login`). |

A tool needs neither `readme_file` nor `readme_github` — it'll just
have no "View full README" button, only the `help` summary.

## Regenerating after a README changes

- Local `readme_file`: just edit the file and rerun `python build.py`.
- `readme_github`: delete the cached copy under `readmes/<name>.md` and
  rerun `python build.py` to re-fetch it.

## What's included

- `build.py` — the generator; reads `config.py`, writes `index.html`.
- `config.py` — your data: title, categories, and the tool list. This
  is the only file most people need to edit.
- `readmes/` — local Markdown cache/source for the "View full README"
  modal. Ships with three placeholder example files; replace or remove
  them along with the example tools in `config.py`.
- `index.html` — generated output. Open it directly; nothing else to
  install or serve.

## License

Public domain — see [LICENSE](LICENSE) (The Unlicense). Use it, fork
it, strip the examples, ship it as your own; no attribution needed.
