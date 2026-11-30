with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

pos = txt.find('gsmg-enter-token-is-the-openssl-line-break')
if pos != -1:
    print(txt[pos+1500:pos+4500])

