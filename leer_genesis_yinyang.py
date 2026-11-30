with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

pos = txt.find('The genesis image IS a yin-yang')
if pos != -1:
    print(txt[pos-100:pos+2500])

