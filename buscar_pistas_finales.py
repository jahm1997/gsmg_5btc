import re

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

# Find all insights I1, I2, ... or lines mentioning 'in front of your eyes', 'close friends', 'salph_inner', 'checkerboard', 'keyword'
for kw in ["in front of your eyes", "close friends", "giveaway", "checkerboard", "salph_inner", "keyed", "rabbit", "171", "1047", "75"]:
    matches = [m.start() for m in re.finditer(re.escape(kw), text, re.IGNORECASE)]
    print(f"Keyword '{kw}': {len(matches)} matches")
    for pos in matches[:3]:
        snippet = text[max(0, pos-120):min(len(text), pos+200)].replace("\n", " ")
        print(f"  -> {snippet}")

