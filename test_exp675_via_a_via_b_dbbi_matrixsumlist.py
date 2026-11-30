"""
================================================================================
GSMG 5 BTC - EXPERIMENTO 675: AUDITORÍA FORENSE VÍA A Y VÍA B
================================================================================
Objetivo:
  Ejecución exhaustiva de Vía A y Vía B sobre dbbi, M91, s0 y matrixsumlist:
  1. VÍA A (Estructura 7x13 de dbbi, columnas saturadas en 'b', dígrafos 'be',
     base 9/10 y tail de 64 caracteres).
  2. VÍA B (Acoplamiento de columnas con el palíndromo matrixsumlist de 13 elementos,
     modulaciones mod 9/10/26, pivote #FEFEFE en (7,4)<->(4,7)).
  3. AUDITORÍA CRIPTOGRÁFICA DUAL:
     - KDF OpenSSL (sha256 y md5) contra ct_p32_trailing.txt y ct_salphaseion.txt.
     - Verificación directa secp256k1 (escalares 256-bit derivados de 81 chars base-9)
       contra direcciones de Half (1GSMG1...) y Lucy (17ucy...).
  4. CONTROLES OBLIGATORIOS:
     - Positivo Real Fase 2 y Fase 3.2.
     - Positivo Plantado en Bucle (Ablación/In-Loop Control).
================================================================================
"""

import os
import sys
import math
import hashlib
import base64
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import ecdsa

BASE_DIR = Path(__file__).resolve().parent

# Constantes del Tablero Unificado y del Puzzle
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
DIAG14 = "FUBCDORA.LETHI"
MATRIXSUMLIST = [23, 19, 21, 23, 22, 21, 20, 21, 22, 23, 21, 19, 23]

# Hashes de direcciones de premio
HASH160_HALF = bytes.fromhex("a9553269572a317e39f0f518cb87c1a0ee1dbae4")
HASH160_LUCY = bytes.fromhex("4bc468447fe1b048ad030a2f9a125478eabc4ed6")
SECP_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# ------------------------------------------------------------------------------
# 1. FUNCIONES CRIPTOGRÁFICAS Y ORÁCULO DE VALIDACIÓN
# ------------------------------------------------------------------------------
def pubkey_to_hash160(pub_bytes: bytes) -> bytes:
    s = hashlib.sha256(pub_bytes).digest()
    r = hashlib.new('ripemd160')
    r.update(s)
    return r.digest()

def check_secp256k1_privkey(k_bytes: bytes):
    if len(k_bytes) != 32:
        return False, None
    scalar = int.from_bytes(k_bytes, 'big')
    if not (1 <= scalar < SECP_N):
        return False, None
    try:
        sk = ecdsa.SigningKey.from_secret_exponent(scalar, curve=ecdsa.SECP256k1)
        vk = sk.verifying_key
        # No comprimida
        pub_uncomp = b'\x04' + vk.to_string()
        if pubkey_to_hash160(pub_uncomp) == HASH160_HALF:
            return True, "HALF (1GSMG1JC...)"
        if pubkey_to_hash160(pub_uncomp) == HASH160_LUCY:
            return True, "LUCY (17ucy1K9...)"
        # Comprimida
        x = vk.pubkey.point.x()
        y = vk.pubkey.point.y()
        prefix = b'\x02' if (y % 2 == 0) else b'\x03'
        pub_comp = prefix + x.to_bytes(32, 'big')
        h_comp = pubkey_to_hash160(pub_comp)
        if h_comp == HASH160_HALF:
            return True, "HALF (1GSMG1JC... comp)"
        if h_comp == HASH160_LUCY:
            return True, "LUCY (17ucy1K9... comp)"
    except Exception:
        pass
    return False, None

def unpad_pkcs7(pt: bytes):
    if not pt or len(pt) % 16 != 0:
        return None
    p = pt[-1]
    if 1 <= p <= 16 and pt[-p:] == bytes([p]) * p:
        return pt[:-p]
    return None

def decrypt_aes_cbc(ct: bytes, key: bytes, iv: bytes):
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    return decryptor.update(ct)

def openssl_kdf(passphrase: bytes, salt: bytes, md: str = "sha256"):
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    d = b""
    out = b""
    while len(out) < 48:
        d = dg(d + passphrase + salt).digest()
        out += d
    return out[:32], out[32:48]

def racha_imprimible(data: bytes) -> int:
    best = cur = 0
    for b in data:
        if 32 <= b <= 126 or b in (9, 10, 13):
            cur += 1
            if cur > best:
                best = cur
        else:
            cur = 0
    return best

