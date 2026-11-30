"""
test_exp450_sadboard14_vic.py
Paso 2: Construcción Geométrica del Straddling Checkerboard 2x14 ("Sad Board")
y Re-decodificación de los 154 dígitos de Fase 3.2 contra ct_p32_trailing.txt.
Bajo protocolo /strict-compliance.
"""

import os
import sys
import base64
import hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

VIC_DIGITS = "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112"
VIC_ALPHA_28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
VIC_ALPHA_26 = "FUBCDORALETHINGKYMVPSJQZXW"
VIC_PLAIN = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

candidatos = []

def add_cand(desc: str, data: bytes):
    if not data:
        return
    candidatos.append((f"{desc} [raw]", data))
    candidatos.append((f"{desc} [sha256_hex]", hashlib.sha256(data).hexdigest().encode("ascii")))
    candidatos.append((f"{desc} [sha256_digest]", hashlib.sha256(data).digest()))

def add_str(desc: str, s: str):
    if not s:
        return
    for v_name, v in [("exact", s), ("lower", s.lower()), ("upper", s.upper())]:
        add_cand(f"{desc}_{v_name}", v.encode("utf-8"))

# 1. Re-decodificación de VIC_DIGITS en pares y matriz de 14 columnas
pairs_2 = [int(VIC_DIGITS[i:i+2]) for i in range(0, len(VIC_DIGITS) - 1, 2)]
# Mapear pares mod 28 y mod 26
dec_mod28 = "".join(VIC_ALPHA_28[p % 28] for p in pairs_2)
dec_mod26 = "".join(VIC_ALPHA_26[p % 26] for p in pairs_2)
print(f"len(VIC_DIGITS) = {len(VIC_DIGITS)}")
print(f"pares mod 28: {dec_mod28[:60]}...")
print(f"pares mod 26: {dec_mod26[:60]}...")
add_str("vic_pairs_mod28", dec_mod28)
add_str("vic_pairs_mod26", dec_mod26)

# 2. Lectura por columnas en matriz de 14 de ancho
rows_14 = (len(VIC_DIGITS) + 13) // 14
cols_14 = ["".join(VIC_DIGITS[r*14 + c] for r in range(rows_14) if r*14 + c < len(VIC_DIGITS)) for c in range(14)]
transposed_14 = "".join(cols_14)
add_str("vic_digits_11x14_cols", transposed_14)

# Decodificar VIC transpuesto 11x14 con straddles 1 y 4
table_vic = {
    '0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A',
    '10':'.','11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
    '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W',
}
def decode_vic(digs: str) -> str:
    out, i = [], 0
    while i < len(digs):
        c = digs[i]
        if c in ('1', '4') and i + 1 < len(digs):
            out.append(table_vic.get(digs[i:i+2], '?'))
            i += 2
        else:
            out.append(table_vic.get(c, '?'))
            i += 1
    return "".join(out)

vic_trans_dec = decode_vic(transposed_14)
print(f"VIC transpuesto 11x14 decodificado: {vic_trans_dec[:60]}...")
add_str("vic_transposed_11x14_dec", vic_trans_dec)

# 3. Tablero 2 x 14: coordenadas (fila 0..1, col 0..13) y (fila 1..2, col 1..14)
row0 = "FUBCDORA.LETHI"
row1 = "NGKYMVPS.JQZXW"
coord_map_0 = {}
coord_map_1 = {}
for idx, ch in enumerate(row0):
    coord_map_0[ch] = f"0{idx:02d}"
    coord_map_1[ch] = f"1{idx+1:02d}"
for idx, ch in enumerate(row1):
    coord_map_0[ch] = f"1{idx:02d}"
    coord_map_1[ch] = f"2{idx+1:02d}"

