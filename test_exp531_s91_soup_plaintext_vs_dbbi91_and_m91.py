"""
Exp 531: EL DESCUBRIMIENTO DE LONGITUD 91 DE LA SOPA LIMPIA (Rebote Neuronal sobre la idea de jahm1997):
jahm1997 senalo en su analisis:
  abba1 = matrixsumlist (13 letras)
  agda  = lastwordsbeforearchichoice (26 letras)
  cfob  = thispassword (12 letras)
  plano = ourfirsthintisyourlastcommand (29 letras) [o con 'shabef' = 35 letras]
  abba2 = enter (5 letras)
  plano = anstoo (6 letras) [o con 'shabef' = 12 letras]

¡MIRA LA SUMA DE LONGITUDES DE ESOS 6 BLOQUES EN SU ORDEN EXACTO!:
  1) S91_A = "matrixsumlist" (13) + "lastwordsbeforearchichoice" (26) + "thispassword" (12)
             + "ourfirsthintisyourlastcommand" (29) + "enter" (5) + "anstoo" (6)
           = 13 + 26 + 12 + 29 + 5 + 6 = ¡91 LETRAS EXACTAS! (= len(dbbi) = 91 = len(M91) = 91!)
  2) S91_B = "matrixsumlist" (13) + "lastwordsbeforearchichoice" (26) + "thispassword" (12)
             + "shabefourfirsthintisyourlastcommand" (35) + "enter" (5)
           = 13 + 26 + 12 + 35 + 5 = ¡91 LETRAS EXACTAS!
  3) S91_C = "matrixsumlist" (13) + "lastwordsbeforearchichoice" (26) + "shabef" (6)
             + "ourfirsthintisyourlastcommand" (29) + "enter" (5) + "shabef" (6) + "anstoo" (6)
           (quitando 'thispassword' de 12 letras, 13+26+6+29+5+6+6 = ¡91 LETRAS EXACTAS!)

Este script alinea caracter por caracter (91 <-> 91) S91_A, S91_B y S91_C contra dbbi (91) y M91 (91):
- Suma y resta modular (mod 26) de dbbi (1..9 y 0..8) sobre S91_A, S91_B, S91_C.
- Resta/suma de S91_A, S91_B, S91_C contra M91 y contra s0 = (dbbi - M91) mod 26.
- Extraccion de caracteres en las posiciones especiales de dbbi (las 5 'i', las 25 'b', los 3 muros C04,C06,C10,
  las 10 'be', las 10 posiciones de 'o' de agda+cfob).
- Imprime todos los estados intermedios y evalua en el oraculo AES con controles positivos.
"""

import base64
import hashlib
import time
from pathlib import Path
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent

def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))

t0 = time.time()
print("Hola jahm1997!")

ct_p2 = load_ct("ct_phase2.txt")
res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
ct_p32 = load_ct("ct_phase32.txt")
res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p2 and res_p32
print(f"[OK] Controles positivos verificados: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")

raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
p0, agda, cfob, p3, p4 = raw_soup.split("z")
dbbi, abba1, faed = p0[:91], p0[91:195], p0[195:]
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()

S91_A = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "ourfirsthintisyourlastcommand" + "enter" + "anstoo"
S91_B = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "shabefourfirsthintisyourlastcommand" + "enter"
S91_C = "matrixsumlist" + "lastwordsbeforearchichoice" + "shabef" + "ourfirsthintisyourlastcommand" + "enter" + "shabef" + "anstoo"

assert len(S91_A) == 91 and len(S91_B) == 91 and len(S91_C) == 91
print(f"Verificacion de longitudes exactas: len(S91_A)={len(S91_A)}, len(S91_B)={len(S91_B)}, len(S91_C)={len(S91_C)}, len(dbbi)={len(dbbi)}")

dbbi_1_9 = [ord(c) - ord('a') + 1 for c in dbbi]
dbbi_0_8 = [ord(c) - ord('a') for c in dbbi]
m91_num = [ord(c) - ord('a') for c in M91]
s0_num = [(dbbi_0_8[i] - m91_num[i]) % 26 for i in range(91)]

candidatos_aes = set()

