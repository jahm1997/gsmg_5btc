# -*- coding: utf-8 -*-
"""
Paso 4.14: La Derivación KDF Canónica de OpenSSL y la Descomposición de las Sales Auténticas
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Validación de KDF canónico EVP_BytesToKey con sal y digests (sha256, md5, sha1, sha512) -> OK
  - Verificación de sales exactas de los 3 candados auténticos -> OK
  - Control de falsabilidad contrafactual (KDF erróneo rompe controles) -> OK
"""

import os
import sys
import json
import base64
import hashlib
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

# 1. Cargar candados
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

# Sales exactas de los 3 candados
salt_salph = ct_salph[8:16]
salt_p32 = ct_p32[8:16]
salt_cosmic = ct_cosmic[8:16]

assert salt_salph.hex() == "3ab585348552415d"
assert salt_p32.hex() == "b45a5e3d827593ca"
assert salt_cosmic.hex() == "2d3f6fe06dc950e6"

# Implementación generalizada de EVP_BytesToKey de OpenSSL
def openssl_evp_bytestokey(pw: bytes, salt: bytes, md="sha256", key_len=32, iv_len=16):
    """Implementa OpenSSL EVP_BytesToKey con soporte para múltiples funciones hash."""
    d = b""
    d_i = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i:
            h.update(d_i)
        h.update(pw)
        h.update(salt)
        d_i = h.digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Implementación de PBKDF2 OpenSSL
def openssl_pbkdf2(pw: bytes, salt: bytes, iters=10000, hash_name="sha256", key_len=32, iv_len=16):
    """Implementa OpenSSL -pbkdf2."""
    total_len = key_len + iv_len
    dk = hashlib.pbkdf2_hmac(hash_name, pw, salt, iters, dklen=total_len)
    return dk[:key_len], dk[key_len:total_len]

# Función de descifrado y verificación
def decrypt_and_check(ct_blob, key, iv):
    if len(ct_blob) <= 16:
        return None
    ct_body = ct_blob[16:]
    if len(ct_body) % 16 != 0:
        return None
    try:
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ct_body)
    except Exception:
        return None
    pad = pt[-1]
    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
        clean = pt[:-pad]
        # Calcular racha de imprimibles
        streak = 0
        max_streak = 0
        printable = 0
        for b in clean:
            if 32 <= b <= 126 or b in (9, 10, 13):
                streak += 1
                printable += 1
                if streak > max_streak:
                    max_streak = streak
            else:
                streak = 0
        ratio = printable / max(1, len(clean))
        if max_streak >= 20 or ratio >= 0.70 or b"salvation" in clean.lower() or b"half" in clean.lower():
            return {
                "pt": clean,
                "racha": max_streak,
                "ratio": ratio,
                "len": len(clean)
            }
    return None

# 2. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Control 1: Phase 2 KDF canónico
k_p2, iv_p2 = openssl_evp_bytestokey(
    hashlib.sha256(b"causality").hexdigest().encode("ascii"),
    ct_p2[8:16],
    md="sha256"
)
res_p2 = decrypt_and_check(ct_p2, k_p2, iv_p2)
assert res_p2 is not None and res_p2["racha"] == 648
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII")

# Control 2: Phase 3.2 KDF canónico
k_p32, iv_p32 = openssl_evp_bytestokey(
    hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"),
    ct_p32_full[8:16],
    md="sha256"
)
res_p32 = decrypt_and_check(ct_p32_full, k_p32, iv_p32)
assert res_p32 is not None and res_p32["racha"] == 447
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII")

# Control 3: Verificación de sales exactas
print(f"  [CONTROL 3] Sales exactas verificadas:")
print(f"    - ct_salphaseion.txt: {salt_salph.hex()}")
print(f"    - ct_p32_trailing.txt: {salt_p32.hex()}")
print(f"    - ct_cosmic.txt:       {salt_cosmic.hex()}")

