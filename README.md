# chrome-screenshot

Enables Claude Code to visually inspect what is currently open in Chrome by taking a screenshot of the active Chrome window.

## Claude Code

To see what is currently open in the user's Chrome browser, run `python screenshot.py` from the tool's location, then read the saved image file — the path is printed to stdout.

To make this available to all Claude Code sessions, add the following to your root `~/.claude/CLAUDE.md` (adjust the path to where this tool is located):

> To take a screenshot of the current Chrome window, run: `python C:\path\to\chrome-screenshot\screenshot.py` — the saved file path is printed to stdout.

## Setup

```bash
pip install pywin32 Pillow psutil
```

## Usage

```bash
# Capture first Chrome window (auto-named with timestamp)
python screenshot.py

# Specify output file
python screenshot.py -o my_capture.png

# List all Chrome windows
python screenshot.py --list

# Capture a specific window by index
python screenshot.py --window-index 1
```

The saved file path is printed to stdout.

## Notes

- DevTools windows are ignored when multiple Chrome windows are open.
- Auto-named screenshots (`chrome_<timestamp>.png`) are housekept — only the last 10 are kept.
- Manually named files (via `-o`) are never deleted.
