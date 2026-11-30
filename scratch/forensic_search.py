import os
import re
import json
from pathlib import Path
import pypdf

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

print("=== 1. LISTANDO ARCHIVOS RELEVANTES (.js, .md, .json, .pdf, .txt) ===")
exts = {".js", ".md", ".json", ".pdf", ".txt"}
files_by_ext = {e: [] for e in exts}
for root, dirs, filenames in os.walk(BASE):
    # Skip .git or node_modules if any
    dirs[:] = [d for d in dirs if d not in {".git", "node_modules", "__pycache__"}]
    for fn in filenames:
        p = Path(root) / fn
        ext = p.suffix.lower()
        if ext in exts:
            files_by_ext[ext].append(p)

for ext, lst in files_by_ext.items():
    print(f"{ext}: {len(lst)} archivos")
    if ext in {".js", ".md", ".json", ".pdf"}:
        for p in sorted(lst):
            print(f"  - {p.relative_to(BASE)} ({p.stat().st_size} bytes)")

print("\n=== 2. BUSQUEDA EN ARCHIVOS .js, .md, .json, .txt ===")
patterns = [
    r"6030[0-9]", r"6031[0-9]",
    r"7030[0-9]", r"7031[0-9]",
    r"\b831[0-9]\b", r"\b832[0-9]\b",
    r"3922[0-9]", r"3923[0-9]",
    r"gnomad", r"barrystyle",
    r"2026-03-04", r"2026-09-01",
    r"Looks at gnomad", r"scary specific",
    r"\bBingo\b"
]
combined_re = re.compile("|".join(patterns), re.IGNORECASE)

search_files = []
for ext in [".js", ".md", ".json", ".txt"]:
    search_files.extend(files_by_ext[ext])

for p in sorted(search_files):
    rel = str(p.relative_to(BASE))
    if rel.startswith("scratch"):
        continue
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        print(f"Error leyendo {rel}: {e}")
        continue
    lines = text.splitlines()
    matches = []
    for idx, line in enumerate(lines, 1):
        if combined_re.search(line):
            matches.append((idx, line))
    if matches:
        print(f"\n--- Archivo: {rel} ({len(matches)} coincidencias) ---")
        for idx, line in matches[:80]:
            snippet = line if len(line) <= 350 else line[:350] + "..."
            print(f"  L{idx}: {snippet}")
        if len(matches) > 80:
            print(f"  ... ({len(matches) - 80} coincidencias adicionales)")
