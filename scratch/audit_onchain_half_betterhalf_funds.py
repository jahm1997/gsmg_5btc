#!/usr/bin/env python3
"""
audit_onchain_half_betterhalf_funds.py
Offline forensic audit of gsmg_tx1.hex and gsmg_tx2.hex, and cryptographic
evaluation against gsmg_oracle.py (ct_salphaseion.txt, ct_p32_trailing.txt,
ct_cosmic.txt) and secp256k1.
"""

import base64
import hashlib
import os
import sys
import time
from decimal import Decimal
import base58
import ecdsa

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import gsmg_oracle

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

SECP_P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
SECP_N = gsmg_oracle.SECP_N
SECP_G = ecdsa.SECP256k1.generator

ADDR_HALF = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
ADDR_BETTERHALF = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"


def sha256(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()


def dsha256(b: bytes) -> bytes:
    return sha256(sha256(b))


def hash160(b: bytes) -> bytes:
    r = hashlib.new("ripemd160")
    r.update(sha256(b))
    return r.digest()


def read_varint(buf: bytes, pos: int) -> tuple[int, int]:
    b0 = buf[pos]
    pos += 1
    if b0 < 0xFD:
        return b0, pos
    if b0 == 0xFD:
        return int.from_bytes(buf[pos : pos + 2], "little"), pos + 2
    if b0 == 0xFE:
        return int.from_bytes(buf[pos : pos + 4], "little"), pos + 4
    return int.from_bytes(buf[pos : pos + 8], "little"), pos + 8


def encode_varint(n: int) -> bytes:
    if n < 0xFD:
        return bytes([n])
    if n <= 0xFFFF:
        return b"\xfd" + n.to_bytes(2, "little")
    if n <= 0xFFFFFFFF:
        return b"\xfe" + n.to_bytes(4, "little")
    return b"\xff" + n.to_bytes(8, "little")


def parse_pushdata(script: bytes) -> list[bytes]:
    items = []
    i = 0
    while i < len(script):
        op = script[i]
        i += 1
        if 1 <= op <= 75:
            items.append(script[i : i + op])
            i += op
        elif op == 0x4C:
            ln = script[i]
            i += 1
            items.append(script[i : i + ln])
            i += ln
        elif op == 0x4D:
            ln = int.from_bytes(script[i : i + 2], "little")
            i += 2
            items.append(script[i : i + ln])
            i += ln
        else:
            items.append(bytes([op]))
    return items


def parse_der_sig(sig_with_hashtype: bytes) -> dict:
    hashtype = sig_with_hashtype[-1]
    der = sig_with_hashtype[:-1]
    assert der[0] == 0x30, f"Invalid DER header: {der[0]:02x}"
    total_len = der[1]
    assert total_len + 2 == len(der), "DER length mismatch"
    assert der[2] == 0x02, "Missing R marker"
    r_len = der[3]
    r_bytes = der[4 : 4 + r_len]
    s_off = 4 + r_len
    assert der[s_off] == 0x02, "Missing S marker"
    s_len = der[s_off + 1]
    s_bytes = der[s_off + 2 : s_off + 2 + s_len]
    assert s_off + 2 + s_len == len(der), "Trailing DER bytes"
    r_int = int.from_bytes(r_bytes, "big")
    s_int = int.from_bytes(s_bytes, "big")
    return {
        "raw_hex": sig_with_hashtype.hex(),
        "der_hex": der.hex(),
        "hashtype": hashtype,
        "r_bytes_32": r_int.to_bytes(32, "big"),
        "s_bytes_32": s_int.to_bytes(32, "big"),
        "r": r_int,
        "s": s_int,
        "low_s": s_int <= (SECP_N // 2),
    }


def decode_script_pubkey(spk: bytes) -> dict:
    ln = len(spk)
    if ln == 25 and spk[:3] == b"\x76\xa9\x14" and spk[23:] == b"\x88\xac":
        h160 = spk[3:23]
        addr = base58.b58encode_check(b"\x00" + h160).decode("ascii")
        return {"type": "P2PKH", "hash160": h160.hex(), "address": addr}
    if ln == 23 and spk[:2] == b"\xa9\x14" and spk[22:] == b"\x87":
        h160 = spk[2:22]
        addr = base58.b58encode_check(b"\x05" + h160).decode("ascii")
        return {"type": "P2SH", "hash160": h160.hex(), "address": addr}
    if ln >= 1 and spk[0] == 0x6A:
        return {"type": "OP_RETURN", "payload_hex": spk[1:].hex(), "address": None}
    if ln in (22, 34) and spk[0] == 0x00 and spk[1] in (20, 32):
        return {"type": f"SegWit_v0_{spk[1]}B", "program_hex": spk[2:].hex(), "address": "bc1_v0_program"}
    return {"type": "OTHER", "script_hex": spk.hex(), "address": None}


def verify_ecdsa_sig(px: int, py: int, z: int, r: int, s: int) -> bool:
    if not (1 <= r < SECP_N and 1 <= s < SECP_N):
        return False
    p_pt = ecdsa.ellipticcurve.Point(ecdsa.SECP256k1.curve, px, py)
    s_inv = pow(s, -1, SECP_N)
    u1 = (z * s_inv) % SECP_N
    u2 = (r * s_inv) % SECP_N
    r_pt = u1 * SECP_G + u2 * p_pt
    return (r_pt.x() % SECP_N) == r


def parse_raw_tx(filename: str) -> dict:
    path = os.path.join(BASE_DIR, filename)
    raw_hex = open(path, "r", encoding="utf-8").read().strip()
    raw = bytes.fromhex(raw_hex)
    pos = 0
    version_bytes = raw[pos : pos + 4]
    version = int.from_bytes(version_bytes, "little")
    pos += 4

    segwit = False
    if raw[pos : pos + 2] == b"\x00\x01":
        segwit = True
        pos += 2

    nin, pos = read_varint(raw, pos)
    inputs = []
    for idx in range(nin):
        prevout_le = raw[pos : pos + 32]
        prevout_be = prevout_le[::-1]
        pos += 32
        vout = int.from_bytes(raw[pos : pos + 4], "little")
        pos += 4
        slen, pos = read_varint(raw, pos)
        script_sig = raw[pos : pos + slen]
        pos += slen
        seq_bytes = raw[pos : pos + 4]
        seq = int.from_bytes(seq_bytes, "little")
        pos += 4

        pushes = parse_pushdata(script_sig)
        assert len(pushes) == 2, f"Expected 2 push items in P2PKH scriptSig, got {len(pushes)}"
        sig_info = parse_der_sig(pushes[0])
        pubkey_raw = pushes[1]
        pk_len = len(pubkey_raw)
        if pk_len == 65 and pubkey_raw[0] == 0x04:
            pk_format = "UNCOMPRESSED_65B"
            px_bytes = pubkey_raw[1:33]
            py_bytes = pubkey_raw[33:65]
        elif pk_len == 33 and pubkey_raw[0] in (0x02, 0x03):
            pk_format = "COMPRESSED_33B"
            px_bytes = pubkey_raw[1:33]
            py_bytes = b""
        else:
            raise ValueError(f"Unexpected pubkey format len={pk_len} prefix={pubkey_raw[0]:02x}")

        px_int = int.from_bytes(px_bytes, "big")
        py_int = int.from_bytes(py_bytes, "big") if py_bytes else None
        if py_int is not None:
            on_curve = (pow(py_int, 2, SECP_P) == (pow(px_int, 3, SECP_P) + 7) % SECP_P)
            prefix_comp = b"\x02" if (py_int % 2 == 0) else b"\x03"
            pub_comp = prefix_comp + px_bytes
        else:
            on_curve = False
            pub_comp = pubkey_raw

        h160_pub = hash160(pubkey_raw)
        h160_comp = hash160(pub_comp)
        addr_from_pub = base58.b58encode_check(b"\x00" + h160_pub).decode("ascii")
        addr_from_comp = base58.b58encode_check(b"\x00" + h160_comp).decode("ascii")

        inputs.append({
            "index": idx,
            "prevout_le": prevout_le,
            "prevout_be": prevout_be,
            "vout": vout,
            "script_sig": script_sig,
            "sequence_bytes": seq_bytes,
            "sequence": seq,
            "sig": sig_info,
            "pubkey_raw": pubkey_raw,
            "pubkey_comp": pub_comp,
            "pk_format": pk_format,
            "px_bytes": px_bytes,
            "py_bytes": py_bytes,
            "px": px_int,
            "py": py_int,
            "on_curve": on_curve,
            "hash160_pub": h160_pub,
            "hash160_comp": h160_comp,
            "addr_from_pub": addr_from_pub,
            "addr_from_comp": addr_from_comp,
        })

    nout, pos = read_varint(raw, pos)
    outputs = []
    for idx in range(nout):
        val_bytes = raw[pos : pos + 8]
        val_sats = int.from_bytes(val_bytes, "little")
        pos += 8
        plen, pos = read_varint(raw, pos)
        spk = raw[pos : pos + plen]
        pos += plen
        decoded_spk = decode_script_pubkey(spk)
        outputs.append({
            "index": idx,
            "value_bytes_le": val_bytes,
            "value_sats": val_sats,
            "value_btc": Decimal(val_sats) / Decimal(100_000_000),
            "script_pubkey": spk,
            "decoded": decoded_spk,
        })

    assert not segwit, "SegWit witness parsing not needed for legacy tx"
    locktime_bytes = raw[pos : pos + 4]
    locktime = int.from_bytes(locktime_bytes, "little")
    pos += 4
    assert pos == len(raw), f"Unconsumed bytes in {filename}: {pos} != {len(raw)}"

    txid_le = dsha256(raw)
    txid_be = txid_le[::-1]

    # Compute SIGHASH_ALL (z) assuming standard P2PKH prevout for 1GSMG1JC... and verify ECDSA
    prev_spk_half = bytes.fromhex("76a914" + gsmg_oracle.HASH160_HALF.hex() + "88ac")
    for idx, inp in enumerate(inputs):
        buf = bytearray(version_bytes)
        buf += encode_varint(len(inputs))
        for j, jinp in enumerate(inputs):
            buf += jinp["prevout_le"]
            buf += jinp["vout"].to_bytes(4, "little")
            if j == idx:
                buf += encode_varint(len(prev_spk_half)) + prev_spk_half
            else:
                buf += b"\x00"
            buf += jinp["sequence_bytes"]
        buf += encode_varint(len(outputs))
        for outp in outputs:
            buf += outp["value_bytes_le"]
            buf += encode_varint(len(outp["script_pubkey"])) + outp["script_pubkey"]
        buf += locktime_bytes
        buf += inp["sig"]["hashtype"].to_bytes(4, "little")
        z_bytes = dsha256(bytes(buf))
        z_int = int.from_bytes(z_bytes, "big")
        inp["z_bytes"] = z_bytes
        inp["z"] = z_int
        inp["ecdsa_valid"] = verify_ecdsa_sig(
            inp["px"], inp["py"], z_int, inp["sig"]["r"], inp["sig"]["s"]
        )

    return {
        "filename": filename,
        "raw": raw,
        "byte_len": len(raw),
        "version": version,
        "version_bytes": version_bytes,
        "segwit": segwit,
        "txid_le": txid_le,
        "txid_be": txid_be,
        "inputs": inputs,
        "outputs": outputs,
        "locktime": locktime,
        "locktime_bytes": locktime_bytes,
    }


def run_positive_controls() -> None:
    print("=== 1. CONTROLES POSITIVOS OBLIGATORIOS (gsmg_oracle.py + secp256k1) ===")
    ct_p2 = base64.b64decode("".join(open(os.path.join(BASE_DIR, "ct_phase2.txt"), "r").read().split()))
    pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2, md="sha256")
    assert res_p2 and res_p2["valido"] and res_p2["accepted"] and res_p2["tipo"] == "ASCII_TEXT"
    print(f"  [PASS] ct_phase2.txt -> tipo={res_p2['tipo']} racha={res_p2['racha']} modo={res_p2['modo']}")

    ct_p32 = base64.b64decode("".join(open(os.path.join(BASE_DIR, "ct_phase32.txt"), "r").read().split()))
    pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, pw_p32, md="sha256")
    assert res_p32 and res_p32["valido"] and res_p32["accepted"] and res_p32["tipo"] == "ASCII_TEXT"
    print(f"  [PASS] ct_phase32.txt -> tipo={res_p32['tipo']} racha={res_p32['racha']} modo={res_p32['modo']}")

    k_one = (1).to_bytes(32, "big")
    g_uncomp = b"\x04" + SECP_G.x().to_bytes(32, "big") + SECP_G.y().to_bytes(32, "big")
    g_comp = b"\x02" + SECP_G.x().to_bytes(32, "big")
    h_g_uncomp = gsmg_oracle.pubkey_to_hash160(g_uncomp)
    h_g_comp = gsmg_oracle.pubkey_to_hash160(g_comp)
    assert h_g_comp == bytes.fromhex("751e76e8199196d454941c45d1b3a323f1433bd6")
    assert h_g_uncomp == bytes.fromhex("91b24bf9f5288532960ac687abb035127b1d28a5")

    orig_half = gsmg_oracle.HASH160_HALF
    try:
        gsmg_oracle.HASH160_HALF = h_g_comp
        kat_buf = b"\xAA" * 11 + k_one + b"\xBB" * 21
        m_kat = gsmg_oracle.check_secp256k1_matches(kat_buf)
        assert m_kat is not None and m_kat["offset"] == 11
    finally:
        gsmg_oracle.HASH160_HALF = orig_half

    assert gsmg_oracle.check_secp256k1_matches(k_one) is None
    print("  [PASS] secp256k1 KAT (d=1 -> G, pubkey_to_hash160, check_secp256k1_matches offset=11)")


