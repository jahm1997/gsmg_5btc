#!/usr/bin/env python3
"""
Experimento 359 — Movimiento 2: Topología, Análisis de Bloques y Dualidad Yin-Yang sobre faed (570 chars).

Objetivos de Paso 2:
1. faed (570 caracteres) tiene un Índice de Coincidencia (IC = 0.11809) significativamente superior al azar uniforme (0.11111).
2. Explorar las particiones canónicas de faed como cuarto ingrediente (yinyang):
   - Partición Dualidad: Primos Básicos (277 chars) vs No-Primos (293 chars).
   - Partición Paridad (Azul vs Amarillo / Impar vs Par):
     * Impares (Azules en la espiral): 'a'=1 (54), 'c'=3 (52), 'e'=5 (69), 'g'=7 (107), 'i'=9 (75) -> Total: 357 chars!
     * Pares (Amarillos en la espiral): 'b'=2 (49), 'd'=4 (49), 'f'=6 (57), 'h'=8 (58) -> Total: 213 chars!
   - Representación en matrices rectangulares basadas en factores de 570 (19x30, 30x19, 38x15, 15x38, 10x57, 57x10).
   - Lectura por columnas y diagonales de la matriz.
   - Evaluación en candados AES y en la Receta Cósmica de 4 partes.
"""

import os
import sys
import json
import hashlib
import binascii
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

