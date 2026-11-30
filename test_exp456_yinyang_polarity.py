"""
test_exp456_yinyang_polarity.py
Evaluación de términos, frases y conceptos exactos de la sección Yin-Yang / Polaridad
(págs. 34-36, 49, 66 de Cosmic Duality en texto.txt) frente a ct_cosmic.txt y ct_salphaseion.txt.
"""

import base64
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent
CT_COSMIC = base64.b64decode(b"".join((BASE_DIR / "ct_cosmic.txt").read_bytes().split()))
CT_SALPH = base64.b64decode(b"".join((BASE_DIR / "ct_salphaseion.txt").read_bytes().split()))

COSMIC_AB = "theoneandonly"
COSMIC_D = "matrixsumlist"
COSMIC_E_CANDS = ["lastwords", "enterlastwords", ""]

YINYANG_TERMS = [
    # Polarity & Greek root
    "polarity", "polos", "pivot", "polarityratherthanduality",
    "alanwatts", "eitheror", "bothand", "binarycomparisons",
    "discrimination", "hardedgeddichotomies", "antagonisticdichotomies",
    "twohalvesofthesamewhole", "twopartsofthesamewhole",
    "magnet", "positiveandnegative", "interdependent", "lumpofmetal",
    # Yin-Yang symbol description (pp. 34-35)
    "yinyang", "yinyangsymbol", "yinandYang", "yin", "yang",
    "halfblackandhalfwhite", "halfwhiteandhalfblack",
    "sigmoid", "sigmoidline", "letters", "curvingintwodirections",
    "seedoftheother", "containsaseedoftheother", "embryonicgerm",
    "penetrates", "joinedinseparably", "formthewhole",
    "maleprinciple", "femaleprinciple", "heavenandearth",
    # I Ching / Tao / Qi
    "iching", "bookofchanges", "thebookofchanges",
    "chi", "qi", "tao", "singlecosmiccell", "complementaryopposites",
    "continualflux", "continualfluxandinvention", "fluctuatingstates",
    "harmonybetweenopposites", "oppositeness",
    # Shiva & Shakti / Tantra / Mercury
    "shivaandshakti", "shivawithoutshaktiisacorpse", "corpse",
    "shakti", "tantra", "tantrism", "cosmiconeness",
    "twoheadeddragon", "mercury", "metalandliquid", "goldenperfection",
    "lotusseat", "fortunawheel", "wheeloffortune",
    # Gender / Intuition dualities (pp. 49, 66)
    "shadowandlight", "warmthandcold", "moistureanddryness",
    "feminineyin", "masculineyang", "intuitionandlogic",
    "virtus", "atman", "being", "hermaphroditic",
    "maleandfemalerightandleft", "moreheatthanlight",
]

PHRASES = [
    "sigmoid line",
    "seed of the other",
    "Book of Changes",
    "I Ching",
    "Shiva without Shakti is a corpse",
    "single cosmic cell",
    "polarity rather than duality",
    "both and",
    "either or",
    "half black and half white",
    "two parts of the same whole",
    "complementary opposites",
    "the essence of the conscious mind is discrimination",
]

cands = set()
for t in YINYANG_TERMS + PHRASES:
    t_clean = t.strip()
    cands.add(t_clean)
    cands.add(t_clean.lower())
    alnum = "".join(c for c in t_clean.lower() if c.isalnum())
    if alnum:
        cands.add(alnum)
        for e in COSMIC_E_CANDS:
            cands.add(f"{COSMIC_AB}{COSMIC_D}{e}{alnum}")
            cands.add(f"{COSMIC_AB}{alnum}{COSMIC_D}{e}")
            cands.add(f"{alnum}{COSMIC_AB}{COSMIC_D}{e}")
            cands.add(f"{COSMIC_AB}{e}{COSMIC_D}{alnum}")

print(f"Total candidatos Yin-Yang/Polaridad únicos: {len(cands)}")

evals = 0
hits = []
for pwd in sorted(cands):
    pwd_b = pwd.encode("utf-8")
    for ct_name, ct in [("ct_cosmic", CT_COSMIC), ("ct_salph", CT_SALPH)]:
        for md in ("sha256", "md5"):
            evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct, pwd_b, md=md)
            if res:
                hits.append((ct_name, md, pwd, res))
                print(f"[HIT] {ct_name} ({md}) -> pwd='{pwd}' | {res}")

print(f"\n=== RESULTADOS EXP 456 (YIN-YANG & POLARIDAD) ===")
print(f"Total evaluaciones AES: {evals}")
print(f"Total HITS reales: {len(hits)}")

