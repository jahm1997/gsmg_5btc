import re

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

for kw in ["engine-14wide-genesis-board-and-matrix-invariants-null", "r102_creator_corpus_personal_tokens", "msg #66573"]:
    print(f"=== {kw} ===")
    for m in re.finditer(re.escape(kw), text, re.IGNORECASE):
        pos = m.start()
        print(text[max(0, pos-200):min(len(text), pos+2500)])
        print("=" * 60)

