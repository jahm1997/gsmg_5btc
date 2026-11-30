"""
test_exp449_poda_bidireccional_del_zero.py
Paso 1: Ataque Bidireccional (Poda Arquimediana + 2-Ádica) y Máscaras DEL / Zero-Out
sobre dbbi (91 chars) y faed (570 chars).
Bajo protocolo /strict-compliance.
"""

import os
import sys
import json
import base64
import hashlib
import re

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle
from analizar_azules_espiral import generate_ccw_spiral

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
    sopa = f.read().strip()

sec0 = sopa.split("z")[0]
m = re.search(r"([ab]{104})", sec0)
dbbi = sec0[:m.start()]
faed = sec0[m.end():]

board = json.load(open(os.path.join(BASE_DIR, "tablero_genesis_14x14.json")))

# Cargar oráculos
with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_cosmic.txt"), "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

A1Z9 = {c: str(ord(c) - ord('a') + 1) for c in 'abcdefghi'}
BIFID = {'d': '0', 'b': '1', 'i': '2', 'f': '3', 'h': '4', 'c': '5', 'e': '6', 'g': '7', 'a': '8', 'k': '9'}

def is_az(b: int) -> bool:
    return 97 <= b <= 122

def is_printable(data: bytes) -> bool:
    return all(32 <= b <= 126 for b in data)

print("=== 1. ANÁLISIS 2-ÁDICO (DERECHA, ÚLTIMOS 16 CHARS) ===")
for name, seq in [("dbbi", dbbi), ("faed", faed)]:
    tail16 = seq[-16:]
    for map_name, mp in [("A1Z9", A1Z9), ("BIFID", BIFID)]:
        d_tail = [mp[c] for c in tail16]
        
        # A) Puesta a cero ('0') en tail16 (2^16 = 65536 máscaras)
        zero_az2 = []
        for mask in range(1 << 16):
            s = "".join('0' if (mask >> (15 - i)) & 1 else d_tail[i] for i in range(16))
            val = int(s) % 65536
            b1, b2 = val >> 8, val & 0xFF
            if is_az(b1) and is_az(b2):
                zero_az2.append((bin(mask).count('1'), s, bytes([b1, b2]).decode('ascii')))
        
        # B) Borrado (DEL) en tail16 (dejando >= 8 dígitos)
        del_az1 = []
        for mask in range(1 << 16):
            s = "".join(d_tail[i] for i in range(16) if not ((mask >> (15 - i)) & 1))
            if len(s) >= 8:
                b_last = int(s[-8:]) % 256
                if is_az(b_last):
                    del_az1.append((16 - len(s), chr(b_last)))
                    
        # Contar terminaciones más frecuentes con pocos ceros (<= 4 ceros)
        low_zero = [(zc, b_str) for zc, _, b_str in zero_az2 if zc <= 3]
        print(f"{name} [{map_name}] tail16='{tail16}':")
        print(f"   Zero-Out -> pares a..z totales: {len(zero_az2)}, con <=3 ceros: {len(low_zero)} -> ejemplos: {low_zero[:12]}")
        # Mostrar qué letras finales aparecen con <= 2 DELs
        low_del = sorted(set(ch for dc, ch in del_az1 if dc <= 2))
        print(f"   DEL (<=2 borrados) -> último byte a..z posibles: {''.join(low_del)}")

