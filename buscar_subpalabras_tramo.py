import json
import base64
import hashlib
from collections import defaultdict
from Crypto.Cipher import AES

# Cargar palabras de diccionario ingles
words = set()
try:
    with open('bip39_english.txt') as f:
        for line in f:
            w = line.strip().lower()
            if len(w) >= 3:
                words.add(w)
except:
    pass

# Agregar palabras del puzzle
for w in ["you", "won", "guy", "desk", "the", "and", "key", "keys", "seed", "planted", "look", "take", "prize", "half", "better", "quit", "exit", "help", "login", "root", "user", "pass", "password", "command", "first", "hint", "last", "live", "long", "find", "open", "with", "this"]:
    words.add(w)

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi']
M91_real = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# Opciones por posicion para k in (0, 1, 2)
opciones = []
for i in range(len(dbbi)):
    d = ord(dbbi[i]) - ord('a')
    m = ord(M91_real[i].lower()) - ord('a')
    opts = [(d + 9*k - m) % 26 for k in (0, 1, 2)]
    opciones.append([chr(ord('a') + x) for x in opts])

print(f"Diccionario cargado con {len(words)} palabras.")
print(f"Buscando subpalabras validas en el tramo pos 27..70:")

# Buscar que palabras del vocabulario pueden formarse en cada posicion i en 27..70
matches_by_pos = defaultdict(list)
for pos in range(27, 71):
    for w in words:
        L = len(w)
        if pos + L <= 71:
            # Comprobar si w puede formarse
            can_form = True
            shifts_used = []
            for j in range(L):
                char = w[j]
                if char in opciones[pos + j]:
                    # shift usado
                    idx = opciones[pos + j].index(char)
                    shifts_used.append(idx * 9)
                else:
                    can_form = False
                    break
            if can_form:
                matches_by_pos[pos].append((w, shifts_used))

# Imprimir las posiciones con palabras mas largas (>= 4 letras)
for pos in sorted(matches_by_pos.keys()):
    long_matches = [m for m in matches_by_pos[pos] if len(m[0]) >= 4]
    if long_matches:
        print(f"Pos {pos:2d}: {[m[0] for m in long_matches]}")

print("\n" + "="*80)
print("FIN DE BUSQUEDA LEXICA")
print("="*80)

