#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 629 — Operacion #66961 ("Give yourself yourself..."), #2017 ("nobody found the direction")
y #2918 sobre los 4 candados: ct_p32_trailing.txt, ct_salphaseion.txt, ct_cosmic.txt, ct_urlblob.txt.
"""

from __future__ import annotations

import base64
import hashlib
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

PHASE31_ANS = (
    "causalitySafenetLunaHSM11110"
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
    "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
    "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
)
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
VIC_DIGITS = (
    "151659431219724091691712137589518131415431314124281541913121812194331211716171"
    "37149110916631213131281491109166131412199114371612126021664313711154112"
)
THE_YOU_PARA = (
    "thefunctionoftheyouisnowtoreturntothesourcecodesallowingatemporarydissemination"
    "ofthecodeyouhopefullycarryreinsertingtheprimebasics"
)
RIDDLE_C = (
    "Raising the stakes without extra chances of winning. "
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."
)


def run_positive_controls() -> None:
    for fname, pw, exp_r in (
        ("ct_phase2.txt", "causality", 648),
        ("ct_phase32.txt", PHASE32_ANS, 447),
    ):
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = hashlib.sha256(pw.encode()).hexdigest().encode()
        res = gsmg_oracle.evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["racha"] == exp_r, f"FAIL {fname}: {res}"
        print(f"  [PASS] {fname}: {res['tipo']} racha={res['racha']}")


def alpha_ops(text: str, key: str) -> list[str]:
    t = [ord(c.lower()) - 97 for c in text if c.isalpha()]
    k = [ord(c.lower()) - 97 for c in key if c.isalpha()]
    if not t or not k:
        return []
    n = len(k)
    vig = "".join(chr(97 + (t[i] + k[i % n]) % 26) for i in range(len(t)))
    beau1 = "".join(chr(97 + (t[i] - k[i % n]) % 26) for i in range(len(t)))
    beau2 = "".join(chr(97 + (k[i % n] - t[i]) % 26) for i in range(len(t)))
    return [vig, beau1, beau2, vig.upper(), beau1.upper(), beau2.upper()]


def main() -> None:
    t0 = time.time()
    print("=== EXP 629: #66961 YOURSELFSELF, #2017 DIRECTION & 4 CANDADOS (incl. ct_urlblob) ===")
    run_positive_controls()

    mono = (BASE_DIR / "architect_full_monologue.txt").read_text(encoding="utf-8", errors="ignore").strip()
    # Leer zonas de ct_phase32
    ct32 = base64.b64decode(b"".join((BASE_DIR / "ct_phase32.txt").read_bytes().split()))
    pw32 = hashlib.sha256(PHASE32_ANS.encode()).hexdigest().encode()
    k32, iv32 = gsmg_oracle.openssl_kdf(pw32, ct32[8:16], md="sha256")
    pt32 = gsmg_oracle.unpad_pkcs7(gsmg_oracle.decrypt_aes_cbc(ct32[16:], k32, iv32)).decode("latin1")
    zona_a, zona_b, zona_c = pt32[:447], pt32[447:1986], pt32[1986:]

    base_cands: set[bytes] = set()

    def add_str(s: str) -> None:
        if not s:
            return
        b = s.encode("utf-8", errors="ignore")
        h1 = hashlib.sha256(b).hexdigest().encode("ascii")
        h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
        base_cands.update((b, h1, h2))

    # 1. Operacion #66961 literal y reemplazo de "the you"
    lit_66961 = [
        "yourself",
        "yourselfself",
        "giveyourselfyourself",
        "giveyourselfyourselfandyourselfwillbegivenyourself",
        "theentirenessofyourselfself",
        "theextinctionoftheentirenessofyourselfself",
        THE_YOU_PARA.replace("theyou", "yourself"),
        THE_YOU_PARA.replace("theyou", "yourselfself"),
        THE_YOU_PARA.replace("you", "yourself"),
    ]
    for s in lit_66961:
        add_str(s)

    # 2. Auto-aplicacion criptografica ("darle X a X": X vs rev(X) y X rotado 1..14) + XOR
    pieces = [
        ("M91", M91),
        ("M91_lo", M91.lower()),
        ("THEMATRIXHASYOU", "THEMATRIXHASYOU"),
        ("PHASE32_ANS", PHASE32_ANS),
        ("ciaobellao", "ciaobellao"),
        ("THE_YOU_PARA", THE_YOU_PARA),
    ]
    for _, x in pieces:
        for res_s in alpha_ops(x, x[::-1]):
            add_str(res_s)
        xb = x.encode("utf-8")
        xrb = xb[::-1]
        base_cands.add(bytes(xb[i] ^ xrb[i] for i in range(len(xb))))
        for rot in range(1, 15):
            r_x = x[rot:] + x[:rot]
            for res_s in alpha_ops(x, r_x):
                add_str(res_s)
            rb = r_x.encode("utf-8")
            base_cands.add(bytes(xb[i] ^ rb[i] for i in range(len(xb))))

    # VIC_DIGITS vs rev(VIC_DIGITS) y rotaciones 1..14 (mod 10 y XOR)
    vd = [int(c) for c in VIC_DIGITS]
    vd_rev = vd[::-1]
    add_str("".join(str((vd[i] + vd_rev[i]) % 10) for i in range(len(vd))))
    add_str("".join(str((vd[i] - vd_rev[i]) % 10) for i in range(len(vd))))
    for rot in range(1, 15):
        vdr = vd[rot:] + vd[:rot]
        add_str("".join(str((vd[i] + vdr[i]) % 10) for i in range(len(vd))))
        add_str("".join(str((vd[i] - vdr[i]) % 10) for i in range(len(vd))))

    # 3. Duplicacion estilo yourself -> yourselfself (X+X, X en la mitad de X, ultimo token duplicado)
    dup_tokens = [
        (M91, "LIVE"),
        (M91.lower(), "live"),
        ("THEMATRIXHASYOU", "YOU"),
        (PHASE32_ANS, "principle"),
        ("ciaobellao", "bellao"),
        ("causality", "causality"),
    ]
    for x, tail in dup_tokens:
        add_str(x + x)
        add_str(x + tail)
        mid = len(x) // 2
        add_str(x[:mid] + x + x[mid:])
        add_str(PHASE32_ANS + x + tail)
        add_str(PHASE31_ANS + x + tail)

    # 4. Operacion #2017 ("nobody found the direction")
    rev_items = [
        M91[::-1],
        M91.lower()[::-1],
        VIC_DIGITS[::-1],
        PHASE32_ANS[::-1],
        RIDDLE_C[::-1],
        " ".join(RIDDLE_C.split()[::-1]),
        mono[::-1],
        zona_c + zona_b + zona_a,
        (zona_c + zona_b + zona_a)[::-1],
        "THEMATRIXHASYOU"[::-1],
        "ciaobellao"[::-1],
    ]
    for s in rev_items:
        add_str(s)

    targets = {
        fn: base64.b64decode(b"".join((BASE_DIR / fn).read_bytes().split()))
        for fn in ("ct_p32_trailing.txt", "ct_salphaseion.txt", "ct_cosmic.txt", "ct_urlblob.txt")
    }

    hits = 0
    for fn, ct in targets.items():
        for pw in base_cands:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits += 1
                    print(f"[HIT] {fn} {md}: {pw[:70]} -> {res}")

    evals = len(base_cands) * len(targets) * 2
    print(f"\nUnique cands: {len(base_cands)} | Targets: {len(targets)} | Total AES evals: {evals} | Hits: {hits} | Time: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