def print_tx_forensic_report(txs: list[dict]) -> None:
    print("\n=== 2. PARSEO FORENSE MANUAL 100% OFFLINE (gsmg_tx1.hex & gsmg_tx2.hex) ===")
    all_rs = []
    all_addrs = set()
    for tx in txs:
        print(f"\n--- {tx['filename']} ({tx['byte_len']} bytes) ---")
        print(f"  version       : {tx['version']} (hex LE: {tx['version_bytes'].hex()})")
        print(f"  segwit        : {tx['segwit']}")
        print(f"  txid (BE)     : {tx['txid_be'].hex()}")
        print(f"  txid (LE raw) : {tx['txid_le'].hex()}")
        print(f"  locktime      : {tx['locktime']} (hex LE: {tx['locktime_bytes'].hex()} | hex BE: {tx['locktime_bytes'][::-1].hex()})")
        print(f"  num_inputs    : {len(tx['inputs'])}")
        for inp in tx["inputs"]:
            print(f"    [in{inp['index']}] prevout_be  : {inp['prevout_be'].hex()}:{inp['vout']}")
            print(f"          prevout_le  : {inp['prevout_le'].hex()}:{inp['vout']}")
            print(f"          sequence    : {inp['sequence']} (hex LE: {inp['sequence_bytes'].hex()})")
            print(f"          scriptSig   : {len(inp['script_sig'])} B")
            print(f"          sig DER     : r={inp['sig']['r']:064x}")
            print(f"                        s={inp['sig']['s']:064x} (hashtype=0x{inp['sig']['hashtype']:02x}, low_s={inp['sig']['low_s']})")
            print(f"          sighash z   : {inp['z']:064x} | ecdsa_valid={inp['ecdsa_valid']}")
            print(f"          pubkey      : {inp['pk_format']} (prefix=0x{inp['pubkey_raw'][0]:02x}, len={len(inp['pubkey_raw'])}B)")
            print(f"          PX (32B)    : {inp['px_bytes'].hex()}")
            print(f"          PY (32B)    : {inp['py_bytes'].hex()}")
            print(f"          on_curve    : {inp['on_curve']}")
            print(f"          h160(uncomp): {inp['hash160_pub'].hex()} -> {inp['addr_from_pub']} (matches 1GSMG1: {inp['hash160_pub'] == gsmg_oracle.HASH160_HALF})")
            print(f"          pub_comp33B : {inp['pubkey_comp'].hex()}")
            print(f"          h160(comp)  : {inp['hash160_comp'].hex()} -> {inp['addr_from_comp']}")
            all_rs.append((tx["filename"], inp["index"], inp["sig"]["r"], inp["sig"]["s"]))

        total_out = sum(o["value_sats"] for o in tx["outputs"])
        print(f"  num_outputs   : {len(tx['outputs'])} (total out = {total_out} sats = {Decimal(total_out)/Decimal(1e8):.8f} BTC)")
        op_returns = []
        for outp in tx["outputs"]:
            d = outp["decoded"]
            if d["address"]:
                all_addrs.add(d["address"])
            if d["type"] == "OP_RETURN":
                op_returns.append(d)
            print(f"    [out{outp['index']}] value      : {outp['value_sats']} sats ({outp['value_btc']:.8f} BTC) | LE: {outp['value_bytes_le'].hex()}")
            print(f"           scriptPK   : {outp['script_pubkey'].hex()} ({d['type']})")
            print(f"           destino    : {d['address']} (hash160={d.get('hash160')})")
        print(f"  OP_RETURN present : {len(op_returns) > 0} (count={len(op_returns)})")

    r_vals = [x[2] for x in all_rs]
    print("\n--- Verificación global de direcciones y nonces ---")
    print(f"  Direcciones únicas en outputs : {sorted(all_addrs)}")
    print(f"  ¿Existe 3.ª dirección o OP_RETURN? : {len(all_addrs - {ADDR_HALF, ADDR_BETTERHALF}) > 0}")
    print(f"  Total firmas (r,s) extraídas : {len(all_rs)} | r distintos: {len(set(r_vals))}/{len(r_vals)}")
    print(f"  Link tx1 -> tx2: tx2.in0 gasta tx1.out0 ({txs[1]['inputs'][0]['prevout_be'] == txs[0]['txid_be']}, vout={txs[1]['inputs'][0]['vout']})")


