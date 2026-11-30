#!/usr/bin/env python3
"""
Experimento 357 — Movimiento Q: faed como yinyang, Reversa y Oráculo Calibrado sin Ceguera.

Hipótesis de Paso 3:
1. En la anatomía de SalPhaseIon:
   - abba1 (104) = matrixsumlist
   - agda (63)   = lastwordsbeforearchichoice
   - cfob (29)   = thispassword
   - dbbi (91)   = precede a matrixsumlist (exactamente como yellowblueprimes)
   - faed (570)  = sucede a matrixsumlist (exactamente como yinyang)
2. Se evalúa faed (570 caracteres) bajo:
   - Lectura forward y Reversa ("return to source codes" / H8)
   - Reemplazo y supresión de 'c' ('C' DEL 'o')
   - Agrupación en bloques rectangulares (divisores de 570: 190x3, 114x5, 95x6, 57x10, 38x15)
   - Separación de los 277 primos básicos {b,c,e,g} y 293 no-primos {a,d,f,h,i}
   - Interacción directa como 4.º ingrediente de la Receta Cósmica (con yellowblueprimes y matrixsumlist)
3. Oráculo calibrado contra los candados salph_inner, p32_trailing, cosmic y Wallets.
"""

import hashlib
import binascii
from Crypto.Cipher import AES
import ecdsa

import json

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

TARGET_HASH160 = {
    'Half': bytes.fromhex('a9553269572a317e39f0f518cb87c1a0ee1dbae4'),
    'Lucy': bytes.fromhex('4bc468447fe1b048ad030a2f9a125478eabc4ed6')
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

def max_printable_streak(b: bytes) -> int:
    cur = 0
    mx = 0
    for byte in b:
        if 32 <= byte <= 126 or byte in (9, 10, 13):
            cur += 1
            if cur > mx: mx = cur
        else:
            cur = 0
    return mx

def test_aes_candado(candado_name, key, iv, raw_candado):
    try:
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = cipher.decrypt(raw_candado['ct'])
        pad_len = pt[-1]
        if 1 <= pad_len <= 16 and pt[-pad_len:] == bytes([pad_len]) * pad_len:
            clean = pt[:-pad_len]
            streak = max_printable_streak(clean)
            return True, streak, clean
    except Exception:
        pass
    return False, 0, b''

def run_experiment():
    print("=" * 80)
    print("EXPERIMENTO 357: FAED COMO YINYANG, REVERSA Y RECETA CÓSMICA CALIBRADA")
    print("=" * 80)

    # 1. Candidatos de faed
    candidatos_faed = {}
    
    # Forward y Reversa
    candidatos_faed["faed_fwd"] = FAED
    candidatos_faed["faed_rev"] = FAED[::-1]
    
    # Con 'c' -> '0' ('C' DEL 'o')
    map_digs = {chr(ord('a')+i): str(i+1) for i in range(9)}
    map_digs['c'] = '0'
    candidatos_faed["faed_c0_fwd"] = "".join(map_digs[c] for c in FAED)
    candidatos_faed["faed_c0_rev"] = "".join(map_digs[c] for c in FAED[::-1])
    
    # Con supresión de 'c' (DEL 'c') -> 518 chars
    candidatos_faed["faed_del_c_fwd"] = FAED.replace('c', '')
    candidatos_faed["faed_del_c_rev"] = FAED[::-1].replace('c', '')

    # Subbloques de 190 (570 = 3 * 190)
    b190_1 = FAED[:190]
    b190_2 = FAED[190:380]
    b190_3 = FAED[380:]
    candidatos_faed["faed_b190_1"] = b190_1
    candidatos_faed["faed_b190_2"] = b190_2
    candidatos_faed["faed_b190_3"] = b190_3

    # Ensamble de la Receta Cósmica:
    # 1. yellowblueprimes = [479, 484, 157, 143, 24]
    # 2. matrixsumlist = 6108766549978798108108736759668
    # 3. lastwordsbeforearchichoice = ciaobellao
    # 4. yinyang = candidatos_faed
    msl = "6108766549978798108108736759668"
    lw = "ciaobellao"
    
    receta_candidatos = {}
    for ybp in ["479", "484", "157", "143", "157143", "143157", "24"]:
        for f_name, f_val in candidatos_faed.items():
            # Con sha256 del faed candidato o resumen
            h_f = hashlib.sha256(f_val.encode('utf-8')).hexdigest()
            receta_candidatos[f"receta_{ybp}_{f_name}_raw"] = f"{ybp}{msl}{lw}{f_val[:32]}"
            receta_candidatos[f"receta_{ybp}_{f_name}_sha"] = f"{ybp}{msl}{lw}{h_f}"
            receta_candidatos[f"receta_{ybp}_{f_name}_tail"] = f"{ybp}{msl}{lw}{f_val[-32:]}"

    total_candidates = len(candidatos_faed) + len(receta_candidatos)
    print(f"Total candidatos de faed y combinaciones cósmicas generados: {total_candidates}")

    total_aes_tests = 0
    padding_hits = 0
    real_aes_hits = 0

    print("\n--- EVALUACIÓN CRIPTOGRÁFICA MULTICAPA ---")

    todos = {**candidatos_faed, **receta_candidatos}
    for name, cand in todos.items():
        pw_bytes = cand.encode('utf-8')
        passwords_to_test = [pw_bytes, hashlib.sha256(pw_bytes).hexdigest().encode('utf-8')]

        for cname, cdata in CANDADOS.items():
            for pw in passwords_to_test:
                for md in ['sha256', 'md5']:
                    key, iv = evp_bytes_to_key(pw, cdata['salt'], key_len=32, iv_len=16, md=md)
                    total_aes_tests += 1
                    ok, streak, pt = test_aes_candado(cname, key, iv, cdata)
                    if ok:
                        padding_hits += 1
                        if streak >= 24 or b'gsmg' in pt.lower() or b'bitcoin' in pt.lower() or b'private' in pt.lower():
                            real_aes_hits += 1
                            print(f"\n[🚨 AES HIT EN CANDADO {cname}! 🚨]")
                            print(f"Candidato: {name} (KDF {md})")
                            print(f"Plaintext (streak {streak}): {pt[:64]}")

    print("\n--- RESULTADOS EXPERIMENTO 357 ---")
    print(f"Total operaciones AES ejecutadas: {total_aes_tests}")
    print(f"Eventos de padding PKCS#7 estocástico: {padding_hits} (esperado por azar: ~{total_aes_tests // 256})")
    print(f"Aciertos reales en candados AES: {real_aes_hits}")
    print("=" * 80)

if __name__ == '__main__':
    run_experiment()
