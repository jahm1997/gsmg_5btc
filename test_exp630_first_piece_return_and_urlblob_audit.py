#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 630 — Retorno de Fase 3.2 a puzzle.png (SALPH_ENTRY_PREIMAGE),
acertijo #66961 ("Give yourself yourself...") y auditoria completa de ct_urlblob.txt.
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

SALPH_ENTRY_PREIMAGE = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
SALPH_ENTRY_HASH = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
assert hashlib.sha256(SALPH_ENTRY_PREIMAGE.encode()).hexdigest() == SALPH_ENTRY_HASH

PHASE1_ANS = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
PHASE2_ANS = "causality"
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


def expand_3_modes(s: str, out_set: set[bytes]) -> None:
    b = s.encode("utf-8", errors="ignore")
    h1 = hashlib.sha256(b).hexdigest().encode("ascii")
    h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
    out_set.update((b, h1, h2))


def main() -> None:
    t0 = time.time()
    print("=== EXP 630: RETORNO A PUZZLE.PNG, #66961 Y AUDITORIA CT_URLBLOB.TXT ===")
    run_positive_controls()

    targets = gsmg_oracle.cargar_4_candados(BASE_DIR)
    print(f"  Candados activos ({len(targets)}): {list(targets.keys())}")

    cands_all: set[bytes] = set()

    # 1. Cruce aBa, connected enf entre puzzle.png y Fase 3.2
    p1_pieces = [
        SALPH_ENTRY_PREIMAGE,
        "GSMGIO5BTCPUZZLECHALLENGE",
        "GSMG.IO 5 BTC PUZZLE CHALLENGE",
        "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
        "HASHTHETEXT",
        SALPH_ENTRY_HASH,
        "theseedisplanted",
    ]
    p32_pieces = [
        PHASE32_ANS,
        "THEMATRIXHASYOU",
        "ciaobellao",
        M91,
        M91.lower(),
        VIC_DIGITS,
        "FUBCDORA.LETHINGKYMVPS.JQZXW",
        "FUBCDORA.LETHINGKYMVPS",
    ]
    for a in p1_pieces:
        expand_3_modes(a, cands_all)
        for b in p32_pieces:
            for sep in ("", " "):
                expand_3_modes(f"{a}{sep}{b}", cands_all)
                expand_3_modes(f"{b}{sep}{a}", cands_all)

    # 2. Acertijo #66961 ("Give yourself yourself and yourself will be given yourself")
    args_66961 = [
        "you",
        "yourself",
        "yourselfself",
        "theone",
        "neo",
        "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        M91,
        M91.lower(),
    ]
    for x in args_66961:
        hx = hashlib.sha256(x.encode()).hexdigest()
        for s in (x + x, x + " " + x, hx + x, x + hx):
            expand_3_modes(s, cands_all)

    # 3. Auditoria completa de ct_urlblob.txt con objetos canonicos + CANDIDATOS_P32_TRAILING.txt
    sopa = "".join((BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").split())
    canon_seeds = [
        PHASE1_ANS,
        PHASE2_ANS,
        PHASE31_ANS,
        PHASE32_ANS,
        SALPH_ENTRY_PREIMAGE,
        SALPH_ENTRY_HASH,
        "HASHTHETEXT",
        "hashthetext",
        "theseedisplanted",
        "gsmg.io/theseedisplanted",
        "WARNING LOGIC CAN YOU DIG IT",
        "warninglogiccanyoudigit",
        "little bunny hunter",
        "littlebunnyhunter",
        "479484",
        "yellowblueprimes",
        "6108766549978798108108736759668",
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "thispassword",
        "ourfirsthintisyourlastcommand",
        "enter",
        "shabef",
        "shabefanstoo",
        "anstoo",
        "yinyang",
        "yingyang",
        "yin yang",
        "cosmicduality",
        "Cosmic Duality",
        "S91_A",
        "S91_B",
        "S91_C",
        sopa[0:91],
        sopa[91:195],
        sopa[195:765],
        sopa[766:829],
        sopa[830:859],
        sopa[895:959] + sopa[999:1063],
        sopa,
    ]
    cand_file = BASE_DIR / "CANDIDATOS_P32_TRAILING.txt"
    if cand_file.exists():
        for ln in cand_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            ln = ln.strip()
            if ln and not ln.startswith("#"):
                canon_seeds.append(ln)

    cands_urlblob: set[bytes] = set(cands_all)
    for cs in canon_seeds:
        expand_3_modes(cs, cands_urlblob)

    hits = 0
    # Evaluar cands_all contra los 4 candados (EVP sha256 + md5)
    for fn, ct in targets.items():
        pool = cands_urlblob if fn == "ct_urlblob.txt" else cands_all
        for pw in pool:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits += 1
                    print(f"[EVP HIT] {fn} {md}: {pw[:70]} -> {res}")

    # PBKDF2-HMAC-SHA256 (10,000 iters) sobre las semillas canonicas contra ct_urlblob.txt
    ct_ub = targets["ct_urlblob.txt"]
    salt_ub = ct_ub[8:16]
    enc_ub = ct_ub[16:]
    pbkdf2_seeds = list(dict.fromkeys(canon_seeds))[:80]
    pbkdf2_evals = 0
    for s in pbkdf2_seeds:
        for pw in (s.encode("utf-8", errors="ignore"), hashlib.sha256(s.encode("utf-8", errors="ignore")).hexdigest().encode("ascii")):
            dk = hashlib.pbkdf2_hmac("sha256", pw, salt_ub, 10000, dklen=48)
            pt_np = gsmg_oracle.decrypt_aes_cbc(enc_ub, dk[:32], dk[32:48])
            pt_up = gsmg_oracle.unpad_pkcs7(pt_np)
            r = gsmg_oracle.racha_imprimible(pt_up) if pt_up else gsmg_oracle.racha_imprimible(pt_np)
            pbkdf2_evals += 1
            if r >= 24:
                hits += 1
                print(f"[PBKDF2 HIT] ct_urlblob.txt: {s[:60]} racha={r}")

    evp_evals = (len(cands_all) * 3 + len(cands_urlblob)) * 2
    print(
        f"\ncands_all={len(cands_all)} | cands_urlblob={len(cands_urlblob)} | "
        f"EVP_evals={evp_evals} | PBKDF2_evals={pbkdf2_evals} | Total={evp_evals + pbkdf2_evals} | Hits={hits} | Time={time.time() - t0:.2f}s"
    )


if __name__ == "__main__":
    main()