def add_binary_variants(
    passphrases: set[bytes],
    raw_32b: set[bytes],
    aes_keys_32b: dict[bytes, str],
    label: str,
    data: bytes,
    include_reversed_hex: bool = True,
) -> None:
    """Register direct, byte-reversed, hex, hex-reversed, and sha256 variants."""
    rev_b = data[::-1]
    passphrases.add(data)
    passphrases.add(rev_b)

    h_low = data.hex()
    h_upp = h_low.upper()
    h_rev_b = rev_b.hex()
    passphrases.add(h_low.encode("ascii"))
    passphrases.add(h_upp.encode("ascii"))
    passphrases.add(h_rev_b.encode("ascii"))
    passphrases.add(h_rev_b.upper().encode("ascii"))

    if include_reversed_hex:
        passphrases.add(h_low[::-1].encode("ascii"))
        passphrases.add(h_upp[::-1].encode("ascii"))

    for sub_lbl, base_item in (
        ("raw", data),
        ("rev_b", rev_b),
        ("hex", h_low.encode("ascii")),
        ("HEX", h_upp.encode("ascii")),
    ):
        d1 = sha256(base_item)
        d2 = sha256(d1)
        passphrases.add(d1)
        passphrases.add(d1.hex().encode("ascii"))
        passphrases.add(d1.hex().upper().encode("ascii"))
        passphrases.add(d2.hex().encode("ascii"))
        raw_32b.add(d1)
        raw_32b.add(d1[::-1])
        raw_32b.add(d2)
        if sub_lbl in ("raw", "rev_b", "hex"):
            aes_keys_32b.setdefault(d1, f"sha256({label}:{sub_lbl})")

    if len(data) == 32:
        raw_32b.add(data)
        raw_32b.add(rev_b)
        aes_keys_32b.setdefault(data, f"raw({label})")
        aes_keys_32b.setdefault(rev_b, f"rev({label})")


