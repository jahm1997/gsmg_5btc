"""
Exp 532: Profundizacion Exhaustiva de los HECHOS 1, 2 y 3 + Regreso a los Codigos de Fase 1, 2 y 3 (/strict-compliance - Seccion 11):
1) PROFUNDIZACION DEL HECHO 1 (Estructura (1+2+4)*13 = 91 y 'jrk' en pos 13..15):
   - Despliegue ternario mod 9 (k in {0, 1, 2} -> +0, +9, +18 mod 26) de:
     * (S91 - dbbi + k*9) mod 26
     * (dbbi - S91 + k*9) mod 26
     * (S91 + dbbi + k*9) mod 26
     para S91_A, S91_B y S91_C en la matriz 7x13!
   - Busqueda exacta de palabras inglesas (>=4 letras) y de 'bgrt' / 'jrk' / vocabulario del puzzle en las 3 ramas (+0, +9, +18)
     celda por celda y fila por fila en la rejilla 7x13 (igual que hicimos con M91 donde salieron YOU WON y DESK).
   - Transposicion de S91_A/B/C y dbbi por las 13 columnas ordenadas segun 'matrixsumlist' (13 letras) y segun las sumas
     de las 13 columnas de dbbi.

2) PROFUNDIZACION DEL HECHO 2 (Las 7 letras 'o' de S91_B [18,25,35,48,57,72,80], las 9 de S91_A y las 8 de S91_C):
   - Extraccion tipo captura '^' (donde S91 == 'o' y donde S91 != 'o') sobre dbbi, M91, s0 y sus transpuestas 7x13 <-> 13x7.
   - Rotacion de las 7 filas de dbbi y M91 usando la posicion de 'o' en cada fila de S91_B.

3) PROFUNDIZACION DEL HECHO 3 (Los 26 segmentos de dbbi.split('b') <-> las 26 letras de 'lastwordsbeforearchichoice'
   + los 28 enteros de matrixsumlist [14 filas + 14 cols] <-> los 28 tokens de 2 chars {b*,e*} de dbbi):
   - Tabla completa i=0..25 de dbbi.split('b')[i] vs lastwordsbeforearchichoice[i]: que letras emergen con lens, sums,
     primer digito, ultimo digito, producto y resta/suma mod 26.
   - Acoplamiento 28 <-> 28: Los 28 numeros reales de matrixsumlist (14 sumas de filas + 14 sumas de columnas del tablero 14x14)
     operados 1-a-1 contra los 28 tokens de 2 caracteres ('b*' y 'e*') de dbbi!

4) REGRESO A LAS FASES 1, 2 Y 3 ("return to the source codes... reinserting the prime basics"):
   - Cruce directo de dbbi (91), S91_A/B/C (91) y M91 (91) con:
     * Fase 1: 'theseedisplanted', 'thematrixhasyou', 'followtherabbit', los 28 enteros de matrixsumlist, primos amarillos/azules (228, 769, 997).
     * Fase 2: 'causality', Beaufort con 'THEMATRIXHASYOU' y 'CAUSALITY'.
     * Fase 3 / 3.2: '1616', '0x736B6E61', 'jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple' (62 chars = len(agda)-1!),
       y el tablero VIC oficial 'FUBCDORA.LETHINGKYMVPS.JQZXW'.
"""

import base64
import hashlib
import re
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

dbbi_1_9 = [ord(c) - ord('a') + 1 for c in dbbi]
dbbi_0_8 = [ord(c) - ord('a') for c in dbbi]
m91_num = [ord(c) - ord('a') for c in M91]
s0_num = [(dbbi_0_8[i] - m91_num[i]) % 26 for i in range(91)]

candidatos_aes = set()

# ==============================================================================
# 1. PROFUNDIZACION DEL HECHO 1: DESPLIEGUE TERNARIO (+0, +9, +18) EN 7x13 Y 'jrk'
# ==============================================================================
print("\n" + "="*85)
print("1. PROFUNDIZACION HECHO 1: MATRIZ 7x13 DE S91_A/B Y DESPLIEGUE (+0, +9, +18 MOD 26)")
print("="*85)

