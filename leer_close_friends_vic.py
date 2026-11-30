import re, json

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

for kw in ["close friends", "vic-straddling-checkerboard", "9595"]:
    print(f"=== KEYWORD: {kw} ===")
    for m in re.finditer(re.escape(kw), text, re.IGNORECASE):
        pos = m.start()
        print(text[max(0, pos-300):min(len(text), pos+1200)])
        print("-" * 60)