def evaluar_descifrado(ct_raw: bytes, passphrase: bytes, md: str = "sha256"):
    if len(ct_raw) < 16 or not ct_raw.startswith(b"Salted__"):
        return None
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    key, iv = openssl_kdf(passphrase, salt, md=md)
    pt_nopad = decrypt_aes_cbc(ct_enc, key, iv)
    pt_unpadded = unpad_pkcs7(pt_nopad)

    # Nivel 1: Chequeo de secp256k1 en ventanas de 32 bytes (con padding)
    if pt_unpadded and len(pt_unpadded) >= 32:
        for offset in range(len(pt_unpadded) - 31):
            chunk = pt_unpadded[offset:offset+32]
            is_prize, wallet = check_secp256k1_privkey(chunk)
            if is_prize:
                return {"tipo": "SECP256K1_HIT", "wallet": wallet, "md": md, "offset": offset, "pt": pt_unpadded}

    # Nivel 2: Racha imprimible >= 24 (con padding)
    if pt_unpadded:
        racha = racha_imprimible(pt_unpadded)
        if racha >= 24:
            return {"tipo": "ASCII_HIT", "racha": racha, "md": md, "pt": pt_unpadded}

    # Nivel 3: Chequeo secp256k1 en modo -nopad
    if len(pt_nopad) >= 32:
        for offset in range(len(pt_nopad) - 31):
            chunk = pt_nopad[offset:offset+32]
            is_prize, wallet = check_secp256k1_privkey(chunk)
            if is_prize:
                return {"tipo": "SECP256K1_NOPAD_HIT", "wallet": wallet, "md": md, "offset": offset, "pt": pt_nopad}

    return None

# ------------------------------------------------------------------------------
# 2. GENERADORES DE CANDIDATOS: VÍA A Y VÍA B
# ------------------------------------------------------------------------------
def generar_candidatos_via_a():
    """Genera candidatos de la Vía A: 7x13, dígrafos be, columnas saturadas y tail 64."""
    cands = set()

    # 1.1 Columnas y lecturas 7x13
    grid_7x13 = [DBBI[r*13 : (r+1)*13] for r in range(7)]
    cols_7x13 = ["".join(grid_7x13[r][c] for r in range(7)) for c in range(13)]

    # Concatenación de columnas
    cands.add("".join(cols_7x13))
    cands.add("".join(reversed(cols_7x13)))
    cands.add("".join(col[::-1] for col in cols_7x13))
    cands.add("".join(reversed([col[::-1] for col in cols_7x13])))

    # Boustrophedon columnas
    boustro_cols = []
    for c, col in enumerate(cols_7x13):
        boustro_cols.append(col if c % 2 == 0 else col[::-1])
    cands.add("".join(boustro_cols))

    # 1.2 Columnas saturadas en 'b': C4, C6, C10
    c4 = cols_7x13[4]   # bbbbbei
    c6 = cols_7x13[6]   # bbbbcbb
    c10 = cols_7x13[10] # bbhbbia
    cands.add(c4 + c6 + c10)
    cands.add(c10 + c6 + c4)
    # Extraer caracteres no 'b' de esas columnas
    non_b_c4 = "".join([ch for ch in c4 if ch != 'b'])    # ei
    non_b_c6 = "".join([ch for ch in c6 if ch != 'b'])    # c
    non_b_c10 = "".join([ch for ch in c10 if ch != 'b'])  # hia
    cands.add(non_b_c4 + non_b_c6 + non_b_c10)           # eichia
    cands.add(non_b_c10 + non_b_c6 + non_b_c4)           # hiacei
    cands.add(non_b_c4 + non_b_c10 + non_b_c6)
    cands.add("eichbia")
    cands.add("eicbhia")

    # 1.3 Dígrafos 'be'
    # Sustitución de 'be'
    cands.add(DBBI.replace("be", "b"))    # 81 chars
    cands.add(DBBI.replace("be", "e"))    # 81 chars
    cands.add(DBBI.replace("be", ""))     # 71 chars
    cands.add(DBBI.replace("be", " "))    # delimitado por espacio
    cands.add(DBBI.replace("be", "_"))
    cands.add(DBBI.replace("be", "0"))
    cands.add(DBBI.replace("be", "1"))
    
    # Segmentos divididos por 'be'
    segs = [s for s in DBBI.split("be") if s]
    for seg in segs:
        cands.add(seg)
    cands.add("".join(segs))
    cands.add("".join(reversed(segs)))
    cands.add("-".join(segs))
    cands.add(" ".join(segs))

    # 1.4 Tail de 64 caracteres (dbbi[27:91]) y Head de 27
    head27 = DBBI[:27]
    tail64 = DBBI[27:]
    cands.add(head27)
    cands.add(tail64)
    cands.add(tail64[::-1])
    # Matriz 8x8 de tail64
    grid_8x8 = [tail64[r*8 : (r+1)*8] for r in range(8)]
    cols_8x8 = ["".join(grid_8x8[r][c] for r in range(8)) for c in range(8)]
    cands.add("".join(cols_8x8))
    cands.add("".join(reversed(cols_8x8)))

    # Combinación con M91 tail y head
    m91_head27 = M91[:27]
    m91_tail64 = M91[27:]
    cands.add(head27 + m91_tail64)
    cands.add(m91_head27 + tail64)

    return list(cands)