# Mostramos las 3 bandas (+0, +9, +18) de (S91_B - dbbi(1..9) + k*9) mod 26 en las 7 filas de 13 columnas!
s_b_num = [ord(c) - ord('a') for c in S91_B]
print("Matriz 7x13 de (S91_B - dbbi(1..9) + k*9) mod 26 por filas (k=0, k=1, k=2):")
for r in range(7):
    s_row = S91_B[r*13:(r+1)*13]
    d_row = dbbi[r*13:(r+1)*13]
    k0 = "".join(chr((s_b_num[r*13+c] - dbbi_1_9[r*13+c]) % 26 + ord('a')) for c in range(13))
    k1 = "".join(chr((s_b_num[r*13+c] - dbbi_1_9[r*13+c] + 9) % 26 + ord('a')) for c in range(13))
    k2 = "".join(chr((s_b_num[r*13+c] - dbbi_1_9[r*13+c] + 18) % 26 + ord('a')) for c in range(13))
    print(f"  Fila {r} ({s_row} | {d_row}): k0='{k0}' | k1='{k1}' | k2='{k2}'")
    candidatos_aes.update([k0, k1, k2])

# ¿Podemos formar 'jrkbgrt' en la Fila 1 (pos 13..19) eligiendo k in {0,1,2} o sumando/restando?
print("\nVerificacion de 'jrkbgrt' en Fila 1 (pos 13..19: S91='lastwor', dbbi='bihabeb'):")
for idx_in_r1, target_ch in enumerate("jrkbgrt"):
    pos = 13 + idx_in_r1
    s_ch = S91_B[pos]
    d_ch = dbbi[pos]
    opts_minus = [chr((s_b_num[pos] - dbbi_1_9[pos] + k*9) % 26 + ord('a')) for k in range(3)]
    opts_plus  = [chr((s_b_num[pos] + dbbi_1_9[pos] + k*9) % 26 + ord('a')) for k in range(3)]
    print(f"  pos {pos} (S='{s_ch}', dbbi='{d_ch}'={dbbi_1_9[pos]}): target='{target_ch}' | S-d+9k={opts_minus} | S+d+9k={opts_plus}")