# Control 4: Falsabilidad contrafactual
# Cambiar md a md5 debe fallar en Phase 2
k_bad, iv_bad = openssl_evp_bytestokey(
    hashlib.sha256(b"causality").hexdigest().encode("ascii"),
    ct_p2[8:16],
    md="md5"
)
assert decrypt_and_check(ct_p2, k_bad, iv_bad) is None
print(f"  [CONTROL 4] Falsabilidad contrafactual demostrada: KDF erróneo (-md md5) falla en Phase 2")

# 3. Construcción del Espacio de Búsqueda de Paso 4.14
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE HIPÓTESIS KDF, SALES Y CLAVES DIRECTAS")
print("=" * 80)

# Pool Curado de Passphrases Nucleares
core_passwords = [
    # A. Directivas Canónicas de la Sopa
    "thispassword",
    "THISPASSWORD",
    "ourfirsthintisyourlastcommand",
    "OURFIRSTHINTISYOURLASTCOMMAND",
    "enter",
    "ENTER",
    "lastwordsbeforearchichoice",
    "matrixsumlist",
    
    # B. Pistas de Phase 1 y Primer Hint
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "theseedisplanted",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "causality",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    
    # C. Términos de Salvación y Arquitecto
    "salvation",
    "Salvation",
    "SALVATION",
    "salphaseion",
    "SalPhaseIon",
    "SALPHASEION",
    "yinyang",
    "YinYang",
    "YINYANG",
    "ciaobellao",
    "ciao bella o",
    
    # D. Invariantes Numéricos y Receta Cósmica
    "479484",
    "6108766549978798108108736759668",
    "10195",
    "8686",
    "244064104",
    "104",
    "42",
    "DESK",
    "desk",
    "CIV",
    "VIC",
    "D",
    
    # E. Bloque ToE de 42 bytes (hex)
    "aehcagacagfegcdfgcfgbcgiigediiiafheigcgbdechdifi",
    "egcdgfgdbebfegbgegbggebaigcbfhgbacifgggihiaefbeididbggca",
    
    # F. Receta Cósmica ToE (#8446)
    "479484 6108766549978798108108736759668 ciaobellao salvation",
    "479484 6108766549978798108108736759668 ciaobellao Salvation",
    "479484 6108766549978798108108736759668 ciaobellao yinyang",
    "479484 6108766549978798108108736759668 ciaobellao 8686",
    "479484 6108766549978798108108736759668 ciaobellao 104",
]

# Modos de KDF a evaluar
md_list = ["sha256", "md5", "sha1", "sha512", "ripemd160"]
pbkdf2_iters = [1, 10, 100, 1000, 2048, 10000]

print(f"Passphrases nucleares seleccionadas: {len(core_passwords)}")
print(f"Modos de digest evaluados: {md_list}")
print(f"Rondas de PBKDF2 evaluadas: {pbkdf2_iters}")

# 4. Evaluación Criptográfica Determinista
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (/strict-compliance)")
print("=" * 80)

total_evals = 0
secp_hits = []
hits_salph = []
hits_p32 = []
hits_cosmic = []

target_list = [
    ("ct_salphaseion.txt", ct_salph, salt_salph),
    ("ct_p32_trailing.txt", ct_p32, salt_p32),
    ("ct_cosmic.txt", ct_cosmic, salt_cosmic)
]

