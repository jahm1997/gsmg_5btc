import json

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi']
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# Generar las 3 opciones exactas para cada posicion (+0, +9, +18 mod 26)
# Ordenadas segun shift k in (0, 1, 2)
opciones = []
for i in range(91):
    d = ord(dbbi[i]) - ord('a')
    m = ord(M91[i].lower()) - ord('a')
    opts = [chr(ord('a') + (d + 9*k - m) % 26) for k in (0, 1, 2)]
    opciones.append(opts)

print("="*80)
print("VENTANA QUIRURGICA: POSICIONES 50 A 90 DE DBBI (DATOS 100% REALES)")
print("="*80)

for idx in range(50, 91):
    d_char = dbbi[idx]
    m_char = M91[idx]
    opts = opciones[idx]
    print(f"pos {idx:2d} | M91='{m_char}' dbbi='{d_char}' | +0='{opts[0]}'  +9='{opts[1]}'  +18='{opts[2]}'")

# Analizar combinaciones en los bloques clave:
# 1. Alrededor de pos 59..67 (quit ... fead/feed/fade)
print("\n--- Analisis de pos 58 a 68 ---")
# pos 58: opts = opciones[58]
# pos 59..62: quit (q in opts[59], u in opts[60], i in opts[61], t in opts[62])
# pos 63: conector?
# pos 64..67: f-e-a-d? f-a-d-e? f-e-e-d?
print(f"pos 58: {opciones[58]}")
print(f"pos 59..62 ('quit'): {[opciones[i] for i in range(59, 63)]}")
print(f"pos 63: {opciones[63]}")
print(f"pos 64..67 ('f-e-a-d' / candidatos): {[opciones[i] for i in range(64, 68)]}")
print(f"pos 68..70: {[opciones[i] for i in range(68, 71)]}")
print(f"pos 71..74 ('desk'): {[opciones[i] for i in range(71, 75)]}")
print(f"pos 75..79: {[opciones[i] for i in range(75, 80)]}")
print(f"pos 80..84 ('seeds'): {[opciones[i] for i in range(80, 85)]}")
print(f"pos 85..90: {[opciones[i] for i in range(85, 91)]}")

# Cargar diccionario de ingles para buscar todas las palabras validas de 3 a 8 letras que caben exactamente en 50..90
import urllib.request
words = set()
try:
    with open('bip39_english.txt') as f:
        for line in f:
            w = line.strip().lower()
            if len(w) >= 3:
                words.add(w)
except:
    pass

# Agregar palabras comunes en ingles
vocab_extra = ["and", "the", "for", "with", "from", "you", "won", "guy", "quit", "desk", "seed", "seeds",
               "fade", "feed", "fead", "food", "find", "keys", "half", "live", "long", "fund", "need", "also",
               "then", "that", "this", "take", "make", "help", "user", "root", "open", "pass", "word",
               "tell", "well", "will", "shall", "must", "have", "been", "seen", "game", "over", "play", "done"]
for w in vocab_extra:
    words.add(w)

print(f"\nBuscando palabras exactas del vocabulario que caben en el rango 50..90:")
for start in range(50, 91):
    for w in sorted(list(words)):
        L = len(w)
        if start + L <= 91:
            if all(w[j] in opciones[start + j] for j in range(L)):
                if L >= 4 or w in ["and", "the", "for", "you", "won", "fed"]:
                    # Formato legible
                    shifts = [opciones[start+j].index(w[j])*9 for j in range(L)]
                    print(f"  Pos {start:2d}..{start+L-1:2d}: '{w}' (shifts: {shifts})")


