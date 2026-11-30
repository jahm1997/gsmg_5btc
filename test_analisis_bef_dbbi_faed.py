"""
Analisis de la pregunta del usuario:
¿Qué pasa si reemplazamos 'bef' (256) o las letras b, e, f en dbbi y faed?
"""
import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    data = json.load(f)

dbbi = data["dbbi"]
faed = data["faed"]

print("=== DBBI CON BEF ===")
print("DBBI original (91):", dbbi)
idx_bef = dbbi.find("bef")
print(f"Ocurrencia de 'bef': índice {idx_bef}")
print("Contexto [-10:10]:", dbbi[idx_bef-10:idx_bef+13])

# Reemplazo 1: 'bef' -> '256'
dbbi_sub_bef = dbbi.replace("bef", "256")
print("\nReemplazo 'bef' -> '256':", dbbi_sub_bef)

# Mapeo 1-based: a->1, b->2, c->3, d->4, e->5, f->6, g->7, h->8, i->9
map_1based = {chr(ord('a') + i): str(i + 1) for i in range(9)}
dbbi_digits = "".join(map_1based.get(ch, ch) for ch in dbbi)
print("\nDBBI en dígitos 1..9 (91 chars):")
print(dbbi_digits)

# Ver si hay secuencias de bytes o números notables en dbbi_digits
print("\nSubcadenas notables en dbbi_digits:")
for target in ["256", "128", "64", "32", "16", "255", "256"]:
    if target in dbbi_digits:
        print(f"  Encontrado '{target}' en índice {dbbi_digits.find(target)}")

# ¿Qué pasa en faed?
print("\n=== FAED Y BEF ===")
print("Ocurrencias de 'bef' en faed:", faed.count("bef"))
print("Ocurrencias de 'be' en faed:", faed.count("be"))
print("Ocurrencias de 'ef' en faed:", faed.count("ef"))
print("Ocurrencias de 'fb' en faed:", faed.count("fb"))

# En faed, tokenizado en 436 tokens:
# ¿Aparecen secuencias de tokens 'b', 'e', 'f'?
tokens = []
i = 0
while i < len(faed):
    if faed[i] in ('g', 'i'):
        tokens.append(faed[i:i+2])
        i += 2
    else:
        tokens.append(faed[i])
        i += 1

# Buscar subsecuencias de tokens
token_str = " ".join(tokens)
print("\n¿Aparece 'b e f' contiguo en tokens de faed?")
print(" 'b e f' in tokens?:", "b e f" in token_str)
print(" 'f e d' in tokens?:", "f a e d" in token_str)

indices_bef_tokens = []
for k in range(len(tokens) - 2):
    if tokens[k] == 'b' and tokens[k+1] == 'e' and tokens[k+2] == 'f':
        indices_bef_tokens.append(k)
print("Índices de 'b e f' en tokens:", indices_bef_tokens)

indices_b_e_tokens = [k for k in range(len(tokens)-1) if tokens[k] == 'b' and tokens[k+1] == 'e']
print("Índices de 'b e' en tokens:", indices_b_e_tokens)
