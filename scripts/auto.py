import json
import math
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import unquote, urlsplit

import numpy as np
from build import build
from PIL import Image
from prepare import prepare


def known_folder(key, fallback):
    if os.name == "nt":
        import winreg

        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
            ) as reg:
                return Path(os.path.expandvars(winreg.QueryValueEx(reg, key)[0]))
        except OSError:
            pass
    return Path.home() / fallback


BASE = Path(
    os.getenv("MANHWA_DESTINO") or known_folder("Desktop", "Desktop") / "Manhwa"
)
HERE = Path(__file__).resolve().parent


def node():
    import importlib.metadata

    package = importlib.metadata.distribution("nodejs-wheel-binaries")
    for item in package.files:
        if item.name in ("node.exe", "node"):
            return str(package.locate_file(item))
    raise RuntimeError("Node em falta. Executa INSTALAR.bat.")


def install():
    import imageio_ffmpeg

    print("FFmpeg", imageio_ffmpeg.get_ffmpeg_version())
    print(call("install"))
    (Path(sys.prefix) / "manhwa.ok").write_text("1", encoding="ascii")


SELECT = 'img[src*="/chapter-"][src*="/page-"], .reading-content img, #readerarea img, .page-break img, .chapter-content img, #chapter-reader img'


def call(tool, **params):
    r = subprocess.run(
        [node(), str(HERE / "bridge.mjs"), tool],
        input=params.get("code", ""),
        capture_output=True,
        check=False,
        encoding="utf8",
        timeout=300,
    )
    if r.returncode:
        raise RuntimeError(r.stderr[-300:])
    ans = json.loads(r.stdout)
    if ans.get("error") or ans.get("ok") is False:
        raise RuntimeError(str(ans)[:400])
    return ans


def choose(root):
    pool = []
    files = sorted((root / "02_Candidatos").glob("*.png"))
    for i, p in enumerate(files):
        with Image.open(p) as a:
            w, h = a.size
            if len(files) > 15 and (h / w < 0.59 or h / w > 3.65 or i == 0):
                continue
            v = np.asarray(a.convert("RGB").resize((60, 100)), dtype=float)
            if len(files) > 10 and i >= len(files) - 2:
                # Detect end cards with several full-width, flat-colour banners.
                flat = (v[:, 5:-5].std(axis=1).mean(axis=1) < 17) & (
                    v.mean((1, 2)) < 220
                )
                if flat.sum() > 8 and np.ptp(v[flat].mean(axis=1), axis=0).max() > 65:
                    continue
            g = v.mean(2)
            white = (g > 242).mean()
            color = (v.max(2) - v.min(2)).mean()
            if white > 0.65 or g.std() < 12:
                continue
            thumb = np.asarray(a.convert("L").resize((12, 16)), dtype=float)
            if any(np.abs(x[3] - thumb).mean() < 9 for x in pool):
                continue
            score = (
                g.std() / 70
                + min(color / 75, 1.3)
                - white * 2
                - abs(math.log(h / w / 1.72)) * 0.9
            )
            pool.append((i, score, int(p.stem.split("_")[0]), thumb))
    if not pool:
        raise ValueError("Sem quadros utilizáveis. Consulta as folhas de revisão.")
    if len(files) > 12 and pool[-1][0] == len(files) - 1:
        with Image.open(files[-1]) as last:
            a = np.asarray(last.convert("RGB").resize((160, 220)), float)
            edges = (np.abs(np.diff(a, axis=0)).mean(axis=2) > 28).mean(axis=1)
            if len(pool) > 1 and (edges > 0.66).sum() >= 5:
                pool.pop()
    k = min(19, len(pool))
    best = []
    for group in np.array_split(np.arange(len(pool)), k):
        best.append(max((pool[j] for j in group), key=lambda x: x[1]))
    weights = np.interp(
        np.linspace(0, 1, k), [0, 0.25, 0.5, 0.75, 1], [1.15, 1, 0.65, 1, 1.35]
    )
    times = np.rint(np.cumsum(weights) * 900 / weights.sum()).astype(int)
    return [
        {"id": x[2], "label": f"Quadro_{x[2]:03}_PNG", "frames": int(d)}
        for x, d in zip(best, np.diff(np.r_[0, times]))
    ]