# ¿Que pasa si usamos el cociente entero q_i = (S91_B[i] // 9) como selector de k_i in {0,1,2}
# para reconstruir una cadena de 91 letras desde dbbi_0_8 (donde dbbi guarda el residuo mod 9)?
# Es decir: R[i] = (S91[i] // 9) * 9 + dbbi_0_8[i] (mod 26)!
for sname, s91 in [("S91_A", S91_A), ("S91_B", S91_B), ("S91_C", S91_C), ("M91", M91)]:
    sn = [ord(c) - ord('a') for c in s91]
    recon_08 = "".join(chr(((sn[i] // 9) * 9 + dbbi_0_8[i]) % 26 + ord('a')) for i in range(91))
    recon_19 = "".join(chr(((sn[i] // 9) * 9 + (dbbi_1_9[i] % 9)) % 26 + ord('a')) for i in range(91))
    print(f"  Reconstruccion cociente(9)*9 + dbbi sobre {sname:5s}: '{recon_08[:55]}...'")
    candidatos_aes.update([recon_08, recon_19])

# Transposicion columnar de ancho 13 sobre S91_A, S91_B, S91_C y M91 ordenada por:
# (a) orden alfabetico de 'matrixsumlist' (las 13 columnas!)
# (b) sumas de las 13 columnas de dbbi
msl_order = sorted(range(13), key=lambda c: ("matrixsumlist"[c], c))
colsum_order = sorted(range(13), key=lambda c: (sum(dbbi_1_9[r*13+c] for r in range(7)), c))
print(f"\nOrden de las 13 columnas por 'matrixsumlist': {msl_order}")
print(f"Orden de las 13 columnas por sumas de dbbi:   {colsum_order}")

for sname, s91 in [("S91_A", S91_A), ("S91_B", S91_B), ("dbbi", dbbi), ("M91", M91)]:
    by_msl = "".join(s91[r*13 + c] for c in msl_order for r in range(7))
    by_csum = "".join(s91[r*13 + c] for c in colsum_order for r in range(7))
    print(f"  {sname:5s} transpuesto por cols('matrixsumlist'): '{by_msl[:55]}...'")
    candidatos_aes.update([by_msl, by_csum])

# ==============================================================================
# 2. PROFUNDIZACION DEL HECHO 2: LAS 7 LETRAS 'o' DE S91_B (Y 9 DE S91_A, 8 DE S91_C)
# ==============================================================================
print("\n" + "="*85)
print("2. PROFUNDIZACION HECHO 2: EXTRACCION '^' EN LAS POSICIONES DE 'o' DE S91_A/B/C")
print("="*85)

for sname, s91 in [("S91_A (9 'o's)", S91_A), ("S91_B (7 'o's)", S91_B), ("S91_C (8 'o's)", S91_C)]:
    pos_o = [i for i, c in enumerate(s91) if c == 'o']
    pos_no_o = [i for i, c in enumerate(s91) if c != 'o']
    ext_dbbi = "".join(dbbi[i] for i in pos_o)
    ext_m91  = "".join(M91[i] for i in pos_o)
    ext_s0   = "".join(chr(s0_num[i] + ord('a')) for i in pos_o)
    # Y sobre la matriz transpuesta 13x7 -> 7x13 (donde pos i corresponde a (i%7)*13 + (i//7)):
    ext_dbbi_T = "".join(dbbi[(i % 7) * 13 + (i // 7)] for i in pos_o)
    ext_m91_T  = "".join(M91[(i % 7) * 13 + (i // 7)] for i in pos_o)
    print(f"  {sname} pos={pos_o}:")
    print(f"    -> en dbbi: '{ext_dbbi}' (T: '{ext_dbbi_T}') | en M91: '{ext_m91}' (T: '{ext_m91_T}') | en s0: '{ext_s0}'")
    candidatos_aes.update([ext_dbbi, ext_m91, ext_s0, ext_dbbi_T, ext_m91_T])
    candidatos_aes.add("".join(dbbi[i] for i in pos_no_o))
    candidatos_aes.add("".join(M91[i] for i in pos_no_o))

# ==============================================================================
# 3. PROFUNDIZACION DEL HECHO 3: TABLA 26<->26 (dbbi.split('b') vs lastwords...) Y 28<->28
# ==============================================================================
print("\n" + "="*85)
print("3. PROFUNDIZACION HECHO 3: LOS 26 SEGMENTOS DE dbbi.split('b') Y LOS 28 PARES DE matrixsumlist")
print("="*85)

segs_26 = dbbi.split("b")
agda_plain = "lastwordsbeforearchichoice"
print("Tabla detallada i=0..25: seg_dbbi | len | sum | agda_ch | agda+len | agda-len | agda+sum | agda-sum")
for i in range(26):
    seg = segs_26[i]
    ln = len(seg)
    sm = sum(ord(c) - ord('a') + 1 for c in seg)
    ach = agda_plain[i]
    av = ord(ach) - ord('a')
    c_plen = chr((av + ln) % 26 + ord('a'))
    c_mlen = chr((av - ln) % 26 + ord('a'))
    c_psum = chr((av + sm) % 26 + ord('a'))
    c_msum = chr((av - sm) % 26 + ord('a'))
    if i < 10 or ln == 0:
        print(f"  [{i:2d}] seg={seg:6s} | len={ln} | sum={sm:2d} | '{ach}' -> +len='{c_plen}', -len='{c_mlen}', +sum='{c_psum}', -sum='{c_msum}'")

# ¡MIRA EL ACOPLAMIENTO 28 <-> 28!
# matrixsumlist tiene exactamente 28 numeros (14 sumas de filas + 14 sumas de columnas del tablero 14x14):
MSL_28 = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9,   8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
# Y en dbbi (91 chars), al tokenizar con 'b' y 'e', hay exactamente 28 tokens de 2 caracteres ('b*' y 'e*')!
tokens_63 = []
idx_t = 0
while idx_t < len(dbbi):
    if dbbi[idx_t] in ("b", "e") and idx_t + 1 < len(dbbi):
        tokens_63.append(dbbi[idx_t:idx_t+2])
        idx_t += 2
    else:
        tokens_63.append(dbbi[idx_t])
        idx_t += 1

toks_28_twochar = [t for t in tokens_63 if len(t) == 2]
assert len(toks_28_twochar) == 28 and len(MSL_28) == 28
print(f"\n[Acoplamiento Exacto 28 <-> 28]: len(toks_28_twochar)={len(toks_28_twochar)} == len(MSL_28)={len(MSL_28)}!")
# Operamos cada uno de los 28 tokens de 2 chars con los 28 numeros de matrixsumlist:
tok28_vals = [(ord(t[0]) - ord('a') + 1) * 10 + (ord(t[1]) - ord('a') + 1) for t in toks_28_twochar]
tok28_sums = [(ord(t[0]) - ord('a') + 1) + (ord(t[1]) - ord('a') + 1) for t in toks_28_twochar]
diff_28_mod26 = "".join(chr((tok28_vals[i] - MSL_28[i]) % 26 + ord('a')) for i in range(28))
sum_28_mod26  = "".join(chr((tok28_sums[i] + MSL_28[i] - 1) % 26 + ord('a')) for i in range(28))
sub_28_mod26  = "".join(chr((tok28_sums[i] - MSL_28[i]) % 26 + ord('a')) for i in range(28))
print(f"  28 tokens (val_2dig - MSL_28) mod 26: '{diff_28_mod26}'")
print(f"  28 tokens (sum_dig + MSL_28)  mod 26: '{sum_28_mod26}'")
print(f"  28 tokens (sum_dig - MSL_28)  mod 26: '{sub_28_mod26}'")
candidatos_aes.update([diff_28_mod26, sum_28_mod26, sub_28_mod26])

# ¿Y si al reemplazar los 28 tokens de 2 chars en tokens_63 por (tok_sum - MSL_28[k]) mod 10 (que introduce los '0's!)
# pasamos el numero de 63 digitos resultante por la tuberia humana dec -> hex -> ascii?!
k28 = 0
dec63_from_msl_sub = []
dec63_from_msl_mod = []
for t in tokens_63:
    if len(t) == 1:
        dec63_from_msl_sub.append(str(ord(t) - ord('a') + 1))
        dec63_from_msl_mod.append(str(ord(t) - ord('a') + 1))
    else:
        tsum = (ord(t[0]) - ord('a') + 1) + (ord(t[1]) - ord('a') + 1)
        t2nd = ord(t[1]) - ord('a') + 1
        dec63_from_msl_sub.append(str((tsum - MSL_28[k28]) % 10))
        dec63_from_msl_mod.append(str((t2nd - MSL_28[k28]) % 10))
        k28 += 1

for lbl63, s63_list in [("dec63_tsum_minus_MSL28", dec63_from_msl_sub), ("dec63_t2nd_minus_MSL28", dec63_from_msl_mod)]:
    s63 = "".join(s63_list).lstrip("0")
    bs63 = int(s63, 10).to_bytes(27, "big").lstrip(b"\x00")
    alnum63 = sum(1 for b in bs63 if (48 <= b <= 57) or (65 <= b <= 90) or (97 <= b <= 122))
    print(f"  [{lbl63:24s}] -> alnum={alnum63}/{len(bs63)} | {repr(bs63)}")
    candidatos_aes.add(bs63.decode("latin1"))

# ==============================================================================
# 4. REGRESO AL CODIGO Y LLAVES DE FASES 1, 2 Y 3 SOBRE dbbi Y S91
# ==============================================================================
print("\n" + "="*85)
print("4. REGRESO A LAS FASES 1, 2 Y 3 (TABLERO VIC F3.2, BEAUFORT F2, SEMILLAS F1/F3)")
print("="*85)

# Decodificar los 63 tokens de dbbi usando el TABLERO VIC OFICIAL DE FASE 3.2:
# Fila 0 (1 digito: a,c,d,f,g,h,i,o -> 8 celdas): F U B C D O R A
# Fila 1 (escape 'b'=1: ba..bi -> 9 celdas): . L E T H I N G K Y
# Fila 4 (escape 'e'=4: ea..ei -> 9 celdas): M V P S . J Q Z X W
row0_map = dict(zip("acdfghio", "FUBCDORA"))
row1_map = dict(zip("abcdefghi", ".LETHINGK"))
row4_map = dict(zip("abcdefghi", "MVPS.JQZX"))
vic_decoded_a = []
for t in tokens_63:
    if len(t) == 1:
        vic_decoded_a.append(row0_map.get(t, "?"))
    elif t[0] == "b":
        vic_decoded_a.append(row1_map.get(t[1], "?"))
    elif t[0] == "e":
        vic_decoded_a.append(row4_map.get(t[1], "?"))
s_vic_a = "".join(vic_decoded_a).lower()

# Y con 'b'=escape 4, 'e'=escape 1:
vic_decoded_b = []
for t in tokens_63:
    if len(t) == 1:
        vic_decoded_b.append(row0_map.get(t, "?"))
    elif t[0] == "b":
        vic_decoded_b.append(row4_map.get(t[1], "?"))
    elif t[0] == "e":
        vic_decoded_b.append(row1_map.get(t[1], "?"))
s_vic_b = "".join(vic_decoded_b).lower()
print(f"  dbbi (63 tokens) en Tablero VIC Fase 3.2 (b=fila1, e=fila4): '{s_vic_a}'")
print(f"  dbbi (63 tokens) en Tablero VIC Fase 3.2 (b=fila4, e=fila1): '{s_vic_b}'")
candidatos_aes.update([s_vic_a, s_vic_b, s_vic_a.replace(".", ""), s_vic_b.replace(".", "")])

# Cruce de Beaufort (herramienta exacta de Fase 2) entre S91_A/B y las claves de Fase 1, 2, 3:
keys_f123 = [
    "theseedisplanted",
    "thematrixhasyou",
    "followtherabbit",
    "followthewhiterabbit",
    "causality",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "1616",
    "0x736b6e61",
    "ciaobellao",
    "6108766549978798108108736759668",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
]
for k in keys_f123:
    k_alpha = re.sub(r"[^a-z]", "", k.lower())
    if k_alpha:
        # Beaufort sobre dbbi y sobre S91_B: (K - P) mod 26
        beau_dbbi = "".join(chr((ord(k_alpha[i % len(k_alpha)]) - ord(dbbi[i])) % 26 + ord('a')) for i in range(91))
        vig_dbbi  = "".join(chr((ord(dbbi[i]) - ord(k_alpha[i % len(k_alpha)])) % 26 + ord('a')) for i in range(91))
        candidatos_aes.update([beau_dbbi, vig_dbbi])
    # Concatenaciones con S91_A, S91_B, S91_C
    for s91 in (S91_A, S91_B, S91_C):
        candidatos_aes.add(k + s91)
        candidatos_aes.add(s91 + k)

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

print(f"\n=== RESULTADOS EXP 532 (PROFUNDIZACION HECHOS 1, 2, 3 + REGRESO A FASES 1, 2, 3) ===")
print(f"Strings candidatos: {len(candidatos_aes)} | Passphrases unicas: {len(passphrases)} | Evaluaciones AES totales: {total_evals}")
print(f"Hits reales: {hits}")
print(f"Tiempo: {time.time() - t0:.2f}s")
