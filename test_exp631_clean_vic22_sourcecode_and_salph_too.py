#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 631 — Alfabeto VIC limpio de 22 letras (FUBCDORACLETHINGKYMVPS sin .JQZXW),
retorno a theseedisplanted.html ('source codes' + primos basicos), y gramatica
bimodal O2+O3+O5 (thispassword + shabef(H) + enter + shabef(A)).
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import itertools
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

SALPH_ENTRY_PREIMAGE = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
SALPH_ENTRY_HASH = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
H2_FIRST_HINT_HASH = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"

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

VIC22_UPPER = "FUBCDORACLETHINGKYMVPS"
VIC22_LOWER = VIC22_UPPER.lower()

# Tabla VIC limpia de 22 letras (escapes 1 y 4):
# Fila 0 (0,2,3,5,6,7,8,9): F U B C D O R A
# Fila 1 (10..19):          C L E T H I N G K Y
# Fila 4 (40..43):          M V P S
VIC22_MAP = {
    "F": "0", "U": "2", "B": "3", "C": "5", "D": "6", "O": "7", "R": "8", "A": "9",
    "L": "11", "E": "12", "T": "13", "H": "14", "I": "15", "N": "16", "G": "17", "K": "18", "Y": "19",
    "M": "40", "V": "41", "P": "42", "S": "43",
}


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def run_positive_controls() -> None:
    for fname, pw, exp_r in (
        ("ct_phase2.txt", "causality", 648),
        ("ct_phase32.txt", PHASE32_ANS, 447),
    ):
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = sha256_hex(pw).encode("ascii")
        res = gsmg_oracle.evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["racha"] == exp_r, f"FAIL {fname}: {res}"
        print(f"  [PASS] {fname}: {res['tipo']} racha={res['racha']}")


def expand_3_modes(s: str, out_set: set[bytes]) -> None:
    b = s.encode("utf-8", errors="ignore")
    h1 = hashlib.sha256(b).hexdigest().encode("ascii")
    h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
    out_set.update((b, h1, h2))


def encode_vic22_with_c_choices(text: str, c_choices: tuple[str, ...] | None = None) -> str:
    out = []
    c_idx = 0
    for ch in text.upper():
        if ch == "C":
            if c_choices is not None and c_idx < len(c_choices):
                out.append(c_choices[c_idx])
                c_idx += 1
            else:
                out.append("5")
        elif ch in VIC22_MAP:
            out.append(VIC22_MAP[ch])
    return "".join(out)


def build_frente1() -> set[bytes]:
    cands: set[bytes] = set()
    base_forms = [
        VIC22_UPPER,
        VIC22_LOWER,
        "fubcd oracle thingky mvps",
        "FUBCD ORACLE THINGKY MVPS",
        "fubcd-king & oracle-queen, thingky mvps",
        "A fubcd-king & oracle-queen, thingky mvps",
        "fubcdkingoraclequeenthingkymvps",
        "FUBCDKINGORACLEQUEENTHINGKYMVPS",
    ]
    for s in base_forms:
        expand_3_modes(s, cands)

    # Combinaciones en orden de aparicion en Fase 3.2
    whys = ["Why", "why"]
    mats = ["THEMATRIXHASYOU", "thematrixhasyou"]
    cps = ["1141", "cp1141"]
    ciaos = ["ciaobellao"]
    fourteens = ["14"]
    vics = [VIC22_UPPER, VIC22_LOWER]
    m91s = [M91, M91.lower()]

    for sep in ("", " "):
        for w, mat, cp, ciao, f14, v, m in itertools.product(whys, mats, cps, ciaos, fourteens, vics, m91s):
            chain = sep.join([w, mat, cp, ciao, f14, v, m])
            expand_3_modes(chain, cands)
            expand_3_modes(PHASE32_ANS + sep + chain, cands)
            expand_3_modes(PHASE31_ANS + sep + chain, cands)

        # Subcadenas clave
        for v in vics:
            for m in m91s:
                for sub in (
                    v + sep + m,
                    m + sep + v,
                    PHASE32_ANS + sep + v,
                    PHASE32_ANS + sep + v + sep + m,
                    PHASE31_ANS + sep + v,
                    "THEMATRIXHASYOU" + sep + "ciaobellao" + sep + v + sep + m,
                    "thematrixhasyou" + sep + "ciaobellao" + sep + v + sep + m,
                    "Why" + sep + "THEMATRIXHASYOU" + sep + v,
                ):
                    expand_3_modes(sub, cands)

    # Recodificacion de M91 y PHASE32_ANS usando la tabla de 22 celdas
    # Verificar que C='5' en M91 reproduce exactamente VIC_DIGITS
    assert encode_vic22_with_c_choices(M91, ("5", "5", "5")) == VIC_DIGITS

    for c_combo in itertools.product(("5", "10"), repeat=3):
        enc_m91 = encode_vic22_with_c_choices(M91, c_combo)
        expand_3_modes(enc_m91, cands)
        expand_3_modes(VIC22_UPPER + enc_m91, cands)
        expand_3_modes(VIC22_LOWER + enc_m91, cands)

    for c_fixed in ("5", "10"):
        enc_p32 = encode_vic22_with_c_choices(PHASE32_ANS, (c_fixed,) * 20)
        expand_3_modes(enc_p32, cands)
        enc_vic = encode_vic22_with_c_choices(VIC22_UPPER, (c_fixed,) * 2)
        expand_3_modes(enc_vic, cands)

    return cands