def main():
    print("MANHWA  |  PNG + PDF + DAVINCI RESOLVE  |  SEM IA\n")
    source = (
        input("Cola o link do capítulo, PDF ou pasta e prime Enter: ")
        .strip()
        .strip('"')
    )
    if not source:
        raise ValueError("Falta o capítulo.")
    online = source.startswith(("https://", "http://"))
    if online:
        path = unquote(urlsplit(source).path).strip("/")
        slug = path.split("/")[-1]
        m = re.search(
            r"(?:cap[ií]tulo|chapter|cap|ch)[-_ ]*(\d+(?:[.]\d+)?)$|^(\d+(?:[.]\d+)?)$",
            slug,
            re.IGNORECASE,
        )
        num = (m.group(1) or m.group(2)) if m else "Web"
        title = (slug[: m.start()].strip("-_ ") if m else slug) or path.split("/")[-2:][
            0
        ]
    else:
        p = Path(source).resolve()
        if not (p.is_dir() or (p.is_file() and p.suffix.lower() == ".pdf")):
            raise ValueError("Preciso de uma pasta, PDF ou URL.")
        source = str(p)
        title = p.stem
        num = "Local"
    slug = re.sub(r"[^\w-]+", "-", title).strip("-")[:68] or "Manhwa"
    title = (
        slug.replace("-", " ").title().replace(" Dos ", " dos ").replace(" Da ", " da ")
    )
    if re.fullmatch(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", title, re.IGNORECASE):
        title = "Obra " + title
    chapter = "Capitulo " + num[:20]
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    root = BASE / title / chapter / ("Auto_" + stamp)
    print("Destino:", root)
    try:
        project = call("project_info")["project"]
        print("Projeto:", project)
    except (
        OSError,
        RuntimeError,
        subprocess.SubprocessError,
        ValueError,
        KeyError,
    ) as e:
        print("Resolve indisponível. Vou preparar os ficheiros locais.", e)
        project = ""
    print("[1/4] A obter páginas e preparar PDF")
    args = SimpleNamespace(source=source, out=root, list=False, selector=SELECT)
    try:
        prepare(args)
    except (OSError, ValueError):
        if (
            not online
            or num == "Web"
            or urlsplit(source).hostname == "kitsuneyako.com"
            or any((root / "01_Originais").glob("*.png"))
        ):
            raise
        args.source = f"https://kitsuneyako.com/{slug.lower()}-capitulo-{num.zfill(2)}/"
        print("A tentar fonte alternativa:", args.source)
        root = root.with_name(root.name + "_Kit")
        args.out = root
        prepare(args)
    print("[2/4] A selecionar imagens por contraste, cor, formato e ordem")
    shots = choose(root)
    plan = {
        "project": project,
        "title": title,
        "chapter": chapter,
        "timeline": f"{slug}_CAP{num}_AUTO_{stamp}",
        "shots": shots,
    }
    (root / "plano.json").write_text(
        json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf8"
    )
    print("[3/4] A criar PNGs e procurar música local")
    folders = [known_folder("My Music", "Music"), BASE / "Musicas"]
    if "MANHWA_MUSICAS" in os.environ:
        folders = [
            Path(x) for x in os.environ["MANHWA_MUSICAS"].split(os.pathsep) if x.strip()
        ]
    build(root, plan, [p for p in folders if p.exists()])
    edit = root / "06_Resolve"
    print("Folha de contacto:", edit / "Contacto_01.png")
    if not project:
        print("Sem importação automática. XML disponível em", edit)
        print("Abre o projeto e ativa Workspace > Scripts > resolve_free_mcp.")
        return
    print("[4/4] A importar a nova timeline no Resolve. Mantém o projeto aberto.")
    result = call(
        "run_lua",
        code=(edit / "Importar.lua").read_text(encoding="utf8"),
    )
    (edit / "Resultado.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf8"
    )
    print(result)
    if not result.get("saved"):
        raise ValueError("Verifica a gravação do projeto.")
    print("Concluído. Timeline:", plan["timeline"])


if __name__ == "__main__":
    try:
        install() if sys.argv[1:] == ["--install"] else main()
    except (
        OSError,
        ValueError,
        RuntimeError,
        subprocess.SubprocessError,
        KeyError,
    ) as e:
        print("Processo incompleto:", e)
        sys.exit(1)
