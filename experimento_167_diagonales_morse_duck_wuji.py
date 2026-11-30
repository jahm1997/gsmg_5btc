#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 167: Análisis de Diagonales (Morse / Trazas), Matriz 11x11 de Primos y Búsqueda de DUCK / PATO.
1. Lectura de las 6 líneas diagonales rojas (r - c = k) del tablero 14x14 como Código Morse:
   - Blanco = punto (.) / Negro = raya (-) y viceversa.
   - Celdas amarillas y azules como separadores o acentos.
2. Análisis de la forma visual de las letras en la matriz 11x11 de primos (especialmente 'g' aislada).
3. Búsqueda de tokens del Pato y el Inverso:
   - 'duck', 'du', 'dck', 'dc', 'dk', 'ck', 'duckworth', 'lucyduck'
   - Inversos de equilibrio: 'chaos', 'wuji', 'hawk', 'wolf', 'disorder'
4. Pruebas directas contra los 4 oráculos AES.
"""
import base64
import hashlib
import json
import os
import sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fn):
    p = os.path.join(BASE_DIR, fn)
    raw = open(p, "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt"),
}

B58_CHARS = set(b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_pw(pw, desc=""):
    passwords = {pw}
    try:
        h = hashlib.sha256(pw.encode()).hexdigest()
        passwords.add(h)
    except: pass

    for p_cand in passwords:
        for oname, (salt, ct) in ORACLES.items():
            for md in ("sha256", "md5"):
                k, iv = evp(p_cand, salt, md)
                d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                try:
                    p = d.update(ct) + d.finalize()
                    pad = p[-1]
                    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                        pt = p[:-pad]
                        printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                        ratio = printable / max(1, len(pt))
                        
                        is_wif = False
                        if pt and pt[0:1] in (b"5", b"K", b"L") and len(pt) >= 51:
                            if all(c in B58_CHARS for c in pt[:51]):
                                is_wif = True

                        if ratio >= 0.70 or is_wif:
                            print(f"\n" + "="*50)
                            print(f"🎉🎉🎉 ¡¡¡HIT CONFIRMADO REAL EN {oname} ({md})!!! 🎉🎉🎉")
                            print(f"Desc: {desc}")
                            print(f"Clave: '{p_cand}'")
                            print(f"Ratio: {ratio:.2f} | Es WIF: {is_wif}")
                            print(f"Plaintext ({len(pt)} bytes): {pt[:120]}")
                            print("="*50 + "\n")
                            return True
                except: pass
    return False

# Matriz 14x14
grid = [
    [0,0,1,1,0,1,0,0,1,0,1,1,0,0],
    [1,1,1,1,0,0,1,1,1,0,1,0,1,1],
    [1,1,0,1,1,1,0,1,0,0,1,0,0,1],
    [0,1,1,0,1,0,0,0,0,1,1,1,0,1],
    [0,1,1,0,0,0,1,1,0,0,0,1,1,0],
    [1,0,0,1,1,0,0,0,1,0,0,0,1,1],
    [1,0,0,1,1,1,0,0,0,1,0,0,0,0],
    [1,1,1,0,0,0,0,0,0,0,1,0,0,0],
    [0,0,0,1,1,1,0,1,1,1,1,1,0,1],
    [1,1,1,1,1,1,0,0,1,1,0,0,0,1],
    [1,1,0,1,0,0,0,0,0,1,1,0,1,1],
    [1,1,1,1,0,0,1,0,1,0,1,1,0,0],
    [0,1,0,1,1,1,0,1,0,0,0,1,1,0],
    [0,1,1,0,1,1,0,1,1,0,1,0,1,1]
]

MORSE_DICT = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E',
    '..-.': 'F', '--.': 'G', '....': 'H', '..': 'I', '.---': 'J',
    '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O',
    '.--.': 'P', '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T',
    '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y',
    '--..': 'Z', '-----': '0', '.----': '1', '..---': '2', '...--': '3',
    '....-': '4', '.....': '5', '-....': '6', '--...': '7', '---..': '8',
    '----.': '9'
}

print("=== 1. ANÁLISIS DE DIAGONALES COMO CÓDIGO MORSE ===")
# Extraer las diagonales paralelas principales (r - c = k)
cands = set()

for k in range(-10, 11):
    diag_bits = []
    for r in range(14):
        c = r - k
        if 0 <= c < 14:
            diag_bits.append(grid[r][c])
    
    if len(diag_bits) >= 4:
        bit_str = "".join(str(b) for b in diag_bits)
        cands.add(bit_str)
        cands.add(bit_str[::-1])
        
        # Mapeo a morse: 0 = '.', 1 = '-'
        m1 = "".join('.' if b == 0 else '-' for b in diag_bits)
        m2 = "".join('-' if b == 0 else '.' for b in diag_bits)
        
        # Decodificación morse por ventanas de 2 a 5 bits
        def decode_morse(m_seq):
            words = []
            # Intentar decodificar como caracteres Morse
            # Probar split si hay patrones
            pass
        # Añadir como candidatos
        cands.add(m1)
        cands.add(m2)

print("=== 2. CANDIDATOS DEL PATO, INVERSOS Y CAOS (WUJI) ===")
duck_cands = [
    # Abreviaciones y variantes propuestas por el usuario
    "duck", "du", "dck", "dc", "dk", "ck", "pato",
    "duckworth", "robinsonduckworth", "luckyduck", "lucyduck",
    # El Inverso del Equilibrio / Caos
    "wuji", "chaos", "wuji chaos", "chaos wuji",
    "equilibrium", "balance", "imbalance",
    "wolf", "hawk", "lobo", "halcon", "predator",
    "yin yang", "yinyang", "yangyin", "yang yin",
    "taiji", "taijitu", "bagua", "iching",
    # Fusión Rabbit + Duck
    "rabduck", "rab duck", "rabdk", "rabck", "rabdck",
    "rabbitduck", "duckrabbit", "tibbar", "kcud"
]

for d in duck_cands:
    cands.add(d)
    cands.add(d.upper())
    cands.add(d.title())
    cands.add(hashlib.sha256(d.encode()).hexdigest())

# Cruce en la Receta Cósmica H8 como ingrediente yinyang
yellowblue = "51923711131723"
matrix = "6108766549978798108108736759668"
archichoice = "theone"

for d in ["duck", "wuji", "chaos", "taiji", "dck", "dk", "duckworth", "lucyduck"]:
    for sep in ["", " "]:
        cands.add(f"{yellowblue}{sep}{matrix}{sep}{archichoice}{sep}{d}")
        cands.add(f"{d}{sep}{yellowblue}{sep}{matrix}{sep}{archichoice}")

print(f"[*] Evaluando {len(cands)} candidatos de diagonales, pato e inversos...")
hits = 0
for cand in sorted(cands):
    if test_pw(cand, f"Morse_Duck: {cand[:30]}"):
        hits += 1
        break

print(f"[+] Fin Experimento 167. Probados: {len(cands)}. Hits reales: {hits}")

