import os

os.chdir(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
with open("hj_content_attempts.js", encoding="utf-8") as f:
    txt = f.read()

pos = txt.find("engine-salphaseion-matrixsumlist-operator")
pos2 = txt.find('"output":', pos)
print(txt[pos2:pos2+2000])

