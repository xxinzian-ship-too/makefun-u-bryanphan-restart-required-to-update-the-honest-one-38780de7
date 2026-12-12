#!/usr/bin/env python3
"""Honest restart-popup entry, one line.

The popup line is validated up front; only a passing line is written
to entry.txt in $MAKEFUN_OUTPUT_DIR (or /output). Standard library
only and fully deterministic.
"""
import os
import sys
from pathlib import Path

POPUP = "Restart required to update. Honestly? It could wait until Monday, but no: surrender your 40 unsaved tabs and that half-written email now, or we'll ask again in 4 minutes."
LIMIT_CHARS = 199
# A failing line exits before any file is created.


def validate_popup(text):
    """Return a complaint string, or None for a shippable line."""
    if text.strip() == "":
        return "popup text is empty"
    if "\n" in text or "\r" in text:
        return "popup text broke across lines"
    if len(text) > LIMIT_CHARS:
        return f"popup text has {len(text)} chars, cap {LIMIT_CHARS}"
    return None


def dump_entry(text, directory):
    """Atomically place text into directory/entry.txt and verify."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    final_path = directory / "entry.txt"
    partial_path = directory / ".entry-partial"
    data = text + "\n"
    try:
        partial_path.write_text(data, encoding="utf-8", newline="\n")
        partial_path.chmod(0o644)
        partial_path.replace(final_path)
    except OSError as error:
        print(f"cannot write {final_path}: {error}", file=sys.stderr)
        partial_path.unlink(missing_ok=True)
        return 1
    if final_path.read_text(encoding="utf-8", newline="\n") != data:
        print(f"verification failed for {final_path}", file=sys.stderr)
        return 1
    print(f"entry.txt written, {len(text)} characters")
    return 0


def launch():
    complaint = validate_popup(POPUP)
    if complaint is not None:
        print(complaint, file=sys.stderr)
        return 1
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return dump_entry(POPUP, output_dir)


if __name__ == "__main__":
    raise SystemExit(launch())
