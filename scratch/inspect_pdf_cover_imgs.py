from pathlib import Path
import pypdf

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
reader = pypdf.PdfReader(str(BASE / "cosmic-duality_compress.pdf"))

print("=== INSPECCION DE PAGINAS 1..15 (imagenes, dimensiones, texto) ===")
for i in range(15):
    pg = reader.pages[i]
    txt = (pg.extract_text() or "").strip()
    imgs = list(pg.images) if hasattr(pg, "images") else []
    print(f"PDF Page {i+1}: mediabox={pg.mediabox}, images={len(imgs)}, text_len={len(txt)}")
    if imgs:
        for im in imgs[:3]:
            print(f"  img: {im.name}, len={len(im.data)}")
    if txt:
        print(f"  txt preview: {txt[:200].replace(chr(10), ' | ')}")
