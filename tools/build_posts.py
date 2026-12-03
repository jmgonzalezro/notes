#!/usr/bin/env python3
"""Transforma los artículos con `publish: true` al formato de la web personal.

Uso:
    build_posts.py [--out DIR] [--sync DIR]

- Lee `articulos/*.md` con `publish: true` y genera un post por artículo en
  `--out` (por defecto `dist/`) con:
    * frontmatter: title, date, subtitle (si existe) y `source: notes`
      (marca de procedencia; la web ignora la clave extra).
    * enlaces resueltos contra el cuaderno:
        - `[[articulo-publicado]]`      -> enlace real a /posts/Titulo
        - `[[nota-interna]]` (sin publicar) -> solo texto (alias o título)
        - enlaces markdown a notas internos -> misma conversión
      Los bloques de código y el texto entre `comillas invertidas` se
      tocan literalmente (para que los ejemplos sigan mostrándose como tal).
    * elimina el H1 inicial del cuerpo si es idéntico al título (la
      plantilla de la web ya lo pinta desde el frontmatter).
- `--sync DIR` copia los posts generados a DIR (p. ej. la carpeta
  `posts/` de personal_site) y borra de DIR los posts con `source: notes`
  que ya no se publiquen. Los posts escritos a mano nunca se tocan.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("Falta PyYAML: pip install pyyaml")

NOTEBOOK = Path(__file__).resolve().parent.parent
NOTE_DIRS = ("articulos", "notas", "diario")

WIKI_RE = re.compile(r"\[\[([^\[\]|]+)(?:\|([^\[\]]+))?\]\]")
MD_RE = re.compile(r"(?<!!)\[([^\[\]]+)\]\(([^)\s]+)\)")
FENCE_RE = re.compile(r"^\s*(```|~~~)")


# ------------------------------------------------------------------ utilidades
def truthy(value) -> bool:
    return value is True or (isinstance(value, str) and value.lower() == "true")


def sanitize(title: str) -> str:
    """Nombre de archivo de post: sin caracteres hostiles, espacios -> _."""
    s = re.sub(r'[\\/:*?"<>|#\[\]]', "", title)
    s = re.sub(r"\s+", "_", s.strip())
    s = s.strip("._")
    return s or "sin-titulo"


def split_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    m = re.match(r"^---[ \t]*\n(.*?)\n---[ \t]*\n?", text, re.S)
    if not m:
        return {}, text
    try:
        meta = yaml.safe_load(m.group(1))
    except yaml.YAMLError:
        meta = None
    return (meta if isinstance(meta, dict) else {}), text[m.end():]


def as_date_str(value):
    if isinstance(value, datetime):
        value = value.date()
    return value.isoformat() if isinstance(value, date) else value


# ------------------------------------------------------------------ índice
def build_index(root: Path) -> dict[str, dict]:
    """Mapa de todas las notas del cuaderno para resolver enlaces.

    Claves en minúscula: ruta con/sin .md, nombre de archivo y título.
    Articulos/ se indexa primero para que gane en empates de nombre.
    """
    index: dict[str, dict] = {}

    def add(keys, note):
        for key in keys:
            if key:
                index.setdefault(key, note)

    for dirname in NOTE_DIRS:
        base = root / dirname
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.md")):
            meta, _ = split_frontmatter(path.read_text(encoding="utf-8"))
            rel = path.relative_to(root).as_posix()
            title = str(meta.get("title") or path.stem)
            published = dirname == "articulos" and truthy(meta.get("publish"))
            note = {
                "title": title,
                "out": sanitize(title) + ".md" if published else None,
            }
            add(
                [rel.lower(), rel[:-3].lower(), path.stem.lower(),
                 path.name.lower(), title.lower()],
                note,
            )
    return index


def resolve(target: str, index: dict[str, dict]) -> dict | None:
    t = target.strip()
    t = re.sub(r"^\./+", "", t).lstrip("/")
    candidates = [t.lower()]
    if not t.lower().endswith(".md"):
        candidates.append(t.lower() + ".md")
    for key in candidates:
        if key in index:
            return index[key]
    return None


# ------------------------------------------------------------ conversión
def make_replacers(index: dict[str, dict]):
    def wiki(m: re.Match) -> str:
        target, alias = m.group(1), m.group(2)
        if "#" in target:
            target = target.split("#", 1)[0]
        note = resolve(target, index)
        display = (alias or "").strip() or (note["title"] if note else target.strip())
        if note and note.get("out"):
            return f"[{display}](/posts/{note['out'][:-3]})"
        return display

    def mdlink(m: re.Match) -> str:
        text, href = m.group(1), m.group(2)
        if re.match(r"^(?:https?:|mailto:|#|/)", href):
            return m.group(0)
        path = href.split("#", 1)[0].split("?", 1)[0]
        note = resolve(path, index)
        if not note:
            return m.group(0)
        if note.get("out"):
            return f"[{text}](/posts/{note['out'][:-3]})"
        return text

    return wiki, mdlink


def convert_line(line: str, wiki, mdlink) -> str:
    # El texto entre `comillas invertidas` es código: se copia tal cual.
    parts = re.split(r"(`[^`]*`)", line)
    for i, part in enumerate(parts):
        if part.startswith("`"):
            continue
        part = WIKI_RE.sub(wiki, part)
        part = MD_RE.sub(mdlink, part)
        parts[i] = part
    return "".join(parts)


def convert_body(body: str, index: dict[str, dict]) -> str:
    wiki, mdlink = make_replacers(index)
    out, in_fence = [], False
    for line in body.split("\n"):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            out.append(line)
            continue
        out.append(line if in_fence else convert_line(line, wiki, mdlink))
    return "\n".join(out)


def drop_dup_h1(body: str, title: str) -> str:
    lines = body.split("\n")
    i = 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i < len(lines) and lines[i].strip() == f"# {title}":
        del lines[i]
    return "\n".join(lines)


def render(meta: dict, body: str) -> str:
    out_meta = {}
    for key in ("title", "date", "subtitle"):
        value = meta.get(key)
        if value is None:
            continue
        # date como objeto date para que PyYAML lo emita sin comillas
        # (igual que los posts existentes de la web).
        out_meta[key] = value.date() if isinstance(value, datetime) else value
    out_meta["source"] = "notes"
    fm = yaml.dump(out_meta, default_flow_style=False, allow_unicode=True,
                   sort_keys=False)
    return f"---\n{fm}---\n\n{body.lstrip(chr(10))}"


# ------------------------------------------------------------------ sync
def has_marker(path: Path) -> bool:
    try:
        meta, _ = split_frontmatter(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return False
    return meta.get("source") == "notes"


def do_sync(out_dir: Path, target: Path) -> None:
    if not target.is_dir():
        sys.exit(f"ERROR: no existe el directorio destino: {target}")

    generated = {p.name for p in out_dir.glob("*.md")}

    for name in sorted(generated):
        dest = target / name
        if dest.exists() and not has_marker(dest):
            sys.exit(
                f"ERROR: {dest} ya existe y no viene de este cuaderno "
                "(no tiene `source: notes`). Renombra el artículo o el post."
            )

    copied = 0
    for name in sorted(generated):
        shutil.copyfile(out_dir / name, target / name)
        copied += 1

    removed = 0
    for path in sorted(target.glob("*.md")):
        if path.name not in generated and has_marker(path):
            path.unlink()
            removed += 1

    print(f"Sincronizado con {target}: {copied} publicado(s), {removed} retirado(s)")


# ------------------------------------------------------------------ main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="dist", help="directorio de salida")
    ap.add_argument("--sync", metavar="DIR",
                    help="copiar a DIR y retirar despublicados (p. ej. "
                         "../projects/personal_site/posts)")
    args = ap.parse_args()

    index = build_index(NOTEBOOK)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.md"):  # limpia salidas previas
        old.unlink()

    art_dir = NOTEBOOK / "articulos"
    articles = sorted(art_dir.glob("*.md")) if art_dir.is_dir() else []

    count, seen = 0, {}
    for path in articles:
        meta, body = split_frontmatter(path.read_text(encoding="utf-8"))
        if not truthy(meta.get("publish")):
            continue
        title = str(meta.get("title") or path.stem)
        name = sanitize(title) + ".md"
        if name in seen:
            print(f"AVISO: {path.name} y {seen[name]} comparten nombre "
                  f"de post ({name}): se queda con el último.", file=sys.stderr)
        seen[name] = path.name

        body = drop_dup_h1(convert_body(body, index), title)
        (out_dir / name).write_text(render(meta, body), encoding="utf-8")
        count += 1
        print(f"  + {name}")

    print(f"Artículos con publish: true -> {out_dir}/ ({count})")

    if args.sync:
        do_sync(out_dir, Path(args.sync))


if __name__ == "__main__":
    main()
