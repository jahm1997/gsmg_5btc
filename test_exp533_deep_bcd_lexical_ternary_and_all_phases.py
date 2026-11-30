"""
Exp 533: Profundizacion Total de B (Hecho 1), C (Hecho 2) y D (Hecho 3) + Todas las Variables de Fases 1, 2, 3 y 3.2
(/strict-compliance - Seccion 11: Rebote Neuronal + Control Positivo + Control de Ablacion / Nulo Estadistico).

Contenido:
- B (Hecho 1): Escaneo lexico completo en las 3 bandas k in {0, 1, 2} (+0, +9, +18 mod 26) de:
    (S91_A/B/C - dbbi + 9k), (dbbi - S91_A/B/C + 9k), (S91_A/B/C + dbbi + 9k), y control con M91.
    Incluye control de ablacion (50 barajados de dbbi) para medir si la densidad lexica supera al azar.
- C (Hecho 2): Analisis 7x13 de las 7 posiciones 'o' de S91_B ([18,25,35,48,57,72,80]), rotaciones por fila,
    zero-out + transposiciones 7x13 / 13x7 -> dec -> hex -> ascii.
- D (Hecho 3): Profundizacion de 26 <-> 26 (dbbi.split('b') vs lastwordsbeforearchichoice),
    28 <-> 28 (28 tokens {b*,e*} de dbbi vs MSL_28 [14 filas + 14 cols de matrixsumlist]),
    y 10 <-> 10 (ciaobellao [10 letras] vs los 10 'be', 10 'f', 10 'g', 10 'b no-muro' de dbbi).
- Todas las variables de Fases 1, 2, 3, 3.2 y SalPhaseIon evaluadas en el oraculo AES-256-CBC.
"""

import base64
import hashlib
import random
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

# Variables completas de Fases 1, 2, 3, 3.2 y SalPhaseIon
F1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
F2 = "causality"
F32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
SALTO_TEXT = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
SALTO_SHA = hashlib.sha256(SALTO_TEXT.encode()).hexdigest()
MSL_STR = "6108766549978798108108736759668"
MSL_28 = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9, 8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
CIAO = "ciaobellao"

dbbi_1_9 = [ord(c) - ord('a') + 1 for c in dbbi]
dbbi_0_8 = [ord(c) - ord('a') for c in dbbi]

# Vocabulario ingles limpio (>=4 letras) desde Cosmic Duality + palabras clave del puzzle
book_words = set()
if (BASE_DIR / "formulas/texto.txt").exists():
    txt = (BASE_DIR / "formulas/texto.txt").read_text(encoding="utf-8", errors="ignore").lower()
    book_words = {w for w in re.findall(r"[a-z]{4,14}", txt)}
puzzle_words = {
    "youwon", "quit", "desk", "seed", "seeds", "fead", "faed", "dbbi", "jrkbgrt", "jrk", "bgrt",
    "sowut", "wif", "key", "keys", "private", "bitcoin", "wallet", "password", "passphrase",
    "matrix", "causality", "heisenberg", "jacque", "fresco", "luna", "safenet", "rabbit", "white",
    "follow", "enter", "anstoo", "shabef", "prime", "primes", "yellow", "blue", "yinyang", "yingyang",
    "zero", "zeros", "zeroed", "door", "another", "forty", "hundred", "cosmic", "duality", "ciaobellao",
    "salvation", "phase", "from", "afrom", "half", "better", "funds", "live", "crack", "manage",
    "first", "hint", "last", "command", "before", "archichoice", "words", "planted", "congrats", "winner"
}
VOCAB = {w for w in (book_words | puzzle_words) if 4 <= len(w) <= 13}
VOCAB_5 = {w for w in VOCAB if len(w) >= 5}

def scan_ternary_words(base_vec, vocab_set):
    """
    Dado base_vec de longitud 91 (valores 0..25), cada posicion i tiene 3 letras validas:
    {(base_vec[i] + 9*k) % 26 : k in (0,1,2)}.
    Busca todas las palabras de vocab_set que encajan en cualquier posicion i=0..91-L.
    """
    pos_sets = [set((base_vec[i] + 9 * k) % 26 for k in (0, 1, 2)) for i in range(91)]
    found = []
    for w in vocab_set:
        L = len(w)
        wnums = [ord(ch) - ord('a') for ch in w]
        for i in range(91 - L + 1):
            if all(wnums[j] in pos_sets[i + j] for j in range(L)):
                # calcular los k usados
                ks = []
                for j in range(L):
                    for k in (0, 1, 2):
                        if (base_vec[i + j] + 9 * k) % 26 == wnums[j]:
                            ks.append(k)
                            break
                found.append((L, i, w, ks))
    found.sort(key=lambda x: (x[0], -x[1]), reverse=True)
    return found

# ==============================================================================
# B. PROFUNDIZACION DEL HECHO 1: ESCANEO LEXICO EN 3 BANDAS (+0, +9, +18) + ABLACION
# ==============================================================================
print("\n" + "="*88)
print("B. HECHO 1: ESCANEO LEXICO TERNARIO (+0, +9, +18 MOD 26) + CONTROL DE ABLACION (50 BARAJADOS)")
print("="*88)

