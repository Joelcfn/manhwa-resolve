"""Build the still-only Resolve interchange. Music is attached separately."""

import argparse
import hashlib
import json
import shutil
import subprocess
import wave
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps
from prepare import sheet


def add(parent, name, value=None, **attrs):
    child = ET.SubElement(parent, name, **attrs)
    if value is not None:
        child.text = str(value)
    return child


def rate(node):
    r = add(node, "rate")
    add(r, "timebase", 30)
    add(r, "ntsc", "FALSE")


def size(node):
    rate(node)
    add(node, "width", 1080)
    add(node, "height", 1920)
    add(node, "pixelaspectratio", "square")


def interchange(paths, frames, title, out):
    xml = ET.Element("xmeml", version="5")
    seq = add(xml, "sequence")
    add(seq, "name", title)
    add(seq, "duration", sum(frames))
    rate(seq)
    video = add(add(seq, "media"), "video")
    size(add(add(video, "format"), "samplecharacteristics"))
    track = add(video, "track")
    pos = 0
    for i, (p, dur) in enumerate(zip(paths, frames)):
        c = add(track, "clipitem", id=f"clip-{i}")
        add(c, "name", p.name)
        rate(c)
        for k, v in [
            ("duration", 900),
            ("start", pos),
            ("end", pos + dur),
            ("in", 0),
            ("out", dur),
        ]:
            add(c, k, v)
        f = add(c, "file", id=f"file-{i}")
        add(f, "name", p.name)
        add(f, "pathurl", p.as_uri())
        rate(f)
        add(f, "duration", 900)
        add(c, "stillframe", "TRUE")
        add(f, "stillframe", "TRUE")
        size(add(add(add(f, "media"), "video"), "samplecharacteristics"))
        pos += dur
    ET.indent(xml)
    ET.ElementTree(xml).write(out, encoding="utf-8", xml_declaration=True)


