# example-video-tool

*Placeholder content for the Utility Browser Free template — replace with
your own repo's real README.*

A small command-line utility that processes video files with ffmpeg: trim,
extract frames, convert, whatever your real tool does.

## Usage

```
example-video-tool.py [options] [file | -C | -R]
```

| Switch | Meaning |
|---|---|
| `-C` | All videos in the current folder |
| `-R` | All videos in this folder and its subfolders |
| `-F file` | A specific file |
| `-n`, `--dry-run` | Preview only, write nothing |
| `-h`, `--help` | Show help |

## Requirements

- Python 3.8+
- `ffmpeg` / `ffprobe` on `PATH`
