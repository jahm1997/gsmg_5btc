with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

pos = txt.find("H1+H2 is 127 chars")
if pos != -1:
    print(txt[max(0, pos-200):min(len(txt), pos+1500)])