# Codificar frases clave sobre el tablero 2x14
for phrase_name, phrase in [
    ("HALF", "HALF"),
    ("BETTERHALF", "BETTERHALF"),
    ("HALFANDBETTERHALF", "HALFANDBETTERHALF"),
    ("CIAOBELLAO", "CIAOBELLAO"),
    ("FUBCDKING", "FUBCDK"),
    ("ORACLEQUEEN", "ORACLEQ"),
    ("THINGKYMVPS", "THINGKYMVPS"),
    ("VIC_PLAIN", VIC_PLAIN)
]:
    c0 = "".join(coord_map_0.get(ch, "") for ch in phrase)
    c1 = "".join(coord_map_1.get(ch, "") for ch in phrase)
    add_str(f"board2x14_0idx_{phrase_name}", c0)
    add_str(f"board2x14_1idx_{phrase_name}", c1)

# 4. Cifrado Beaufort / Vigenère sobre VIC_PLAIN (como en Phase 3.2.1)
def beaufort(text: str, key: str) -> str:
    res = []
    for i, ch in enumerate(text):
        t = ord(ch) - 65
        k = ord(key[i % len(key)]) - 65
        res.append(chr(((k - t) % 26) + 65))
    return "".join(res)

def vigenere_dec(text: str, key: str) -> str:
    res = []
    for i, ch in enumerate(text):
        t = ord(ch) - 65
        k = ord(key[i % len(key)]) - 65
        res.append(chr(((t - k) % 26) + 65))
    return "".join(res)

keys_32 = [
    "THEMATRIXHASYOU", "FUBCDORACLETHINGKYMVPS", "FUBCD", "ORACLE", "THINGKY",
    "MVPS", "SADBOARD", "HALF", "BETTERHALF", "HALFANDBETTERHALF", "CIAOBELLAO",
    "ONEFORONEFOURFORONE", "RAISINGTHESTAKES"
]
for k in keys_32:
    b_out = beaufort(VIC_PLAIN, k)
    v_out = vigenere_dec(VIC_PLAIN, k)
    add_str(f"vic_beaufort_{k}", b_out)
    add_str(f"vic_vigenere_{k}", v_out)

# 5. Notación algebraica de ajedrez sobre tablero de ancho 14 (a..n x 1..14)
# FUBCD-king & ORACLE-queen, THINGKY MVPS
# Mapear letras a columnas (a..n = 0..13) o filas
def to_a1z26_mod14(s: str) -> str:
    return "".join(str((ord(c) - 65) % 14) for c in s)

for lbl, w in [("FUBCD", "FUBCD"), ("ORACLE", "ORACLE"), ("THINGKY", "THINGKY"), ("MVPS", "MVPS")]:
    add_str(f"mod14_{lbl}", to_a1z26_mod14(w))

# Posiciones FEN en tablero 14-wide derivadas de fubcd-king (5), oracle-queen (6), thingky (7), mvps (4)
fen_cands = [
    "14/14/14/14/14/14/14/14/14/14/14/14/14/14",
    "5K8/6Q7/7R6/4N9 w - - 0 1",
    "5k8/6q7/7r6/4n9 b - - 0 1",
    "fubcdK8/oracleQ7/thingky7/mvps10",
    "FUBCDK8/ORACLEQ7/THINGKY7/MVPS10",
    "K5Q8/7T6/4M9",
    "k5q8/7t6/4m9",
]
for idx, fc in enumerate(fen_cands):
    add_str(f"fen14_{idx}", fc)

print(f"Total candidatos generados: {len(candidatos)}")

hits = []
total_evals = 0
for desc, key_b in candidatos:
    for md in ["sha256", "md5"]:
        for ct_name, ct_raw in [("p32_trailing", ct_p32), ("salph_inner", ct_salph)]:
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_raw, key_b, md=md)
            if res:
                hits.append((ct_name, desc, md, res))

print(f"\n=== RESULTADOS EXP 450 (PASO 2) ===")
print(f"Total evaluaciones AES: {total_evals}")
print(f"Total HITS reales: {len(hits)}")
for h in hits:
    print("[!] HIT:", h)