def build_frente2() -> set[bytes]:
    cands: set[bytes] = set()
    imgs = [
        "black_banking - war.png",
        "blue_ca.png",
        "blue_dig_i.png",
        "blue_lock_lo.png",
        "red_crypto_gic.png",
        "red_n_you.png",
        "red_open_lock_n_ing.png",
        "red_t.png",
    ]
    imgs_noext = [x[:-4] for x in imgs]

    src_tokens = [
        "Nice to see you around! Good luck little bunny hunter ;)",
        "littlebunnyhunter",
        "little bunny hunter",
        "/phase1verification",
        "phase1verification",
        "theseedisplanted",
        "theseedisplanted.html",
        "puzzle.png",
        "".join(imgs),
        " ".join(imgs),
        "".join(imgs_noext),
        "blackblueblueblueredredredred",
        "134",
        "KBBBRRRR",
        "kbbbrrrr",
        "WARNING LOGIC CAN YOU DIG IT",
        "warninglogiccanyoudigit",
        PHASE1_ANS,
    ] + imgs + imgs_noext

    for t in src_tokens:
        expand_3_modes(t, cands)

    # Diseminacion temporal + reinsercion de primos basicos (2,3,5,7 / 479484)
    prime_tokens = ["2357", "2,3,5,7", "479484"]
    primes_idx = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]

    def insert_at_primes(s: str, ins: str) -> str:
        res = []
        for idx, ch in enumerate(s):
            if idx in primes_idx:
                res.append(ins)
            res.append(ch)
        return "".join(res)

    for base in (M91, M91.lower(), PHASE32_ANS):
        for pt in prime_tokens:
            expand_3_modes(base + pt, cands)
            expand_3_modes(pt + base, cands)
            expand_3_modes(insert_at_primes(base, pt), cands)

        for tok in (
            "littlebunnyhunter",
            "phase1verification",
            "/phase1verification",
            "blackblueblueblueredredredred",
            "134",
            "KBBBRRRR",
            "warninglogiccanyoudigit",
            PHASE1_ANS,
            "".join(imgs),
        ):
            for sep in ("", " "):
                expand_3_modes(f"{base}{sep}{tok}", cands)
                expand_3_modes(f"{tok}{sep}{base}", cands)
                for pt in ("2357", "479484"):
                    expand_3_modes(f"{base}{sep}{pt}{sep}{tok}", cands)
                    expand_3_modes(f"{tok}{sep}{pt}{sep}{base}", cands)

    return cands


