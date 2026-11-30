import os
import re
from pathlib import Path
import pypdf

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

# 1. Search all .js, .md, .json, .html, .txt (excluding huge result jsons/count files) for 60310, 60311, 60312, 70303..70306, gnomad, barrystyle, 17348, 14035
q_re = re.compile(r"60310|60311|60312|70303|70304|70305|70306|gnomad|barrystyle|17348|14035|8441|8310\b", re.IGNORECASE)
print("=== 1. BUSQUEDA EXHAUSTIVA DE MENSAJES Y AUTORES ===")
for root, dirs, files in os.walk(BASE):
    dirs[:] = [d for d in dirs if d not in {".git", "node_modules", "__pycache__", "respuestas_re_evaluacion", "scratch", "scratch_oficina"}]
    for fn in sorted(files):
        p = Path(root) / fn
        if p.suffix.lower() not in {".js", ".md", ".json", ".html", ".txt"}:
            continue
        if fn in {"count_2w.txt", "english_ngrams_candidate.txt", "wordlist_bip39.txt"} or fn.startswith("paso_"):
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        for i, line in enumerate(txt.splitlines(), 1):
            if q_re.search(line):
                rel = p.relative_to(BASE)
                sn = line if len(line) <= 280 else line[:280] + "..."
                print(f"  {rel}:L{i}: {sn}")

# 2. Extract Index, Picture Credits, Bibliography (pages 136-152) and search captions/terms in cosmic-duality_compress.pdf
pdf_path = BASE / "cosmic-duality_compress.pdf"
reader = pypdf.PdfReader(str(pdf_path))
num_pages = len(reader.pages)
print(f"\n=== 2. EXTRACCION FINAL DEL PDF (paginas 135..{num_pages}) ===")
out_end = BASE / "scratch" / "cosmic_end_pages.txt"
with out_end.open("w", encoding="utf-8") as f:
    for i in range(134, num_pages):
        t = reader.pages[i].extract_text() or ""
        f.write(f"=== PDF PAGE {i+1} ===\n{t}\n\n")
        if t.strip():
            lines = [ln.strip() for ln in t.splitlines() if ln.strip()]
            print(f"PDF Page {i+1}: {len(lines)} lines | sample: {' / '.join(lines[:4])[:180]}")

print("\n=== 3. BUSQUEDA DE TERMINOS EN TODO EL PDF ===")
kw_pdf = re.compile(r"\b(yin|yang|genesis|speck|seed|germ|escher|binary|dualit|mirror|twin|salvation|cosmic|puzzle|cipher|code|prime|rabbit|chess|key|matrix|seven|twenty-three|sixteen)\b", re.IGNORECASE)
for i in range(num_pages):
    t = reader.pages[i].extract_text() or ""
    hits = sorted(set(m.lower() for m in kw_pdf.findall(t)))
    if any(k in hits for k in ["yin", "yang", "genesis", "speck", "germ", "escher", "binary", "salvation", "cipher", "puzzle", "rabbit", "chess", "matrix"]):
        print(f"  PDF p.{i+1}: {hits}")
