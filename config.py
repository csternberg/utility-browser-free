"""
Utility Browser Free - configuration

Edit this file to describe YOUR OWN repos, then run `python build.py` to
(re)generate index.html. Nothing else in this project needs to change.

See README.md for the full field reference. The short version:

- TITLE / SUBTITLE / FOOTER: text shown at the top/bottom of the page.
- SECTIONS / SECTION_LABELS / TILE_COLORS: your categories (see below).
- TOOLS: one dict per repo/tool. Required: name, section, tiles, desc, help.
  Optional: private (bool), url (overrides the auto-built GitHub link),
  readme_file (a local markdown file under readmes/) or
  readme_github ("owner/repo", fetched and cached via the GitHub CLI).
  A tool with neither readme_file nor readme_github just won't show a
  "View full README" button.

The four example tools below show one per section, plus a multi-tile one
(a tool that touches more than one category even though it is only listed
under one section heading). Delete them and add your own.

## Adding, removing or renaming categories

Categories are plain data — nothing in build.py needs to change. A
category is three things kept in sync by name:

1. An entry in SECTIONS (controls the order; a section with no tools in
   it is simply left off the page).
2. Its heading text in SECTION_LABELS.
3. A color for its tile in TILE_COLORS (any CSS color: `#rrggbb`,
   `rgb(...)`, a named color, ...).

To add a category, e.g. "Audio": add "Audio" to SECTIONS, add
`"Audio": "Audio utilities"` to SECTION_LABELS, and add
`"Audio": "#c792ea"` (pick any color) to TILE_COLORS. Then use `"Audio"`
in any tool's `section` and/or `tiles`.

To remove one, delete it from all three and update any tool that used it.
To rename one, change its text in SECTION_LABELS only — the key tools
reference (and TILE_COLORS) can stay whatever short id you like.

A tool's `tiles` list is independent of its `section`: `tiles` are just
the colored pills shown on its card, so a tool can be filed under one
section heading while carrying tiles for every category it touches (see
example-multi-tool below). Every tag used in `tiles` or `section` must
exist in TILE_COLORS / SECTIONS respectively, or build.py stops with a
config error telling you which tool and tag.
"""

GITHUB_USER = "yourusername"

TITLE = "Utility Browser"
SUBTITLE = (
    "A listing of my GitHub utility repos, grouped by how they're used. "
    "Click a name to see its switches; each tile shows every category a "
    "tool actually touches."
)
FOOTER = f"Generated from github.com/{GITHUB_USER} repositories."

# Category headings, in the order they should appear on the page.
# A section with no tools in it is simply left out of the generated page.
SECTIONS = ["Image", "Video", "File", "Misc"]
SECTION_LABELS = {
    "Image": "Image utilities",
    "Video": "Video utilities",
    "File": "File utilities",
    "Misc": "Miscellaneous",
}

# Tile color legend: category tag -> any CSS color. Used both for the
# legend at the top of the page and for each tool card's tiles. Add,
# remove or recolor entries freely; see "Adding, removing or renaming
# categories" above.
TILE_COLORS = {
    "Video": "#3ddc84",  # green
    "Image": "#ff6b6b",  # red
    "File": "#5aa9ff",   # blue
    "Misc": "#f4c542",   # yellow
}

TOOLS = [
    dict(
        name="example-image-tool",
        section="Image",
        tiles=["Image"],
        private=False,
        desc="EXAMPLE — replace with your own image repo. One or two lines "
             "describing what it does.",
        readme_file="readmes/example-image-tool.md",
        help=r"""usage: example-image-tool.py [options] [files ...]

  -c, --current        Process every image in the current folder
  -r, --recursive       Also process subfolders
  -o DIR, --output     Write results to DIR instead of next to the source
  -d, --dry-run        Show what would happen, change nothing
  -h, --help           Show help

Replace this block with the real usage/switches text for your tool
(close to what its own --help would print).""",
    ),
    dict(
        name="example-video-tool",
        section="Video",
        tiles=["Video"],
        private=False,
        desc="EXAMPLE — replace with your own video repo. One or two lines "
             "describing what it does.",
        readme_file="readmes/example-video-tool.md",
        help=r"""usage: example-video-tool.py [options] [file | -C | -R]

  -C                   All videos in the current folder
  -R                   All videos in this folder and its subfolders
  -F file              A specific file
  -n, --dry-run        Preview only, write nothing
  -h, --help           Show help""",
    ),
    dict(
        name="example-file-tool",
        section="File",
        tiles=["File"],
        private=False,
        desc="EXAMPLE — replace with your own file-management repo. One or "
             "two lines describing what it does.",
        readme_file="readmes/example-file-tool.md",
        help=r"""usage: example-file-tool.py [options] [folder]

  -r, --recursive      Include subfolders
  -d, --dry-run        Show what would happen; change nothing
  -l, --log [FILE]     Write a log file
  -h, --help           Show help""",
    ),
    dict(
        name="example-multi-tool",
        section="Video",
        tiles=["Video", "Image", "Misc"],
        private=True,
        desc="EXAMPLE — a tool that spans several categories (here: video "
             "in, image out, plus a misc side-feature) but is only listed "
             "once, under Video.",
        readme_github=f"{GITHUB_USER}/example-multi-tool",
        help=r"""usage: example-multi-tool.py [options] [file | -C | -R]

A tool like this (e.g. a media converter that also handles images, or a
metadata tool that reports on both images and video) can still be filed
under one section heading while its tiles show every category it touches.

  -C                   All matching files in the current folder
  -R                   Also recurse into subfolders
  -h, --help           Show help

This entry uses readme_github instead of readme_file: on first build it
is fetched with `gh api repos/<owner>/<repo>/readme` and cached under
readmes/example-multi-tool.md. Since that repo doesn't really exist, the
sample build.py run will skip its "View full README" button and print a
warning — replace readme_github with a real "owner/repo" you can read,
or use readme_file instead.""",
    ),
]
