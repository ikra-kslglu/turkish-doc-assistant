import importlib.util
from pathlib import Path

from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "make_demo_gif.py"


def _load_script():
    spec = importlib.util.spec_from_file_location("make_demo_gif", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_assemble_gif_merges_duplicates_and_resizes(tmp_path):
    mod = _load_script()
    red, blue = Image.new("RGB", (1280, 800), "red"), Image.new("RGB", (1280, 800), "blue")
    frames = [(red, 100), (red.copy(), 200), (blue, 300)]  # first two identical
    out = mod.assemble_gif(frames, tmp_path / "demo.gif", width=640)
    gif = Image.open(out)
    assert gif.n_frames == 2
    assert gif.size == (640, 400)
    assert gif.info["duration"] == 300  # 100 + 200 merged