for sname, s91 in [("S91_A (sin shabef)", S91_A), ("S91_B (con 1er shabef)", S91_B), ("S91_C (con 2 shabef, sin thispw)", S91_C)]:
    print("\n" + "="*85)
    print(f"ANALISIS DE {sname}: '{s91}'")
    print("="*85)
    s_num = [ord(c) - ord('a') for c in s91]

    # 1) Operaciones mod 26 contra dbbi (1..9 y 0..8), M91 y s0
    ops = [
        ("S - dbbi(1..9)", [(s_num[i] - dbbi_1_9[i]) % 26 for i in range(91)]),
        ("S + dbbi(1..9)", [(s_num[i] + dbbi_1_9[i]) % 26 for i in range(91)]),
        ("dbbi(1..9) - S", [(dbbi_1_9[i] - s_num[i]) % 26 for i in range(91)]),
        ("S - dbbi(0..8)", [(s_num[i] - dbbi_0_8[i]) % 26 for i in range(91)]),
        ("S + dbbi(0..8)", [(s_num[i] + dbbi_0_8[i]) % 26 for i in range(91)]),
        ("S - M91",        [(s_num[i] - m91_num[i]) % 26 for i in range(91)]),
        ("S + M91",        [(s_num[i] + m91_num[i]) % 26 for i in range(91)]),
        ("S - s0",         [(s_num[i] - s0_num[i]) % 26 for i in range(91)]),
        ("S + s0",         [(s_num[i] + s0_num[i]) % 26 for i in range(91)]),
    ]
    for op_lbl, vec in ops:
        out_str = "".join(chr(v + ord('a')) for v in vec)
        print(f"  {op_lbl:16s} -> {out_str}")
        candidatos_aes.add(out_str)

    # 2) Extracciones por mascaras estructurales de dbbi sobre S91:
    # - Posiciones donde dbbi == 'b' (25 posiciones)
    # - Posiciones donde dbbi == 'e' (18 posiciones)
    # - Posiciones donde dbbi == 'i' (5 posiciones: [3, 13, 21, 74, 82])
    # - Los 3 muros C04, C06, C10 en 7x13 (21 posiciones) y las 6 celdas no-'b' de los muros
    # - Las 24 posiciones primas de 0..90
    pos_b = [i for i in range(91) if dbbi[i] == 'b']
    pos_not_b = [i for i in range(91) if dbbi[i] != 'b']
    pos_e = [i for i in range(91) if dbbi[i] == 'e']
    pos_i = [i for i in range(91) if dbbi[i] == 'i']
    pos_walls = [i for i in range(91) if (i % 13) in (4, 6, 10)]
    pos_wall_nonb = [i for i in pos_walls if dbbi[i] != 'b']
    pos_non_walls = [i for i in range(91) if (i % 13) not in (4, 6, 10)]
    # Donde dbbi tiene el digrafo 'be' (10 ocurrencias)
    pos_be = [i for i in range(90) if dbbi[i:i+2] == 'be']

    masks = [
        ("at_dbbi_b(25)", pos_b),
        ("at_dbbi_not_b(66)", pos_not_b),
        ("at_dbbi_e(18)", pos_e),
        ("at_dbbi_i(5)", pos_i),
        ("at_walls_C04_06_10(21)", pos_walls),
        ("at_wall_non_b(6)", pos_wall_nonb),
        ("at_non_walls(70)", pos_non_walls),
        ("at_be_starts(10)", pos_be),
    ]
    for m_lbl, m_idx in masks:
        ext = "".join(s91[i] for i in m_idx)
        print(f"  Mask {m_lbl:24s} -> '{ext}'")
        candidatos_aes.add(ext)

    # 3) ¿Que pasa si donde S91 tiene la letra 'o' (o las vocales), ponemos '0' en dbbi (zeroed out) y hacemos dec->hex->ascii?
    # ¡MIRA ESO! En S91_A hay letras 'o' (en lastwordsbeforearchichoice, ourfirsthintisyourlastcommand, anstoo)!
    pos_o_in_s91 = [i for i, ch in enumerate(s91) if ch == 'o']
    dbbi_zero_at_s91_o = "".join("0" if s91[i] == 'o' else str(dbbi_1_9[i]) for i in range(91))
    val_z = int(dbbi_zero_at_s91_o.lstrip("0") or "0", 10)
    hx_z = hex(val_z)[2:]
    if len(hx_z) % 2 == 1:
        hx_z = "0" + hx_z
    bs_z = bytes.fromhex(hx_z)
    alnum_z = sum(1 for b in bs_z if (48 <= b <= 57) or (65 <= b <= 90) or (97 <= b <= 122))
    print(f"  Posiciones de 'o' en {sname[:5]} ({len(pos_o_in_s91)}): {pos_o_in_s91}")
    print(f"  dbbi con '0' donde {sname[:5]}=='o' -> dec->hex->ascii (alnum={alnum_z}/{len(bs_z)}): {repr(bs_z)}")
    candidatos_aes.add(bs_z.decode("latin1"))
    candidatos_aes.add(dbbi_zero_at_s91_o)

cts = [
    ("salph_inner", load_ct("ct_salphaseion.txt")),
    ("p32_trailing", load_ct("ct_p32_trailing.txt")),
    ("cosmic", load_ct("ct_cosmic.txt")),
]
passphrases = set()
for cand in candidatos_aes:
    b = cand.encode("utf-8", errors="ignore")
    passphrases.add(b)
    passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))

total_evals = 0
hits = 0
for pw in sorted(passphrases):
    for ct_name, ct_raw in cts:
        for md in ("sha256", "md5"):
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
            if res:
                hits += 1
                print(f"[HIT!] {ct_name} ({md}) {pw[:60]} -> {res}")

print(f"\n=== RESULTADOS EXP 531 (ALINEACION 91<->91 DE LA SOPA DECODIFICADA S91_A/B/C CONTRA dbbi Y M91) ===")
print(f"Strings candidatos: {len(candidatos_aes)} | Passphrases unicas: {len(passphrases)} | Evaluaciones AES totales: {total_evals}")
print(f"Hits reales: {hits}")
print(f"Tiempo: {time.time() - t0:.2f}s")
