with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Imprimir el final de la columna IDEAS y lo que sigue
pos_ideas = 180293
print(content[pos_ideas:pos_ideas+1500])
print("=" * 60)
print(content[-1500:])

