#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 624: "The Code You Hopefully Carry" + "Seven Intertwined Passwords" + Sobrantes.
Verifica controles positivos en gsmg_oracle.py y evalúa las familias de código acumulado,
entrelazado, reinserción de primos básicos, sobrantes y cápsula shabef(first_hint)+sep+shabef(ans)
contra ct_salphaseion.txt, ct_p32_trailing.txt y ct_cosmic.txt (KDF sha256 y md5).
"""
import os
import sys
import hashlib
import itertools

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from gsmg_oracle import cargar_4_candados, evaluar_candidato_aes


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_bytes(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()


def primes_up_to(n: int) -> list[int]:
    if n < 2:
        return []
    sieve = [True] * (n + 1)
    sieve[0] = sieve[1] = False
    for p in range(2, int(n**0.5) + 1):
        if sieve[p]:
            for m in range(p * p, n + 1, p):
                sieve[m] = False
    return [i for i, ok in enumerate(sieve) if ok]


def insert_primes_at_prime_indices(s: str, max_insert: int = 12) -> str:
    """Inserta los primos básicos (2,3,5,7,...) en las posiciones primas de s."""
    if not s:
        return s
    primes = primes_up_to(min(len(s) + 1, 60))[:max_insert]
    prime_set = set(primes)
    out = []
    p_idx = 0
    for i, ch in enumerate(s):
        if i in prime_set and p_idx < len(primes):
            out.append(str(primes[p_idx]))
            p_idx += 1
        out.append(ch)
    return "".join(out)


def run_positive_controls() -> None:
    """Control positivo obligatorio sobre los candados resueltos ct_phase2 y ct_phase32."""
    import base64

    controls = [
        ("ct_phase2.txt", "causality"),
        ("ct_phase32.txt", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"),
    ]
    for fname, pw in controls:
        with open(os.path.join(BASE_DIR, fname), "rb") as f:
            ct_raw = base64.b64decode(b"".join(f.read().split()))
        res = evaluar_candidato_aes(ct_raw, sha256_hex(pw).encode("utf-8"), md="sha256")
        if not res or res.get("tipo") != "ASCII_TEXT":
            raise RuntimeError(f"Control positivo FALLÓ para {fname}: {res}")
        print(f"  [OK] Control positivo {fname}: {res['tipo']} (racha={res.get('racha')})")


def build_candidates() -> list[str]:
    F0 = "theseedisplanted"
    F0_URL = "gsmg.io/theseedisplanted"
    F1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
    F2 = "causality"
    F3_PART_ONLY = (
        "SafenetLunaHSM11110"
        "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
        "B5KR/1r5B/6R1/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
    )
    F3_FULL = F2 + F3_PART_ONLY
    F32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    F32_BEAUFORT = "THEMATRIXHASYOU"
    F32_VIC = "FUBCDORA.LETHINGKYMVPS.JQZXW"
    M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
    CIAO = "ciaobellao"
    SALTO_CMD = "HASHTHETEXT"
    SALPH_PREIMAGE = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
    SALPH_URL_HASH = sha256_hex(SALPH_PREIMAGE)

    FIRST_HINTS = [
        F0,
        F0_URL,
        F1,
        sha256_hex(F1),
        "WARNINGLOGICANYOUDIGIT",
        "warninglogiccanyoudigit",
        "WARNING LOGIC CAN YOU DIG IT",
        "little bunny hunter",
        "followthewhiterabbit",
        SALTO_CMD,
        "hashthetext",
        SALPH_URL_HASH,
    ]

    chains = [
        [F1, F2, F3_PART_ONLY, F32],
        [F0, F1, F2, F3_PART_ONLY, F32],
        [F1, F3_FULL, F32],
        [F0, F1, F3_FULL, F32],
        [F1, F2, F3_PART_ONLY, F32, CIAO],
        [F1, F2, F3_PART_ONLY, F32, M91],
        [F1, F2, F3_PART_ONLY, F32, CIAO, M91],
        [F0, F1, F2, F3_PART_ONLY, F32, CIAO, M91],
        [F0, F1, F2, F3_PART_ONLY, F32, F32_BEAUFORT.lower(), F32_VIC.lower(), M91, CIAO],
        [F0, F1, F2, F3_FULL, F32, M91, SALTO_CMD.lower()],
        [F0, F1, F2, F3_FULL, F32, CIAO, SALTO_CMD],
        [F1, F2, F3_FULL, F32, F32_BEAUFORT, F32_VIC, M91],
    ]

    carried: list[str] = []
    for ch in chains:
        for sep in ["", "\n", " ", "2357", "bceg", "479484"]:
            s = sep.join(ch)
            carried.extend([s, s.lower(), s[::-1]])

        # Reinserción de primos en índices primos sobre la cadena directa
        s_direct = "".join(ch)
        carried.append(insert_primes_at_prime_indices(s_direct))

        h_list = [sha256_hex(x) for x in ch]
        carried.append("".join(h_list))
        carried.append("\n".join(h_list))

        acc_h = sha256_hex(ch[0])
        for step in ch[1:]:
            acc_h = sha256_hex(acc_h + step)
        carried.append(acc_h)

        acc_h2 = sha256_hex(ch[0])
        for step in ch[1:]:
            acc_h2 = sha256_hex(acc_h2 + sha256_hex(step))
        carried.append(acc_h2)

        # Entrelazado carácter por carácter y hash por hash
        inter_chars = "".join("".join(t) for t in itertools.zip_longest(*ch, fillvalue=""))
        inter_hashes = "".join("".join(t) for t in zip(*h_list))
        carried.extend([inter_chars, inter_hashes])

        xor_acc = bytearray(32)
        for x in ch:
            d = sha256_bytes(x.encode("utf-8"))
            for i in range(32):
                xor_acc[i] ^= d[i]
        carried.append(bytes(xor_acc).hex())

    leftover_chains = [
        ["fefefe", "warninglogiccanyoudigit", "32428225", "ciaobellao", "halfandbetterhalf"],
        ["FEFEFE", "134", "32428225", "-16", "140", "ciaobellao", "-41-17"],
        ["479484", "6108766549978798108108736759668", "32428225", "ciaobellao", "halfandbetterhalf"],
        ["74", "163", "103", "32428225", "140", "ciaobellao", "jqzxw"],
        ["0000", "fefefe", "blackbluered", "32428225", "oneforonefourforone", "ciaobellao"],
    ]
    for lch in leftover_chains:
        for sep in ["", "_", "\n", "2357"]:
            s = sep.join(lch)
            carried.extend([s, s.lower(), insert_primes_at_prime_indices(s)])

    carried = list(dict.fromkeys(carried))

    candidates: list[str] = []
    seen: set[str] = set()

    def add_cand(val: str) -> None:
        if val not in seen:
            seen.add(val)
            candidates.append(val)

    for code in carried:
        h_code = sha256_hex(code)
        add_cand(code)
        add_cand(h_code)
        add_cand("2357" + code)
        add_cand(code + "2357")
        add_cand("479484" + "6108766549978798108108736759668" + CIAO + code)
        add_cand("479484" + "6108766549978798108108736759668" + CIAO + h_code)

        for fh in FIRST_HINTS:
            h_fh = sha256_hex(fh)
            for sep in ["", "\n", "enter", "\nenter\n", "thispassword"]:
                combo1 = f"{h_fh}{sep}{h_code}"
                combo2 = f"{fh}{sep}{code}"
                combo3 = f"thispassword{h_fh}{sep}{h_code}"
                for c in (combo1, combo2, combo3):
                    add_cand(c)
                    add_cand(sha256_hex(c))

    return candidates


def main() -> None:
    print("[*] Verificando controles positivos del oráculo...")
    run_positive_controls()

    candados = cargar_4_candados(BASE_DIR)
    targets = ["ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"]

    candidates = build_candidates()
    print(f"[*] Candidatos únicos generados: {len(candidates)}")
    print(f"[*] Evaluando contra {targets} (modo directo + sha256(cand), KDF sha256 y md5)...")

    hits = []
    pkcs_anomalies = 0
    total_ops = 0

    for idx, cand in enumerate(candidates, 1):
        pw_variants = [cand.encode("utf-8"), sha256_hex(cand).encode("utf-8")]
        for tname in targets:
            ct_raw = candados[tname]
            for pw_b in pw_variants:
                for md in ("sha256", "md5"):
                    total_ops += 1
                    res = evaluar_candidato_aes(ct_raw, pw_b, md=md)
                    if res:
                        tipo = res.get("tipo")
                        if tipo in ("SECP256K1_HIT", "ASCII_TEXT", "EBCDIC_CP037_TEXT", "EBCDIC_CP500_TEXT"):
                            hits.append((tname, md, cand[:80], res))
                            print(f"[!!! HIT REAL !!!] {tname} ({md}) cand={cand[:80]!r} -> {res}")
                        else:
                            pkcs_anomalies += 1

        if idx % 2500 == 0:
            print(f"    Progreso: {idx}/{len(candidates)} candidatos ({total_ops} ops AES)...")

    print(f"[*] Finalizado EXP 624. Ops totales: {total_ops} | Hits reales: {len(hits)} | Baja entropía: {pkcs_anomalies}")


if __name__ == "__main__":
    main()
