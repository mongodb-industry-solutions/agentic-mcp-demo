#
# Copyright (c) 2026 MongoDB Inc.
# Author: Benjamin Lorenz <benjamin.lorenz@mongodb.com>
#

"""
Draw the Solutions Library's diagrams as SVG into web/help_img/, next to the
help page's PNGs (same generators as render.py, 960x540):

    pip install pymupdf
    python tools/diagrams/svg.py [--base http://localhost:8190]

  fleet-architecture.svg      architecture.html        data in and out of the operational data layer (robotaxis)
  green-data-layer.svg        green-architecture.html  the same for the night shift's energy savings
  green-night-incident.svg    night.py                 the transit alert, the lesson, the night's events and power
  green-cell-sleep-query.svg  green.py                 what Atlas reads to answer "Can this cell sleep?"
  reference-architecture.svg  reference.py             the Solutions Library item's reference architecture

Chrome prints each diagram to a one-page vector PDF, and PyMuPDF turns the
page into SVG with the text as outlines, so the fonts need not be installed
where the SVG is shown. PyMuPDF is only needed here, so it is not in
requirements.txt. The night's power curve comes from a running network map
(--base), as in render.py. Re-run after a change to the scenarios' data.
"""

import argparse
import asyncio
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pymupdf

from render import CHROME, HERE, OUT, night_power

PRINT = ("<style>@page{size:960px 540px;margin:0}"
         "html,body{-webkit-print-color-adjust:exact;print-color-adjust:exact}</style>")


def svg(html: Path, name: str, profile: str) -> None:
    page = html.with_name(html.stem + ".print.html")
    page.write_text(html.read_text().replace("</head>", PRINT + "</head>", 1))
    pdf = html.with_suffix(".pdf")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={profile}", "--no-pdf-header-footer",
                    "--virtual-time-budget=4000", f"--print-to-pdf={pdf}", page.as_uri()],
                   check=True, capture_output=True, timeout=90)
    doc = pymupdf.open(pdf)
    if doc.page_count != 1:
        sys.exit(f"{name}: printed to {doc.page_count} pages, expected one")
    dst = OUT / f"{name}.svg"
    dst.write_text(doc[0].get_svg_image(text_as_path=True))
    print("drew", dst.relative_to(HERE.parents[1]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8190", help="a running network map, for the night's power curve")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        profile = str(tmp / "chrome")
        for name, src in [("fleet-architecture", "architecture.html"), ("green-data-layer", "green-architecture.html")]:
            html = tmp / src
            html.write_text((HERE / src).read_text())
            svg(html, name, profile)
        html = tmp / "green-cell-sleep-query.html"
        subprocess.run([sys.executable, str(HERE / "green.py"), str(html)], check=True)
        svg(html, "green-cell-sleep-query", profile)
        html = tmp / "reference-architecture.html"
        subprocess.run([sys.executable, str(HERE / "reference.py"), str(html)], check=True)
        svg(html, "reference-architecture", profile)
        power = tmp / "power.json"
        power.write_text(json.dumps(asyncio.run(night_power(args.base, str(tmp / "chrome-cdp")))))
        html = tmp / "green-night-incident.html"
        subprocess.run([sys.executable, str(HERE / "night.py"), str(html), str(power)], check=True)
        svg(html, "green-night-incident", profile)


if __name__ == "__main__":
    main()
