"""Download the public legislation used as the evaluation corpus.

    python scripts/download_mevzuat.py

Official texts of Turkish laws can be freely reproduced (FSEK art. 31).
If a download fails, open the page link printed below, click the PDF button,
and save the file into data/mevzuat/ with the given name.
"""

from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "mevzuat"

LAWS = {
    "4857_is_kanunu.pdf": 4857,
    "6698_kvkk.pdf": 6698,
}

PDF_URL = "https://www.mevzuat.gov.tr/MevzuatMetin/1.5.{no}.pdf"
PAGE_URL = "https://www.mevzuat.gov.tr/mevzuat?MevzuatNo={no}&MevzuatTur=1&MevzuatTertip=5"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    failed = 0
    for name, no in LAWS.items():
        target = OUT / name
        if target.exists():
            print(f"✓ {name} already exists")
            continue
        url = PDF_URL.format(no=no)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
            if not data.startswith(b"%PDF"):
                raise ValueError("response is not a PDF")
            target.write_bytes(data)
            print(f"✓ {name} ({len(data) // 1024} KB)")
        except Exception as err:  # noqa: BLE001
            failed += 1
            print(f"✗ {name}: {err}\n  Download it manually from {PAGE_URL.format(no=no)}\n  and save it as {target}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