def generar_candidatos_via_b():
    """Genera candidatos de la Vía B: acoplamiento con matrixsumlist, mod 9/10/26, pivote #FEFEFE."""
    cands = set()

    grid_7x13 = [DBBI[r*13 : (r+1)*13] for r in range(7)]
    m91_7x13 = [M91[r*13 : (r+1)*13] for r in range(7)]

    # Modulaciones mod 9 (+S y -S)
    res_add_mod9 = []
    res_sub_mod9 = []
    for r in range(7):
        for c in range(13):
            v = ord(grid_7x13[r][c]) - ord('a')
            s = MATRIXSUMLIST[c]
            res_add_mod9.append(chr(ord('a') + ((v + s) % 9)))
            res_sub_mod9.append(chr(ord('a') + ((v - s) % 9)))
    str_add_mod9 = "".join(res_add_mod9)
    str_sub_mod9 = "".join(res_sub_mod9)
    cands.add(str_add_mod9)
    cands.add(str_sub_mod9)
    cands.add(str_add_mod9[:27])
    cands.add(str_add_mod9[27:])
    cands.add(str_sub_mod9[:27])
    cands.add(str_sub_mod9[27:])

    # Modulaciones mod 10 (0..9)
    res_add_mod10 = []
    res_sub_mod10 = []
    for r in range(7):
        for c in range(13):
            v = ord(grid_7x13[r][c]) - ord('a')
            s = MATRIXSUMLIST[c]
            res_add_mod10.append(str((v + s) % 10))
            res_sub_mod10.append(str((v - s) % 10))
    cands.add("".join(res_add_mod10))
    cands.add("".join(res_sub_mod10))

    # Modulaciones mod 26 sobre M91
    res_m91_add = []
    res_m91_sub = []
    for r in range(7):
        for c in range(13):
            v = ord(m91_7x13[r][c]) - ord('A')
            s = MATRIXSUMLIST[c]
            res_m91_add.append(chr(ord('A') + ((v + s) % 26)))
            res_m91_sub.append(chr(ord('A') + ((v - s) % 26)))
    cands.add("".join(res_m91_add))
    cands.add("".join(res_m91_sub))

    # Diferencia s0 = (dbbi - M91) mod 26 acoplada con matrixsumlist
    s0_list = []
    for d, m in zip(DBBI, M91):
        v = (ord(d) - ord('a')) - (ord(m) - ord('A'))
        s0_list.append(v % 26)
    
    s0_add_s = []
    s0_sub_s = []
    for idx_char, val in enumerate(s0_list):
        c = idx_char % 13
        s = MATRIXSUMLIST[c]
        s0_add_s.append(chr(ord('A') + ((val + s) % 26)))
        s0_sub_s.append(chr(ord('A') + ((val - s) % 26)))
    cands.add("".join(s0_add_s))
    cands.add("".join(s0_sub_s))

    # Pivote #FEFEFE en (7,4) = 'h' en dbbi <-> (4,7) = 'H' en M91
    # Offset relativo del pivote: shift = ord('h') - ord('a') = 7
    shift_pivot = 7
    cands.add("".join(chr(ord('a') + ((ord(ch) - ord('a') + shift_pivot) % 9)) for ch in DBBI))
    cands.add("".join(chr(ord('a') + ((ord(ch) - ord('a') - shift_pivot) % 9)) for ch in DBBI))
    cands.add("".join(chr(ord('A') + ((ord(ch) - ord('A') + shift_pivot) % 26)) for ch in M91))
    cands.add("".join(chr(ord('A') + ((ord(ch) - ord('A') - shift_pivot) % 26)) for ch in M91))

    # Añadir variantes mayúsculas y minúsculas
    expanded = set()
    for cand in cands:
        expanded.add(cand)
        expanded.add(cand.upper())
        expanded.add(cand.lower())
    return list(expanded)

