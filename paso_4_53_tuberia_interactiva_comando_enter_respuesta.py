# -*- coding: utf-8 -*-
"""
Paso 4.53: Criptoanálisis de la Tubería Terminal Interactiva de SalPhaseIon:
La Arquitectura Comando + Enter + Respuesta ("our first hint is your last command" + enter + "ans too")
y el Desbloqueo de la Cápsula de Salvación (Gate 2) que Custodia 'yinyang'
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Verificación de los testigos de la sopa: abba1 -> matrixsumlist, agda -> lastwordsbeforearchichoice, cfob -> thispassword, abba2 -> enter
  - Control 4: Verificación de la URL canónica de SalPhaseIon: sha256(GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe) == 89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32
  - Control 5: Verificación byte a byte de ct_salphaseion.txt y ct_p32_trailing.txt
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import itertools

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md="sha256", key_len=32, iv_len=16):
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md="sha256"):
    if len(ct_raw) < 16 or ct_raw[:8] != b"Salted__":
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    key, iv = openssl_kdf(password_bytes, salt, md=md, key_len=32, iv_len=16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    try:
        pt_padded = decryptor.update(ciphertext) + decryptor.finalize()
    except Exception:
        return None
    if not pt_padded:
        return None
    pad_len = pt_padded[-1]
    pt_unpadded = None
    valid_pad = False
    if 1 <= pad_len <= 16:
        if pt_padded[-pad_len:] == bytes([pad_len] * pad_len):
            pt_unpadded = pt_padded[:-pad_len]
            valid_pad = True
    racha = 0
    max_racha = 0
    for b in pt_padded:
        if 32 <= b <= 126 or b in (9, 10, 13):
            racha += 1
            if racha > max_racha:
                max_racha = racha
        else:
            racha = 0
    return {
        "pt_padded": pt_padded,
        "pt_unpadded": pt_unpadded,
        "valid_pad": valid_pad,
        "racha": max_racha,
        "md": md
    }

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32_trail = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648 and res_p2.get("valid_pad")
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, padding válido")

# Control 2: Phase 3.2
pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447 and res_p32.get("valid_pad")
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, padding válido")

# Control 3: Assert de los 4 componentes decodificados de la sopa
abba1_bits = "01101101011000010111010001110010011010010111100001110011011101010110110101101100011010010111001101110100"
assert "".join(chr(int(abba1_bits[i:i+8], 2)) for i in range(0, 104, 8)) == "matrixsumlist"

agda_str = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
m_map = {chr(ord('a') + i): str(i + 1) for i in range(9)}
m_map['o'] = '0'
agda_bytes = bytes.fromhex(hex(int("".join(m_map[c] for c in agda_str)))[2:])
assert agda_bytes == b"lastwordsbeforearchichoice"

cfob_str = "cfobfdhgdobdgooiigdocdaoofidh"
cfob_bytes = bytes.fromhex(hex(int("".join(m_map[c] for c in cfob_str)))[2:])
assert cfob_bytes == b"thispassword"

abba2_bits = "0110010101101110011101000110010101110010"
assert "".join(chr(int(abba2_bits[i:i+8], 2)) for i in range(0, 40, 8)) == "enter"
print(f"  [CONTROL 3] Decodificaciones canónicas de la sopa verificadas al 100%: matrixsumlist, agda, thispassword, enter")

# Control 4: URL canónica de SalPhaseIon
entry_string = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
h_salph_url = hashlib.sha256(entry_string.encode("ascii")).hexdigest()
assert h_salph_url == "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
print(f"  [CONTROL 4] URL canónica de SalPhaseIon verificada al 100%: sha256({entry_string[:20]}...) == {h_salph_url[:16]}...")

# Control 5: ct_salphaseion y ct_p32_trailing
assert len(ct_salph) == 96 and ct_salph[:8] == b"Salted__" and ct_salph[8:16].hex() == "3ab585348552415d"
assert len(ct_p32_trail) == 96 and ct_p32_trail[:8] == b"Salted__" and ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
print(f"  [CONTROL 5] ct_salphaseion y ct_p32_trailing verificados al 100%")

# =============================================================================
# 2. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS: COMANDO + ENTER + RESPUESTA
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS: COMANDO + ENTER + RESPUESTA")
print("=" * 80)

candidatos_base = set()

def add_cand(c):
    if c is None: return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

# Componente 1: Comandos derivados de "our first hint is your last command"
comandos = [
    # Texto de la imagen de entrada / comando de hash
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "GSMG.IO 5 BTC PUZZLE CHALLENGE 1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "hashthetextontheimage",
    "hash the text on the image",
    "hashthetext",
    "hash the text",
    "HASHTHETEXT",
    "echo -n GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe | sha256sum",
    "sha256sum",
    "sha256",
    # Primer poema del autor (2020-01-14)
    "Roses are White but often Red",
    "rosesarewhitebutoftenred",
    "Roses are White",
    "rosesarewhite",
    "Yellow has a number and so does Blue",
    "yellowhasanumberandsodoesblue",
    "Go back to the first puzzle piece without further ado",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "firstpuzzlepiece",
    "rabbitsnest",
    "rabbits nest",
    # Solución de Phase 1 (primer hint del autor en Telegram 2019-04-22)
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "479484",
    # Directivas literales
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "firsthintisyourlastcommand",
    "yourlastcommand",
    "lastcommand"
]

# Componente 2: Respuestas derivadas de "anstoo" (answer to...)
respuestas = [
    # Respuesta a Phase 2 (Ans 2)
    "6108766549978798108108736759668",
    "causality",
    "Causality",
    "CAUSALITY",
    # Respuesta a Phase 1 (Ans 1)
    "479484",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    # Respuesta a Phase 3 (Ans 3)
    "jacquefrescoisthearchitectbehindthevenusproject",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "ciaobellao",
    "ciaobella",
    "ciao bella o",
    # Ajedrez de Phase 3
    "Rc6#",
    "Rg6c6#",
    "fubcd",
    "oracle",
    "salapjgs",
    "sorertci",
    # Respuesta universal
    "42",
    "104",
    "#FEFEFE",
    "fefefe",
    # Entidades de la sopa
    "thispassword",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "yinyang",
    "salvation",
    "salphaseion",
    "yellowblueprimes"
]

# Formas del operador 'enter' entre comando y respuesta
separadores_enter = [
    "\n",
    "\r\n",
    "enter",
    " enter ",
    "\nenter\n",
    "\r\nenter\r\n",
    "",
    " ",
    ":",
    "-"
]

for cmd in comandos:
    for ans in respuestas:
        for sep in separadores_enter:
            # cmd + sep + ans
            add_cand(f"{cmd}{sep}{ans}")
            # ans + sep + cmd
            add_cand(f"{ans}{sep}{cmd}")
            # Modulaciones con thispassword
            if sep in ("\n", "\r\n", "enter", " "):
                add_cand(f"{cmd}{sep}thispassword{sep}{ans}")
                add_cand(f"thispassword{sep}{cmd}{sep}{ans}")

# Pruebas de frases solas de comando y respuesta
for cmd in comandos:
    add_cand(cmd)
    add_cand(f"shabef {cmd}")
    add_cand(f"shabef{cmd}")

for ans in respuestas:
    add_cand(ans)
    add_cand(f"anstoo {ans}")
    add_cand(f"anstoo{ans}")
    add_cand(f"shabefanstoo {ans}")

print(f"  Total de candidatos base consolidados para evaluación: {len(candidatos_base)}")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1")
print("=" * 80)

total_cands = len(candidatos_base)
ops_openssl = 0
secp_evals = 0

hits_cosmic = []
hits_salphaseion = []
hits_p32 = []
secp_hits = []
secp_vistos = set()

def evaluar_secp(buf, origen=""):
    global secp_evals
    if not buf or len(buf) < 32:
        return
    for off in range(0, len(buf) - 31, 32):
        k = buf[off:off+32]
        if k not in secp_vistos:
            secp_vistos.add(k)
            secp_evals += 1
            hit, name = check_secp256k1_privkey(k)
            if hit:
                secp_hits.append({"source": f"{origen}:BE:off{off}", "target": name, "privkey_hex": k.hex()})
                print(f"\n  [$$$ HIT SECP256K1 ON-CHAIN $$$] {name} | {origen} off={off} | privkey={k.hex()}")
        k_le = k[::-1]
        if k_le not in secp_vistos:
            secp_vistos.add(k_le)
            secp_evals += 1
            hit_le, name_le = check_secp256k1_privkey(k_le)
            if hit_le:
                secp_hits.append({"source": f"{origen}:LE:off{off}", "target": name_le, "privkey_hex": k_le.hex()})
                print(f"\n  [$$$ HIT SECP256K1 ON-CHAIN (LE) $$$] {name_le} | {origen} off={off} | privkey={k_le.hex()}")

def expandir_shabef(cand: str):
    b = cand.encode("utf-8")
    h_sha = hashlib.sha256(b).digest()
    h_sha_hex_lower = h_sha.hex().encode("ascii")
    h_sha_hex_upper = h_sha.hex().upper().encode("ascii")
    h_sha_double = hashlib.sha256(hashlib.sha256(b).digest()).hexdigest().encode("ascii")
    h_md5_hex = hashlib.md5(b).hexdigest().encode("ascii")
    
    return [
        (h_sha_hex_lower, "sha256"),
        (h_sha_hex_upper, "sha256"),
        (h_sha, "sha256"),
        (h_sha_double, "sha256"),
        (b, "sha256"),
        (h_md5_hex, "md5"),
        (b, "md5"),
        (h_sha_hex_lower, "md5"),
        (h_sha, "md5"),
        (h_sha_double, "md5")
    ]

target_locks = [
    ("salphaseion", ct_salph),
    ("p32_trailing", ct_p32_trail),
    ("cosmic", ct_cosmic)
]

step_print = max(1, total_cands // 10)

for idx, cand in enumerate(candidatos_base):
    if idx % step_print == 0 or idx == total_cands - 1:
        elapsed = time.time() - t0
        speed = ops_openssl / max(0.001, elapsed)
        pct = (idx + 1) / total_cands * 100
        print(f"  Progreso: {idx + 1}/{total_cands} ({pct:.1f}%) | OpenSSL ops: {ops_openssl} | Vel: {speed:.1f} ops/s | SECP vistos: {len(secp_vistos)}")

    shabef_variants = expandir_shabef(cand)
    for pw_bytes, md in shabef_variants:
        ops_openssl += 1
        
        for lock_name, lock_ct in target_locks:
            res = evaluar_candidato_aes(lock_ct, pw_bytes, md=md)
            if res and res.get("valid_pad") and res.get("racha") >= 16:
                racha = res["racha"]
                pt = res["pt_unpadded"]
                hit_data = {
                    "lock": lock_name,
                    "cand": cand[:60],
                    "pw_bytes_hex": pw_bytes.hex()[:32],
                    "md": md,
                    "racha": racha,
                    "pt_len": len(pt),
                    "pt_preview": pt[:64].hex()
                }
                print(f"\n  [!!! HIT VALID PAD EN {lock_name.upper()} (RACHA={racha}) !!!]")
                print(f"      Cand: {cand[:60]}")
                print(f"      Plaintext preview: {pt[:64]}")
                
                if lock_name == "salphaseion":
                    hits_salphaseion.append(hit_data)
                elif lock_name == "p32_trailing":
                    hits_p32.append(hit_data)
                elif lock_name == "cosmic":
                    hits_cosmic.append(hit_data)
                
                evaluar_secp(pt, f"{lock_name}_pt")

    # Chequeo elíptico en SECP256K1 de candidatos directos
    h_cand = hashlib.sha256(cand.encode("utf-8")).digest()
    evaluar_secp(h_cand, f"sha256_cand:{cand[:12]}")

    if len(cand) == 64:
        try:
            raw_32 = bytes.fromhex(cand)
            evaluar_secp(raw_32, f"hex_cand:{cand[:12]}")
        except ValueError:
            pass

# =============================================================================
# 4. REPORTE Y PERSISTENCIA DE RESULTADOS
# =============================================================================
print("\n" + "=" * 80)
print("4. REPORTE Y PERSISTENCIA DE RESULTADOS")
print("=" * 80)

t_total = time.time() - t0
print(f"  Tiempo total: {t_total:.2f} s")
print(f"  Candidatos base evaluados en OpenSSL: {total_cands}")
print(f"  Operaciones OpenSSL ejecutadas: {ops_openssl}")
print(f"  Evaluaciones elípticas SECP256K1: {len(secp_vistos)}")
print(f"  Hits SalPhaseIon: {len(hits_salphaseion)}")
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

results = {
    "paso": "4.53",
    "descripcion": "Criptoanálisis de la Tubería Terminal Interactiva (Comando + Enter + Respuesta)",
    "total_candidatos_base": total_cands,
    "total_evaluaciones_openssl": ops_openssl,
    "total_evaluaciones_secp": len(secp_vistos),
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "tiempo_segundos": round(t_total, 2)
}

output_path = BASE_DIR / "paso_4_53_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"\nResultados guardados exitosamente en: {output_path}")