print("\n=== 2. ANÁLISIS ARQUIMEDIANO (IZQUIERDA, PRIMEROS 15 CHARS) ===")
# Rangos hexadecimales para 3..5 bytes de 'a..z'
for name, seq in [("dbbi", dbbi), ("faed", faed)]:
    head16 = seq[:16]
    for map_name, mp in [("A1Z9", A1Z9), ("BIFID", BIFID)]:
        d_head = [mp[c] for c in head16]
        valid_prefixes = []
        # Probar DEL sobre los primeros 16 caracteres (borrando entre 0 y 8)
        for mask in range(1 << 16):
            del_cnt = bin(mask).count('1')
            if del_cnt > 6:
                continue
            s = "".join(d_head[i] for i in range(16) if not ((mask >> (15 - i)) & 1))
            if len(s) < 10:
                continue
            # Si la longitud restante total (91 - del_cnt o 570 - del_cnt) se alinea a N bytes
            # Para dbbi, verificamos si los primeros 10 dígitos escalan a bytes a..z (3..4 bytes)
            # Evaluamos para longitud total aproximada entre 20 y 38 bytes (dbbi) o 200-237 bytes (faed)
            # Forma exacta: n_min = int(s + '0'*k), n_max = int(s + '9'*k)
            if name == "dbbi":
                rem_len = 91 - del_cnt - len(s)
                n_min = int(s + '0' * rem_len)
                n_max = int(s + '9' * rem_len)
                bl_min = (n_min.bit_length() + 7) // 8
                bl_max = (n_max.bit_length() + 7) // 8
                if bl_min == bl_max and bl_min > 0:
                    b_min = n_min.to_bytes(bl_min, 'big')[:4]
                    b_max = n_max.to_bytes(bl_max, 'big')[:4]
                    if all(is_az(x) for x in b_min[:3]) and b_min[:3] == b_max[:3]:
                        valid_prefixes.append((del_cnt, bl_min, b_min[:3].decode('ascii'), s))
        print(f"{name} [{map_name}] DEL (<=6 borrados al inicio) con 3 primeros bytes fijos a..z: {len(valid_prefixes)}")
        if valid_prefixes:
            print("   Ejemplos:", valid_prefixes[:10])

print("\n=== 3. MÁSCARAS DETERMINISTAS GLOBALES (DEL Y ZERO-OUT) ===")
def get_primes(n):
    primes = set()
    for x in range(2, n + 1):
        if all(x % p != 0 for p in range(2, int(x**0.5) + 1)):
            primes.add(x)
    return primes

PRIMES_570 = get_primes(570)

# Construir máscaras T13=91 del tablero Génesis
cells_row = [(i, j, board[i][j]) for i in range(14) for j in range(i + 1, 14)]
g_sp = generate_ccw_spiral(14)
cells_sp = sorted([(g_sp[i][j], i, j, board[i][j]) for i in range(14) for j in range(i + 1, 14)], key=lambda x: x[0])

candidatos_globales = []

def add_cand_from_digits(desc: str, dig_str: str):
    if not dig_str:
        return
    try:
        val = int(dig_str, 10)
        if val == 0:
            return
        bl = (val.bit_length() + 7) // 8
        raw_bytes = val.to_bytes(bl, 'big')
        candidatos_globales.append((desc, raw_bytes))
        # Si es texto ASCII imprimible, reportar de inmediato!
        if is_printable(raw_bytes) and len(raw_bytes) >= 4:
            print(f"  [!!! TEXTO ASCII DIRECTO] {desc} ({len(raw_bytes)}B): {raw_bytes}")
    except Exception:
        pass

for seq_name, seq in [("dbbi", dbbi), ("faed", faed)]:
    for map_name, mp in [("A1Z9", A1Z9), ("BIFID", BIFID)]:
        # 3.1 Borrar (DEL) o Cero ('0') por letra individual
        for ch in 'abcdefghi':
            d_del = "".join(mp[c] for c in seq if c != ch)
            d_zer = "".join('0' if c == ch else mp[c] for c in seq)
            add_cand_from_digits(f"{seq_name}_{map_name}_DEL_{ch}", d_del)
            add_cand_from_digits(f"{seq_name}_{map_name}_ZERO_{ch}", d_zer)
        # 3.2 Borrar o Cero por pares b+e, a+b, etc.
        for pair in ['be', 'bf', 'ef', 'ab', 'cd', 'ae']:
            d_del = "".join(mp[c] for c in seq if c not in pair)
            d_zer = "".join('0' if c in pair else mp[c] for c in seq)
            add_cand_from_digits(f"{seq_name}_{map_name}_DEL_{pair}", d_del)
            add_cand_from_digits(f"{seq_name}_{map_name}_ZERO_{pair}", d_zer)
        # 3.3 Posiciones primas / no primas (1-indexed y 0-indexed)
        for idx_mode, offset in [("1idx", 1), ("0idx", 0)]:
            d_del_p = "".join(mp[c] for i, c in enumerate(seq) if (i + offset) not in PRIMES_570)
            d_del_np = "".join(mp[c] for i, c in enumerate(seq) if (i + offset) in PRIMES_570)
            d_zer_p = "".join('0' if (i + offset) in PRIMES_570 else mp[c] for i, c in enumerate(seq))
            d_zer_np = "".join('0' if (i + offset) not in PRIMES_570 else mp[c] for i, c in enumerate(seq))
            add_cand_from_digits(f"{seq_name}_{map_name}_DEL_primes_{idx_mode}", d_del_p)
            add_cand_from_digits(f"{seq_name}_{map_name}_KEEP_primes_{idx_mode}", d_del_np)
            add_cand_from_digits(f"{seq_name}_{map_name}_ZERO_primes_{idx_mode}", d_zer_p)
            add_cand_from_digits(f"{seq_name}_{map_name}_ZERO_nonprimes_{idx_mode}", d_zer_np)

        # 3.4 Múltiplos de 2, 3, 5, 7 (primos del creador)
        for mod in [2, 3, 5, 7]:
            for rem in range(mod):
                d_del = "".join(mp[c] for i, c in enumerate(seq) if (i + 1) % mod != rem)
                d_zer = "".join('0' if (i + 1) % mod == rem else mp[c] for i, c in enumerate(seq))
                add_cand_from_digits(f"{seq_name}_{map_name}_DEL_posmod{mod}eq{rem}", d_del)
                add_cand_from_digits(f"{seq_name}_{map_name}_ZERO_posmod{mod}eq{rem}", d_zer)

