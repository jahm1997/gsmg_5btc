with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()
pos = txt.find('Nobody had')
if pos != -1:
    pos2 = txt.find('"output":', pos)
    print(txt[pos2:pos2+500])

