import pypdf
from pathlib import Path

pdf_path = Path('cosmic-duality_compress.pdf')
if not pdf_path.exists():
    pdf_path = Path('formulas/cosmic-duality_compress.pdf')

print(f"Opening PDF: {pdf_path}")
reader = pypdf.PdfReader(str(pdf_path))
num_pages = len(reader.pages)
print(f"Total pages: {num_pages}")

# Extract table of contents or first 15 pages
toc_text = ""
for i in range(min(15, num_pages)):
    t = reader.pages[i].extract_text() or ""
    if "contents" in t.lower() or "chapter" in t.lower() or "duality" in t.lower():
        print(f"--- Page {i+1} ---")
        print(t[:500])
        print("...")
