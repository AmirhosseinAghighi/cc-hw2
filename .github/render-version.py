"""Stamp a disposable copy of the site before uploading it to Pages."""

from html import escape
import os
from pathlib import Path

page = Path("part2/site/index.html")
html = page.read_text(encoding="utf-8")
if html.count("__VERSION__") != 1:
    raise SystemExit("Expected one __VERSION__ placeholder")
page.write_text(html.replace("__VERSION__", escape(os.environ["VERSION"])), encoding="utf-8")
