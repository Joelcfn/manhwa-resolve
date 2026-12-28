"""Prepare the chapter and a review sheet. Coordinates are in original pixels."""

import argparse
import hashlib
import itertools
import json
import re
from io import BytesIO
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import numpy as np
import pymupdf
import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageOps


def fetch(url, ref=None):
    if urlsplit(url).scheme not in ("http", "https"):
        raise ValueError(url)
    headers = {"User-Agent": "Mozilla/5.0"}
    if ref:
        headers["Referer"] = ref
    response = requests.get(url, headers=headers, timeout=40)
    response.raise_for_status()
    return response


def sources(args):
    local = (
        Path(args.source)
        if not args.source.startswith(("https://", "http://"))
        else None
    )
    if local and local.is_dir():

        def key(p):
            return [
                int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", p.name)
            ]

        for p in sorted(local.iterdir(), key=key):
            if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                yield Image.open(p)
    elif local and local.suffix.lower() == ".pdf":
        with pymupdf.open(local) as book:
            for page in book:
                pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
                yield Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    else:
        response = fetch(args.source)
        html = BeautifulSoup(response.content, "html.parser")
        print(response.url, html.title.get_text() if html.title else "")
        urls = []
        for tag in html.select(args.selector):
            src = next(
                (
                    tag.get(k)
                    for k in ("data-src", "data-lazy-src", "data-original", "src")
                    if tag.get(k)
                ),
                None,
            )
            if src and not src.startswith("data:"):
                urls.append(urljoin(response.url, src.strip()))
        if args.list:
            print(*urls, sep="\n")
            return
        for url in dict.fromkeys(urls):
            yield Image.open(BytesIO(fetch(url, response.url).content))


def sheet(files, out):
    for start in range(0, len(files), 40):
        chunk = files[start : start + 40]
        board = Image.new("RGB", (1000, 320 * ((len(chunk) + 4) // 5)), "#131927")
        for i, p in enumerate(chunk):
            a = Image.open(p)
            a.thumbnail((192, 288))
            x, y = i % 5 * 200, i // 5 * 320
            board.paste(a, (x + 100 - a.width // 2, y + 24))
            ImageDraw.Draw(board).text((x + 8, y + 5), p.stem, fill="#ffe4ae")
        board.save(out.parent / (out.name + f"_{start // 40 + 1:02}.png"))


def prepare(args):
    if args.list:
        list(sources(args))
        return
    root = Path(args.out).resolve()
    root.mkdir(parents=True, exist_ok=False)
    orig = root / "01_Originais"
    cand = root / "02_Candidatos"
    orig.mkdir()
    cand.mkdir()
    pdf = pymupdf.open()
    seen = set()
    spans = []
    total = 0
    width = None
    for i, img in enumerate(sources(args), 1):
        print("Página", i, flush=True)
        a = ImageOps.exif_transpose(img).convert("RGB")
        if width and a.width != width:
            raise ValueError(
                "Larguras diferentes. Verificar a fonte e normalizar cópias antes de repetir."
            )
        width = a.width
        digest = hashlib.sha256(a.tobytes()).digest()
        if digest in seen:
            raise ValueError(f"Página repetida {i}. Verifica a fonte.")
        seen.add(digest)
        a.save(orig / f"{i:03}_pagina_{digest.hex()[:8]}_orig.png", compress_level=2)
        v = np.asarray(a.resize((64, a.height))).astype(float)
        active = np.where((v.std((1, 2)) > 6) | (v.mean((1, 2)) < 235))[0]
        if len(active):
            for run in np.split(
                active, np.where(np.diff(active) > max(20, width // 10))[0] + 1
            ):
                y, z = total + int(run[0]), total + int(run[-1]) + 1
                if spans and y - spans[-1][1] < width // 10:
                    spans[-1][1] = z
                else:
                    spans.append([y, z])
        total += a.height
        y = 0
        while y < a.height:
            z = min(y + int(width * 2.5), a.height)
            if z < a.height:
                lo = y + int(width * 1.35)
                gaps = np.where(v[lo:z].min((1, 2)) > 247)[0]
                if len(gaps):
                    z = lo + int(gaps[-1]) + 1
            buf = BytesIO()
            a.crop((0, y, width, z)).save(buf, "JPEG", quality=95, subsampling=0)
            pg = pdf.new_page(width=width / 2, height=(z - y) / 2)
            pg.insert_image(pg.rect, stream=buf.getvalue())
            y = z
    if not seen:
        raise ValueError(
            "Sem páginas. Confirmar o URL, o seletor ou usar uma pasta local."
        )
    pdf.save(root / "Capitulo.pdf")
    pdf.close()
    with pymupdf.open(root / "Capitulo.pdf") as check:
        for page in check:
            page.get_pixmap(matrix=pymupdf.Matrix(0.1, 0.1))
    files = []
    index = {}
    pages = sorted(orig.glob("*.png"))
    from functools import lru_cache

    @lru_cache(maxsize=2)
    def load(page):
        with Image.open(page) as im:
            return im.convert("RGB")

    boundaries = [0]
    for page in pages:
        with Image.open(page) as im:
            boundaries.append(boundaries[-1] + im.height)
    if len(spans) < 4 and len(pages) > 3:
        spans = list(itertools.pairwise(boundaries))
    for j, (y, z) in enumerate(spans, 1):
        if z - y < width * 0.14:
            continue
        p = cand / f"{j:03}_quadro.png"
        out = Image.new("RGB", (width, z - y))
        for page, start, end in zip(pages, boundaries, boundaries[1:]):
            if start < z and end > y:
                out.paste(
                    load(page).crop((0, max(y - start, 0), width, min(end, z) - start)),
                    (0, max(start - y, 0)),
                )
        out.save(p, compress_level=2)
        files.append(p)
        index[str(j)] = [y, z]
    (root / "indice.json").write_text(json.dumps(index), encoding="utf8")
    (root / "fonte.txt").write_text(args.source, encoding="utf8")
    sheet(files, root / "Revisao")
    print(len(seen), "originais,", len(files), "candidatos", root)


def crop(pages, y, z):
    width = Image.open(pages[0]).width
    out = Image.new("RGB", (width, z - y))
    offset = 0
    for p in pages:
        with Image.open(p) as a:
            if offset < z and y < offset + a.height:
                out.paste(
                    a.crop((0, max(0, y - offset), width, min(a.height, z - offset))),
                    (0, max(0, offset - y)),
                )
            offset += a.height
            if offset >= z:
                return out
    raise ValueError("Recorte fora da imagem")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("out")
    ap.add_argument(
        "--selector",
        default='img[src*="/chapter-"][src*="/page-"], .reading-content img, #readerarea img, .page-break img',
    )
    ap.add_argument("--list", action="store_true")
    prepare(ap.parse_args())
