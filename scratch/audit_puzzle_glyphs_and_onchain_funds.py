#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_puzzle_glyphs_and_onchain_funds.py
Paso 1 del Plan Revisado:
1. Validacion matematica y estadistica de los glifos visuales (5, 2, 4, 0) señalados en puzzle.png:
   - Mapeo exacto celda a celda en la grilla 14x14 contra los 192 bits de 'gsmg.io/theseedisplanted'.
   - Control nulo de 10.000 URLs aleatorias gsmg.io/[a-z]{16} en la misma espiral CCW.
   - Analisis de componentes conexas (4-conexas y 8-conexas) y coordenadas de los dos '4' gemelos.
2. Forense 100% offline de gsmg_tx1.hex y gsmg_tx2.hex (Half, Better Half y Funds to Live):
   - Extraccion completa de txid, prevout_txid, vout, firmas DER (r, s), pubkey P=(PX, PY), locktime y outputs.
3. Evaluacion en multiproceso en gsmg_oracle.py contra ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt y secp256k1.
"""

import base64
import hashlib
import json
import os
import random
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor
import time

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

import gsmg_oracle
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

B58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def base58check_encode(version: int, payload: bytes) -> str:
    data = bytes([version]) + payload
    chk = hashlib.sha256(hashlib.sha256(data).digest()).digest()[:4]
    raw = data + chk
    num = int.from_bytes(raw, "big")
    out = []
    while num > 0:
        num, rem = divmod(num, 58)
        out.append(B58_ALPHABET[rem])
    lz = len(raw) - len(raw.lstrip(b"\x00"))
    return ("1" * lz) + "".join(reversed(out))


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        return base64.b64decode(b"".join(f.read().split()))


def load_matrix():
    with open(os.path.join(BASE_DIR, "hj_content_matrix.js"), "r", encoding="utf-8") as f:
        txt = f.read()
    return json.loads(txt[txt.find("{"):txt.rfind("}") + 1])


def verify_positive_controls():
    print("=" * 78)
    print("0. CONTROLES POSITIVOS OBLIGATORIOS (gsmg_oracle.py + secp256k1)")
    print("=" * 78)
    ct_p2 = load_ct("ct_phase2.txt")
    pw_p2 = hashlib.sha256(b"causality").hexdigest().encode()
    r2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2)
    assert r2 and r2["valido"] and r2["accepted"] and r2["tipo"] == "ASCII_TEXT" and r2["racha"] >= 600
    print(f"  [PASS] ct_phase2.txt: {r2['tipo']} racha={r2['racha']}")

    ct_p32 = load_ct("ct_phase32.txt")
    pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode()
    r32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, pw_p32)
    assert r32 and r32["valido"] and r32["accepted"] and r32["tipo"] == "ASCII_TEXT" and r32["racha"] >= 400
    print(f"  [PASS] ct_phase32.txt: {r32['tipo']} racha={r32['racha']}")

    # Control secp256k1: G (k=1)
    k1 = (1).to_bytes(32, "big")
    import ecdsa
    sk = ecdsa.SigningKey.from_secret_exponent(1, curve=ecdsa.SECP256k1)
    vk = sk.verifying_key
    x = vk.pubkey.point.x()
    y = vk.pubkey.point.y()
    h160_c = gsmg_oracle.pubkey_to_hash160((b"\x02" if y % 2 == 0 else b"\x03") + x.to_bytes(32, "big"))
    assert h160_c.hex() == "751e76e8199196d454941c45d1b3a323f1433bd6"
    assert gsmg_oracle.check_secp256k1_matches(b"\x00" * 64) is None
    print(f"  [PASS] secp256k1 k=1 -> {h160_c.hex()}")

    # Control positivo AES-256-CBC sintetico
    salt_s = b"12345678"
    pw_s = b"control_positivo_sintetico_gsmg"
    k_s, iv_s = gsmg_oracle.openssl_kdf(pw_s, salt_s, md="sha256")
    pt_s = b"CONTROL_POSITIVO_DE_VERIFICACION_DEL_ORACULO_GSMG" + bytes([15] * 15)
    enc = Cipher(algorithms.AES(k_s), modes.CBC(iv_s), backend=default_backend()).encryptor()
    blob_s = b"Salted__" + salt_s + enc.update(pt_s) + enc.finalize()
    r_s = gsmg_oracle.evaluar_candidato_aes(blob_s, pw_s, md="sha256")
    assert r_s and r_s["accepted"] and r_s["tipo"] == "ASCII_TEXT"
    print("  [PASS] Control AES-256-CBC sintetico OK")


# ==============================================================================
# 1. AUDITORIA DE LOS GLIFOS VISUALES EN puzzle.png
# ==============================================================================
def analyze_puzzle_glyphs():
    print("\n" + "=" * 78)
    print("1. AUDITORIA EXACTA DE LOS NUMEROS SENALADOS EN puzzle.png (14x14)")
    print("=" * 78)
    m = load_matrix()
    grid = m["grid"]
    blue = set(map(tuple, m["blue"]))
    yellow = set(map(tuple, m["yellow"]))
    fefefe = set(map(tuple, m["fefefe"]))
    spiral = list(map(tuple, m["spiral"]))
    url = m["decoded"]

    spiral_idx = {pos: i for i, pos in enumerate(spiral)}

    # Verificar que los 192 bits de spiral[:192] reproducen exactamente url
    bits_192 = "".join(str(grid[r][c]) for r, c in spiral[:192])
    dec_url = "".join(chr(int(bits_192[i:i + 8], 2)) for i in range(0, 192, 8))
    assert dec_url == url, f"Esperado {url}, obtenido {dec_url}"
    print(f"  Verificado: spiral[:192] -> '{dec_url}' (exacto, 0 grados de libertad en esas 192 celdas)")

    print("\n  Mapa visual de colores (W=blanco, .=negro, B=azul, Y=amarillo, X=#FEFEFE):")
    for r in range(14):
        row_ch = []
        for c in range(14):
            if (r, c) in blue:
                row_ch.append("B")
            elif (r, c) in yellow:
                row_ch.append("Y")
            elif (r, c) in fefefe:
                row_ch.append("X")
            elif grid[r][c] == 1:
                row_ch.append(".")
            else:
                row_ch.append("W")
        print(f"    r{r:02d}: " + " ".join(row_ch))

    def describe_cell(r, c):
        idx = spiral_idx[(r, c)]
        col = "AZUL" if (r, c) in blue else ("AMARILLO" if (r, c) in yellow else ("#FEFEFE" if (r, c) in fefefe else ("NEGRO" if grid[r][c] == 1 else "BLANCO")))
        if idx >= 192:
            return f"({r},{c}) {col} val={grid[r][c]} spiral={idx} [NUCLEO CONEJO 2x2]"
        ch_idx = idx // 8
        bit_pos = idx % 8  # 0=MSB .. 7=LSB
        return f"({r},{c}) {col:8s} val={grid[r][c]} spiral={idx:3d} -> url[{ch_idx:2d}]='{url[ch_idx]}' bit#{bit_pos} (MSB=0,LSB=7)"

    # Patron exacto del '4' gemelo 3x3:
    # fila+0: W, B, W  (0, 1, 0)
    # fila+1: W, W, W  (0, 0, 0)
    # fila+2: ., ., W  (1, 1, 0)
    matches_4_grid = []
    matches_4_white_azul = []
    for r in range(12):
        for c in range(12):
            sub = [grid[r + dr][c + dc] for dr in range(3) for dc in range(3)]
            if sub == [0, 1, 0, 0, 0, 0, 1, 1, 0]:
                matches_4_grid.append((r, c))
                if (r, c + 1) in blue:
                    matches_4_white_azul.append((r, c))
    print(f"\n  Ocurrencias del patron 3x3 '4' [0,1,0 / 0,0,0 / 1,1,0]: {matches_4_grid}")
    print(f"  De ellas con el centro superior (r,c+1) AZUL: {matches_4_white_azul}")

    # Cuadrados 2x2 todo blanco (0)
    sq2_white = []
    for r in range(13):
        for c in range(13):
            if all(grid[r + dr][c + dc] == 0 for dr in range(2) for dc in range(2)):
                sq2_white.append((r, c))
    print(f"  Ocurrencias de bloque 2x2 blanco (valor=0): {len(sq2_white)} -> {sq2_white}")

    # Detalle de las regiones anotadas en la imagen del usuario:
    regions = {
        "0_izq (5..6, 1..2)": [(5, 1), (5, 2), (6, 1), (6, 2)],
        "0_inf (10..11, 4..5)": [(10, 4), (10, 5), (11, 4), (11, 5)],
        "4_izq (3..5, 3..5)": [(r, c) for r in range(3, 6) for c in range(3, 6)],
        "4_cen (2..4, 6..8)": [(r, c) for r in range(2, 5) for c in range(6, 9)],
        "5_2_der (0..5, 9..12)": [(r, c) for r in range(0, 6) for c in range(9, 13)],
    }
    print("\n  Mapeo de las regiones anotadas hacia los bits de 'gsmg.io/theseedisplanted':")
    for rname, cells in regions.items():
        print(f"  -- {rname} --")
        for r, c in cells:
            if rname.startswith("5_2") and grid[r][c] == 1 and (r, c) not in blue:
                continue
            print("    " + describe_cell(r, c))

    # Analisis de componentes conexas (4-conexas y 8-conexas) blancas (val=0) y negras (val=1)
    def comp_sizes(target_val, eight_conn=False):
        seen = set()
        sizes = []
        dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        if eight_conn:
            dirs += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        for r in range(14):
            for c in range(14):
                if grid[r][c] == target_val and (r, c) not in seen:
                    q = deque([(r, c)])
                    seen.add((r, c))
                    cells = []
                    while q:
                        cr, cc = q.popleft()
                        cells.append((cr, cc))
                        for dr, dc in dirs:
                            nr, nc = cr + dr, cc + dc
                            if 0 <= nr < 14 and 0 <= nc < 14 and (nr, nc) not in seen and grid[nr][nc] == target_val:
                                seen.add((nr, nc))
                                q.append((nr, nc))
                    sizes.append((len(cells), sorted(cells)))
        sizes.sort(reverse=True)
        return sizes

    w4 = comp_sizes(0, False)
    b4 = comp_sizes(1, False)
    print("\n  Componentes 4-conexas BLANCAS/AMARILLAS (val=0):", [s[0] for s in w4])
    print("  Componentes 4-conexas NEGRAS/AZULES (val=1):   ", [s[0] for s in b4])

    # Control nulo de 10.000 URLs aleatorias gsmg.io/[a-z]{16} en la misma espiral CCW
    rng = random.Random(20261126)
    n_trials = 10000
    n_ge_2_pat4 = 0
    n_ge_1_pat4 = 0
    sq2_counts = []
    # Tambien nulo completamente uniforme con densidad 95/196 de ceros
    n_ge_2_pat4_unif = 0

    spiral_192 = spiral[:192]
    prefix_bits = "".join(f"{ord(ch):08b}" for ch in "gsmg.io/")
    core_cells = [(6, 6), (7, 6), (7, 7), (6, 7)]

    for _ in range(n_trials):
        rand_letters = "".join(chr(rng.randint(97, 122)) for _ in range(16))
        full_bits = prefix_bits + "".join(f"{ord(ch):08b}" for ch in rand_letters)
        g = [[0] * 14 for _ in range(14)]
        for idx, (rr, cc) in enumerate(spiral_192):
            g[rr][cc] = int(full_bits[idx])
        # nucleo blanco (0)
        for rr, cc in core_cells:
            g[rr][cc] = 0

        c4 = 0
        c2 = 0
        for rr in range(13):
            for cc in range(13):
                if g[rr][cc] == 0 and g[rr][cc + 1] == 0 and g[rr + 1][cc] == 0 and g[rr + 1][cc + 1] == 0:
                    c2 += 1
                if rr < 12 and cc < 12:
                    if (g[rr][cc] == 0 and g[rr][cc + 1] == 1 and g[rr][cc + 2] == 0 and
                        g[rr + 1][cc] == 0 and g[rr + 1][cc + 1] == 0 and g[rr + 1][cc + 2] == 0 and
                        g[rr + 2][cc] == 1 and g[rr + 2][cc + 1] == 1 and g[rr + 2][cc + 2] == 0):
                        c4 += 1
        sq2_counts.append(c2)
        if c4 >= 1:
            n_ge_1_pat4 += 1
        if c4 >= 2:
            n_ge_2_pat4 += 1

        # Nulo uniforme 101 unos / 95 ceros
        cells_u = [1] * 101 + [0] * 95
        rng.shuffle(cells_u)
        gu = [cells_u[i * 14:(i + 1) * 14] for i in range(14)]
        c4u = 0
        for rr in range(12):
            for cc in range(12):
                if (gu[rr][cc] == 0 and gu[rr][cc + 1] == 1 and gu[rr][cc + 2] == 0 and
                    gu[rr + 1][cc] == 0 and gu[rr + 1][cc + 1] == 0 and gu[rr + 1][cc + 2] == 0 and
                    gu[rr + 2][cc] == 1 and gu[rr + 2][cc + 1] == 1 and gu[rr + 2][cc + 2] == 0):
                    c4u += 1
        if c4u >= 2:
            n_ge_2_pat4_unif += 1

    mean_sq2 = sum(sq2_counts) / n_trials
    p_ge_sq2 = sum(1 for x in sq2_counts if x >= len(sq2_white)) / n_trials
    print("\n  [CONTROL NULO 10.000 URLs gsmg.io/[a-z]{16}]")
    print(f"    Bloques 2x2 blancos observados: {len(sq2_white)} | Media nula={mean_sq2:.2f} | P(>= {len(sq2_white)})={p_ge_sq2:.4f}")
    print(f"    Patron 3x3 '4' [0,1,0/0,0,0/1,1,0]: P(>=1)={n_ge_1_pat4/n_trials:.4f} | P(>=2)={n_ge_2_pat4/n_trials:.4f}")
    print(f"    Patron 3x3 '4' en nulo uniforme (101/95): P(>=2)={n_ge_2_pat4_unif/n_trials:.4f}")

    # Generar candidatos desde los glifos visuales 5 2 4 0
    glyph_cands = set()
    base_nums = [
        "5240", "0425", "042452", "0424520", "5244200", "5242400", "024425", "2540",
        "044520", "024452", "445200", "52400", "042520", "044250", "424520", "5420",
        "0524", "4025", "2450", "5204", "4250", "0254", "0452",
        "3427", "2734", "(3,4)(2,7)", "(2,7)(3,4)", "3,4,2,7", "2,7,3,4",
        "".join(map(str, [s[0] for s in w4])),
        "".join(map(str, [s[0] for s in b4])),
    ]
    for bn in base_nums:
        glyph_cands.add(bn)
        glyph_cands.add(bn[::-1])

    # Combinaciones con anclas de SalPhaseIon / Cosmic
    ybp_variants = ["23711131723", "519", "159", "915", "24"]
    msl = "6108766549978798108108736759668"
    lw_list = ["lastwordsbeforearchichoice", "ciaobellao", "yourselfself", "theone"]
    for bn in base_nums[:16]:
        for lw in lw_list:
            for sep in ["", " "]:
                glyph_cands.add(f"{bn}{sep}{msl}{sep}{lw}")
                glyph_cands.add(f"{msl}{sep}{lw}{sep}{bn}")
                glyph_cands.add(f"matrixsumlist{sep}{lw}{sep}{bn}")
                glyph_cands.add(f"{bn}{sep}matrixsumlist{sep}{lw}")
        for tok in ["thispassword", "enter", "shabef", "anstoo", "theseedisplanted"]:
            glyph_cands.add(f"{bn}{tok}")
            glyph_cands.add(f"{tok}{bn}")
            glyph_cands.add(f"{bn} {tok}")
            glyph_cands.add(f"{tok} {bn}")

    print(f"  Candidatos generados desde glifos visuales: {len(glyph_cands)}")
    return glyph_cands


# ==============================================================================
# 2. FORENSE OFFLINE DE gsmg_tx1.hex Y gsmg_tx2.hex
# ==============================================================================
def read_varint(b: bytes, i: int):
    f = b[i]
    i += 1
    if f < 0xFD:
        return f, i
    if f == 0xFD:
        return int.from_bytes(b[i:i + 2], "little"), i + 2
    if f == 0xFE:
        return int.from_bytes(b[i:i + 4], "little"), i + 4
    return int.from_bytes(b[i:i + 8], "little"), i + 8


def parse_der_sig_and_pub(script: bytes):
    i = 0
    sig_len = script[i]; i += 1
    sig = script[i:i + sig_len]; i += sig_len
    assert sig[0] == 0x30
    r_len = sig[3]
    r = sig[4:4 + r_len]
    s_off = 4 + r_len
    assert sig[s_off] == 0x02
    s_len = sig[s_off + 1]
    s = sig[s_off + 2:s_off + 2 + s_len]
    pk_len = script[i]; i += 1
    pub = script[i:i + pk_len]
    return int.from_bytes(r, "big"), int.from_bytes(s, "big"), pub


def decode_scriptpubkey(spk: bytes):
    # P2PKH: 76 a9 14 <20> 88 ac
    if len(spk) == 25 and spk[:3] == b"\x76\xa9\x14" and spk[23:] == b"\x88\xac":
        h160 = spk[3:23]
        return "P2PKH", base58check_encode(0x00, h160), h160.hex()
    # P2SH: a9 14 <20> 87
    if len(spk) == 23 and spk[:2] == b"\xa9\x14" and spk[22:] == b"\x87":
        h160 = spk[2:22]
        return "P2SH", base58check_encode(0x05, h160), h160.hex()
    # OP_RETURN
    if len(spk) >= 1 and spk[0] == 0x6A:
        return "OP_RETURN", spk[1:].hex(), spk[1:].hex()
    return "OTHER", spk.hex(), spk.hex()


def parse_raw_tx(hex_path: str, label: str):
    raw = bytes.fromhex(open(hex_path, "r", encoding="utf-8").read().strip())
    txid_le = hashlib.sha256(hashlib.sha256(raw).digest()).digest()
    txid_be = txid_le[::-1].hex()

    i = 0
    version = int.from_bytes(raw[i:i + 4], "little"); i += 4
    nin, i = read_varint(raw, i)
    ins = []
    for _ in range(nin):
        prev_le = raw[i:i + 32]; i += 32
        prev_be = prev_le[::-1].hex()
        vout = int.from_bytes(raw[i:i + 4], "little"); i += 4
        slen, i = read_varint(raw, i)
        script = raw[i:i + slen]; i += slen
        seq = int.from_bytes(raw[i:i + 4], "little"); i += 4
        r, s, pub = parse_der_sig_and_pub(script)
        ins.append({
            "prev_txid_be": prev_be,
            "prev_txid_le": prev_le.hex(),
            "vout": vout,
            "r": r,
            "s": s,
            "pub": pub,
            "seq": seq,
        })
    nout, i = read_varint(raw, i)
    outs = []
    for _ in range(nout):
        val = int.from_bytes(raw[i:i + 8], "little"); i += 8
        plen, i = read_varint(raw, i)
        spk = raw[i:i + plen]; i += plen
        typ, addr, payload_hex = decode_scriptpubkey(spk)
        outs.append({
            "value_sats": val,
            "value_btc": val / 1e8,
            "type": typ,
            "address": addr,
            "payload_hex": payload_hex,
            "spk_hex": spk.hex(),
        })
    locktime = int.from_bytes(raw[i:i + 4], "little"); i += 4
    assert i == len(raw), f"Bytes sin consumir en {label}: {i} != {len(raw)}"
    return {
        "label": label,
        "txid_be": txid_be,
        "txid_le": txid_le.hex(),
        "version": version,
        "locktime": locktime,
        "ins": ins,
        "outs": outs,
    }


def analyze_onchain_txs():
    print("\n" + "=" * 78)
    print("2. FORENSE OFFLINE DE gsmg_tx1.hex Y gsmg_tx2.hex (HALF / BETTER HALF / FUNDS)")
    print("=" * 78)
    tx1 = parse_raw_tx(os.path.join(BASE_DIR, "gsmg_tx1.hex"), "TX1 (Halving 1)")
    tx2 = parse_raw_tx(os.path.join(BASE_DIR, "gsmg_tx2.hex"), "TX2 (Halving 2)")

    pubs = set()
    onchain_str_cands = set()
    onchain_raw_keys = set()

    for tx in (tx1, tx2):
        print(f"\n  === {tx['label']} ===")
        print(f"  txid (BE): {tx['txid_be']}")
        print(f"  txid (LE): {tx['txid_le']}")
        print(f"  version={tx['version']} | locktime={tx['locktime']} (0x{tx['locktime']:08x})")
        onchain_str_cands.update([
            tx["txid_be"], tx["txid_be"].upper(), tx["txid_be"][::-1],
            tx["txid_le"], tx["txid_le"][::-1], str(tx["locktime"]),
        ])
        onchain_raw_keys.add(bytes.fromhex(tx["txid_be"]))
        onchain_raw_keys.add(bytes.fromhex(tx["txid_le"]))

        for idx, inp in enumerate(tx["ins"]):
            pubs.add(inp["pub"])
            print(f"  IN[{idx}]: {inp['prev_txid_be']}:{inp['vout']} | seq=0x{inp['seq']:08x}")
            print(f"         r={inp['r']:064x}")
            print(f"         s={inp['s']:064x}")
            onchain_str_cands.update([
                inp["prev_txid_be"], inp["prev_txid_be"][::-1],
                inp["prev_txid_le"], f"{inp['prev_txid_be']}:{inp['vout']}",
                f"{inp['r']:064x}", f"{inp['s']:064x}",
                f"{inp['r']:064x}"[::-1], f"{inp['s']:064x}"[::-1],
            ])
            onchain_raw_keys.add(bytes.fromhex(inp["prev_txid_be"]))
            onchain_raw_keys.add(bytes.fromhex(inp["prev_txid_le"]))
            onchain_raw_keys.add(inp["r"].to_bytes(32, "big"))
            onchain_raw_keys.add(inp["s"].to_bytes(32, "big"))

        for idx, out in enumerate(tx["outs"]):
            print(f"  OUT[{idx}]: {out['value_sats']:10d} sats ({out['value_btc']:.8f} BTC) -> {out['address']} [{out['type']}]")
            onchain_str_cands.update([
                out["address"], out["address"][::-1],
                out["payload_hex"], out["payload_hex"][::-1],
                str(out["value_sats"]), str(out["value_sats"])[::-1],
                f"{out['value_btc']:.8f}",
            ])

    assert len(pubs) == 1
    pub_uncomp = list(pubs)[0]
    assert len(pub_uncomp) == 65 and pub_uncomp[0] == 0x04
    px = pub_uncomp[1:33]
    py = pub_uncomp[33:65]
    py_int = int.from_bytes(py, "big")
    pub_comp = (b"\x02" if py_int % 2 == 0 else b"\x03") + px
    h160_uncomp = gsmg_oracle.pubkey_to_hash160(pub_uncomp)
    h160_comp = gsmg_oracle.pubkey_to_hash160(pub_comp)
    assert h160_uncomp == gsmg_oracle.HASH160_HALF
    print(f"\n  Pubkey verificada de 1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe:")
    print(f"    PX (32B): {px.hex()}")
    print(f"    PY (32B): {py.hex()}")
    print(f"    Uncomp (65B) hash160: {h160_uncomp.hex()} -> {base58check_encode(0, h160_uncomp)}")
    print(f"    Comp   (33B) hash160: {h160_comp.hex()} -> {base58check_encode(0, h160_comp)}")

    # Candidatos derivados de PX, PY, direcciones y hashes
    addr_half = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
    addr_lucy = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
    h_half = gsmg_oracle.HASH160_HALF
    h_lucy = gsmg_oracle.HASH160_LUCY
    xor_h = bytes(a ^ b for a, b in zip(h_half, h_lucy))
    add_h = bytes((a + b) % 256 for a, b in zip(h_half, h_lucy))
    sub_h = bytes((a - b) % 256 for a, b in zip(h_half, h_lucy))
    xor_pxpy = bytes(a ^ b for a, b in zip(px, py))

    for bval in (px, py, px[::-1], py[::-1], xor_pxpy, pub_comp, pub_uncomp, h_half, h_lucy, h_half[::-1], h_lucy[::-1], xor_h, add_h, sub_h, h160_comp):
        hx = bval.hex()
        onchain_str_cands.update([hx, hx.upper(), hx[::-1], hashlib.sha256(bval).hexdigest()])
        if len(bval) == 32:
            onchain_raw_keys.add(bval)
            onchain_raw_keys.add(bval[::-1])

    # Combinaciones entre Half, Better Half y direcciones + salphaseion/m91
    m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
    addr_comp = base58check_encode(0, h160_comp)
    base_addrs = [addr_half, addr_lucy, addr_comp, h_half.hex(), h_lucy.hex(), h160_comp.hex(), px.hex(), py.hex(), pub_comp.hex(), pub_uncomp.hex()]
    for a in base_addrs:
        onchain_str_cands.update([a, a[::-1]])
        for b in [addr_half, addr_lucy, "half", "betterhalf", "thispassword", "enter", "shabef", "anstoo", m91, m91[::-1]]:
            for sep in ("", " ", ":", "\n"):
                onchain_str_cands.add(f"{a}{sep}{b}")
                onchain_str_cands.add(f"{b}{sep}{a}")

    # Combinaciones de los 3 prevouts de TX1 y TX2
    p1 = "".join(x["prev_txid_be"] for x in tx1["ins"])
    p2 = "".join(x["prev_txid_be"] for x in tx2["ins"])
    onchain_str_cands.update([p1, p1[::-1], p2, p2[::-1], tx1["txid_be"] + tx2["txid_be"], tx2["txid_be"] + tx1["txid_be"]])
    onchain_str_cands.add(base58check_encode(0, h160_comp))
    onchain_str_cands.add(base58check_encode(0, h160_comp)[::-1])

    print(f"  Candidatos on-chain unicos: {len(onchain_str_cands)} | Llaves 32B crudas: {len(onchain_raw_keys)}")
    return onchain_str_cands, onchain_raw_keys


# ==============================================================================
# 3. EVALUADOR MULTIPROCESO EN ORACULO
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
        m_direct = gsmg_oracle.check_secp256k1_matches(pw_bytes)
        if m_direct:
            hits.append(("SECP_DIRECT", pw_bytes[:40], m_direct))
        if len(pw_bytes) == 64:
            try:
                raw32 = bytes.fromhex(pw_bytes.decode("ascii"))
                secp_ops += 1
                m_hex = gsmg_oracle.check_secp256k1_matches(raw32)
                if m_hex:
                    hits.append(("SECP_HEX32", pw_bytes[:40], m_hex))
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
    glyph_cands = analyze_puzzle_glyphs()
    onchain_str, onchain_raw = analyze_onchain_txs()

    targets = {
        "ct_salphaseion.txt": load_ct("ct_salphaseion.txt"),
        "ct_p32_trailing.txt": load_ct("ct_p32_trailing.txt"),
        "ct_cosmic.txt": load_ct("ct_cosmic.txt"),
    }

    all_str = glyph_cands | onchain_str
    passphrases = expand_passphrases(all_str)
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

    # Evaluar claves crudas de 32B directamente como -K / IV=0 o IV=salt+salt en AES-256-CBC/CTR
    raw_aes_ops = 0
    for rk in onchain_raw:
        if len(rk) != 32:
            continue
        secp_r = gsmg_oracle.check_secp256k1_matches(rk)
        total_secp += 1
        if secp_r:
            all_hits.append(("SECP_RAW32", rk.hex()[:32], secp_r))
        for tname, ct_raw in targets.items():
            salt = ct_raw[8:16]
            ct_enc = ct_raw[16:]
            for iv in (b"\x00" * 16, salt + b"\x00" * 8, salt + salt):
                raw_aes_ops += 1
                pt = gsmg_oracle.decrypt_aes_cbc(ct_enc, rk, iv)
                res = gsmg_oracle.evaluate_plaintext(pt)
                if res and res.get("accepted") and (res["tipo"] != "BAJA_ENTROPIA_ESTRUCTURADA" or res.get("entropia", 8.0) < 4.5):
                    all_hits.append((tname, "RAW_K", rk.hex()[:32], res["tipo"], res["pt"][:80]))

    print(f"  Evaluaciones AES (EVP): {total_aes:,}")
    print(f"  Evaluaciones AES (RAW -K): {raw_aes_ops:,}")
    print(f"  Chequeos secp256k1: {total_secp:,}")
    print(f"  Hits validos encontrados: {len(all_hits)}")
    for h in all_hits:
        print("  [HIT]", h)
    print(f"  Tiempo total: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
