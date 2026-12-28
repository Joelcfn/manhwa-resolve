"""Local smoke test using only generated geometric images."""

import json
import tempfile
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree as ET

from build import build
from PIL import Image, ImageDraw
from prepare import prepare

with tempfile.TemporaryDirectory() as work:
    src = Path(work) / "source"
    src.mkdir()
    img = Image.new("RGB", (320, 1200), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((15, 100, 305, 400), fill="red")
    d.rectangle((30, 700, 290, 1100), fill="blue")
    img.save(src / "1.png")
    root = Path(work) / "chapter"
    prepare(SimpleNamespace(source=str(src), out=root, list=False))
    plan = {
        "project": "Demo",
        "title": "Demo",
        "chapter": "01",
        "timeline": "Demo_v1",
        "shots": [
            {"id": 1, "label": "Red", "frames": 300},
            {"id": 2, "label": "Blue", "frames": 600},
        ],
    }
    build(root, plan, [str(src)])
    doc = ET.parse(root / "06_Resolve/Timeline.xml")
    assert [int(n.text) for n in doc.findall(".//clipitem/end")] == [300, 900]
    assert all(n.text.endswith(".png") for n in doc.findall(".//pathurl"))
    assert not list(root.rglob("*.mp4")) and not list(root.rglob("*.wav"))
    assert json.loads((root / "05_Musicas/analise.json").read_text()) == []
    assert (root / "06_Resolve/Importar.lua").is_file()
    assert len(list(root.glob("04_Verticais/*.png"))) == 2
    print("OK")
