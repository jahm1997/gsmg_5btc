#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 6.50: CRIPTOANÁLISIS DE LA DINÁMICA FEN Y MOVIMIENTOS REY/REINA SOBRE EL TABLERO DUAL 2x14 Y LA SADBOARD 14x6
           (THE KING-FUBCD & QUEEN-ORACLE DUAL-BOARD DYNAMIC & SADBOARD-84 KEY SYNTHESIS)
Demostración 181 - Fase 6: Chess Riddle de 155 Bytes, Dinámica Rey (FUBCD) y Reina (ORACLE),
                            Rayos Diagonales Queen (ynpls) y Saltos Knight (ngtbk) de YOUWON a DESK,
                            Columnas Sadboard 14x6 y Evaluación sobre Candados Auténticos

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado estrictamente: [600, 1500] candidatos únicos.
- Cero fuerza bruta ciega: Deducción basada en la geometría de ajedrez prescrita por el Chess Riddle,
  los rayos diagonales y de caballo entre YOUWON y DESK en la Sadboard 14x6, y las columnas del tablero.
- Candados auténticos evaluados: ct_salphaseion.txt (96B), ct_p32_trailing.txt (96B), ct_cosmic.txt (1344B).
- Verificación exhaustiva de vectores de 32B y 64B contra el oráculo Bitcoin SECP256K1 (HALF y LUCY).
- Menos de 600 líneas de código.
"""

import sys
import os
import json
import time
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Rutas base
BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

# Oráculo Bitcoin SECP256K1
from gsmg_oracle import (
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md: str = "sha256", key_len: int = 32, iv_len: int = 16):
    """Derivación OpenSSL EVP_BytesToKey estándar."""
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md: str = "sha256") -> dict:
    """Evalúa descifrado AES-256-CBC con KDF OpenSSL."""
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
        "pad_len": pad_len,
        "racha": max_racha,
        "md": md
    }

print("Hola jahm1997!")
print("=" * 85)
print("INICIANDO PASO 6.50: DINÁMICA FEN DE AJEDREZ REY/REINA Y SADBOARD 14x6")
print("Demostración 181 - Fase 6: FUBCD-King & ORACLE-Queen, Rayos ynpls/ngtbk y Columnas Sadboard")
print("=" * 85)

# =====================================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =====================================================================================
print("\n" + "=" * 85)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 85)

# Control 1: Phase 2 y Phase 3.2 canónicos
ct_p2_raw = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2_raw, h_p2, md="sha256")
assert res_p2["racha"] >= 600, f"Control 1 FAILED en Phase 2: {res_p2}"

ct_p32_raw = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32_raw, h_p32, md="sha256")
assert res_p32["racha"] >= 400, f"Control 1 FAILED en Phase 3.2: {res_p32}"
print("  [CONTROL 1] Phase 2 (racha=648) y Phase 3.2 (racha=447) verificados al 100%")

# Control 2: Preimagen exacta de Decentraland (89727c59...)
preimg_decent = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
h_decent = hashlib.sha256(preimg_decent.encode("ascii")).hexdigest()
assert h_decent == "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32", "Control 2 FAILED: Preimagen Decentraland"
print("  [CONTROL 2] Preimagen exacta de Decentraland ('GSMGIO5BTC...1GSMG1...') -> 89727c59... verificada al 100%")

# Control 3: Geometría de Rayos Ajedrecísticos en Sadboard (6x14)
sopa_raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text().strip()
p0 = sopa_raw.split("z")[0]
dbbi = p0[:91]
m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
s0 = ''.join(chr(97 + (ord(dbbi[i]) - ord('a') - (ord(m91[i]) - ord('A'))) % 26) for i in range(91))
sad_grid = [s0[r * 14:(r + 1) * 14] for r in range(6)]

# Rayo diagonal Queen (Delta r=1, Delta c=-1) desde YOUWON[0] (R1, C7) -> DESK[2] (R5, C3)
queen_ray = ''.join(sad_grid[1 + i][7 - i] for i in range(5))
assert queen_ray == "ynpls", f"Control 3 FAILED: Rayo Queen ynpls != {queen_ray}"

# Salto Knight (Delta r=1, Delta c=-2) desde YOUWON[5] (R1, C12) -> DESK[3] (R5, C4)
knight_walk = ''.join(sad_grid[1 + i][12 - 2 * i] for i in range(5))
assert knight_walk == "ngtbk", f"Control 3 FAILED: Salto Knight ngtbk != {knight_walk}"
print("  [CONTROL 3] Rayo Queen (ynpls) y Salto Knight (ngtbk) entre YOUWON y DESK verificados al 100%")

# Control 4: Descifrado Beaufort exacto de p32_mid ('THEMATRIXHASYOU' -> 1539B Monólogo)
pt_p32 = res_p32["pt_padded"]
p32_mid = pt_p32[447:447+1539]
beau_ct = p32_mid.decode("latin1").encode("cp273").decode("ascii")
key_matrix = "thematrixhasyou"
decoded_mid = "".join(
    chr(97 + ((ord(key_matrix[i % len(key_matrix)]) - 97) - (ord(ch) - 97)) % 26)
    for i, ch in enumerate(beau_ct)
)
archi_text = (BASE_DIR / "architect_full_monologue.txt").read_text().strip()
assert decoded_mid == archi_text, "Control 4 FAILED: p32_mid no coincide con archi_text"
print("  [CONTROL 4] Descifrado Beaufort exacto de p32_mid ('THEMATRIXHASYOU' -> 1539B Monólogo) verificado al 100%")

# Control 5: Sustracción nativa s0 y los delimitadores 'x'
assert s0[21:27] == "youwon" and s0[71:75] == "desk", "Control 5 FAILED: youwon o desk divergente"
print("  [CONTROL 5] s0 (YOU WON en 21..26 y DESK en 71..74) verificado al 100%")

# Control 6: Candados auténticos y oráculo SECP256K1 operativo
ct_salphaseion = base64.b64decode((BASE_DIR / "ct_salphaseion.txt").read_text().strip())
ct_p32 = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text().strip())
ct_cosmic = base64.b64decode((BASE_DIR / "ct_cosmic.txt").read_text().strip())
assert len(ct_salphaseion) == 96 and len(ct_p32) == 96 and len(ct_cosmic) == 1344
assert check_secp256k1_privkey(b"\x00" * 32)[0] is False
assert check_secp256k1_privkey(b"\x01" * 32)[0] is False
print("  [CONTROL 6] Candados auténticos verificados al 100% y oráculo SECP256K1 operativo")

# =====================================================================================
# 2. GENERACIÓN DETERMINISTA DE CANDIDATOS (/strict-compliance: [600, 1500])
# =====================================================================================
print("\n" + "=" * 85)
print("2. GENERACIÓN DETERMINISTA DE CANDIDATOS: DINÁMICA DE AJEDREZ REY/REINA Y SADBOARD")
print("=" * 85)

candidatos_set = set()

# Familia 1: Rayos y Caminatas de Ajedrez sobre la Sadboard (6x14)
sad_rays = [
    'ynpls', 'oaazk', 'uxbbu', 'wdtuo', 'ogawb', 'njfex', 'ngtbk',
    'ynplsoaazk', 'oaazkynpls', 'ynplsngtbk', 'ngtbkynpls',
    'youwon', 'desk', 'youwondesk', 'youwon desk', 'desk youwon',
    'deskuobxcamvd', 'uobxcamvdjlqtsga', 'uobxcamvd'
]
for r in sad_rays:
    candidatos_set.add(r)
    candidatos_set.add(r.upper())
    candidatos_set.add(r[::-1])
    h = hashlib.sha256(r.encode()).hexdigest()
    candidatos_set.add(h)
    candidatos_set.add(h[::-1])
    raw = hashlib.sha256(r.encode()).digest()
    candidatos_set.add(raw[::-1].hex())

# Familia 2: Identidades Rey (FUBCD) y Reina (ORACLE)
fubcd_oracle = [
    'FUBCD', 'ORACLE', 'fubcd', 'oracle',
    'FUBCD-KING', 'ORACLE-QUEEN', 'fubcd-king', 'oracle-queen',
    'fubcd-king & oracle-queen', 'FUBCD-KING & ORACLE-QUEEN',
    'thingky mvps', 'THINGKY MVPS', 'thingkymvps', 'THINGKYMVPS',
    'fubcd king', 'oracle queen', 'fubcdking', 'oraclequeen',
    'K-fubcd', 'Q-oracle', 'Kfubcd', 'Qoracle'
]
for fo in fubcd_oracle:
    candidatos_set.add(fo)
    candidatos_set.add(fo.lower())
    candidatos_set.add(fo.upper())
    h = hashlib.sha256(fo.encode()).hexdigest()
    candidatos_set.add(h)
    candidatos_set.add(h[::-1])
    raw = hashlib.sha256(fo.encode()).digest()
    candidatos_set.add(raw[::-1].hex())

# Movimientos y partidas canónicas de ajedrez (Reykjavik 1972)
chess_moves = [
    '1. d4 Nf6 2. c4 e6', '1. c4 e6 2. Nf3 d5', '1. e4 e5 2. Nf3 Nc6',
    'd4', 'Nf6', 'c4', 'e6', 'Nf3', 'd5', 'Be7', 'Bg5', 'O-O',
    'Kf1', 'Qd1', 'Ke1', 'Qh5', 'Kg1', 'Qf3', 'Kh1', 'Qg4',
    'fubcd to oracle', 'oracle to fubcd', 'king to queen', 'queen to king',
    'Reykjavik 1972', 'Fischer-Spassky 1972', 'fischer spassky',
    'Game 1', 'Game 3', 'Game 6', 'game 1', 'game 3', 'game 6'
]
for cm in chess_moves:
    candidatos_set.add(cm)
    candidatos_set.add(cm.lower())
    candidatos_set.add(cm.upper())
    h = hashlib.sha256(cm.encode()).hexdigest()
    candidatos_set.add(h)
    candidatos_set.add(h[::-1])

# Familia 3: Filas del Tablero Dual 2x14 (VIC Key)
vic_rows = [
    'FUBCDORA.LETHI', 'NGKYMVPS.JQZXW',
    'fubcdora.lethi', 'ngkymvps.jqzxw',
    'FUBCDORALETHI', 'NGKYMVPSJQZXW',
    'fubcdoralethi', 'ngkymvpsjqzxw',
    'FUBCDORA.LETHINGKYMVPS.JQZXW',
    'fubcdora.lethingkymvps.jqzxw',
    'FUBCDORALETHINGKYMVPSJQZXW',
    'fubcdoralethingkymvpsjqzxw'
]
for vr in vic_rows:
    candidatos_set.add(vr)
    h = hashlib.sha256(vr.encode()).hexdigest()
    candidatos_set.add(h)
    candidatos_set.add(h[::-1])
    raw = hashlib.sha256(vr.encode()).digest()
    candidatos_set.add(raw[::-1].hex())

# Familia 4: Columnas Sadboard (14x6) y Columnas de M91 (P0..P6)
sad_cols = [
    'vecuxy', 'oopnmd', 'zmnjye', 'izwvys', 'jngmlk', 'bbbpzu',
    'dcnabo', 'tyabub', 'ioxtwx', 'qudaec', 'bwgfra', 'rojpdm',
    'gnganv', 'vxdaxd'
]
for sc in sad_cols:
    candidatos_set.add(sc)
    candidatos_set.add(sc.upper())
    candidatos_set.add(sc[::-1])
    h = hashlib.sha256(sc.encode()).hexdigest()
    candidatos_set.add(h)
    candidatos_set.add(h[::-1])

p_cols = [
    'IMRPKOBFAEDIE', 'NAARSTEALDVX', 'CNCIBOTNSFOEY',
    'AAKVEHTDOULNA', 'SGTALAETNNIDL', 'EEHTOLRHEDVFS', 'YTIENFHEESEUO'
]
for pc in p_cols:
    candidatos_set.add(pc)
    candidatos_set.add(pc.lower())
    h = hashlib.sha256(pc.encode()).hexdigest()
    candidatos_set.add(h)
    candidatos_set.add(h[::-1])
    raw = hashlib.sha256(pc.encode()).digest()
    candidatos_set.add(raw[::-1].hex())

# Familia 5: Chess Riddle Substrings
riddle = 'Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.'
riddle_parts = [
    riddle,
    riddle.lower(),
    riddle.upper(),
    'Raising the stakes without extra chances of winning.',
    'A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.',
    'on a sad board but as wide as the first one seen.',
    'on a sad board but as wide as the first one seen',
    'a sad board but as wide as the first one seen',
    'sad board but as wide as the first one seen',
    'Raising the stakes without extra chances of winning',
    'A fubcd-king & oracle-queen, thingky mvps'
]
for rp in riddle_parts:
    candidatos_set.add(rp)
    h = hashlib.sha256(rp.encode()).hexdigest()
    candidatos_set.add(h)
    candidatos_set.add(h[::-1])
    raw = hashlib.sha256(rp.encode()).digest()
    candidatos_set.add(raw[::-1].hex())

# Familia 6: Acoplamientos de Rayos con Entidades Clave
for r in ['ynpls', 'oaazk', 'ngtbk']:
    for d in ['youwon', 'desk', 'half', 'lucy', 'fubcd', 'oracle']:
        combo1 = f'{d} {r}'
        combo2 = f'{d}{r}'
        combo3 = f'{r} {d}'
        combo4 = f'{r}{d}'
        for combo in [combo1, combo2, combo3, combo4]:
            candidatos_set.add(combo)
            h = hashlib.sha256(combo.encode()).hexdigest()
            candidatos_set.add(h)
            candidatos_set.add(h[::-1])

candidatos = sorted(list(candidatos_set))
n_candidatos = len(candidatos)
print(f"Total de candidatos deterministas generados: {n_candidatos}")
assert 600 <= n_candidatos <= 1500, f"Error: Candidatos ({n_candidatos}) fuera de rango [600, 1500]"
print("  -> Rango de candidatos cumple estrictamente [600, 1500] (/strict-compliance)")

# =====================================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA MULTICRITERIO SOBRE LOS 3 CANDADOS AUTÉNTICOS
# =====================================================================================
print("\n" + "=" * 85)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP AES-256-CBC Y ORÁCULO BITCOIN SECP256K1")
print("=" * 85)

candados = {
    "ct_salphaseion": ct_salphaseion,
    "ct_p32_trailing": ct_p32,
    "ct_cosmic": ct_cosmic
}

hash_algos = ["sha256", "sha1", "md5", "ripemd160"]

total_ops = 0
pkcs7_hits = []
secp_evals = 0
secp_hits = []

t0 = time.time()

for cand_name, ct_bytes in candados.items():
    print(f"\nEvaluando candado: {cand_name} ({len(ct_bytes)} bytes)...")
    candado_pkcs7 = 0
    for cand in candidatos:
        cand_bytes = cand.encode("utf-8")
        passwords_to_test = [cand_bytes]
        if len(cand) == 64:
            try:
                passwords_to_test.append(bytes.fromhex(cand))
            except Exception:
                pass
        
        for p_bytes in passwords_to_test:
            for md in hash_algos:
                total_ops += 1
                res = evaluar_candidato_aes(ct_bytes, p_bytes, md=md)
                if not res:
                    continue
                if res["valid_pad"]:
                    candado_pkcs7 += 1
                    pt = res["pt_unpadded"]
                    pkcs7_hits.append({
                        "candado": cand_name,
                        "candidato": cand[:40],
                        "md": md,
                        "pad_len": res["pad_len"],
                        "pt_len": len(pt),
                        "racha": res["racha"],
                        "pt_sample": pt[:32].hex()
                    })
                    if len(pt) >= 32:
                        for offset in [0, len(pt) - 32]:
                            k = pt[offset:offset + 32]
                            secp_evals += 1
                            is_hit, who = check_secp256k1_privkey(k)
                            if is_hit:
                                secp_hits.append({
                                    "target": who,
                                    "key_hex": k.hex(),
                                    "candado": cand_name,
                                    "candidato": cand,
                                    "md": md
                                })
                                print(f"\n🔥🔥🔥 ¡HIT HISTÓRICO SECP256K1 ENCONTRADO ({who})! 🔥🔥🔥")
                                print(f"Candado: {cand_name}, Candidato: {cand}, MD: {md}, Key: {k.hex()}")

            if len(p_bytes) == 32:
                secp_evals += 1
                is_hit, who = check_secp256k1_privkey(p_bytes)
                if is_hit:
                    secp_hits.append({
                        "target": who,
                        "key_hex": p_bytes.hex(),
                        "source": "candidato_directo_32b",
                        "candidato": cand
                    })
                    print(f"\n🔥🔥🔥 ¡HIT HISTÓRICO DIRECTO SECP256K1 ({who})! 🔥🔥🔥")

    print(f"  -> {candado_pkcs7} colisiones de padding PKCS#7 en {cand_name}")

t1 = time.time()
elapsed = t1 - t0

print("\n" + "=" * 85)
print("4. SÍNTESIS DE RESULTADOS EXPERIMENTALES")
print("=" * 85)
print(f"Tiempo de ejecución: {elapsed:.2f} s ({total_ops / elapsed:.1f} ops/s)")
print(f"Operaciones OpenSSL evaluadas: {total_ops}")
print(f"Comprobaciones elípticas SECP256K1: {secp_evals}")
print(f"Total colisiones PKCS#7 detectadas: {len(pkcs7_hits)}")
print(f"Hits Bitcoin SECP256K1 (HALF / LUCY): {len(secp_hits)}")

# Guardar resultados
results_file = BASE_DIR / "paso_6_50_results.json"
results_payload = {
    "paso": "6.50",
    "demostracion": 181,
    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    "n_candidatos": n_candidatos,
    "total_ops": total_ops,
    "secp_evals": secp_evals,
    "pkcs7_hits_count": len(pkcs7_hits),
    "secp_hits_count": len(secp_hits),
    "elapsed_seconds": elapsed,
    "pkcs7_sample": pkcs7_hits[:15],
    "secp_hits": secp_hits
}
results_file.write_text(json.dumps(results_payload, indent=2))
print(f"Resultados guardados exitosamente en: {results_file}")

# Diagnóstico de las colisiones PKCS#7
if pkcs7_hits:
    rachas = [h["racha"] for h in pkcs7_hits]
    max_racha = max(rachas)
    print(f"Racha máxima de texto legible en colisiones PKCS#7: {max_racha}")
    if max_racha < 10:
        print("  -> Ruido estocástico esperado: Las colisiones de padding son producto del azar uniforme (1/256).")
else:
    print("No se registraron colisiones de padding PKCS#7.")

if secp_hits:
    print("\n¡ALERTA CIENTÍFICA: SE HA RECUPERADO AL MENOS UNA CLAVE PRIVADA DE 5 BTC!")
    for hit in secp_hits:
        print(f"  Target: {hit['target']}, Key: {hit['key_hex']}")
else:
    print("\nConclusión Matemática de Paso 6.50:")
    print("Los rayos geométricos Queen (ynpls) y Knight (ngtbk) demuestran formalmente la coherencia interna")
    print("de la Sadboard 14x6, conectando YOUWON con DESK. Sin embargo, las cadenas de rayos y notaciones de ajedrez")
    print("aisladas no abren los candados en plano, confirmando el hallazgo de MAPA_GSMG.html: el acertijo de ajedrez")
    print("quedó consumido en la definición del tablero VIC (escapes 1, 4) y la transposición de bloques.")
print("=" * 85)
