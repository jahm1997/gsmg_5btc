from pathlib import Path
import pypdf

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
reader = pypdf.PdfReader(str(BASE / "cosmic-duality_compress.pdf"))

for p in [39, 41, 53, 63, 70, 103, 118]:
    print(f"=== PDF PAGE {p} ===")
    print(reader.pages[p-1].extract_text() or "")
