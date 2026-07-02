#!/usr/bin/env python3
"""
Concatenador de archivos .txt y .md en un único archivo .md.
Ordena los archivos por su número nPosi (si lo tienen) o alfabéticamente.
"""

import sys
import re
import argparse
from pathlib import Path


def extract_nposi(filename: str) -> int | None:
    m = re.search(r"nPosi_(\d+)", filename)
    return int(m.group(1)) if m else None


def sort_key(path: Path):
    nposi = extract_nposi(path.stem)
    if nposi is not None:
        return (0, nposi)
    return (1, path.name.lower())


def concat_folder(folder: Path, output: Path, verbose: bool = False):
    files = sorted(
        [f for f in folder.iterdir() if f.suffix in (".txt", ".md") and f.name != output.name],
        key=sort_key,
    )

    if not files:
        print("No se encontraron archivos .txt o .md en la carpeta.")
        return

    if verbose:
        print(f"Archivos encontrados: {len(files)}")
        for f in files:
            print(f"  - {f.name}")

    parts = []
    for f in files:
        header = f"=== {f.name} ==="
        content = f.read_text(encoding="utf-8", errors="replace")
        parts.append(f"{header}\n{content}")

    output.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print(f"Concatenados {len(files)} archivos -> {output}")


def main():
    parser = argparse.ArgumentParser(description="Concatena .txt y .md de una carpeta en un único .md")
    parser.add_argument("carpeta", nargs="?", default=".", help="Carpeta de origen (default: cwd)")
    parser.add_argument("-o", "--output", default=None, help="Archivo de salida (default: <carpeta>/concatenado.md)")
    parser.add_argument("-v", "--verbose", action="store_true", help="Mostrar archivos procesados")
    args = parser.parse_args()

    folder = Path(args.carpeta).resolve()
    if not folder.is_dir():
        print(f"Error: '{folder}' no es una carpeta válida.", file=sys.stderr)
        sys.exit(1)

    output = Path(args.output).resolve() if args.output else folder / "concatenado.md"
    concat_folder(folder, output, args.verbose)


if __name__ == "__main__":
    main()
