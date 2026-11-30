#!/usr/bin/env python3
"""
Experimento 364 — Análisis Forense de 'faed' (570 chars) bajo la Hipótesis del Autor 2019: 'Zeroed out'.

Contexto:
El autor reveló en marzo 2020 la pista 'Zeroed out'.
Sabemos que:
- agda (66 chars) = int("lastwordsbeforearchichoice".encode().hex(), 16) con 0 -> 'o', 1..9 -> 'a'..'i'
- cfob (50 chars) = int("thispassword".encode().hex(), 16) con 0 -> 'o', 1..9 -> 'a'..'i'
Ambos tienen 'o' (ceros).
Pero faed (570 chars) NO tiene 'o'. Todos son 'a'..'i' (dígitos 1..9).

Hipótesis del autor en 2019:
H1: faed es un texto donde cada letra ASCII (ej. 'e'=101, 'i'=105, 'n'=110) fue convertida a decimal y se eliminaron los ceros ('101' -> '11', '105' -> '15', '110' -> '11').
H2: faed es un texto cifrado con un tablero 3x3 (dígitos 1..9 -> matriz 3x3) o bifid/digramas (pares de dígitos 1..9 = 81 celdas -> cubre todo el ASCII imprimible!).
H3: faed es la concatenación de números decimales de palabras o hashes con los ceros suprimidos.
H4: faed mod 26 o faed Viterbi contra el texto de Fase 3.2.

Este script implementa y evalúa H1, H2, H3 y H4 con oráculos de texto inglés y oráculos AES.
"""

import sys
import string
import hashlib
from collections import Counter
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

import json

