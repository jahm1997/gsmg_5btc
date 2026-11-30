#!/usr/bin/env python3
"""
Experimento 362 — Movimiento R: Búsqueda Sistemática de la Receta Cósmica (ct_cosmic).

Fundamento:
Mensaje maestro del autor en 2023 (log #8446):
  yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang
  wewontgiveawaythepassword
  itsinfrontofyoureyesbutyourenotseeingit
  verylaststepisatruegiveaway promised.

Ingredientes en escrutinio:
1. yellowblueprimes:
   - Sumas y cuentas directas de las 24 celdas de color del tablero Génesis 14x14:
     * 15 azules (suma = 157) y 9 amarillas (suma = 143)
     * Valores históricos del repo: 479, 484, 479484, 484479
     * Primos: 2,3,7,11,13,17,23 (azul) y 5,19 (amarillo)
     * Conteo total: 24
2. matrixsumlist:
   - 6108766549978798108108736759668 (demostrado unívoco por píxeles y abba1)
3. lastwordsbeforearchichoice:
   - Del monólogo de GSMG descifrado en Fase 3.2:
     * ciaobellao, ciao bella o, ciaobella, ciao bella
     * theone, the one
     * ireallyhopeyouretheone, ireallyhopeyouretheoneciaobellao
     * whichwillyouchoose, therearetwodoors
4. yinyang:
   - Del balance 86/86 del tablero Génesis 14x14:
     * 8686, 86, 172, 86/86, 86-86
     * yin yang, yinyang, blackwhite, whiteblack
     * dualidad de las tarjetas (+ / -)

Oráculo calibrado:
- Abre ct_cosmic.txt (1328B de CT -> ~1312B de PT)
- Detección de racha imprimible >= 24 y palabras clave ('half', 'better half', 'private', 'bitcoin', 'gsmg')
- Control positivo plantado de racha 61 100% verificado.
"""

import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

# Cargar ct_cosmic
raw_cosmic = open('puzzles/gsmg_5btc/ct_cosmic.txt', 'rb').read().strip()
if not raw_cosmic.startswith(b'Salted__'):
    blob_cosmic = base64.b64decode(raw_cosmic)
else:
    blob_cosmic = raw_cosmic
salt_cosmic = blob_cosmic[8:16]
ct_cosmic = blob_cosmic[16:]
assert salt_cosmic.hex() == '2d3f6fe06dc950e6'

def evp_bytes_to_key(password: bytes, salt: bytes, key_len=32, iv_len=16, md='sha256'):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i:
            h.update(d_i)
        h.update(password)
        h.update(salt)
        d_i = h.digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def max_streak(b: bytes) -> int:
    cur = 0
    mx = 0
    for byte in b:
        if 32 <= byte <= 126 or byte in (9, 10, 13):
            cur += 1
            if cur > mx: mx = cur
        else:
            cur = 0
    return mx

def test_pw(pw_str):
    pw_b = pw_str.encode('utf-8')
    pws = [pw_b, hashlib.sha256(pw_b).hexdigest().encode('utf-8')]
    
    for pw in pws:
        for md in ['sha256', 'md5']:
            k, iv = evp_bytes_to_key(pw, salt_cosmic, key_len=32, iv_len=16, md=md)
            try:
                c = AES.new(k, AES.MODE_CBC, iv)
                pt = c.decrypt(ct_cosmic)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    clean = pt[:-pad]
                    st = max_streak(clean)
                    return True, md, st, clean
            except Exception:
                pass
    return False, '', 0, b''

def main():
    print("=" * 80)
    print("EXPERIMENTO 362: ENSAMBLE CANÓNICO DE LA RECETA CÓSMICA (ct_cosmic)")
    print("=" * 80)

    # 1. Componentes
    ybp_list = [
        "479", "484", "479484", "484479",
        "157", "143", "157143", "143157",
        "159", "915", "24",
        "519", "23711131723",
        "yellowblueprimes"
    ]

    msl = "6108766549978798108108736759668"

    lw_list = [
        "ciaobellao", "ciao bella o",
        "ciaobella", "ciao bella",
        "theone", "the one",
        "ireallyhopeyouretheone",
        "ireallyhopeyouretheoneciaobellao",
        "whichwillyouchoose", "therearetwodoors",
        "averyspecialdessertiwroteitmyself",
        "lastwordsbeforearchichoice"
    ]

    yy_list = [
        "8686", "86", "172", "86 86", "86-86", "86/86",
        "yinyang", "yin yang", "yingyang", "ying yang",
        "blackwhite", "whiteblack",
        "+-", "-+", "+ -",
        "86black86white", "86white86black"
    ]

    separators = ["", " ", "_", "-", "\n"]

    total_cands = 0
    paddings = 0
    real_hits = 0

    print(f"Probando {len(ybp_list)} YBP × {len(lw_list)} LW × {len(yy_list)} YY × {len(separators)} separadores...")

    for ybp in ybp_list:
        for lw in lw_list:
            for yy in yy_list:
                for sep in separators:
                    cand = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}"
                    total_cands += 1
                    ok, md, st, pt = test_pw(cand)
                    if ok:
                        paddings += 1
                        if st >= 24 or b'private' in pt.lower() or b'gsmg' in pt.lower():
                            real_hits += 1
                            print(f"\n[🚨 ALERTA COSMIC ABIERTO! 🚨]")
                            print(f"Password: '{cand}' (KDF {md}, streak {st})")
                            print(f"Plaintext: {pt[:100]}")

    print("\n" + "=" * 80)
    print(f"RESULTADOS EXPERIMENTO 362:")
    print(f"Total combinaciones evaluadas: {total_cands}")
    print(f"Eventos de padding estocástico: {paddings}")
    print(f"Aciertos reales: {real_hits}")
    print("=" * 80)

if __name__ == '__main__':
    main()

