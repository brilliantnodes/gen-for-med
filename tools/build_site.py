#!/usr/bin/env python3
"""Write the five static pages in docs/ from tools/site/*.body.html and one shared header and footer
(tools/site/layout.py), so the notice ("Not medical advice") and the footer ("Built by Brilliant Nodes on GenLayer")
are the same on every page.

    python3 tools/build_site.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "site"))
from layout import FOOT, head  # noqa: E402

PAGES = {"index.html": "Gen for Med: did this finished trial meet its main goal?", "rates.html": "Gen for Med: how often trials met their goal",
         "method.html": "Gen for Med: method", "forecast.html": "Gen for Med: sealed forecast board", "data.html": "Gen for Med: data"}

for page, title in PAGES.items():
    body = (ROOT / "tools" / "site" / page.replace(".html", ".body.html")).read_text()
    html, _, script = body.partition("<!--script-->")
    out = head(page, title) + html + FOOT + script + "</body></html>\n"
    assert "Not medical advice" in out and "Built by Brilliant Nodes on GenLayer" in out
    (ROOT / "docs" / page).write_text(out)
    print("wrote docs/" + page)
