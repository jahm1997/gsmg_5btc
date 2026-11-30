"""
Exp 535: Opcion 1 — "Another DOOR" + "Theory of Everything" + "Close Friends" + "The Secret / 5 BTC was a tiny fraction"
(/strict-compliance - Seccion 11: Control Positivo obligatorio + Familia Conceptual Completa de Jrk Bgrt 2019-2026).

Evalua las hipotesis conceptuales de la "Segunda Puerta" (que no dependen de romper dbbi/faed criptograficamente)
tanto como passphrases directas/sha256 como insertadas en las ranuras de #8446 y SalPhaseIon sobre:
  - salph_inner (ct_salphaseion.txt)
  - p32_trailing (ct_p32_trailing.txt)
  - cosmic (ct_cosmic.txt)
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

concept_terms = [
    # 1. Theory of Everything & Cosmic Duality
    "42", "theanswertoeverything", "answertoeverything", "theoryofeverything", "thetheoryofeverything",
    "lifeuniverseandeverything", "theultimatesecret", "douglasadams", "hitchhikersguidetothegalaxy",
    "everything", "nothing", "zero", "one", "infinity", "duality", "balance", "harmony", "unity",
    "cosmicduality", "unityofopposites", "theunityofopposites", "yinyang", "yingyang",
    # 2. Mr. Robot last scene & financial/anti-fiat secret (2023-08-06, 2024-04-19, 2026-07-12)
    "mrrobot", "hellofriend", "fsociety", "ecorp", "evilcorp", "whiterose", "deusgroup", "darkarmy",
    "elliotalderson", "controlisanillusion", "wearefinallyfree", "endofdebt", "wealthredistribution",
    "redistribution", "five9", "5/9", "59", "ecoin", "bitcoin", "holdontobitcoin", "hodl",
    "satoshi", "satoshinakamoto", "21million", "21000000", "hyperbitcoinization",
    "thetimes03jan2009chancelloronbrinkofsecondbailoutforbanks", "chancelloronbrinkofsecondbailoutforbanks",
    "federalreserve", "centralbank", "fractionalreserve", "fiatisdebt", "moneyisdebt", "endthefed",
    "executiveorder11110", "11110", "jfk", "johnfkennedy", "silvercertificate", "goldstandard",
    "soundmoney", "financialfreedom", "sovereignty", "salvation", "salphaseion",
    "resourcebasedeconomy", "thevenusproject", "venusproject", "jacquefresco", "zeitgeist",
    # 3. Close friends / Amicable numbers / Twin primes / Another Door
    "closefriends", "myclosefriends", "friends", "bestfriends", "220284", "220", "284",
    "anotherdoor", "thereisanotherdoor", "seconddoor", "backdoor", "door", "rabbitsnest", "rabbitshole",
    "whiterabbit", "followthewhiterabbit", "followtherabbit", "tinyhint", "tinyfraction",
    "makethebestofeverything", "happynewyear", "12345", "1357",
    # 4. Exact phase keys & #8446 anchors
    "ciaobellao", "6108766549978798108108736759668", "228769", "997", "0x5f3759df", "1597463007",
]

# Tambien combinaciones con las ranuras reales de #8446 y SalPhaseIon
prefixes = [
    "",
    "9976108766549978798108108736759668ciaobellao",
    "2287696108766549978798108108736759668ciaobellao",
    "6108766549978798108108736759668ciaobellao",
    "matrixsumlistlastwordsbeforearchichoice",
    "matrixsumlistlastwordsbeforearchichoicethispassword",
    "yellowblueprimesmatrixsumlistlastwordsbeforearchichoice",
    "theflowerblossomsthroughwhatseemstobeaconcretesurfacecausality",
]
suffixes = ["", "enter", "anstoo", "enteranstoo", "42", "ciaobellao"]

cands = set()
for t in concept_terms:
    cands.add(t)
    cands.add(t.upper())
    for p in prefixes:
        for s in suffixes:
            cands.add(p + t + s)
            if p or s:
                cands.add(" ".join(x for x in (p, t, s) if x))

passphrases = set()
for c in cands:
    b = c.encode("utf-8")
    passphrases.add(b)
    passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))

cts = [
    ("salph_inner", load_ct("ct_salphaseion.txt")),
    ("p32_trailing", load_ct("ct_p32_trailing.txt")),
    ("cosmic", load_ct("ct_cosmic.txt")),
]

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

print(f"\n=== RESULTADOS EXP 535 (OPCION 1: ANOTHER DOOR / THEORY OF EVERYTHING / CLOSE FRIENDS) ===")
print(f"Strings candidatos: {len(cands)} | Passphrases unicas: {len(passphrases)} | Evaluaciones AES totales: {evals}")
print(f"Hits reales: {hits}")
print(f"Tiempo: {time.time() - t0:.2f}s")