candidatos_aes = set()

for label, target_s in [("S91_B", S91_B), ("S91_A", S91_A), ("S91_C", S91_C), ("M91_CTRL", M91)]:
    tnum = [ord(c) - ord('a') for c in target_s]
    vec_minus = [(tnum[i] - dbbi_1_9[i]) % 26 for i in range(91)]
    vec_dminus = [(dbbi_1_9[i] - tnum[i]) % 26 for i in range(91)]
    hits_m = scan_ternary_words(vec_minus, VOCAB_5)
    hits_dm = scan_ternary_words(vec_dminus, VOCAB_5)
    print(f"\n[{label:8s}] ({label} - dbbi + 9k): {len(hits_m)} palabras (>=5 letras) | Top 10:")
    for L, pos, w, ks in hits_m[:10]:
        print(f"    pos={pos:2d} (F{pos//13}C{pos%13:02d}) len={L} '{w}' ks={ks}")
    print(f"[{label:8s}] (dbbi - {label} + 9k): {len(hits_dm)} palabras (>=5 letras) | Top 10:")
    for L, pos, w, ks in hits_dm[:10]:
        print(f"    pos={pos:2d} (F{pos//13}C{pos%13:02d}) len={L} '{w}' ks={ks}")
    for _, _, w, _ in hits_m[:15] + hits_dm[:15]:
        candidatos_aes.add(w)

# Control de ablacion: 50 barajados de dbbi contra S91_B (para medir z-score real de hits >=5 letras)
rng = random.Random(42)
null_counts = []
s_b_num = [ord(c) - ord('a') for c in S91_B]
real_count = len(scan_ternary_words([(s_b_num[i] - dbbi_1_9[i]) % 26 for i in range(91)], VOCAB_5))
for _ in range(50):
    shuf = dbbi_1_9[:]
    rng.shuffle(shuf)
    null_counts.append(len(scan_ternary_words([(s_b_num[i] - shuf[i]) % 26 for i in range(91)], VOCAB_5)))
mean_null = sum(null_counts) / len(null_counts)
sd_null = (sum((x - mean_null)**2 for x in null_counts) / len(null_counts)) ** 0.5
z_lex = (real_count - mean_null) / max(1e-9, sd_null)
print(f"\n[ABLACION NULO 50x] S91_B - dbbi real={real_count} palabras (>=5L) vs Nulo={mean_null:.2f} +/- {sd_null:.2f} -> z = {z_lex:+.2f}")

# ==============================================================================
# C. PROFUNDIZACION DEL HECHO 2: LAS 7 'o' DE S91_B EN 7x13 + ZERO-OUT + ROTACIONES
# ==============================================================================
print("\n" + "="*88)
print("C. HECHO 2: LAS 7 'o' DE S91_B ([18,25,35,48,57,72,80]) EN 7x13, ROTACIONES Y ZERO-OUT")
print("="*88)

o_cols_B = {1: [5, 12], 2: [9], 3: [9], 4: [5], 5: [7], 6: [2]}
# Rotar cada fila r>0 de dbbi, M91 y S91_B usando la primera posicion de 'o' en esa fila!
for name_t, seq_t in [("dbbi", dbbi), ("M91", M91), ("S91_B", S91_B)]:
    rot_L = []
    rot_R = []
    for r in range(7):
        row = seq_t[r*13:(r+1)*13]
        sh = o_cols_B[r][0] if r in o_cols_B else 0
        rot_L.append(row[sh:] + row[:sh])
        rot_R.append(row[-sh:] + row[:-sh] if sh else row)
    s_rot_L = "".join(rot_L)
    s_rot_R = "".join(rot_R)
    print(f"  {name_t:5s} rotado por 'o' de S91_B -> L: '{s_rot_L[:52]}...' | R: '{s_rot_R[:52]}...'")
    candidatos_aes.update([s_rot_L, s_rot_R])
    if name_t == "dbbi":
        # Probar dec -> hex -> ascii poniendo '0' en las 7 posiciones de 'o' de S91_B tras rotar o directo
        for lbl_d, d_seq in [("rotL", s_rot_L), ("rotR", s_rot_R), ("direct", dbbi)]:
            for zero_rule, ds in [
                ("at_S91B_o", "".join("0" if S91_B[i] == 'o' else str(ord(d_seq[i]) - ord('a') + 1) for i in range(91))),
                ("del_S91B_o", "".join(str(ord(d_seq[i]) - ord('a') + 1) for i in range(91) if S91_B[i] != 'o')),
            ]:
                val = int(ds.lstrip("0") or "0", 10)
                hx = hex(val)[2:]
                if len(hx) % 2: hx = "0" + hx
                bs = bytes.fromhex(hx)
                alnum = sum(1 for b in bs if (48<=b<=57 or 65<=b<=90 or 97<=b<=122))
                if alnum / max(1, len(bs)) >= 0.35:
                    print(f"    [dec->ascii] {lbl_d}+{zero_rule}: alnum={alnum}/{len(bs)} -> {repr(bs)}")
                candidatos_aes.add(bs.decode("latin1"))

