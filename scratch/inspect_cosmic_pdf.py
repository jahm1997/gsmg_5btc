from pathlib import Path
import pypdf
import re

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
pdf_candidates = [
    BASE / "cosmic-duality_compress.pdf",
    BASE / "formulas" / "cosmic-duality_compress.pdf",
]
pdf_path = next((p for p in pdf_candidates if p.exists()), None)
if not pdf_path:
    for p in BASE.rglob("cosmic-duality*.pdf"):
        pdf_path = p
        break

print(f"PDF encontrado: {pdf_path}")
reader = pypdf.PdfReader(str(pdf_path))
num_pages = len(reader.pages)
print(f"Total paginas: {num_pages}")
print(f"Metadata: {reader.metadata}")

out_dir = BASE / "scratch"
out_txt = out_dir / "cosmic_pages_1_25.txt"

terms_re = re.compile(
    r"salph|inner|yin|yang|duality|dbbi|faed|black|white|light|dark|"
    r"good|evil|chaos|order|cosmos|twins|mirror|key|password|code|"
    r"cipher|matrix|spiral|circle|square|center|zero|one|binary|"
    r"genesis|alpha|omega|prime|rabbit|chess|board|knight|tau|phi|pi|"
    r"time|life|mystery|unknown|secret|universe|matter|antimatter|dipole|"
    r"pole|axis|symmetry|asymmetry|balance|harmony|opposite|paradox|"
    r"scary|specific|barrystyle|gnomad|hex|sum|list|command|hint|enter",
    re.IGNORECASE,
)

all_pages_text = []
with out_txt.open("w", encoding="utf-8") as f:
    # Portada, indice y paginas 1-25 (o hasta 35 si la numeracion impresa va desfasada)
    limit = min(35, num_pages)
    for i in range(limit):
        txt = reader.pages[i].extract_text() or ""
        all_pages_text.append((i + 1, txt))
        f.write(f"================ PDF PAGE {i+1} ================\n")
        f.write(txt + "\n\n")

    # Tambien buscar en TODO el PDF por si hay indices, pies de foto o terminos clave
    f.write("================ SEARCH ACROSS ALL PAGES ================\n")
    for i in range(num_pages):
        txt = reader.pages[i].extract_text() or ""
        if i >= limit:
            hits = terms_re.findall(txt)
            if any(h.lower() in {"salph", "dbbi", "faed", "yinyang", "yin", "yang", "duality", "contents", "index", "illustration", "picture credits", "acknowledgments"} for h in hits) or "contents" in txt.lower():
                f.write(f"--- PDF PAGE {i+1} (hits={set(h.lower() for h in hits)}) ---\n")
                f.write(txt + "\n\n")

print(f"Volcado completo guardado en: {out_txt}")
for pg, txt in all_pages_text[:28]:
    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
    print(f"\n--- PAGE {pg} ({len(txt)} chars, {len(lines)} lines) ---")
    for ln in lines[:25]:
        print("  ", ln[:160])
    if len(lines) > 25:
        print(f"   ... (+{len(lines)-25} lineas)")
