"""Record docs/demo.gif from the real Gradio app.

    pip install playwright
    python scripts/make_demo_gif.py

The script starts the app (unless one is already running at --url), opens it in
Microsoft Edge or Chrome via Playwright (no extra browser download needed),
types each question, waits for the answer and stitches the screenshots into a GIF.
Settings such as LLM_PROVIDER / INDEX_DIR come from the environment or .env.
"""

from __future__ import annotations

import argparse
import io
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

DEFAULT_QUESTIONS = [
    "Fazla mesai yaparsam ücretim nasıl hesaplanır?",
    "Hakkımda hangi verilerin tutulduğunu şirketten öğrenebilir miyim?",
    "2026 yılında asgari ücret ne kadar?",  # not in the documents -> should refuse
]


# ------------------------------------------------------------------ GIF assembly
def assemble_gif(frames: list[tuple[Image.Image, int]], out: Path, width: int = 960, colors: int = 128) -> Path:
    """Merge consecutive identical frames (adding up their durations), resize and save."""
    merged: list[list] = []
    for img, ms in frames:
        img = img.convert("RGB")
        if merged and merged[-1][0].tobytes() == img.tobytes():
            merged[-1][1] += ms
        else:
            merged.append([img, ms])
    images = []
    for img, _ in merged:
        if img.width > width:
            img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
        images.append(img.quantize(colors=colors, method=Image.Quantize.MEDIANCUT))
    out.parent.mkdir(parents=True, exist_ok=True)
    images[0].save(out, save_all=True, append_images=images[1:], duration=[ms for _, ms in merged],
                   loop=0, optimize=True)
    return out


# ------------------------------------------------------------------ app handling
def is_up(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=2):
            return True
    except Exception:  # noqa: BLE001
        return False


def start_app(url: str, timeout_s: int = 180) -> subprocess.Popen | None:
    if is_up(url):
        print(f"Using the app already running at {url}")
        return None
    print("Starting the app…")
    proc = subprocess.Popen([sys.executable, str(ROOT / "app" / "gradio_app.py")], cwd=ROOT, env=os.environ.copy())
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if is_up(url):
            return proc
        if proc.poll() is not None:
            raise SystemExit("The app exited during startup; run `python app/gradio_app.py` to see the error.")
        time.sleep(1)
    proc.terminate()
    raise SystemExit(f"The app did not come up at {url} within {timeout_s}s.")


# --------------------------------------------------------------------- recording
def launch_browser(p, headed: bool):
    for channel in ("msedge", "chrome", None):  # installed Edge/Chrome first, then Playwright's own Chromium
        try:
            return p.chromium.launch(channel=channel, headless=not headed) if channel else p.chromium.launch(
                headless=not headed)
        except Exception as err:  # noqa: BLE001
            last = err
    raise SystemExit(f"Could not start a browser ({last}). Try: python -m playwright install chromium")


def shot(page) -> Image.Image:
    return Image.open(io.BytesIO(page.screenshot()))


def record(url: str, questions: list[str], viewport: tuple[int, int], headed: bool,
           answer_timeout_s: int) -> list[tuple[Image.Image, int]]:
    from playwright.sync_api import sync_playwright

    frames: list[tuple[Image.Image, int]] = []
    with sync_playwright() as p:
        browser = launch_browser(p, headed)
        page = browser.new_page(viewport={"width": viewport[0], "height": viewport[1]}, locale="tr-TR")
        for n, question in enumerate(questions, 1):
            print(f"[{n}/{len(questions)}] {question}")
            page.goto(url, wait_until="load")
            box = page.get_by_role("textbox").last
            box.wait_for(state="visible", timeout=30_000)
            time.sleep(1.5)  # let Gradio finish rendering
            box.click()
            frames.append((shot(page), 900))

            # type in small steps so the GIF shows the question being written
            step = max(2, len(question) // 10)
            for i in range(step, len(question) + step, step):
                box.fill(question[: min(i, len(question))])
                frames.append((shot(page), 90))
            frames.append((shot(page), 500))
            box.press("Enter")

            # capture until the screen stops changing (answer fully rendered)
            start, last_bytes, stable = time.time(), None, 0
            while time.time() - start < answer_timeout_s:
                time.sleep(0.5)
                img = shot(page)
                frames.append((img, 500))
                stable = stable + 1 if img.tobytes() == last_bytes else 0
                last_bytes = img.tobytes()
                if stable >= 4 and time.time() - start > 3:
                    break
            frames.append((frames[-1][0], 4000))  # hold the answer
        browser.close()
    return frames


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default="http://127.0.0.1:7860")
    ap.add_argument("--questions", nargs="+", default=DEFAULT_QUESTIONS)
    ap.add_argument("--viewport", default="1280x800", help="browser size, e.g. 1280x800")
    ap.add_argument("--width", type=int, default=960, help="GIF width in pixels")
    ap.add_argument("--headed", action="store_true", help="show the browser window while recording")
    ap.add_argument("--answer-timeout", type=int, default=90)
    ap.add_argument("--out", default="docs/demo.gif")
    args = ap.parse_args(argv)

    try:
        import playwright  # noqa: F401
    except ImportError:
        raise SystemExit("Playwright is missing: pip install playwright") from None

    vw, vh = (int(v) for v in args.viewport.lower().split("x"))
    proc = start_app(args.url)
    try:
        frames = record(args.url, args.questions, (vw, vh), args.headed, args.answer_timeout)
    finally:
        if proc:
            proc.terminate()
    out = assemble_gif(frames, ROOT / args.out if not Path(args.out).is_absolute() else Path(args.out), args.width)
    print(f"saved {out} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
