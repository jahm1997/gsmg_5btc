with open('puzzles/gsmg_5btc/experimento_86_mecanismo1_typos_discurso.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Buscar el texto del discurso
pos = text.find("I'm sorry to tell you")
if pos != -1:
    print(text[pos-200:pos+800])
else:
    print("No se encontró la frase exacta, buscando 'ciaobellao'...")
    p2 = text.find("ciaobellao")
    print(text[p2-500:p2+100])