def generar_escalares_secp256k1_via_a_b():
    """Genera escalares de 32 bytes derivados de números en base 9 / base 10."""
    scalars = []

    # 1. 81 caracteres base 9 resultantes de colapsar 'be' -> 'b'
    dbbi_81_b = DBBI.replace("be", "b")
    val_81_b = 0
    for ch in dbbi_81_b:
        val_81_b = val_81_b * 9 + (ord(ch) - ord('a'))
    b32 = val_81_b.to_bytes((val_81_b.bit_length() + 7) // 8, 'big')
    if len(b32) == 32:
        scalars.append(("dbbi_81_b_big", b32))
        scalars.append(("dbbi_81_b_little", b32[::-1]))
    elif len(b32) > 32:
        scalars.append(("dbbi_81_b_cut32", b32[:32]))
        scalars.append(("dbbi_81_b_cut32_rev", b32[:32][::-1]))

    # 2. 81 caracteres base 9 resultantes de colapsar 'be' -> 'e'
    dbbi_81_e = DBBI.replace("be", "e")
    val_81_e = 0
    for ch in dbbi_81_e:
        val_81_e = val_81_e * 9 + (ord(ch) - ord('a'))
    b32_e = val_81_e.to_bytes((val_81_e.bit_length() + 7) // 8, 'big')
    if len(b32_e) == 32:
        scalars.append(("dbbi_81_e_big", b32_e))
        scalars.append(("dbbi_81_e_little", b32_e[::-1]))
    elif len(b32_e) > 32:
        scalars.append(("dbbi_81_e_cut32", b32_e[:32]))

    # 3. Hash SHA256 de las variantes de Via A y Via B
    cands_a = generar_candidatos_via_a()
    cands_b = generar_candidatos_via_b()
    for c in cands_a + cands_b:
        h = hashlib.sha256(c.encode('utf-8')).digest()
        scalars.append((f"sha256_{c[:10]}", h))
        scalars.append((f"sha256_rev_{c[:10]}", h[::-1]))

    return scalars

# ------------------------------------------------------------------------------
# 3. AUDITORÍA FORENSE EJECUTORA
# ------------------------------------------------------------------------------
def main():
    print("=" * 84)
    print("GSMG 5 BTC - EXP 675: AUDITORÍA FORENSE VÍA A Y VÍA B (7x13, 'be', MATRIXSUMLIST)")
    print("=" * 84)

    # Controles Positivos Reales
    print("\n[1/5] Verificación de Controles Positivos Reales...")
    ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text(encoding="utf-8").strip())
    ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text(encoding="utf-8").strip())

    h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    phase32_ans = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    h_p32 = hashlib.sha256(phase32_ans.encode("utf-8")).hexdigest().encode("ascii")

    hit_p2 = evaluar_descifrado(ct_p2, h_p2, md="sha256")
    hit_p32 = evaluar_descifrado(ct_p32, h_p32, md="sha256")

    assert hit_p2 and hit_p2["tipo"] == "ASCII_HIT", f"FALLÓ Control Positivo Fase 2: {hit_p2}"
    assert hit_p32 and hit_p32["tipo"] == "ASCII_HIT", f"FALLÓ Control Positivo Fase 3.2: {hit_p32}"
    print(f"  ✓ Control Positivo Real Fase 2: PASS (racha={hit_p2['racha']})")
    print(f"  ✓ Control Positivo Real Fase 3.2: PASS (racha={hit_p32['racha']})")

    # Control Positivo Plantado en Bucle
    print("\n[2/5] Verificación de Control Positivo Plantado In-Loop...")
    planted_pw = b"PLANTED_CONTROL_EXP675_TEST"
    planted_salt = os.urandom(8)
    planted_k, planted_iv = openssl_kdf(planted_pw, planted_salt, md="sha256")
    planted_pt = b"THIS IS A PLANTED POSITIVE CONTROL VERIFYING ORACLE FUNCTIONALITY EXACTLY"
    # Pad PKCS#7
    pad_len = 16 - (len(planted_pt) % 16)
    planted_pt_padded = planted_pt + bytes([pad_len]) * pad_len
    cipher = Cipher(algorithms.AES(planted_k), modes.CBC(planted_iv), backend=default_backend())
    enc = cipher.encryptor()
    planted_ct = b"Salted__" + planted_salt + enc.update(planted_pt_padded)
    hit_planted = evaluar_descifrado(planted_ct, planted_pw, md="sha256")
    assert hit_planted and hit_planted["tipo"] == "ASCII_HIT", "FALLÓ Control Positivo Plantado"
    print("  ✓ Control Positivo Plantado In-Loop: PASS")

    # Cargar Candados Objetivo
    print("\n[3/5] Cargando Candados Objetivo...")
    ct_p32_trail = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text(encoding="utf-8").strip())
    ct_salph = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").strip())
    print(f"  • ct_p32_trailing.txt ({len(ct_p32_trail)}B raw)")
    print(f"  • ct_salphaseion.txt  ({len(ct_salph)}B raw)")

    # Generar Candidatos Vía A y Vía B
    print("\n[4/5] Generación de Candidatos Vía A y Vía B...")
    cands_a = generar_candidatos_via_a()
    cands_b = generar_candidatos_via_b()
    all_cands = list(set(cands_a + cands_b))
    print(f"  • Candidatos Vía A: {len(cands_a)}")
    print(f"  • Candidatos Vía B: {len(cands_b)}")
    print(f"  • Total Candidatos Únicos de Passphrase: {len(all_cands)}")

    # Ejecutar Evaluación AES (sha256 y md5)
    print("\n[5/5] Ejecutando Auditoría Dual AES y Verificador secp256k1...")
    hits_aes = []
    ops_aes = 0
    for cand in all_cands:
        raw_b = cand.encode('utf-8')
        sha_hex = hashlib.sha256(raw_b).hexdigest().encode('ascii')
        md5_hex = hashlib.md5(raw_b).hexdigest().encode('ascii')
        sha_bin = hashlib.sha256(raw_b).digest()

        pw_list = [
            ("raw", raw_b),
            ("sha256_hex", sha_hex),
            ("md5_hex", md5_hex),
            ("sha256_bin", sha_bin)
        ]

        for pw_label, pw_bytes in pw_list:
            for md in ("sha256", "md5"):
                ops_aes += 2
                # Target 1: ct_p32_trailing
                res1 = evaluar_descifrado(ct_p32_trail, pw_bytes, md=md)
                if res1:
                    hits_aes.append({"target": "ct_p32_trailing.txt", "cand": cand, "label": pw_label, "hit": res1})
                # Target 2: ct_salphaseion
                res2 = evaluar_descifrado(ct_salph, pw_bytes, md=md)
                if res2:
                    hits_aes.append({"target": "ct_salphaseion.txt", "cand": cand, "label": pw_label, "hit": res2})

    print(f"  • Operaciones AES Evaluadas: {ops_aes}")
    print(f"  • Hits AES Detectados: {len(hits_aes)}")

    # Ejecutar Verificación Directa secp256k1
    scalars = generar_escalares_secp256k1_via_a_b()
    print(f"\n  • Evaluando {len(scalars)} escalares secp256k1 directos contra HALF y LUCY...")
    hits_secp = []
    for desc, sk_bytes in scalars:
        is_prize, wallet = check_secp256k1_privkey(sk_bytes)
        if is_prize:
            hits_secp.append({"desc": desc, "wallet": wallet, "key": sk_bytes.hex()})

    print(f"  • Hits secp256k1 Detectados: {len(hits_secp)}")

    print("\n" + "=" * 84)
    print("RESUMEN EXP 675:")
    print("=" * 84)
    print(f"  • Candidatos probados: {len(all_cands)}")
    print(f"  • Total Operaciones AES: {ops_aes}")
    print(f"  • Total Escalares secp256k1: {len(scalars)}")
    print(f"  • Controles Positivos (Fase 2, Fase 3.2, In-Loop): 3/3 PASS")
    print(f"  • Total Hits Criptográficos: {len(hits_aes) + len(hits_secp)}")

    if hits_aes or hits_secp:
        print("\n🚨🚨🚨 ¡¡¡HITS CRIPTOGRÁFICOS ENCONTRADOS!!! 🚨🚨🚨")
        for h in hits_aes:
            print("  [AES]", h)
        for h in hits_secp:
            print("  [SECP]", h)
    else:
        print("\n✓ Cierre formal: 0 hits criptográficos en Vía A y Vía B sobre los candados aislados.")
        print("✓ Confirmado: Ni las permutaciones directas de 7x13, ni el filtrado de dígrafos 'be',")
        print("  ni la modulación lineal con matrixsumlist abren ct_p32_trailing o ct_salphaseion de forma aislada.")
    print("=" * 84)

if __name__ == "__main__":
    main()