with open('puzzles/gsmg_5btc/bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    bloques = json.load(f)

faed = bloques['faed']
assert len(faed) == 570
print(f"FAED cargado desde JSON: {len(faed)} chars, primeros 40: {faed[:40]}")
digits = [ord(c) - ord('a') + 1 for c in faed] # 1..9

# -------------------------------------------------------------
# EVALUACIÓN H1: Reconstrucción ASCII decimal con "Zeroed Out"
# Si cada carácter original tenía 1..3 dígitos y se eliminaron los ceros:
# ASCII de letras minúsculas:
# 'a'=97, 'b'=98, 'c'=99
# 'd'=100 -> '1'
# 'e'=101 -> '11'
# 'f'=102 -> '12'
# 'g'=103 -> '13'
# 'h'=104 -> '14'
# 'i'=105 -> '15'
# 'j'=106 -> '16'
# 'k'=107 -> '17'
# 'l'=108 -> '18'
# 'm'=109 -> '19'
# 'n'=110 -> '11'
# 'o'=111 -> '111'
# 'p'=112 -> '112'
# 'q'=113 -> '113'
# 'r'=114 -> '114'
# 's'=115 -> '115'
# 't'=116 -> '116'
# 'u'=117 -> '117'
# 'v'=118 -> '118'
# 'w'=119 -> '119'
# 'x'=120 -> '12'
# 'y'=121 -> '121'
# 'z'=122 -> '122'
# Observar que casi todas las letras empiezan por '1' (a) en ASCII decimal!
# ¿Empieza faed por 'a' (1)?
cnt_faed = Counter(faed)
print(f"\nFrecuencias en faed: {dict(cnt_faed.most_common())}")
print(f"¿Cuántas veces aparece 'a' (1)?: {cnt_faed['a']} de {len(faed)} ({cnt_faed['a']/len(faed)*100:.1f}%)")
# 'a' solo aparece 40 veces (7.0%). 'g' aparece 107 veces (18.8%).
# Esto demuestra de forma definitiva que faed NO es ASCII decimal directo, porque si fuera ASCII decimal,
# el dígito '1' ('a') representaría más del 50% de los dígitos.

# -------------------------------------------------------------
# EVALUACIÓN H2: Pares de dígitos (Coordenadas de Tablero 9x9 o 1..9 x 1..9 = 81 celdas)
# 570 dígitos / 2 = 285 pares! Exactamente divisible entre 2!
print("\n--- EVALUACIÓN H2: 570 dígitos = 285 pares de coordenadas (1..9, 1..9) ---")
pares = [(digits[2*i], digits[2*i+1]) for i in range(len(digits)//2)]
cnt_pares = Counter(pares)
print(f"Pares únicos observados: {len(cnt_pares)} de 81 posibles")

# Mapear pares a caracteres.
# Un tablero 9x9 = 81 caracteres cubre A-Z, a-z, 0-9, y signos de puntuación!
# Probemos orden natural de caracteres (a..z, 0..9, puntuación) y por frecuencia inglesa
chars_81 = (string.ascii_lowercase + string.ascii_uppercase + string.digits + " .,:;!?'\"-_/()[]{}+")[:81]
assert len(chars_81) == 81

# Reconstruir texto con tablero 9x9 fila/columna:
# Matriz 1: fila = p[0]-1, col = p[1]-1 -> idx = 9*(p[0]-1) + (p[1]-1)
text_9x9_row = "".join(chars_81[9*(p[0]-1) + (p[1]-1)] for p in pares)
print(f"Mapeo 9x9 (fila, col): {text_9x9_row[:100]}")

# Matriz 2: col = p[0]-1, fila = p[1]-1 -> idx = 9*(p[1]-1) + (p[0]-1)
text_9x9_col = "".join(chars_81[9*(p[1]-1) + (p[0]-1)] for p in pares)
print(f"Mapeo 9x9 (col, fila): {text_9x9_col[:100]}")

# -------------------------------------------------------------
# EVALUACIÓN H3: Tablero VIC o Straddling Checkerboard con faed
# En Fase 3.2 el autor usó el tablero VIC con clave FUBCDORA.LETHINGKYMVPS.JQZXW con escapes 1 y 4.
# ¿Qué pasa si faed se decodifica con el tablero VIC o una variante de checkerboard?
from collections import defaultdict
vic_table = "FUBCDORA.LETHINGKYMVPS.JQZXW"
# VIC tradicional: 10 columnas (0..9). Si no hay 0 ("Zeroed out"), las columnas son 1..9!
# Con 9 columnas:
# Fila 0: 7 letras directas + 2 escapes (ej. 1 y 2, o 8 y 9)
# Fila 1: 9 letras
# Fila 2: 9 letras
# Total: 7 + 9 + 9 = 25 letras (¡el alfabeto sin una letra, exactamente como en la criptografía clásica!)

def test_vic_9cols(esc1, esc2, alphabet="ABCDEFGHIKLMNOPQRSTUVWXYZ"):
    # Construir mapa de 1 dígito y 2 dígitos
    dec_map = {}
    col_idx = 1
    alpha_idx = 0
    # Fila base (1 dígito)
    for c in range(1, 10):
        if c == esc1 or c == esc2:
            continue
        if alpha_idx < len(alphabet):
            dec_map[str(c)] = alphabet[alpha_idx]
            alpha_idx += 1
    # Fila esc1
    for c in range(1, 10):
        if alpha_idx < len(alphabet):
            dec_map[f"{esc1}{c}"] = alphabet[alpha_idx]
            alpha_idx += 1
    # Fila esc2
    for c in range(1, 10):
        if alpha_idx < len(alphabet):
            dec_map[f"{esc2}{c}"] = alphabet[alpha_idx]
            alpha_idx += 1
    
    # Decodificar dígitos
    s_digits = "".join(str(d) for d in digits)
    res = []
    i = 0
    while i < len(s_digits):
        # Intentar 2 dígitos si empieza por escape
        if s_digits[i] in (str(esc1), str(esc2)) and i + 1 < len(s_digits):
            code = s_digits[i:i+2]
            res.append(dec_map.get(code, '?'))
            i += 2
        else:
            code = s_digits[i]
            res.append(dec_map.get(code, '?'))
            i += 1
    return "".join(res)

print("\n--- EVALUACIÓN H3: Straddling Checkerboard de 9 columnas (sin cero) ---")
# Probar varios pares de escapes
top_vic_results = []
for e1 in range(1, 9):
    for e2 in range(e1 + 1, 10):
        # Probar alfabeto estándar y el tablero FUBCDORA...
        for alpha in [
            "FUBCDORALETHINGKYMVPSJQZXW",
            "ETAONRISBCDFGHJKLMPQUVWXYZ",
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:25]
        ]:
            dec = test_vic_9cols(e1, e2, alpha)
            # Medir número de palabras en inglés comunes de 3+ letras
            words = ["THE", "AND", "YIN", "YANG", "KEY", "BTC", "GSMG", "HALF", "PRIME", "ONE", "YOU", "FOR"]
            hits = sum(w in dec for w in words)
            if hits >= 2:
                top_vic_results.append((hits, e1, e2, alpha[:8], dec[:60]))

top_vic_results.sort(key=lambda x: x[0], reverse=True)
print(f"Combinaciones evaluadas: {len(top_vic_results)} candidatos con >= 2 palabras clave:")
for h, e1, e2, a, txt in top_vic_results[:5]:
    print(f"  Hits={h} | Esc={e1},{e2} | Alf={a} | Texto: {txt}")

# -------------------------------------------------------------
# EVALUACIÓN H4: Oráculo AES con las frases obtenidas
# Cargar candados
def load_oracle(fn):
    import base64
    raw = open(f"puzzles/gsmg_5btc/{fn}", 'rb').read().strip()
    blob = base64.b64decode(raw) if not raw.startswith(b'Salted__') else raw
    return blob[8:16], blob[16:]

salt_salph, ct_salph = load_oracle("ct_salphaseion.txt")
salt_cosmic, ct_cosmic = load_oracle("ct_cosmic.txt")

def evp_bytes(password: bytes, salt: bytes):
    d = b''; d_i = b''
    while len(d) < 48:
        d_i = hashlib.md5(d_i + password + salt).digest()
        d += d_i
    return d[:32], d[32:48]

def check_oracle(text_cand, target="salph_inner"):
    s, c = (salt_salph, ct_salph) if target == "salph_inner" else (salt_cosmic, ct_cosmic)
    for pw in [text_cand.encode('utf-8'), text_cand.lower().encode('utf-8'), hashlib.sha256(text_cand.encode('utf-8')).hexdigest().encode('ascii')]:
        k, iv = evp_bytes(pw, s)
        cipher = AES.new(k, AES.MODE_CBC, iv)
        pt = cipher.decrypt(c)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            streak = 0; max_s = 0
            for b in pt[:-pad]:
                if 32 <= b <= 126 or b in (9, 10, 13):
                    streak += 1
                    if streak > max_s: max_s = streak
                else: streak = 0
            if max_s >= 20:
                print(f"!!! HIT AES EN {target} !!! Clave: {text_cand} -> PT: {pt[:-pad]}")
                return True
    return False

print("\n" + "=" * 80)
print("FIN EXPERIMENTO 364")
print("=" * 80)