# 3.5 Máscaras Génesis T13=91 sobre dbbi
for order_name, cells in [("row", cells_row), ("spiral", cells_sp)]:
    colors = [c[-1] for c in cells]
    for map_name, mp in [("A1Z9", A1Z9), ("BIFID", BIFID)]:
        for target_set_name, target_set in [
            ("W", {'W'}), ("K", {'K'}), ("BY", {'B', 'Y'}),
            ("W_B", {'W', 'B'}), ("K_Y", {'K', 'Y'}),
            ("W_Y", {'W', 'Y'}), ("K_B", {'K', 'B'})
        ]:
            d_del = "".join(mp[dbbi[i]] for i in range(91) if colors[i] not in target_set)
            d_keep = "".join(mp[dbbi[i]] for i in range(91) if colors[i] in target_set)
            d_zer = "".join('0' if colors[i] in target_set else mp[dbbi[i]] for i in range(91))
            add_cand_from_digits(f"dbbi_T13_{order_name}_{map_name}_DEL_{target_set_name}", d_del)
            add_cand_from_digits(f"dbbi_T13_{order_name}_{map_name}_KEEP_{target_set_name}", d_keep)
            add_cand_from_digits(f"dbbi_T13_{order_name}_{map_name}_ZERO_{target_set_name}", d_zer)

# 3.6 Borrado específico de 3 unos [17, 45, 89] (ASCII 127 = DEL, 91 - 3 = 88)
for map_name, mp in [("A1Z9", A1Z9), ("BIFID", BIFID)]:
    d_list = [mp[c] for c in dbbi]
    # Quitar posiciones donde d_list[i] == '1' o índices [17, 45, 89] / [16, 44, 88]
    for idx_set_name, idxs in [("idx_17_45_89", {17, 45, 89}), ("idx_16_44_88", {16, 44, 88})]:
        d_del = "".join(d_list[i] for i in range(91) if i not in idxs)
        add_cand_from_digits(f"dbbi_{map_name}_DEL_{idx_set_name}", d_del)

print(f"\nTotal candidatos globales generados: {len(candidatos_globales)}")

# Evaluar todos contra los oráculos reales (raw bytes, sha256 hex, sha256 digest)
hits = []
total_evals = 0
for desc, raw_b in candidatos_globales:
    # Probar secp256k1 directo si mide 32 bytes
    if len(raw_b) == 32:
        is_p, w_name = gsmg_oracle.check_secp256k1_privkey(raw_b)
        if is_p:
            hits.append(("SECP256K1_DIRECT", desc, "raw", w_name))

    pases = [
        ("raw", raw_b),
        ("sha256_hex", hashlib.sha256(raw_b).hexdigest().encode('ascii')),
        ("sha256_digest", hashlib.sha256(raw_b).digest())
    ]
    for p_name, key_b in pases:
        for md in ["sha256", "md5"]:
            for ct_name, ct_raw in [("salph_inner", ct_salph), ("p32_trailing", ct_p32), ("cosmic", ct_cosmic)]:
                total_evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, key_b, md=md)
                if res:
                    hits.append((ct_name, f"{desc} [{p_name}]", md, res))

print(f"\n=== RESULTADOS EXP 449 ===")
print(f"Total evaluaciones AES: {total_evals}")
print(f"Total HITS reales: {len(hits)}")
for h in hits:
    print("[!] HIT:", h)