def add_str_variants(
    passphrases: set[bytes],
    raw_32b: set[bytes],
    aes_keys_32b: dict[bytes, str],
    label: str,
    s: str,
    all_cases: bool = False,
    register_aes_k: bool = False,
) -> None:
    variants = [s, s[::-1]]
    if all_cases:
        variants.extend([s.lower(), s.upper(), s.lower()[::-1], s.upper()[::-1]])
    for sv in dict.fromkeys(variants):
        b = sv.encode("utf-8")
        passphrases.add(b)
        d1 = sha256(b)
        passphrases.add(d1.hex().encode("ascii"))
        raw_32b.add(d1)
        raw_32b.add(d1[::-1])
        if all_cases:
            passphrases.add(d1)
            passphrases.add(d1.hex().upper().encode("ascii"))
        if register_aes_k:
            aes_keys_32b.setdefault(d1, f"sha256({label})")


def main() -> None:
    t0 = time.time()
    run_positive_controls()

    tx1 = parse_raw_tx("gsmg_tx1.hex")
    tx2 = parse_raw_tx("gsmg_tx2.hex")
    print_tx_forensic_report([tx1, tx2])

    # Load ONLY the 3 allowed oracle targets (NO ct_urlblob.txt)
    targets = {}
    for fn in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"):
        raw_b64 = open(os.path.join(BASE_DIR, fn), "rb").read()
        targets[fn] = base64.b64decode(b"".join(raw_b64.split()))
    print(f"\n=== 3. CONSTRUCCIÓN DE CANDIDATOS Y PRUEBAS EN ORÁCULOS ({list(targets.keys())}) ===")

    passphrases: set[bytes] = set()
    raw_32b: set[bytes] = set()
    aes_keys_32b: dict[bytes, str] = {}
    secp_buffers: list[tuple[str, bytes]] = []

    px_b = tx1["inputs"][0]["px_bytes"]
    py_b = tx1["inputs"][0]["py_bytes"]
    pub_uncomp = tx1["inputs"][0]["pubkey_raw"]
    pub_comp = tx1["inputs"][0]["pubkey_comp"]

    # Group A: Public key, PX, PY, txids, prevouts, r/s pairs, locktimes
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "PX", px_b)
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "PY", py_b)
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "PX||PY", px_b + py_b)
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "PY||PX", py_b + px_b)
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "pub_comp", pub_comp)
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "pub_uncomp", pub_uncomp)
    secp_buffers.extend([
        ("PX||PY", px_b + py_b),
        ("PY||PX", py_b + px_b),
        ("pub_uncomp", pub_uncomp),
        ("pub_comp", pub_comp),
    ])

    px_int = int.from_bytes(px_b, "big")
    py_int = int.from_bytes(py_b, "big")
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "PX^PY", bytes(a ^ b for a, b in zip(px_b, py_b)))
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "(PX+PY)%2^256", ((px_int + py_int) % (1 << 256)).to_bytes(32, "big"))
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "(PX-PY)%2^256", ((px_int - py_int) % (1 << 256)).to_bytes(32, "big"))
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "(PX+PY)%n", ((px_int + py_int) % SECP_N).to_bytes(32, "big"))

    # TxIDs
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "tx1_txid_BE", tx1["txid_be"])
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "tx2_txid_BE", tx2["txid_be"])
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "tx1||tx2_BE", tx1["txid_be"] + tx2["txid_be"])
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "tx2||tx1_BE", tx2["txid_be"] + tx1["txid_be"])
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "tx1^tx2", bytes(a ^ b for a, b in zip(tx1["txid_be"], tx2["txid_be"])))
    t1_i = int.from_bytes(tx1["txid_be"], "big")
    t2_i = int.from_bytes(tx2["txid_be"], "big")
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "(tx1+tx2)%2^256", ((t1_i + t2_i) % (1 << 256)).to_bytes(32, "big"))
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "(tx1-tx2)%2^256", ((t1_i - t2_i) % (1 << 256)).to_bytes(32, "big"))
    secp_buffers.append(("tx1||tx2", tx1["txid_be"] + tx2["txid_be"]))

    # Prevout txids and (r, s) signature pairs
    all_r_bytes = []
    all_s_bytes = []
    for tx in (tx1, tx2):
        passphrases.add(tx["raw"])
        passphrases.add(sha256(tx["raw"]))
        passphrases.add(sha256(tx["raw"]).hex().encode("ascii"))
        for inp in tx["inputs"]:
            tag = f"{tx['filename']}.in{inp['index']}"
            add_binary_variants(passphrases, raw_32b, aes_keys_32b, f"{tag}.prev", inp["prevout_be"])
            rb = inp["sig"]["r_bytes_32"]
            sb = inp["sig"]["s_bytes_32"]
            all_r_bytes.append(rb)
            all_s_bytes.append(sb)
            add_binary_variants(passphrases, raw_32b, aes_keys_32b, f"{tag}.r", rb)
            add_binary_variants(passphrases, raw_32b, aes_keys_32b, f"{tag}.s", sb)
            add_binary_variants(passphrases, raw_32b, aes_keys_32b, f"{tag}.r||s", rb + sb, include_reversed_hex=False)
            add_binary_variants(passphrases, raw_32b, aes_keys_32b, f"{tag}.r^s", bytes(a ^ b for a, b in zip(rb, sb)), include_reversed_hex=False)
            secp_buffers.append((f"{tag}.r||s", rb + sb))

    xor_all_r = all_r_bytes[0]
    xor_all_s = all_s_bytes[0]
    for rb, sb in zip(all_r_bytes[1:], all_s_bytes[1:]):
        xor_all_r = bytes(a ^ b for a, b in zip(xor_all_r, rb))
        xor_all_s = bytes(a ^ b for a, b in zip(xor_all_s, sb))
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "xor_all_r", xor_all_r)
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "xor_all_s", xor_all_s)
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "xor_all_r^s", bytes(a ^ b for a, b in zip(xor_all_r, xor_all_s)))

    for lt_str in (str(tx1["locktime"]), str(tx2["locktime"]), f"{tx1['locktime']}{tx2['locktime']}", f"{tx2['locktime']}{tx1['locktime']}"):
        add_str_variants(passphrases, raw_32b, aes_keys_32b, f"locktime_{lt_str}", lt_str, all_cases=True)

    # Group B: Addresses, hash160s, XOR/ADD/SUB and reversed forms
    h1 = gsmg_oracle.HASH160_HALF
    h2 = gsmg_oracle.HASH160_LUCY
    add_str_variants(passphrases, raw_32b, aes_keys_32b, "ADDR_HALF", ADDR_HALF, all_cases=True, register_aes_k=True)
    add_str_variants(passphrases, raw_32b, aes_keys_32b, "ADDR_BETTERHALF", ADDR_BETTERHALF, all_cases=True, register_aes_k=True)
    for sep in ("", " ", "_", "-"):
        add_str_variants(passphrases, raw_32b, aes_keys_32b, "A1+A2", f"{ADDR_HALF}{sep}{ADDR_BETTERHALF}", register_aes_k=(sep == ""))
        add_str_variants(passphrases, raw_32b, aes_keys_32b, "A2+A1", f"{ADDR_BETTERHALF}{sep}{ADDR_HALF}", register_aes_k=(sep == ""))
        add_str_variants(passphrases, raw_32b, aes_keys_32b, "revA1+revA2", f"{ADDR_HALF[::-1]}{sep}{ADDR_BETTERHALF[::-1]}")

    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "h160_half", h1)
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "h160_lucy", h2)
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "h1||h2", h1 + h2)
    add_binary_variants(passphrases, raw_32b, aes_keys_32b, "h2||h1", h2 + h1)
    secp_buffers.extend([("h1||h2", h1 + h2), ("h2||h1", h2 + h1)])

    h_xor = bytes(a ^ b for a, b in zip(h1, h2))
    h_add_b = bytes((a + b) % 256 for a, b in zip(h1, h2))
    h_sub12_b = bytes((a - b) % 256 for a, b in zip(h1, h2))
    h_sub21_b = bytes((b - a) % 256 for a, b in zip(h1, h2))
    h1_i, h2_i = int.from_bytes(h1, "big"), int.from_bytes(h2, "big")
    h_add_i = ((h1_i + h2_i) % (1 << 160)).to_bytes(20, "big")
    h_sub12_i = ((h1_i - h2_i) % (1 << 160)).to_bytes(20, "big")
    h_sub21_i = ((h2_i - h1_i) % (1 << 160)).to_bytes(20, "big")

    for lbl, hval in [
        ("h160_xor", h_xor),
        ("h160_add_byte", h_add_b),
        ("h160_sub12_byte", h_sub12_b),
        ("h160_sub21_byte", h_sub21_b),
        ("h160_add_int", h_add_i),
        ("h160_sub12_int", h_sub12_i),
        ("h160_sub21_int", h_sub21_i),
    ]:
        add_binary_variants(passphrases, raw_32b, aes_keys_32b, lbl, hval)

    # Group C: Half + BetterHalf + Satoshis + M91 / M91[::-1] + thispassword / enter
    sat_tokens = [
        str(tx1["outputs"][0]["value_sats"]),  # 249815966
        str(tx1["outputs"][1]["value_sats"]),  # 250000000
        str(tx2["outputs"][0]["value_sats"]),  # 125000000
        str(tx2["outputs"][1]["value_sats"]),  # 125324300
        "375000000", "500000000", "2.5", "1.25", "3.75",
        "2.49815966", "1.25324300",
    ]
    half_tokens = [
        "Half", "half", "HALF", "BetterHalf", "betterhalf", "BETTERHALF",
        "Better Half", "better half", "HalfBetterHalf", "halfbetterhalf",
        "HalfAndBetterHalf", "halfandbetterhalf", "HALFANDBETTERHALF",
        "Half and Better Half", "half and better half",
    ]
    m91_tokens = [M91, M91.lower(), M91[::-1], M91.lower()[::-1]]
    gate_tokens = ["thispassword", "enter", "enterthispassword", "thispasswordenter"]

    for t in half_tokens + sat_tokens + m91_tokens:
        add_str_variants(passphrases, raw_32b, aes_keys_32b, "tok", t, all_cases=True, register_aes_k=(t in m91_tokens or t in ("HalfAndBetterHalf", "halfandbetterhalf")))

    for ht in ("Half", "half", "BetterHalf", "betterhalf", "halfandbetterhalf", "HalfBetterHalf"):
        for st in sat_tokens[:7]:
            for sep in ("", "_", " "):
                add_str_variants(passphrases, raw_32b, aes_keys_32b, "hs", f"{ht}{sep}{st}")
                add_str_variants(passphrases, raw_32b, aes_keys_32b, "sh", f"{st}{sep}{ht}")

    for m91t in m91_tokens:
        for gt in gate_tokens:
            for sep in ("", " ", "_"):
                add_str_variants(passphrases, raw_32b, aes_keys_32b, "m91_gate", f"{m91t}{sep}{gt}", register_aes_k=(sep == ""))
                add_str_variants(passphrases, raw_32b, aes_keys_32b, "gate_m91", f"{gt}{sep}{m91t}", register_aes_k=(sep == ""))
        for st in sat_tokens[:6]:
            for sep in ("", " "):
                add_str_variants(passphrases, raw_32b, aes_keys_32b, "m91_sat", f"{m91t}{sep}{st}")
                add_str_variants(passphrases, raw_32b, aes_keys_32b, "sat_m91", f"{st}{sep}{m91t}")
        for addr in (ADDR_HALF, ADDR_BETTERHALF, ADDR_HALF + ADDR_BETTERHALF):
            for sep in ("", " "):
                add_str_variants(passphrases, raw_32b, aes_keys_32b, "m91_addr", f"{m91t}{sep}{addr}")
                add_str_variants(passphrases, raw_32b, aes_keys_32b, "addr_m91", f"{addr}{sep}{m91t}")

    for ht in ("half", "betterhalf", "halfandbetterhalf", "HalfBetterHalf"):
        for gt in ("thispassword", "enter", "thispasswordenter"):
            for sep in ("", " "):
                add_str_variants(passphrases, raw_32b, aes_keys_32b, "ht_gt", f"{ht}{sep}{gt}")
                add_str_variants(passphrases, raw_32b, aes_keys_32b, "gt_ht", f"{gt}{sep}{ht}")
                for st in ("250000000", "125000000", "249815966", "125324300"):
                    add_str_variants(passphrases, raw_32b, aes_keys_32b, "ht_st_gt", f"{ht}{sep}{st}{sep}{gt}")
                    add_str_variants(passphrases, raw_32b, aes_keys_32b, "gt_ht_st", f"{gt}{sep}{ht}{sep}{st}")

    for ybp in ("479484", "2347", "yellowblueprimes"):
        for yy in (
            "halfandbetterhalf", "HalfAndBetterHalf", "betterhalf",
            ADDR_HALF, ADDR_BETTERHALF, h_xor.hex(), px_b.hex(), py_b.hex(),
            tx1["txid_be"].hex(), tx2["txid_be"].hex(), "250000000", "125000000",
            M91, M91[::-1]
        ):
            for sep in ("", " "):
                add_str_variants(passphrases, raw_32b, aes_keys_32b, "cosmic_4", sep.join([ybp, "matrixsumlist", "lastwordsbeforearchichoice", yy]))

    print(f"  Passphrases únicas (OpenSSL KDF) : {len(passphrases)}")
    print(f"  Claves binarias 32B (-K directo) : {len(aes_keys_32b)}")
    print(f"  Claves 32B candidatas SECP256K1  : {len(raw_32b)}")
    print(f"  Buffers multi-bloque SECP256K1   : {len(secp_buffers)}")

    # Evaluate SECP256K1
    secp_checks = 0
    secp_hits = []
    for k32 in raw_32b:
        secp_checks += 1
        hit = gsmg_oracle.check_secp256k1_matches(k32)
        if hit:
            secp_hits.append(("32B_key", k32.hex(), hit))
    for lbl, buf in secp_buffers:
        secp_checks += max(0, len(buf) - 31)
        hit = gsmg_oracle.check_secp256k1_matches(buf)
        if hit:
            secp_hits.append((lbl, buf.hex()[:32], hit))
    print(f"  [SECP256K1] {secp_checks} evaluaciones completadas en {time.time()-t0:.1f}s -> Hits: {len(secp_hits)}")

    # Evaluate OpenSSL KDF against the 3 allowed targets
    aes_kdf_checks = 0
    aes_hits = []
    for tname, ct_raw in targets.items():
        t_start = time.time()
        for pw in passphrases:
            for md in ("sha256", "md5"):
                aes_kdf_checks += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    aes_hits.append(("KDF", tname, md, pw[:60], res))
        print(f"  [KDF] {tname} completado ({len(passphrases)*2} evals en {time.time()-t_start:.1f}s)")

    # Evaluate direct -K binary AES-256-CBC keys with candidate IVs
    aes_direct_checks = 0
    t_dir = time.time()
    for tname, ct_raw in targets.items():
        salt = ct_raw[8:16]
        ct_enc = ct_raw[16:]
        ivs = [
            ("zero16", b"\x00" * 16),
            ("salt_pad0", salt + b"\x00" * 8),
            ("md5_salt", hashlib.md5(salt).digest()),
            ("sha256_salt16", sha256(salt)[:16]),
            ("px_hi16", px_b[:16]),
            ("py_hi16", py_b[:16]),
        ]
        for k32, klbl in aes_keys_32b.items():
            for iv_lbl, iv16 in ivs:
                aes_direct_checks += 1
                pt_nopad = gsmg_oracle.decrypt_aes_cbc_key_iv(ct_enc, k32, iv16)
                res = gsmg_oracle.evaluate_plaintext(pt_nopad)
                if res is not None:
                    aes_hits.append((f"DIRECT_K({iv_lbl})", tname, klbl, k32.hex()[:24], res))
    print(f"  [DIRECT_K] {aes_direct_checks} evaluaciones completadas en {time.time()-t_dir:.1f}s")

    print("\n=== 4. RESUMEN DE CONTEOS Y HALLAZGOS DEL ORÁCULO ===")
    print(f"  Pruebas SECP256K1 (ventanas 32B)     : {secp_checks} | Hits: {len(secp_hits)}")
    print(f"  Pruebas AES OpenSSL KDF (sha256+md5) : {aes_kdf_checks} | Hits: {sum(1 for h in aes_hits if h[0]=='KDF')}")
    print(f"  Pruebas AES clave binaria -K directa : {aes_direct_checks} | Hits: {sum(1 for h in aes_hits if h[0].startswith('DIRECT_K'))}")
    print(f"  Total pruebas AES                    : {aes_kdf_checks + aes_direct_checks} | Hits totales: {len(aes_hits)}")
    print(f"  Tiempo total                         : {time.time()-t0:.1f}s")

    for h in secp_hits:
        print(f"  [SECP256K1 HIT] {h}")
    for mode, tname, md_or_lbl, pw_preview, res in aes_hits:
        tipo = res.get("tipo")
        modo = res.get("modo")
        pt = res.get("pt", b"")
        r_asc = gsmg_oracle.racha_imprimible(pt)
        ent = gsmg_oracle.entropia_shannon(pt)
        print(f"  [ORACLE HIT] {mode} | target={tname} | {md_or_lbl} | tipo={tipo} | modo={modo} | racha={r_asc} | ent={ent:.3f} | key={pw_preview!r} | pt[:48]={pt[:48]!r}")


if __name__ == "__main__":
    main()