def build_frente3() -> set[bytes]:
    cands: set[bytes] = set()
    tp = "thispassword"

    h_operands = [
        H2_FIRST_HINT_HASH,
        PHASE1_ANS,
        "followthewhiterabbit",
        "theseedisplanted",
        "warninglogiccanyoudigit",
        "littlebunnyhunter",
        SALPH_ENTRY_PREIMAGE,
    ]
    a_operands = [
        PHASE1_ANS,
        PHASE2_ANS,
        PHASE31_ANS,
        PHASE32_ANS,
        "THEMATRIXHASYOU",
        "thematrixhasyou",
        "ciaobellao",
        M91,
        M91.lower(),
        "479484",
        "6108766549978798108108736759668",
        "HASHTHETEXT",
        "hashthetext",
        SALPH_ENTRY_HASH,
    ]

    def hash_variants(val: str) -> list[str]:
        h = sha256_hex(val)
        # Si ya es hex de 64 chars (H2 o SALPH_ENTRY_HASH), probar tal cual y re-hasheado
        if len(val) == 64 and all(c in "0123456789abcdef" for c in val):
            return [val, h]
        return [h]

    enters = ["\n", "\r\n", "enter", "", " "]

    for h_raw in h_operands:
        for h_hex in hash_variants(h_raw):
            for a_raw in a_operands:
                for a_hex in hash_variants(a_raw):
                    for ent in enters:
                        combos = [
                            tp + h_hex + ent + a_hex,
                            tp + " " + h_hex + ent + a_hex,
                            h_hex + ent + a_hex,
                            h_hex + ent + a_hex + tp,
                            h_hex + tp + a_hex,
                            tp + a_hex + ent + h_hex,
                        ]
                        for c in combos:
                            expand_3_modes(c, cands)

                        # HMAC con thispassword
                        msg = (h_hex + ent + a_hex).encode("utf-8")
                        hm1 = hmac.new(tp.encode("utf-8"), msg, hashlib.sha256).hexdigest()
                        hm2 = hmac.new(msg, tp.encode("utf-8"), hashlib.sha256).hexdigest()
                        expand_3_modes(hm1, cands)
                        expand_3_modes(hm2, cands)

                    # XOR entre ambos hashes
                    xb = bytes(x ^ y for x, y in zip(bytes.fromhex(h_hex), bytes.fromhex(a_hex)))
                    xhex = xb.hex()
                    cands.add(xb)
                    expand_3_modes(xhex, cands)
                    expand_3_modes(tp + xhex, cands)
                    expand_3_modes(xhex + tp, cands)
                    hm_xor = hmac.new(tp.encode("utf-8"), xb, hashlib.sha256).hexdigest()
                    expand_3_modes(hm_xor, cands)

    return cands


def evaluate_pool(name: str, pool: set[bytes], targets: dict[str, bytes]) -> tuple[int, int]:
    hits = 0
    evals = 0
    for fn, ct in targets.items():
        for pw in pool:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits += 1
                    print(f"  [HIT {name}] {fn} ({md}) pw={pw[:72]!r} -> {res}")
    print(f"  [{name}] candidatos={len(pool):,} | evals={evals:,} | hits={hits}")
    return evals, hits


def main() -> None:
    t0 = time.time()
    print("=== EXP 631: VIC-22 LIMPIO + THESEEDISPLANTED.HTML + BIMODAL SHABEF ANS TOO ===")
    run_positive_controls()

    targets = gsmg_oracle.cargar_4_candados(BASE_DIR)
    print(f"  Candados activos ({len(targets)}): {list(targets.keys())}")

    p1 = build_frente1()
    p2 = build_frente2()
    p3 = build_frente3()

    e1, h1 = evaluate_pool("FRENTE 1 (VIC-22 limpio)", p1, targets)
    e2, h2 = evaluate_pool("FRENTE 2 (theseedisplanted.html + primos)", p2, targets)
    e3, h3 = evaluate_pool("FRENTE 3 (bimodal O2+O3+O5 shabef)", p3, targets)

    total_evals = e1 + e2 + e3
    total_hits = h1 + h2 + h3
    union_cands = len(p1 | p2 | p3)
    print(
        f"\nRESUMEN EXP 631: unicos_union={union_cands:,} | total_evals={total_evals:,} | "
        f"total_hits={total_hits} | tiempo={time.time() - t0:.2f}s"
    )


if __name__ == "__main__":
    main()
