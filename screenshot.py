#!/usr/bin/env python3
"""
chrome-screenshot: Find an open Chrome window and take a screenshot.
Usage: python screenshot.py [--output <file>] [--list] [--window-index <n>]
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path

import win32gui
import win32con
import win32process
import psutil
from PIL import ImageGrab


def find_chrome_windows():
    """Return a list of (hwnd, title) for all visible Chrome windows."""
    chrome_windows = []

    def enum_callback(hwnd, _):
        if not win32gui.IsWindowVisible(hwnd):
            return
        title = win32gui.GetWindowText(hwnd)
        if not title:
            return
        class_name = win32gui.GetClassName(hwnd)
        if class_name != "Chrome_WidgetWin_1":
            return
        try:
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            proc = psutil.Process(pid)
            if proc.name().lower() != "chrome.exe":
                return
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return
        chrome_windows.append((hwnd, title))

    win32gui.EnumWindows(enum_callback, None)
    return chrome_windows


def get_window_rect(hwnd):
    """Return (left, top, right, bottom) for a window, using the visible client area."""
    rect = win32gui.GetWindowRect(hwnd)
    return rect


def screenshot_window(hwnd):
    """Take a screenshot of the given window and return a PIL Image."""
    # Bring window to foreground to ensure it's not fully obscured
    try:
        win32gui.SetForegroundWindow(hwnd)
    except Exception:
        pass

    left, top, right, bottom = get_window_rect(hwnd)
    if right <= left or bottom <= top:
        raise ValueError("Window has invalid dimensions.")

    img = ImageGrab.grab(bbox=(left, top, right, bottom))
    return img


def main():
    parser = argparse.ArgumentParser(
        description="Take a screenshot of an open Chrome window."
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Output file path (default: chrome_<timestamp>.png in current directory)",
    )
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List all found Chrome windows and exit.",
    )
    parser.add_argument(
        "--window-index", "-n",
        type=int,
        default=0,
        help="Index of Chrome window to capture if multiple are open (default: 0 = first found)",
    )
    args = parser.parse_args()

    windows = find_chrome_windows()

    if not windows:
        print("No Chrome windows found. Make sure Chrome is open.", file=sys.stderr)
        sys.exit(1)

    if len(windows) > 1:
        filtered = [(hwnd, title) for hwnd, title in windows if title != "DevTools"]
        if filtered:
            windows = filtered

    if args.list:
        print(f"Found {len(windows)} Chrome window(s):")
        for i, (hwnd, title) in enumerate(windows):
            safe_title = title.encode("ascii", errors="replace").decode("ascii")
            print(f"  [{i}] {safe_title}  (hwnd={hwnd})")
        return

    if args.window_index >= len(windows):
        print(
            f"Window index {args.window_index} out of range "
            f"({len(windows)} window(s) found). Use --list to see available windows.",
            file=sys.stderr,
        )
        sys.exit(1)

    hwnd, title = windows[args.window_index]

    output_path = args.output
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"chrome_{timestamp}.png"

    safe_title = title.encode("ascii", errors="replace").decode("ascii")
    print(f"Capturing: {safe_title}")
    img = screenshot_window(hwnd)
    img.save(output_path)
    print(f"Saved to: {Path(output_path).resolve()}")

    # Keep only the last 10 auto-named screenshots
    output_dir = Path(output_path).parent
    auto_shots = sorted(output_dir.glob("chrome_*.png"))
    for old in auto_shots[:-10]:
        old.unlink()


if __name__ == "__main__":
    main()
