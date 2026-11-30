"""
test_exp455_full_corpus_cosmic.py
Evaluación masiva de términos de Cosmic Duality (texto.txt completo del libro)
contra ct_cosmic.txt y ct_salphaseion.txt bajo gsmg_oracle.py.
"""

import base64
import re
import sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent
CT_COSMIC = base64.b64decode(b"".join((BASE_DIR / "ct_cosmic.txt").read_bytes().split()))
CT_SALPH = base64.b64decode(b"".join((BASE_DIR / "ct_salphaseion.txt").read_bytes().split()))

TEXTO_PATH = BASE_DIR / "texto.txt"
content = TEXTO_PATH.read_text(encoding="utf-8", errors="ignore")

# 1. Pistas específicas de Escher en las págs 18-22
ESCHER_TERMS = [
    "Circle Limit IV", "Convex and Concave", "Encounter", "Sky and Water I", "Scapegoat",
    "Circle Limit", "Convex and Concave", "Sky and Water", "Maurits Cornelis Escher",
    "M C Escher", "Maurits Escher", "Escher", "Cordon Art",
    "to make fun of gravity", "make fun of gravity", "we adore chaos because we love to produce order",
    "we adore chaos", "love to produce order", "order and chaos", "chaos and order",
    "Eurynome", "Pelasgian", "Pelasgians", "breaking of primordial unity",
    "separation of light from darkness", "distinction between good and evil",
    "primal division", "first cosmic duality", "dance on the waves",
]

# 2. Extract key phrases and all index entries from lines 4800 to 5350
INDEX_LINES = content.splitlines()[4800:5350]
INDEX_ENTRIES = []
for line in INDEX_LINES:
    parts = re.split(r"[,;.]\s*\d+", line)
    for p in parts:
        clean = re.sub(r"[^\w\s-]", "", p).strip()
        if 3 <= len(clean) <= 40:
            INDEX_ENTRIES.append(clean)

# 3. Recipe parts
COSMIC_AB = "theoneandonly"
COSMIC_D = "matrixsumlist"
COSMIC_E_CANDS = ["lastwords", "enterlastwords", ""]

candidatos = set()

def add_cand(text):
    if not text:
        return
    t = text.strip()
    if not t:
        return
    candidatos.add(t)
    candidatos.add(t.lower())
    alnum = "".join(c for c in t.lower() if c.isalnum())
    if alnum and len(alnum) >= 3:
        candidatos.add(alnum)
        # Combinations in cosmic recipe
        for e in COSMIC_E_CANDS:
            candidatos.add(f"{COSMIC_AB}{COSMIC_D}{e}{alnum}")
            candidatos.add(f"{COSMIC_AB}{alnum}{COSMIC_D}{e}")
            candidatos.add(f"{alnum}{COSMIC_AB}{COSMIC_D}{e}")
            candidatos.add(f"{COSMIC_AB}{e}{COSMIC_D}{alnum}")

for term in ESCHER_TERMS:
    add_cand(term)

for entry in INDEX_ENTRIES:
    add_cand(entry)

print(f"Total candidatos de libro + índice + receta generados: {len(candidatos)}")

evals = 0
hits = []
for pwd in sorted(candidatos):
    pwd_bytes = pwd.encode("utf-8")
    for ct_name, ct in [("ct_cosmic", CT_COSMIC), ("ct_salph", CT_SALPH)]:
        for md in ("sha256", "md5"):
            evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct, pwd_bytes, md=md)
            if res:
                hits.append((ct_name, md, pwd, res))
                print(f"[HIT] {ct_name} ({md}) -> pwd='{pwd}' | {res}")

print(f"\n=== RESULTADOS EXP 455 (FULL BOOK INDEX & ESCHER SECTION) ===")
print(f"Total evaluaciones AES: {evals}")
print(f"Total HITS reales: {len(hits)}")