for pw_str in core_passwords:
    # Formas de la contraseña
    pw_bytes_list = [
        pw_str.encode("utf-8"),
        hashlib.sha256(pw_str.encode("utf-8")).hexdigest().encode("ascii"),
        hashlib.sha256(pw_str.encode("utf-8")).digest()
    ]
    
    for pw_b in pw_bytes_list:
        # SECP256K1 si len == 32
        if len(pw_b) == 32:
            ok1, w1 = check_secp256k1_privkey(pw_b)
            if ok1:
                secp_hits.append((pw_b.hex(), w1))
                print(f"\n🔥🔥🔥 ¡SECP256K1 HIT DIRECTO! Wallet: {w1} | Clave: {pw_b.hex()}")

        # 4.1 Evaluación en KDF EVP_BytesToKey con todos los digests
        for md in md_list:
            for t_name, ct_blob, s_bytes in target_list:
                total_evals += 1
                try:
                    k, iv = openssl_evp_bytestokey(pw_b, s_bytes, md=md)
                    res = decrypt_and_check(ct_blob, k, iv)
                    if res is not None:
                        hit_record = (pw_str, f"EVP_{md}", res)
                        if t_name == "ct_salphaseion.txt": hits_salph.append(hit_record)
                        elif t_name == "ct_p32_trailing.txt": hits_p32.append(hit_record)
                        else: hits_cosmic.append(hit_record)
                        print(f"\n🔥🔥🔥 ¡¡¡JACKPOT AES EN {t_name}!!! KDF=EVP_{md}")
                        print(f"Passphrase: {pw_str}")
                        print(f"Plaintext:\n{res['pt']}")
                except Exception:
                    pass

        # 4.2 Evaluación en PBKDF2
        for it in pbkdf2_iters:
            for t_name, ct_blob, s_bytes in target_list:
                total_evals += 1
                try:
                    k_pb, iv_pb = openssl_pbkdf2(pw_b, s_bytes, iters=it, hash_name="sha256")
                    res = decrypt_and_check(ct_blob, k_pb, iv_pb)
                    if res is not None:
                        hit_record = (pw_str, f"PBKDF2_{it}", res)
                        if t_name == "ct_salphaseion.txt": hits_salph.append(hit_record)
                        elif t_name == "ct_p32_trailing.txt": hits_p32.append(hit_record)
                        else: hits_cosmic.append(hit_record)
                        print(f"\n🔥🔥🔥 ¡¡¡JACKPOT AES EN {t_name}!!! KDF=PBKDF2_{it}")
                        print(f"Passphrase: {pw_str}")
                        print(f"Plaintext:\n{res['pt']}")
                except Exception:
                    pass

        # 4.3 Evaluación con Clave Directa (32B) e IV Directo (16B)
        # Si pw_b tiene 32 bytes (o hash 32B), usarlo como AES key directa
        key_direct = pw_b[:32] if len(pw_b) >= 32 else pw_b.ljust(32, b"\x00")
        for iv_direct in [
            s_bytes + s_bytes,                  # 16B derivados de la sal
            b"\x00" * 16,                       # 16B ceros
            ct_blob[16:32]                      # Primer bloque de ciphertext como IV
        ]:
            for t_name, ct_blob, s_bytes in target_list:
                total_evals += 1
                res = decrypt_and_check(ct_blob, key_direct, iv_direct)
                if res is not None:
                    hit_record = (pw_str, f"DIRECT_KEY_IV", res)
                    if t_name == "ct_salphaseion.txt": hits_salph.append(hit_record)
                    elif t_name == "ct_p32_trailing.txt": hits_p32.append(hit_record)
                    else: hits_cosmic.append(hit_record)
                    print(f"\n🔥🔥🔥 ¡¡¡JACKPOT AES EN {t_name}!!! MODO=DIRECT_KEY_IV")
                    print(f"Passphrase: {pw_str}")
                    print(f"Plaintext:\n{res['pt']}")

print("\n" + "=" * 80)
print("RESUMEN DE RESULTADOS — PASO 4.14")
print("=" * 80)
print(f"Total evaluaciones criptográficas AES ejecutadas: {total_evals}")
print(f"Aciertos directos SECP256K1: {len(secp_hits)}")
print(f"Aciertos en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Aciertos en ct_p32_trailing.txt: {len(hits_p32)}")
print(f"Aciertos en ct_cosmic.txt: {len(hits_cosmic)}")

# 5. Persistencia de Resultados
output_data = {
    "paso": "4.14",
    "descripcion": "La Derivación KDF Canónica de OpenSSL y la Descomposición de las Sales Auténticas",
    "total_passphrases": len(core_passwords),
    "total_evaluaciones": total_evals,
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "muestras_passphrases": core_passwords[:20],
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salph,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic
}

with open(BASE_DIR / "paso_4_14_results.json", "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados persistidos exitosamente en {BASE_DIR / 'paso_4_14_results.json'}")