# ==============================================================================
# D. PROFUNDIZACION DEL HECHO 3: 26<->26, 28<->28 (MSL_28), 10<->10 (ciaobellao) Y FASES 1-3
# ==============================================================================
print("\n" + "="*88)
print("D. HECHO 3: ACOPLAMIENTOS 26<->26, 28<->28 (MSL_28), 10<->10 (ciaobellao) Y FASES 1-3")
print("="*88)

# 1) 10 <-> 10: ciaobellao (10 letras) vs las 10 posiciones de 'be', 'f', 'g', y 'b no-muro' en dbbi!
pos_be = [i for i in range(90) if dbbi[i:i+2] == "be"]
pos_f  = [i for i in range(91) if dbbi[i] == "f"]
pos_g  = [i for i in range(91) if dbbi[i] == "g"]
pos_bnw = [i for i in range(91) if dbbi[i] == "b" and (i % 13) not in (4, 6, 10)]
print(f"Conteos exactos de 10 en dbbi: len(be)={len(pos_be)}, len(f)={len(pos_f)}, len(g)={len(pos_g)}, len(b_nonwall)={len(pos_bnw)}")

for pname, plist in [("be_10", pos_be), ("f_10", pos_f), ("g_10", pos_g), ("bnw_10", pos_bnw)]:
    # ¿Que letras hay en M91 y en S91_B en esas 10 posiciones?
    m91_10 = "".join(M91[i] for i in plist)
    s91_10 = "".join(S91_B[i] for i in plist)
    # Operar con ciaobellao (10)
    m_minus_ciao = "".join(chr((ord(m91_10[k]) - ord(CIAO[k])) % 26 + ord('a')) for k in range(10))
    s_minus_ciao = "".join(chr((ord(s91_10[k]) - ord(CIAO[k])) % 26 + ord('a')) for k in range(10))
    print(f"  {pname:6s} pos={plist} -> M91='{m91_10}', S91_B='{s91_10}' | M91-ciao='{m_minus_ciao}', S91-ciao='{s_minus_ciao}'")
    candidatos_aes.update([m91_10, s91_10, m_minus_ciao, s_minus_ciao])

# 2) 28 <-> 28: MSL_28 vs 28 tokens de 2 chars de dbbi (17 b* + 11 e*) y MSL_28 como desplazamientos sobre F1/F2/F3/F32
tokens_63 = []
idx_t = 0
while idx_t < len(dbbi):
    if dbbi[idx_t] in ("b", "e") and idx_t + 1 < len(dbbi):
        tokens_63.append(dbbi[idx_t:idx_t+2])
        idx_t += 2
    else:
        tokens_63.append(dbbi[idx_t])
        idx_t += 1
toks_28 = [t for t in tokens_63 if len(t) == 2]

# Usar los 28 numeros de MSL_28 para extraer/indexar sobre S91_B, M91, F1, F3, F32, SALTO_TEXT
for tname, tstr in [("S91_B", S91_B), ("S91_A", S91_A), ("M91", M91), ("dbbi", dbbi), ("F1", F1), ("F32", F32), ("SALTO", SALTO_TEXT)]:
    # Indexado directo MSL_28[k] y acumulado sum(MSL_28[:k]) % len(tstr)
    ext_direct = "".join(tstr[v % len(tstr)] for v in MSL_28)
    acc = 0
    ext_walk = []
    for v in MSL_28:
        acc = (acc + v) % len(tstr)
        ext_walk.append(tstr[acc])
    s_walk = "".join(ext_walk)
    print(f"  MSL_28 walk sobre {tname:5s}: '{s_walk}'")
    candidatos_aes.update([ext_direct, s_walk])

# 3) Acoplamiento completo con las llaves de Fases 1, 2, 3, 3.2 y Salto:
all_phase_pieces = [
    F1, F2, F32, SALTO_TEXT, SALTO_SHA, M91, MSL_STR, CIAO,
    S91_A, S91_B, S91_C,
    "yellowblueprimes", "matrixsumlist", "lastwordsbeforearchichoice", "yinyang",
    "thispassword", "ourfirsthintisyourlastcommand", "enter", "anstoo",
    "228", "769", "997", "1597463007", "0x5f3759df", "42",
]
# Combinaciones ordenadas de los 4 ingredientes + Fases 1-3 + S91
for s91 in (S91_A, S91_B, S91_C):
    for fp in [F1, F2, F32, SALTO_TEXT, SALTO_SHA, M91, CIAO, MSL_STR]:
        candidatos_aes.add(fp + s91)
        candidatos_aes.add(s91 + fp)
        candidatos_aes.add(hashlib.sha256(fp.encode()).hexdigest() + s91)

# Evaluacion AES-256-CBC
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

print(f"\n=== RESULTADOS EXP 533 (B-C-D PROFUNDO + ABLACION + FASES 1, 2, 3, 3.2) ===")
print(f"Strings candidatos: {len(candidatos_aes)} | Passphrases unicas: {len(passphrases)} | Evaluaciones AES totales: {total_evals}")
print(f"Hits reales: {hits}")
print(f"Tiempo: {time.time() - t0:.2f}s")
