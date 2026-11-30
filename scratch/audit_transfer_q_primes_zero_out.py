#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_transfer_q_primes_zero_out.py
1. Aplica literalmente la regla "prime numbers" + "zeroed out" a los datos reales
   de las transferencias (TX1, TX2, prevouts, Q=(PX,PY), hash160, montos, firmas)
   y a matrixsumlist (ubicado entre dbbi y faed).
2. Ejecuta Zero-INSERTION y Zero-REPLACEMENT sistematicos sobre dbbi (91), faed (570)
   y dbbi+faed (661) guiados por primos, matrixsumlist (abba1 104b + sumas 14+14),
   yellowblueprimes, TX1 y Q=(PX,PY), verificando int->bytes ASCII y secp256k1.
3. Evalua todo el conjunto unico en multiproceso contra ct_salphaseion.txt,
   ct_p32_trailing.txt, ct_cosmic.txt y secp256k1.
"""

import base64
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

import gsmg_oracle
import coincurve
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def fast_check_secp256k1_matches(data: bytes):
    """Chequeo rapido con libsecp256k1 (coincurve) equivalente a gsmg_oracle.check_secp256k1_matches."""
    if not data or len(data) < 32:
        return None
    for off in range(len(data) - 31):
        chunk = data[off:off + 32]
        scalar = int.from_bytes(chunk, "big")
        if not (1 <= scalar < gsmg_oracle.SECP_N):
            continue
        pk = coincurve.PrivateKey(chunk).public_key
        h_c = gsmg_oracle.pubkey_to_hash160(pk.format(compressed=True))
        if h_c == gsmg_oracle.HASH160_HALF:
            return {"offset": off, "wallet": "HALF (1GSMG1JC...)"}
        if h_c == gsmg_oracle.HASH160_LUCY:
            return {"offset": off, "wallet": "LUCY (17ucy1K9...)"}
        h_u = gsmg_oracle.pubkey_to_hash160(pk.format(compressed=False))
        if h_u == gsmg_oracle.HASH160_HALF:
            return {"offset": off, "wallet": "HALF (1GSMG1JC...)"}
        if h_u == gsmg_oracle.HASH160_LUCY:
            return {"offset": off, "wallet": "LUCY (17ucy1K9...)"}
    return None


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def b58encode_chk(ver: int, payload: bytes) -> str:
    data = bytes([ver]) + payload
    chk = hashlib.sha256(hashlib.sha256(data).digest()).digest()[:4]
    raw = data + chk
    num = int.from_bytes(raw, "big")
    out = []
    while num > 0:
        num, rem = divmod(num, 58)
        out.append(B58[rem])
    lz = len(raw) - len(raw.lstrip(b"\x00"))
    return ("1" * lz) + "".join(reversed(out))


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        return base64.b64decode(b"".join(f.read().split()))


def a1i9o0_to_bytes(s: str) -> bytes:
    tbl = {"o": "0", "a": "1", "b": "2", "c": "3", "d": "4", "e": "5", "f": "6", "g": "7", "h": "8", "i": "9"}
    digs = "".join(tbl[c] if c in tbl else c for c in s)
    if not digs or any(c not in "0123456789" for c in digs):
        return b""
    val = int(digs, 10)
    if val == 0:
        return b"\x00"
    hx = hex(val)[2:]
    if len(hx) % 2:
        hx = "0" + hx
    return bytes.fromhex(hx)


def verify_positive_controls():
    print("=" * 78)
    print("0. CONTROLES POSITIVOS OBLIGATORIOS")
    print("=" * 78)
    # 1. Field decode agda & cfob
    assert a1i9o0_to_bytes("agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde") == b"lastwordsbeforearchichoice"
    assert a1i9o0_to_bytes("cfobfdhgdobdgooiigdocdaoofidh") == b"thispassword"
    print("  [PASS] Decodificador a=1..i=9, o=0: agda y cfob exactos")

    # 2. Oraculos Fase 2 y Fase 3.2
    ct2 = load_ct("ct_phase2.txt")
    r2 = gsmg_oracle.evaluar_candidato_aes(ct2, hashlib.sha256(b"causality").hexdigest().encode())
    assert r2 and r2["accepted"] and r2["racha"] >= 600
    print(f"  [PASS] ct_phase2.txt racha={r2['racha']}")

    ct32 = load_ct("ct_phase32.txt")
    r32 = gsmg_oracle.evaluar_candidato_aes(
        ct32,
        hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(),
    )
    assert r32 and r32["accepted"] and r32["racha"] >= 400
    print(f"  [PASS] ct_phase32.txt racha={r32['racha']}")

    # 3. secp256k1 generador G (gsmg_oracle + equivalencia coincurve)
    import ecdsa
    sk = ecdsa.SigningKey.from_secret_exponent(1, curve=ecdsa.SECP256k1)
    x = sk.verifying_key.pubkey.point.x()
    y = sk.verifying_key.pubkey.point.y()
    h = gsmg_oracle.pubkey_to_hash160((b"\x02" if y % 2 == 0 else b"\x03") + x.to_bytes(32, "big"))
    assert h.hex() == "751e76e8199196d454941c45d1b3a323f1433bd6"
    cc_h = gsmg_oracle.pubkey_to_hash160(coincurve.PrivateKey((1).to_bytes(32, "big")).public_key.format(compressed=True))
    assert cc_h == h
    assert fast_check_secp256k1_matches(b"\x00" * 64) is None
    print(f"  [PASS] secp256k1 k=1 (ecdsa + coincurve) -> {h.hex()}")


def read_varint(b: bytes, i: int):
    f = b[i]; i += 1
    if f < 0xFD:
        return f, i
    if f == 0xFD:
        return int.from_bytes(b[i:i + 2], "little"), i + 2
    if f == 0xFE:
        return int.from_bytes(b[i:i + 4], "little"), i + 4
    return int.from_bytes(b[i:i + 8], "little"), i + 8


def parse_tx(fname: str):
    raw = bytes.fromhex(open(os.path.join(BASE_DIR, fname), "r", encoding="utf-8").read().strip())
    txid_be = hashlib.sha256(hashlib.sha256(raw).digest()).digest()[::-1].hex()
    i = 4
    nin, i = read_varint(raw, i)
    ins = []
    for _ in range(nin):
        prev_be = raw[i:i + 32][::-1].hex(); i += 32
        vout = int.from_bytes(raw[i:i + 4], "little"); i += 4
        slen, i = read_varint(raw, i)
        scr = raw[i:i + slen]; i += slen
        i += 4
        siglen = scr[0]
        sig = scr[1:1 + siglen]
        rlen = sig[3]
        r = int.from_bytes(sig[4:4 + rlen], "big")
        slen_d = sig[5 + rlen]
        s = int.from_bytes(sig[6 + rlen:6 + rlen + slen_d], "big")
        pklen = scr[1 + siglen]
        pub = scr[2 + siglen:2 + siglen + pklen]
        ins.append({"prev": prev_be, "vout": vout, "r": r, "s": s, "pub": pub})
    nout, i = read_varint(raw, i)
    outs = []
    for _ in range(nout):
        val = int.from_bytes(raw[i:i + 8], "little"); i += 8
        plen, i = read_varint(raw, i)
        spk = raw[i:i + plen]; i += plen
        outs.append({"sats": val, "h160": spk[3:23].hex() if len(spk) == 25 else spk.hex()})
    lt = int.from_bytes(raw[i:i + 4], "little")
    return {"txid": txid_be, "ins": ins, "outs": outs, "locktime": lt}


def zero_out_variants(s: str, zero_char: str = "0"):
    out = set()
    if not s:
        return out
    # 1. Digitos decimales primos {2,3,5,7} -> '0' y eliminados
    out.add("".join(zero_char if ch in "2357" else ch for ch in s))
    out.add("".join(ch for ch in s if ch not in "2357"))
    # 2. Digitos hex primos {2,3,5,7,b,d,B,D} -> '0' y eliminados
    out.add("".join(zero_char if ch.lower() in "2357bd" else ch for ch in s))
    out.add("".join(ch for ch in s if ch.lower() not in "2357bd"))
    # 3. Posiciones primas 1-based y 0-based -> '0' y eliminadas
    out.add("".join(zero_char if is_prime(idx) else ch for idx, ch in enumerate(s, 1)))
    out.add("".join(zero_char if is_prime(idx) else ch for idx, ch in enumerate(s, 0)))
    out.add("".join(ch for idx, ch in enumerate(s, 1) if not is_prime(idx)))
    out.add("".join(ch for idx, ch in enumerate(s, 0) if not is_prime(idx)))
    # 4. Solo posiciones primas
    out.add("".join(ch for idx, ch in enumerate(s, 1) if is_prime(idx)))
    out.add("".join(ch for idx, ch in enumerate(s, 0) if is_prime(idx)))
    return out


# ==============================================================================
# 1. BLOQUE A: TRANSFERENCIAS + Q=(PX,PY) + MATRIXSUMLIST CON PRIMOS A CERO
# ==============================================================================
def build_block_a_transfer_and_q():
    print("\n" + "=" * 78)
    print("1. BLOQUE A: TRANSFERENCIAS (TX1/TX2) + Q=(PX,PY) + MATRIXSUMLIST (PRIMOS->0)")
    print("=" * 78)
    tx1 = parse_tx("gsmg_tx1.hex")
    tx2 = parse_tx("gsmg_tx2.hex")

    pub_uncomp = tx1["ins"][0]["pub"]
    px = pub_uncomp[1:33]
    py = pub_uncomp[33:65]
    px_int = int.from_bytes(px, "big")
    py_int = int.from_bytes(py, "big")
    pub_comp = (b"\x02" if py_int % 2 == 0 else b"\x03") + px
    h_half = gsmg_oracle.HASH160_HALF
    h_lucy = gsmg_oracle.HASH160_LUCY
    xor_pxpy = bytes(a ^ b for a, b in zip(px, py))
    xor_h = bytes(a ^ b for a, b in zip(h_half, h_lucy))

    addr_half = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
    addr_lucy = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
    msl_rows = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
    msl_cols = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
    msl_dec = "6108766549978798108108736759668"

    # Fuentes exactas de las transferencias y Q
    sources = {
        "px_hex": px.hex(),
        "py_hex": py.hex(),
        "px_dec": str(px_int),
        "py_dec": str(py_int),
        "pub_comp": pub_comp.hex(),
        "pub_uncomp": pub_uncomp.hex(),
        "xor_pxpy": xor_pxpy.hex(),
        "h_half": h_half.hex(),
        "h_lucy": h_lucy.hex(),
        "xor_h": xor_h.hex(),
        "addr_half": addr_half,
        "addr_lucy": addr_lucy,
        "tx1_id": tx1["txid"],
        "tx2_id": tx2["txid"],
        "tx1_sats0": "249815966",
        "tx1_sats1": "250000000",
        "tx1_sats_sum": "499815966",
        "tx2_sats0": "125000000",
        "tx2_sats1": "125324300",
        "tx2_sats_sum": "250324300",
        "tx1_lt": str(tx1["locktime"]),
        "tx2_lt": str(tx2["locktime"]),
        "msl_dec": msl_dec,
        "msl_rows_str": "".join(map(str, msl_rows)),
        "msl_cols_str": "".join(map(str, msl_cols)),
        "msl_word": "matrixsumlist",
    }
    for idx, inp in enumerate(tx1["ins"]):
        sources[f"tx1_prev{idx}"] = inp["prev"]
        sources[f"tx1_r{idx}"] = f"{inp['r']:064x}"
        sources[f"tx1_s{idx}"] = f"{inp['s']:064x}"
    for idx, inp in enumerate(tx2["ins"]):
        sources[f"tx2_prev{idx}"] = inp["prev"]

    # matrixsumlist: reemplazar primos individuales (3,5,7) por 0 en row/col sums
    msl_rows_zp = "".join("0" if is_prime(x) else str(x) for x in msl_rows)
    msl_cols_zp = "".join("0" if is_prime(x) else str(x) for x in msl_cols)
    # Quitar '101' (suma de filas/cols=101, primo)
    cands = set()
    raw_32b = set()

    for name, val in sources.items():
        vars_v = zero_out_variants(val, "0")
        for v in vars_v:
            cands.add(v)
            cands.add(v[::-1])
            if len(v) == 64:
                try:
                    raw_32b.add(bytes.fromhex(v))
                except Exception:
                    pass
        cands.add(val)
        cands.add(val[::-1])

    # Operaciones Q/k y zero-out binario sobre 32B (bytes que son primos 2..251 -> 0x00!)
    px_plus_py = ((px_int + py_int) % gsmg_oracle.SECP_N).to_bytes(32, "big")
    px_minus_py = ((px_int - py_int) % gsmg_oracle.SECP_N).to_bytes(32, "big")
    px_mul_py = ((px_int * py_int) % gsmg_oracle.SECP_N).to_bytes(32, "big")
    for b32_name, b32 in (
        ("px", px), ("py", py), ("xor_pxpy", xor_pxpy),
        ("px_plus_py", px_plus_py), ("px_minus_py", px_minus_py), ("px_mul_py", px_mul_py),
        ("sha_px", hashlib.sha256(px).digest()), ("sha_py", hashlib.sha256(py).digest()),
    ):
        z_prime_bytes = bytes(0 if is_prime(b) else b for b in b32)
        z_prime_pos = bytes(0 if is_prime(i + 1) else b for i, b in enumerate(b32))
        z_prime_pos0 = bytes(0 if is_prime(i) else b for i, b in enumerate(b32))
        for zb in (b32, z_prime_bytes, z_prime_pos, z_prime_pos0):
            raw_32b.add(zb)
            raw_32b.add(zb[::-1])
            cands.add(zb.hex())
            cands.add(zb[::-1].hex())

    # Combinaciones entre Transferencia/Q con primos a 0 y matrixsumlist / SalPhaseIon
    cands.update([
        msl_rows_zp, msl_cols_zp, msl_rows_zp + msl_cols_zp, msl_cols_zp + msl_rows_zp,
        msl_rows_zp + "101" + msl_cols_zp,
    ])
    anchors = [
        "matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "enter",
        "shabef", "anstoo", "yellowblueprimes", "yinyang", "halfandbetterhalf",
        msl_dec, msl_rows_zp + msl_cols_zp,
    ]
    key_pieces = [
        px.hex(), py.hex(), xor_pxpy.hex(), h_half.hex(), h_lucy.hex(), xor_h.hex(),
        addr_half, addr_lucy, tx1["txid"], "249815966", "250000000",
        "".join("0" if c in "2357" else c for c in "249815966"),
        "".join("0" if c in "2357" else c for c in "250000000"),
        "".join("0" if c in "2357bd" else c for c in px.hex()),
        "".join("0" if c in "2357bd" else c for c in py.hex()),
        "".join("0" if c in "2357bd" else c for c in tx1["txid"]),
    ]
    for kp in key_pieces:
        for anc in anchors:
            for sep in ("", " ", "\n"):
                cands.add(f"{kp}{sep}{anc}")
                cands.add(f"{anc}{sep}{kp}")

    print(f"  Bloque A: {len(cands):,} strings unicos | {len(raw_32b)} llaves binarias 32B")
    return cands, raw_32b, (tx1, tx2, px, py)


# ==============================================================================
# 2. BLOQUE B: ZERO-INSERTION + MATRIXSUMLIST + TRANSFERENCIA SOBRE DBBI & FAED
# ==============================================================================
def insert_zeros_at(seq: str, positions_0b) -> str:
    pos_set = sorted(set(p for p in positions_0b if 0 <= p <= len(seq)), reverse=True)
    arr = list(seq)
    for p in pos_set:
        arr.insert(p, "0")
    return "".join(arr)


def replace_zeros_at(seq: str, positions_0b) -> str:
    pos_set = set(positions_0b)
    return "".join("0" if i in pos_set else ch for i, ch in enumerate(seq))


def build_block_b_dbbi_faed_zero_insertion(tx1, px: bytes, py: bytes):
    print("\n" + "=" * 78)
    print("2. BLOQUE B: ZERO-INSERTION Y REEMPLAZO EN DBBI (91), FAED (570) Y 661")
    print("=" * 78)
    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)
    dbbi = bloques["dbbi"]
    faed = bloques["faed"]
    abba1 = bloques["abba1"]
    s661 = dbbi + faed

    with open(os.path.join(BASE_DIR, "hj_content_matrix.js"), "r", encoding="utf-8") as f:
        mtxt = f.read()
    mj = json.loads(mtxt[mtxt.find("{"):mtxt.rfind("}") + 1])
    blue = [tuple(x) for x in mj["blue"]]
    yellow = [tuple(x) for x in mj["yellow"]]
    spiral = [tuple(x) for x in mj["spiral"]]
    sp_idx_0 = {p: i for i, p in enumerate(spiral)}

    # Posiciones clave
    y_sp0 = sorted(sp_idx_0[p] for p in yellow)
    b_sp0 = sorted(sp_idx_0[p] for p in blue)
    yb_sp0 = sorted(y_sp0 + b_sp0)
    y_ch1 = sorted(i // 8 + 1 for i in y_sp0)
    b_ch1 = sorted(i // 8 + 1 for i in b_sp0)
    msl_rows = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
    msl_cols = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
    # Posiciones desde abba1 (104 bits): 'a'=0, 'b'=1
    abba1_b_0b = [i for i, c in enumerate(abba1) if c == "b"]
    abba1_a_0b = [i for i, c in enumerate(abba1) if c == "a"]

    # Posiciones acumuladas de msl_rows y msl_cols
    cum_r = []
    acc = 0
    for x in msl_rows:
        acc += x; cum_r.append(acc)
    cum_c = []
    acc = 0
    for x in msl_cols:
        acc += x; cum_c.append(acc)

    # Posiciones primas en 1..661
    primes_661_1b = [n for n in range(1, 662) if is_prime(n)]
    assert len(primes_661_1b) == 121
    primes_570_1b = [n for n in range(1, 571) if is_prime(n)]
    assert len(primes_570_1b) == 104  # exacto = len(abba1)!
    primes_91_1b = [n for n in range(1, 92) if is_prime(n)]

    # Mascaras derivadas de TX1 y Q=(PX,PY)
    px_bits = "".join(f"{b:08b}" for b in px)  # 256 bits
    py_bits = "".join(f"{b:08b}" for b in py)  # 256 bits
    tx1_bits = "".join(f"{b:08b}" for b in bytes.fromhex(tx1["txid"]))

    def mask_dict(n: int):
        md = {
            "primes_1b": [p - 1 for p in range(1, n + 1) if is_prime(p)],
            "primes_0b": [p for p in range(n) if is_prime(p)],
            "primes_1b_step2": [p - 1 for idx, p in enumerate([x for x in range(1, n + 1) if is_prime(x)]) if idx % 2 == 0],
            "primes_2357": [p for p in (2, 3, 5, 7) if p < n],
            "primes_2357_1b": [p - 1 for p in (2, 3, 5, 7) if p <= n],
            "y_sp0": [p for p in y_sp0 if p < n],
            "b_sp0": [p for p in b_sp0 if p < n],
            "yb_sp0": [p for p in yb_sp0 if p < n],
            "yb_primes_8k7": [p for p in yb_sp0 if is_prime(p + 1) and p < n],
            "y_ch1": [p - 1 for p in y_ch1 if p <= n],
            "b_ch1": [p - 1 for p in b_ch1 if p <= n],
            "cum_msl_r": [p - 1 for p in cum_r if p <= n],
            "cum_msl_c": [p - 1 for p in cum_c if p <= n],
            "msl_digits": [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31],
            "px_ones": [i for i in range(min(n, len(px_bits))) if px_bits[i] == "1"],
            "py_ones": [i for i in range(min(n, len(py_bits))) if py_bits[i] == "1"],
            "tx1_ones": [i for i in range(min(n, len(tx1_bits))) if tx1_bits[i] == "1"],
        }
        if n == 570:
            # 104 bits de abba1 mapeados a las 104 posiciones primas de faed!
            md["faed_p104_abba1_b"] = [primes_570_1b[i] - 1 for i in range(104) if abba1[i] == "b"]
            md["faed_p104_abba1_a"] = [primes_570_1b[i] - 1 for i in range(104) if abba1[i] == "a"]
        if n == 91:
            # 13 columnas de 7 filas en dbbi: columnas primas 1-based {2,3,5,7,11,13} (0-based {1,2,4,6,10,12})
            md["dbbi_prime_cols_1b"] = [i for i in range(91) if is_prime((i % 13) + 1)]
            md["dbbi_abba1_b_first91"] = [i for i in range(91) if abba1[i] == "b"]
            md["dbbi_abba1_a_first91"] = [i for i in range(91) if abba1[i] == "a"]
        return md

    cands = set()
    notable_ascii = []
    secp_direct_hits = []

    for bname, seq in (("dbbi", dbbi), ("faed", faed), ("s661", s661)):
        # Ordenamientos: directo y transpuesto (si es 91 -> 7x13, si es 570 -> 19x30 / 6x95)
        seqs = [(bname, seq), (bname + "_rev", seq[::-1])]
        if bname == "dbbi":
            cols13 = "".join(seq[r * 13 + c] for c in range(13) for r in range(7))
            seqs.append(("dbbi_col13", cols13))
            # Shift con matrixsumlist (13 letras -> periodo 13)
            msl_sh = [ord(c) - 97 for c in "matrixsumlist"]
            d_msl_sub = "".join("abcdefghi"[(ord(seq[i]) - 97 - msl_sh[i % 13]) % 9] for i in range(91))
            d_msl_add = "".join("abcdefghi"[(ord(seq[i]) - 97 + msl_sh[i % 13]) % 9] for i in range(91))
            seqs.extend([("dbbi_msl_sub9", d_msl_sub), ("dbbi_msl_add9", d_msl_add)])

        masks = mask_dict(len(seq))
        for s_lbl, s_cur in seqs:
            for m_lbl, pos_list in masks.items():
                for op_lbl, num_s in (
                    ("INS", insert_zeros_at(s_cur, pos_list)),
                    ("REP", replace_zeros_at(s_cur, pos_list)),
                ):
                    for d_lbl, base_tbl in (
                        ("19", {"a": "1", "b": "2", "c": "3", "d": "4", "e": "5", "f": "6", "g": "7", "h": "8", "i": "9", "0": "0"}),
                        ("08", {"a": "0", "b": "1", "c": "2", "d": "3", "e": "4", "f": "5", "g": "6", "h": "7", "i": "8", "0": "0"}),
                    ):
                        digs = "".join(base_tbl[c] for c in num_s)
                        cands.add(digs)
                        # Decodificar como int Base-10 -> bytes (y Base-9 cuando d_lbl=='08')
                        bases = (10,) if d_lbl == "19" else (9, 10)
                        for base in bases:
                            try:
                                val = int(digs, base)
                                raw = val.to_bytes(max(1, (val.bit_length() + 7) // 8), "big")
                            except Exception:
                                continue
                            for dir_lbl, rb in (("BE", raw), ("LE", raw[::-1])):
                                r_asc = gsmg_oracle.racha_imprimible(rb)
                                if r_asc >= 10 or b"Salted__" in rb:
                                    notable_ascii.append((f"{s_lbl}|{m_lbl}|{op_lbl}|{d_lbl}|b{base}|{dir_lbl}", r_asc, len(rb), rb[:48]))
                                m_secp = fast_check_secp256k1_matches(rb)
                                if m_secp:
                                    secp_direct_hits.append((f"{s_lbl}|{m_lbl}|{op_lbl}|{d_lbl}|b{base}|{dir_lbl}", m_secp))
                                if len(rb) <= 260:
                                    cands.add(rb.hex())
                                    try:
                                        cands.add(rb.decode("latin1"))
                                    except Exception:
                                        pass

    notable_ascii.sort(key=lambda x: -x[1])
    print(f"  Rachas ASCII >= 10 encontradas en int->bytes: {len(notable_ascii)}")
    for row in notable_ascii[:10]:
        print("   ", row)
    print(f"  Matches secp256k1 directos en int->bytes: {len(secp_direct_hits)} -> {secp_direct_hits}")
    print(f"  Candidatos unicos generados en Bloque B: {len(cands):,}")
    return cands


# ==============================================================================
# 3. EVALUADOR MULTIPROCESO
# ==============================================================================
_G_TARGETS = None


def _init_worker(targets):
    global _G_TARGETS
    _G_TARGETS = targets


def _eval_chunk(chunk):
    hits = []
    aes_ops = 0
    secp_ops = 0
    for pw_bytes in chunk:
        secp_ops += 1
        m_d = fast_check_secp256k1_matches(pw_bytes)
        if m_d:
            hits.append(("SECP_DIRECT", pw_bytes[:40], m_d))
        if len(pw_bytes) == 64:
            try:
                raw32 = bytes.fromhex(pw_bytes.decode("ascii"))
                secp_ops += 1
                m_h = fast_check_secp256k1_matches(raw32)
                if m_h:
                    hits.append(("SECP_HEX32", pw_bytes[:40], m_h))
            except Exception:
                pass
        for tname, ct_raw in _G_TARGETS.items():
            for md in ("sha256", "md5"):
                aes_ops += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw_bytes, md=md)
                if res and res.get("accepted"):
                    if res["tipo"] != "BAJA_ENTROPIA_ESTRUCTURADA" or res.get("entropia", 8.0) < 4.5:
                        hits.append((tname, md, pw_bytes[:64], res["tipo"], res.get("racha", 0), res["pt"][:80]))
    return aes_ops, secp_ops, hits


def expand_passphrases(str_cands):
    out = set()
    for s in str_cands:
        if not s:
            continue
        for v in (s, s.lower(), s.upper()):
            b = v.encode("utf-8", errors="ignore")
            out.add(b)
            out.add(hashlib.sha256(b).hexdigest().encode("ascii"))
            out.add(hashlib.sha256(b).digest())
    return sorted(out)


def main():
    t0 = time.time()
    verify_positive_controls()
    cands_a, raw_32b, (tx1, tx2, px, py) = build_block_a_transfer_and_q()
    cands_b = build_block_b_dbbi_faed_zero_insertion(tx1, px, py)

    all_str = cands_a | cands_b
    passphrases = expand_passphrases(all_str)
    targets = {
        "ct_salphaseion.txt": load_ct("ct_salphaseion.txt"),
        "ct_p32_trailing.txt": load_ct("ct_p32_trailing.txt"),
        "ct_cosmic.txt": load_ct("ct_cosmic.txt"),
    }

    print("\n" + "=" * 78)
    print(f"3. BARRIDO MULTIPROCESO EN ORACULO ({len(all_str):,} strings -> {len(passphrases):,} passphrases)")
    print("=" * 78)
    chunks = [passphrases[i:i + 400] for i in range(0, len(passphrases), 400)]
    total_aes = 0
    total_secp = 0
    all_hits = []
    workers = min(12, os.cpu_count() or 4)
    with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker, initargs=(targets,)) as ex:
        for aes_o, secp_o, hlist in ex.map(_eval_chunk, chunks):
            total_aes += aes_o
            total_secp += secp_o
            all_hits.extend(hlist)

    raw_aes = 0
    for rk in raw_32b:
        if len(rk) != 32:
            continue
        total_secp += 1
        ms = gsmg_oracle.check_secp256k1_matches(rk)
        if ms:
            all_hits.append(("SECP_RAW32", rk.hex()[:32], ms))
        for tname, ct_raw in targets.items():
            salt = ct_raw[8:16]
            ct_enc = ct_raw[16:]
            for iv in (b"\x00" * 16, salt + b"\x00" * 8, salt + salt):
                raw_aes += 1
                pt = gsmg_oracle.decrypt_aes_cbc(ct_enc, rk, iv)
                res = gsmg_oracle.evaluate_plaintext(pt)
                if res and res.get("accepted") and (res["tipo"] != "BAJA_ENTROPIA_ESTRUCTURADA" or res.get("entropia", 8.0) < 4.5):
                    all_hits.append((tname, "RAW_K", rk.hex()[:32], res["tipo"], res["pt"][:80]))

    print(f"  Evaluaciones AES (EVP): {total_aes:,}")
    print(f"  Evaluaciones AES (RAW -K): {raw_aes:,}")
    print(f"  Chequeos secp256k1: {total_secp:,}")
    print(f"  Hits validos encontrados: {len(all_hits)}")
    for h in all_hits:
        print("  [HIT]", h)
    print(f"  Tiempo total: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
