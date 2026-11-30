with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

pos = txt.find('creator-neo-passport-date-give-away')
if pos != -1:
    print(txt[pos:pos+2500])

