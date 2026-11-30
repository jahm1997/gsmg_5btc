import re, json

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

# Find all entries with dates in 2026-07
for m in re.finditer(r'"id":\s*"([^"]+)"', text):
    pos = m.start()
    block = text[pos:min(len(text), pos+2000)]
    if '"2026-07' in block:
        id_val = m.group(1)
        title_m = re.search(r'"title":\s*"([^"]+)"', block)
        date_m = re.search(r'"date":\s*"([^"]+)"', block)
        quote_m = re.search(r'"sourceQuote":\s*"([^"]+)"', block)
        print(f"[{date_m.group(1) if date_m else ''}] {id_val}: {title_m.group(1) if title_m else ''}")
        if quote_m:
            print(f"   Quote: {quote_m.group(1)}")

