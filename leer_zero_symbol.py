import os

os.chdir(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
with open("hj_content_attempts.js", encoding="utf-8") as f:
    txt = f.read()

pos = txt.find("the author's own symbol for zero")
pos2 = txt.find('"insight":', pos)
print(txt[pos2:pos2+1200])

