import re

with open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

pos = text.find("r102_creator_corpus_personal_tokens")
print(text[max(0, pos-2500):pos+500])

