#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 637 — Ingenieria inversa de peculiaridades reales del binario openssl CLI:
  1. Quirk 1: Residuos \r (CR), \r\n (CRLF) y espacio final de Windows CMD / BIO_gets.
  2. Quirk 2: Salida literal por tuberia de `openssl dgst -sha256`, `shasum -a 256` y `CertUtil`.
  3. Quirk 3: `openssl dgst -sha256 -hmac <key>` sobre los 18 tokens principales.
  4. Quirk 4: Truncamiento C `strlen` (\x00 en primos / 103 / 104) y ASCII 127 (\x7f DEL, #32613).
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import re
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
P32_KEY_HASH = "250f37726d6862939f723edc4f993fde9d33c6004aab4f331980ee9ef7312b94"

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
        h = hashlib.sha256(pw.encode()).hexdigest().encode("ascii")
        res = gsmg_oracle.evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["racha"] == exp_r, f"FAIL {fname}: {res}"
        print(f"  [PASS] {fname}: {res['tipo']} racha={res['racha']}")


def collect_base_seeds() -> list[str]:
    sopa = "".join((BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").split())
    seeds = [
        PHASE1_ANS,
        PHASE2_ANS,
        PHASE31_ANS,
        PHASE32_ANS,
        P32_KEY_HASH,
        H2_FIRST_HINT_HASH,
        "THEMATRIXHASYOU",
        "thematrixhasyou",
        "ciaobellao",
        M91,
        M91.lower(),
        VIC_DIGITS,
        "FUBCDORA.LETHINGKYMVPS.JQZXW",
        "FUBCDORACLETHINGKYMVPS",
        "fubcdoraclethingkymvps",
        SALPH_ENTRY_PREIMAGE,
        "HASHTHETEXT",
        "hashthetext",
        SALPH_ENTRY_HASH,
        "matrixsumlist",
        "enter",
        "lastwordsbeforearchichoice",
        "thispassword",
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "shabef",
        "shabefanstoo",
        "anstoo",
        "479484",
        "6108766549978798108108736759668",
        "yellowblueprimes",
        "yinyang",
        "yingyang",
        "yin yang",
        "cosmicduality",
        "479484matrixsumlistlastwordsbeforearchichoice",
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoice",
        "479484matrixsumlistlastwordsbeforearchichoiceyinyang",
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang",
        "theseedisplanted",
        "warninglogiccanyoudigit",
        "littlebunnyhunter",
        "B5KR/7r/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 w - - 0 1",
        "B6R/7K/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
        sopa[0:91],
        sopa[91:195],
        sopa[195:765],
    ]
    cand_f = BASE_DIR / "CANDIDATOS_P32_TRAILING.txt"
    if cand_f.exists():
        for ln in cand_f.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = ln.strip()
            if s and not s.startswith(("#", "=", "-")):
                s_clean = re.sub(r"^\d+\.\s*", "", s)
                if len(s_clean) <= 300 and "->" not in s_clean:
                    seeds.append(s_clean)

    return list(dict.fromkeys(seeds))[:750]


def build_quirk1_crlf(seeds: list[str]) -> set[bytes]:
    out: set[bytes] = set()
    for s in seeds:
        b = s.encode("utf-8", errors="ignore")
        h = hashlib.sha256(b).hexdigest().encode("ascii")
        for suf in (b"\r", b"\r\n", b" ", b" \r\n"):
            out.add(b + suf)
            out.add(h + suf)
            out.add(hashlib.sha256(b + suf).hexdigest().encode("ascii"))
    return out


def build_quirk2_dgst_pipes(seeds: list[str]) -> set[bytes]:
    out: set[bytes] = set()
    for s in seeds:
        b = s.encode("utf-8", errors="ignore")
        h = hashlib.sha256(b).hexdigest().encode("ascii")
        wrappers = [
            b"(stdin)= " + h,
            b"(stdin)= " + h + b"\n",
            b"(stdin)= " + h + b"\r",
            b"SHA256(stdin)= " + h,
            b"SHA256(stdin)= " + h + b"\n",
            b"SHA256(stdin)= " + h + b"\r",
            h + b"  -",
            h + b"  -\n",
            h + b" *-",
            h.upper(),
            h.upper() + b"\r",
            h.upper() + b"\r\n",
        ]
        out.update(wrappers)
    return out


def build_quirk3_hmac() -> set[bytes]:
    tokens = [
        "thispassword",
        "enter",
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "anstoo",
        PHASE1_ANS,
        H2_FIRST_HINT_HASH,
        PHASE2_ANS,
        PHASE31_ANS,
        PHASE32_ANS,
        P32_KEY_HASH,
        SALPH_ENTRY_PREIMAGE,
        SALPH_ENTRY_HASH,
        "THEMATRIXHASYOU",
        "ciaobellao",
        M91,
        "479484",
        "6108766549978798108108736759668",
    ]
    out: set[bytes] = set()
    for k in tokens:
        kb = k.encode("utf-8")
        for m in tokens:
            mb = m.encode("utf-8")
            dig = hmac.new(kb, mb, hashlib.sha256).digest()
            hx = dig.hex().encode("ascii")
            out.add(dig)
            out.add(hx)
            out.add(hx.upper())
            out.add(hashlib.sha256(hx).hexdigest().encode("ascii"))
    return out


def build_quirk4_null_and_del(seeds: list[str]) -> set[bytes]:
    out: set[bytes] = set()
    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 103, 104]
    small_primes = [2, 3, 5, 7]

    # Seleccionar semillas principales (hasta 120) para no explotar combinaciones
    core = seeds[:120]
    for s in core:
        b = s.encode("utf-8", errors="ignore")
        # 1. Truncamiento C strlen en \x00 en indices primos y 103/104
        for p in primes:
            if 1 <= p < len(b):
                pref = b[:p]
                out.add(pref)
                out.add(hashlib.sha256(pref).hexdigest().encode("ascii"))
                pref0 = b[:p - 1]
                if pref0:
                    out.add(pref0)
                    out.add(hashlib.sha256(pref0).hexdigest().encode("ascii"))

        # 2. ASCII 127 (\x7f DEL) en posiciones primas {2,3,5,7} y efecto backspace
        for one_based in (True, False):
            # Reemplazo con \x7f
            ba_rep = bytearray(b)
            # Backspace: eliminar caracter en p-1 (cuando p >= 1)
            keep_bs = []
            del_set = set()
            for p in small_primes:
                idx = (p - 1) if one_based else p
                if 0 <= idx < len(b):
                    ba_rep[idx] = 0x7F
                    if idx > 0:
                        del_set.add(idx - 1)
                    del_set.add(idx)
            out.add(bytes(ba_rep))
            out.add(hashlib.sha256(bytes(ba_rep)).hexdigest().encode("ascii"))

            bs_bytes = bytes(ch for i, ch in enumerate(b) if i not in del_set)
            if bs_bytes:
                out.add(bs_bytes)
                out.add(hashlib.sha256(bs_bytes).hexdigest().encode("ascii"))

    return out


def eval_quirk(name: str, pool: set[bytes], targets: dict[str, bytes]) -> tuple[int, int]:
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
    print(f"  [{name}] claves_unicas={len(pool):,} | evals={evals:,} | hits={hits}")
    return evals, hits


def main() -> None:
    t0 = time.time()
    print("=== EXP 637: INGENIERIA INVERSA DE QUIRKS DE OPENSSL CLI (CRLF, DGST PIPE, HMAC, NULL/DEL) ===")
    run_positive_controls()

    targets = gsmg_oracle.cargar_4_candados(BASE_DIR)
    seeds = collect_base_seeds()
    print(f"  Semillas base recolectadas: {len(seeds)} | Candados: {list(targets.keys())}\n")

    q1 = build_quirk1_crlf(seeds)
    q2 = build_quirk2_dgst_pipes(seeds)
    q3 = build_quirk3_hmac()
    q4 = build_quirk4_null_and_del(seeds)

    e1, h1 = eval_quirk("Quirk 1 (CR/CRLF/CMD space)", q1, targets)
    e2, h2 = eval_quirk("Quirk 2 (dgst/shasum pipes)", q2, targets)
    e3, h3 = eval_quirk("Quirk 3 (dgst -hmac)", q3, targets)
    e4, h4 = eval_quirk("Quirk 4 (C strlen \\x00 + DEL \\x7f)", q4, targets)

    tot_evals = e1 + e2 + e3 + e4
    tot_hits = h1 + h2 + h3 + h4
    tot_uniq = len(q1 | q2 | q3 | q4)
    print(
        f"\nRESUMEN EXP 637: claves_unicas_totales={tot_uniq:,} | total_evals={tot_evals:,} | "
        f"total_hits={tot_hits} | tiempo={time.time() - t0:.2f}s"
    )


if __name__ == "__main__":
    main()