def music(folders, out):
    opts = []
    try:
        from imageio_ffmpeg import get_ffmpeg_exe

        ffmpeg = get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return []
    found = set()
    for folder in folders:
        root = Path(folder).expanduser().resolve()
        for p in [root] if root.is_file() else root.rglob("*"):
            if (
                p.suffix.lower()
                not in {".mp3", ".m4a", ".wav", ".flac", ".ogg", ".aac"}
                or p in found
            ):
                continue
            found.add(p)
            try:
                data = subprocess.check_output(
                    [
                        ffmpeg,
                        "-nostdin",
                        "-v",
                        "error",
                        "-i",
                        str(p),
                        "-t",
                        "180",
                        "-ac",
                        "1",
                        "-ar",
                        "8000",
                        "-f",
                        "f32le",
                        "-",
                    ],
                    timeout=30,
                    stderr=subprocess.DEVNULL,
                )
            except (subprocess.SubprocessError, OSError):
                continue
            x = np.frombuffer(data, np.float32)
            if len(x) < 240000 or not np.isfinite(x).all():
                continue
            a = x[: len(x) // 80 * 80].reshape(-1, 80)
            e = np.sqrt((a * a).mean(1))
            bass = abs(a.mean(1))
            if e.mean() < 0.002 or e.std() < 0.001:
                continue
            onset = np.maximum(0, np.diff(e + bass))
            onset -= onset.mean()
            lag = max(range(36, 81), key=lambda k: onset[k:] @ onset[:-k])
            v = e + bass

            def score(i, v=v, bass=bass):
                return float(
                    v[i : i + 200].mean()
                    - v[i - 200 : i].mean()
                    + v[i : i + 1700].mean()
                    + bass[i : i + 40].max() * 0.3
                )

            j = max(range(1300, len(e) - 1699, 5), key=score)
            opts.append((score(j), p, (j - 1300) / 100, round(6000 / lag)))
    result = []
    for score, p, start, bpm in sorted(opts, reverse=True):
        target = out / f"{len(result) + 1:02}_musica.wav"
        try:
            subprocess.run(
                [
                    ffmpeg,
                    "-nostdin",
                    "-v",
                    "error",
                    "-y",
                    "-ss",
                    str(start),
                    "-i",
                    str(p),
                    "-t",
                    "30",
                    "-ac",
                    "2",
                    "-ar",
                    "48000",
                    "-af",
                    "afade=t=out:st=29.5:d=0.5,volume=-5dB",
                    str(target),
                ],
                check=True,
                timeout=40,
            )
            with wave.open(str(target)) as wav:
                if wav.getnframes() != 1440000:
                    target.unlink()
                    continue
        except (OSError, subprocess.SubprocessError, wave.Error):
            target.unlink(missing_ok=True)
            continue
        result.append(
            {
                "file": str(target),
                "source": str(p),
                "start": start,
                "bpm": bpm,
                "score": score,
            }
        )
        if len(result) == 5:
            break
    return result


def build(root, plan, folders):
    root = root.resolve()
    rows = plan["shots"]
    frames = [r["frames"] for r in rows]
    if not rows or any(type(d) != int or d <= 0 for d in frames) or sum(frames) != 900:
        raise ValueError("Usar durações inteiras positivas com soma 900")
    cuts, vertical, audio, edit = [
        root / n for n in ("03_Recortes", "04_Verticais", "05_Musicas", "06_Resolve")
    ]
    if any(p.exists() for p in (cuts, vertical, audio, edit)):
        raise FileExistsError("Usar uma nova pasta de versão")
    for p in (cuts, vertical, audio, edit):
        p.mkdir()
    seen = set()
    files = []
    for i, row in enumerate(rows, 1):
        p = root / "02_Candidatos" / f"{int(row['id']):03}_quadro.png"
        a = Image.open(p).convert("RGB")
        if "box" in row:
            x, y, r, b = row["box"]
            if not (0 <= x < r <= a.width and 0 <= y < b <= a.height):
                raise ValueError(row)
            a = a.crop(row["box"])
        digest = hashlib.sha256(a.tobytes()).digest()
        if digest in seen:
            raise ValueError(f"Plano duplicado {i}")
        seen.add(digest)
        name = (
            f"{i:02}_"
            + "".join(c for c in row["label"] if c.isalnum() or c in "-_")[:48]
            + ".png"
        )
        a.save(cuts / name)
        bg = (
            ImageOps.fit(a, (54, 96))
            .filter(ImageFilter.GaussianBlur(7))
            .resize((1080, 1920))
        )
        bg = Image.blend(bg, Image.new("RGB", bg.size, "#080d19"), 0.74)
        fg = ImageOps.contain(a, (1080, 1870), Image.Resampling.LANCZOS)
        bg.paste(fg, ((1080 - fg.width) // 2, (1920 - fg.height) // 2))
        bg.save(vertical / name, compress_level=2)
        for f in (cuts / name, vertical / name):
            with Image.open(f) as check:
                check.verify()
        files.append(vertical / name)
    sheet(sorted(cuts.glob("*.png")), edit / "Contacto")
    interchange(files, frames, plan["timeline"], edit / "Timeline.xml")
    songs = music(folders, audio)
    (audio / "analise.json").write_text(
        json.dumps(songs, indent=2, ensure_ascii=False), encoding="utf8"
    )
    config = {
        "project": plan["project"],
        "title": plan["title"],
        "chapter": plan["chapter"],
        "timeline": plan["timeline"],
        "xml": (edit / "Timeline.xml").as_posix(),
        "frames": frames,
    }
    for k, path, mask in [
        ("orig", root / "01_Originais", "*.png"),
        ("cuts", cuts, "*.png"),
        ("vertical", vertical, "*.png"),
        ("audio", audio, "*.wav"),
    ]:
        config[k] = [p.as_posix() for p in sorted(path.glob(mask))]

    def lua(v):
        if isinstance(v, list):
            return "{" + ",".join(map(lua, v)) + "}"
        if isinstance(v, str) and any(ord(c) < 32 for c in v):
            raise ValueError("Carácter inválido no nome")
        return json.dumps(v, ensure_ascii=False)

    head = "local cfg={" + ",".join(k + "=" + lua(v) for k, v in config.items()) + "}\n"
    (edit / "Importar.lua").write_text(
        head + Path(__file__).with_name("resolve.lua").read_text(encoding="utf8"),
        encoding="utf8",
    )
    print(len(files), "PNG,", len(songs), "WAV", edit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--music", nargs="*", default=[])
    args = parser.parse_args()
    build(args.root, json.loads(args.plan.read_text(encoding="utf-8-sig")), args.music)
