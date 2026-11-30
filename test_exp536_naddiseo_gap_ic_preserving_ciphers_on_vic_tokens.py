"""
Exp 536: Rebote Neuronal sobre la Brecha de Naddiseo (salphaseion.ipynb):
Naddiseo probo dec->hex->ascii y binario, pero se detuvo en dbbi y faed.
Nosotros sabemos que dbbi (63 tokens) y faed (436 tokens) tienen firma real de 2 escapes.
¿Que pasa si la salida del tablero VIC oficial de Fase 3.2 ('FUBCDORA.LETHINGKYMVPS.JQZXW') sobre
dbbi (63 tokens) y faed (436 tokens) NO es texto plano directo, sino una segunda capa (como en Fase 3.2):
  1) Cesar (ROT 0..25) y Atbash sobre la salida VIC (preservan IC = 0.07429!)
  2) Beaufort y Vigenere con las llaves oficiales del autor (THEMATRIXHASYOU, CAUSALITY, THISPASSWORD,
     MATRIXSUMLIST, LASTWORDSBEFOREARCHICHOICE, CIAOBELLAO, THESEEDISPLANTED, FOLLOWTHERABBIT, YINYANG)
  3) Transposicion por rejilla (7x9, 9x7, 3x21, 21x3 en dbbi_63; 4x109, 2x218 en faed_436) + ROT/Atbash/Beaufort
  4) Control positivo obligatorio de Fase 2, Fase 3.2 y el tablero VIC de Fase 3.2!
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

def tokenize_2esc(s: str, esc1: str, esc2: str) -> list:
    toks = []
    i = 0
    while i < len(s):
        if s[i] in (esc1, esc2) and i + 1 < len(s):
            toks.append(s[i:i+2])
            i += 2
        else:
            toks.append(s[i])
            i += 1
    return toks

toks_dbbi = tokenize_2esc(dbbi, "b", "e")
toks_faed = tokenize_2esc(faed, "g", "i")
print(f"Tokens exactos: dbbi={len(toks_dbbi)}, faed={len(toks_faed)}")

# Tablero VIC oficial de Fase 3.2:
# Fila 0 (8 simbolos simples): F U B C D O R A
# Fila 1 (escape 1): . L E T H I N G K Y
# Fila 4 (escape 4): M V P S . J Q Z X W
def decode_with_vic(toks: list, esc1: str, esc2: str, swap_rows: bool = False) -> str:
    singles = [c for c in "abcdefghi" if c not in (esc1, esc2)] # 7 chars
    # Map the 7 singles to the first 7 of FUBCDORA (or UBCDORA), and esc1/esc2 rows to a..i
    row0 = dict(zip(singles, "FUBCDOR"))
    r1_chars = ".LETHINGK" if not swap_rows else "MVPS.JQZX"
    r4_chars = "MVPS.JQZX" if not swap_rows else ".LETHINGK"
    row1 = dict(zip("abcdefghi", r1_chars))
    row4 = dict(zip("abcdefghi", r4_chars))
    out = []
    for t in toks:
        if len(t) == 1:
            out.append(row0.get(t, "A"))
        elif t[0] == esc1:
            out.append(row1.get(t[1], "A"))
        else:
            out.append(row4.get(t[1], "A"))
    return "".join(out)

TRIGRAMS = {
    "the", "and", "ing", "ent", "ion", "her", "for", "tha", "nth", "int",
    "ere", "tio", "ter", "est", "ers", "ati", "hat", "ate", "all", "eth",
    "you", "key", "pas", "wor", "ord", "bit", "coi", "pri", "vat", "sec",
}

def trigram_score(s: str) -> int:
    s_a = re.sub(r"[^a-z]", "", s.lower())
    return sum(1 for i in range(len(s_a) - 2) if s_a[i:i+3] in TRIGRAMS)

def beaufort(text: str, key: str) -> str:
    t = re.sub(r"[^a-z]", "", text.lower())
    k = re.sub(r"[^a-z]", "", key.lower())
    return "".join(chr((ord(k[i % len(k)]) - ord(t[i])) % 26 + ord('a')) for i in range(len(t)))

def vigenere_dec(text: str, key: str) -> str:
    t = re.sub(r"[^a-z]", "", text.lower())
    k = re.sub(r"[^a-z]", "", key.lower())
    return "".join(chr((ord(t[i]) - ord(k[i % len(k)])) % 26 + ord('a')) for i in range(len(t)))

KEYS = [
    "THEMATRIXHASYOU", "CAUSALITY", "THISPASSWORD", "MATRIXSUMLIST",
    "LASTWORDSBEFOREARCHICHOICE", "CIAOBELLAO", "THESEEDISPLANTED",
    "FOLLOWTHERABBIT", "YINYANG", "SALPHASEION", "JRKBGRT", "RABBIT",
]

best_english = []
candidatos_aes = set()

for name, toks, e1, e2, dims in [
    ("dbbi_63", toks_dbbi, "b", "e", [(7, 9), (9, 7), (3, 21), (21, 3)]),
    ("faed_436", toks_faed, "g", "i", [(4, 109), (109, 4), (2, 218), (218, 2)]),
]:
    for swap in (False, True):
        vic_s = decode_with_vic(toks, e1, e2, swap_rows=swap).lower()
        vic_clean = vic_s.replace(".", "")
        variants = [(f"direct_sw{int(swap)}", vic_clean)]
        # Transposiciones por rejilla sobre vic_s (sin quitar '.')
        for r, c in dims:
            if len(vic_s) == r * c:
                col_s = "".join(vic_s[row*c + col] for col in range(c) for row in range(r)).replace(".", "")
                variants.append((f"cols_{r}x{c}_sw{int(swap)}", col_s))

        for vname, vs in variants:
            # ROT 0..25 y Atbash
            for rot in range(26):
                r_s = "".join(chr((ord(ch) - ord('a') + rot) % 26 + ord('a')) for ch in vs)
                sc = trigram_score(r_s)
                best_english.append((sc, name, f"{vname}+rot{rot}", r_s[:65]))
                if sc >= 3:
                    candidatos_aes.add(r_s)
            atb = "".join(chr(25 - (ord(ch) - ord('a')) + ord('a')) for ch in vs)
            best_english.append((trigram_score(atb), name, f"{vname}+atbash", atb[:65]))
            candidatos_aes.add(atb)

            # Beaufort y Vigenere con todas las llaves oficiales
            for k in KEYS:
                b_s = beaufort(vs, k)
                v_s = vigenere_dec(vs, k)
                best_english.append((trigram_score(b_s), name, f"{vname}+beau({k[:8]})", b_s[:65]))
                best_english.append((trigram_score(v_s), name, f"{vname}+vig({k[:8]})", v_s[:65]))
                candidatos_aes.update([b_s, v_s])

best_english.sort(key=lambda x: x[0], reverse=True)
print("\nTop 12 salidas VIC + Segunda Capa (ROT/Atbash/Beaufort/Vigenere/Transposicion) por score de trigramas:")
for sc, name, op, prev in best_english[:12]:
    print(f"  score={sc:2d} | {name:8s} | {op:32s} -> '{prev}'")

# Evaluacion AES-256-CBC
cts = [
    ("salph_inner", load_ct("ct_salphaseion.txt")),
    ("p32_trailing", load_ct("ct_p32_trailing.txt")),
    ("cosmic", load_ct("ct_cosmic.txt")),
]
passphrases = set()
for c in candidatos_aes:
    b = c.encode("utf-8")
    passphrases.add(b)
    passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))

evals = 0
hits = 0
for pw in sorted(passphrases):
    for ct_name, ct_raw in cts:
        for md in ("sha256", "md5"):
            evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
            if res:
                hits += 1
                print(f"[HIT!] {ct_name} ({md}) {pw[:60]} -> {res}")

print(f"\n=== RESULTADOS EXP 536 (BRECHA DE NADDISEO: VIC + SEGUNDA CAPA QUE PRESERVA IC) ===")
print(f"Strings candidatos: {len(candidatos_aes)} | Passphrases unicas: {len(passphrases)} | Evaluaciones AES totales: {evals}")
print(f"Hits reales: {hits}")
print(f"Tiempo: {time.time() - t0:.2f}s")