with open('puzzles/gsmg_5btc/bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    bloques = json.load(f)
FAED = bloques['faed']
assert len(FAED) == 570

CANDADOS = {
    'salph_inner': {
        'salt': bytes.fromhex('3ab585348552415d'),
        'ct': bytes.fromhex('8705f013d80921008779953bf68bcfcb2f08575027582b6bca501bca264decd210e3beac94f066b1d44c8cb5f98884d623258ffb4e8c1482ef3b4be289e6eb2d1f435fb0800c73295fc3bbca0c93a0cb')
    },
    'p32_trailing': {
        'salt': bytes.fromhex('b45a5e3d827593ca'),
        'ct': bytes.fromhex('9efd1e4c7d0d0f5ee66b537c35e69e4695079a0b12bc88eb62d8816f5686be6cfb16e4313fa48c26f0eb5e8d8ee29bc1e5f8f822184a45050f22f77c3a078027a00f22ea891041c2c2f688e146eb493f')
    },
    'cosmic': {
        'salt': bytes.fromhex('2d3f6fe06dc950e6'),
        'ct': binascii.unhexlify(
            '35368a33fae68222ebdfaa87da6a60dbfaeb66014ba361f6c77bb32a93fb5f25a7431e2ec2cfa0303ba4128ba741bd3122c366ffef616eb88390c50d53c306d15b2259eb4dfc9497e69f88461fbf41d6b0542ab77f7c461bdca5968233b8214f'
        )
    }
}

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

def test_candados(name, cand_str):
    pw_bytes = cand_str.encode('utf-8')
    pws = [pw_bytes, hashlib.sha256(pw_bytes).hexdigest().encode('utf-8')]
    hits = []
    
    for cname, cdata in CANDADOS.items():
        for pw in pws:
            for md in ['sha256', 'md5']:
                k, iv = evp_bytes_to_key(pw, cdata['salt'], key_len=32, iv_len=16, md=md)
                try:
                    c = AES.new(k, AES.MODE_CBC, iv)
                    pt = c.decrypt(cdata['ct'])
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        clean = pt[:-pad]
                        # Medir racha
                        streak = 0
                        max_s = 0
                        for b in clean:
                            if 32 <= b <= 126 or b in (9, 10, 13):
                                streak += 1
                                if streak > max_s: max_s = streak
                            else:
                                streak = 0
                        hits.append((cname, md, max_s, clean))
                except Exception:
                    pass
    return hits

def main():
    print("=" * 80)
    print("EXPERIMENTO 359: TOPOLOGÍA Y DUALIDAD YIN-YANG SOBRE FAED (570 CARACTERES)")
    print("=" * 80)

    candidatos_yinyang = {}

    # 1. Partición Dual Primos Básicos vs Compuestos
    primos_set = {'b', 'c', 'e', 'g'}
    faed_primos = "".join(c for c in FAED if c in primos_set)
    faed_no_primos = "".join(c for c in FAED if c not in primos_set)
    print(f"Primos básicos en faed: {len(faed_primos)} chars | No-primos: {len(faed_no_primos)} chars")
    
    candidatos_yinyang["faed_primos_277"] = faed_primos
    candidatos_yinyang["faed_no_primos_293"] = faed_no_primos
    candidatos_yinyang["faed_primos_rev"] = faed_primos[::-1]
    candidatos_yinyang["faed_no_primos_rev"] = faed_no_primos[::-1]

    # 2. Partición por Paridad (Regla Génesis: Azul=Impar, Amarillo=Par)
    impares_set = {'a', 'c', 'e', 'g', 'i'} # 1, 3, 5, 7, 9
    pares_set = {'b', 'd', 'f', 'h'}        # 2, 4, 6, 8
    faed_impares = "".join(c for c in FAED if c in impares_set)
    faed_pares = "".join(c for c in FAED if c in pares_set)
    print(f"Impares (Azules) en faed: {len(faed_impares)} chars | Pares (Amarillos): {len(faed_pares)} chars")
    
    candidatos_yinyang["faed_impares_357"] = faed_impares
    candidatos_yinyang["faed_pares_213"] = faed_pares
    candidatos_yinyang["faed_impares_rev"] = faed_impares[::-1]
    candidatos_yinyang["faed_pares_rev"] = faed_pares[::-1]

    # 3. Representación Matricial (Lectura por Columnas)
    for filas, cols in [(19, 30), (30, 19), (15, 38), (38, 15), (10, 57), (57, 10)]:
        # Matriz por filas
        grid = [FAED[r*cols:(r+1)*cols] for r in range(filas)]
        # Lectura por columnas (transposición)
        trans = "".join("".join(grid[r][c] for r in range(filas)) for c in range(cols))
        candidatos_yinyang[f"faed_trans_{filas}x{cols}"] = trans
        candidatos_yinyang[f"faed_trans_{filas}x{cols}_rev"] = trans[::-1]

    print(f"\nTotal variantes de faed generadas: {len(candidatos_yinyang)}")

    # 4. Ensamble Cósmico con cada variante de faed
    msl = "6108766549978798108108736759668"
    lw = "ciaobellao"
    
    recetas = {}
    for ybp in ["479", "484", "157", "143", "157143", "143157", "24"]:
        for f_name, f_val in list(candidatos_yinyang.items())[:8]:
            # Combinación directa y con sha256
            recetas[f"{ybp}_{f_name}_raw"] = f"{ybp}{msl}{lw}{f_val[:32]}"
            recetas[f"{ybp}_{f_name}_h"] = f"{ybp}{msl}{lw}{hashlib.sha256(f_val.encode()).hexdigest()}"

    total_probar = len(candidatos_yinyang) + len(recetas)
    print(f"Total contraseñas a evaluar contra candados AES: {total_probar}")

    total_ops = 0
    paddings = 0
    real_hits = 0

    todos = {**candidatos_yinyang, **recetas}
    for name, s in todos.items():
        hits = test_candados(name, s)
        total_ops += len(CANDADOS) * 2 * 2
        for cname, md, streak, pt in hits:
            paddings += 1
            if streak >= 24 or b'gsmg' in pt.lower() or b'bitcoin' in pt.lower():
                real_hits += 1
                print(f"\n[🚨 HIT REAL EN CANDADO {cname}! 🚨]")
                print(f"Candidato: {name} (md={md}, streak={streak})")
                print(f"Plaintext: {pt[:64]}")

    print("\n" + "=" * 80)
    print(f"RESULTADOS EXPERIMENTO 359:")
    print(f"Total operaciones AES: {total_ops}")
    print(f"Eventos de padding estocástico: {paddings}")
    print(f"Aciertos reales: {real_hits}")
    print("=" * 80)

if __name__ == '__main__':
    main()

