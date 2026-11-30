"""
Auditoria de la Dimension 3:
1. Operador de inversion de #8446 (2023-02-23) aplicado a la sopa SalPhaseIon y Fase 0.
2. Inspeccion literal de "itsinfrontofyoureyesbutyourenotseeingit" + Dia 1 (puzzle.png / theseedisplanted.html).
3. Evaluacion sistematica en gsmg_oracle.py contra ct_salphaseion.txt, ct_p32_trailing.txt,
   ct_cosmic.txt y check_secp256k1_matches (sin usar ct_urlblob.txt).
"""

import base64
import hashlib
import os
import re
import sys
import time
from collections import OrderedDict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import gsmg_oracle  # noqa: E402

ORACLE_TARGETS = ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")

ADDR_HALF = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
ADDR_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
PUZZLE_IMG_TEXT = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
PUZZLE_IMG_TEXT_DOT = "GSMG.IO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
PUZZLE_IMG_TEXT_SPACED = "GSMG.IO 5 BTC PUZZLE CHALLENGE 1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"

H8_EXPECTED = (
    b"yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang"
    b"wewontgiveawaythepassworditsinfrontofyoureyesbutyourenotseeingit"
    b"verylaststepisatruegiveawaypromised"
)

GENESIS_GRID_LINES = [
    "00110b0010110y",
    "11b1001110b011",
    "1101110b001001",
    "0110b000011101",
    "0b1000110y0110",
    "100110y010y011",
    "100b1100010y00",
    "b11000000010y0",
    "00011b0111110b",
    "11b111y0110001",
    "1101000y011011",
    "11110010b01100",
    "0b0111010y0110",
    "01b0110110b011",
]
GENESIS_ROW_SUMS = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
GENESIS_COL_SUMS = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]


# ---------------------------------------------------------------------------
# Utilidades del operador de inversion (#8446) y deteccion de legibilidad
# ---------------------------------------------------------------------------

def bitrev_byte(b: int) -> int:
    return int(f"{b:08b}"[::-1], 2)


def op_bitrev_per_byte(data: bytes) -> bytes:
    return bytes(bitrev_byte(b) for b in data)


def op_byte_rev(data: bytes) -> bytes:
    return data[::-1]


def op_total_bitrev(data: bytes) -> bytes:
    return op_bitrev_per_byte(data[::-1])


def apply_byte_operators(data: bytes) -> dict:
    return OrderedDict([
        ("direct", data),
        ("bitrev_per_byte", op_bitrev_per_byte(data)),
        ("byte_rev", op_byte_rev(data)),
        ("total_bitrev", op_total_bitrev(data)),
    ])


def max_printable_run(data: bytes) -> int:
    return gsmg_oracle.racha_imprimible(data)


def printable_ratio(data: bytes) -> float:
    if not data:
        return 0.0
    ok = sum(1 for b in data if 32 <= b <= 126 or b in (9, 10, 13))
    return ok / len(data)


def safe_ascii_preview(data: bytes, limit: int = 80) -> str:
    txt = "".join(chr(b) if 32 <= b <= 126 else "." for b in data[:limit])
    if len(data) > limit:
        txt += "..."
    return txt


def load_b64_file(filename: str) -> bytes:
    path = os.path.join(BASE_DIR, filename)
    with open(path, "rb") as f:
        return base64.b64decode(b"".join(f.read().split()))


# ---------------------------------------------------------------------------
# 0. Controles positivos de gsmg_oracle.py
# ---------------------------------------------------------------------------

def run_positive_controls() -> None:
    print("=== 0. CONTROLES POSITIVOS DEL ORACULO ===")
    ct_p2 = load_b64_file("ct_phase2.txt")
    k_p2 = hashlib.sha256(b"causality").hexdigest().encode()
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, k_p2)
    assert res_p2 and res_p2["valido"] and res_p2["tipo"] == "ASCII_TEXT", f"Fallo Fase 2: {res_p2}"
    print(f"  [OK] ct_phase2.txt -> {res_p2['tipo']}, racha={res_p2['racha']}")

    ct_p32 = load_b64_file("ct_phase32.txt")
    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    k_p32 = hashlib.sha256(pw_p32).hexdigest().encode()
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, k_p32)
    assert res_p32 and res_p32["valido"] and res_p32["tipo"] == "ASCII_TEXT", f"Fallo Fase 3.2: {res_p32}"
    print(f"  [OK] ct_phase32.txt -> {res_p32['tipo']}, racha={res_p32['racha']}")

    # Vector conocido secp256k1: k=1 -> 1BgGZ9tcN4rm9KBzDn7KprQz87SZ26SAMH
    # hash160 = 751e76e8199196d454941c45d1b3a323f1433bd6
    import ecdsa
    sk1 = ecdsa.SigningKey.from_secret_exponent(1, curve=ecdsa.SECP256k1)
    vk1 = sk1.verifying_key
    x1 = vk1.pubkey.point.x()
    y1 = vk1.pubkey.point.y()
    pub_comp_1 = (b"\x02" if y1 % 2 == 0 else b"\x03") + x1.to_bytes(32, "big")
    h160_1 = gsmg_oracle.pubkey_to_hash160(pub_comp_1)
    assert h160_1 == bytes.fromhex("751e76e8199196d454941c45d1b3a323f1433bd6"), "Fallo vector secp256k1 k=1"
    assert gsmg_oracle.check_secp256k1_matches(b"\x00" * 31 + b"\x01") is None
    assert len(gsmg_oracle.HASH160_HALF) == 20 and len(gsmg_oracle.HASH160_LUCY) == 20
    print(f"  [OK] secp256k1 vector k=1 -> {h160_1.hex()} | check_secp256k1_matches operativo")


# ---------------------------------------------------------------------------
# 1. Verificacion de #8446 + operadores inversos sobre SalPhaseIon y Fase 0
# ---------------------------------------------------------------------------

def verify_8446_operator() -> None:
    print("\n=== 1. VERIFICACION DEL OPERADOR #8446 (2023-02-23) ===")
    wt_path = os.path.join(BASE_DIR, "hj_docs_WALKTHROUGH.md")
    with open(wt_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    bit_tokens = "".join(lines[2603:2636]).split()
    assert len(bit_tokens) == 161, f"Se esperaban 161 bytes en #8446, hallados {len(bit_tokens)}"

    raw_bytes = bytes(int(tok, 2) for tok in bit_tokens)
    decoded_byte_op = op_total_bitrev(raw_bytes)
    assert decoded_byte_op == H8_EXPECTED, f"Fallo en op_total_bitrev: {decoded_byte_op}"

    full_bitstream = "".join(bit_tokens)
    rev_bitstream = full_bitstream[::-1]
    decoded_bit_op = bytes(int(rev_bitstream[i:i + 8], 2) for i in range(0, len(rev_bitstream), 8))
    assert decoded_bit_op == H8_EXPECTED, "Fallo en bits[::-1]"

    print(f"  [OK] #8446 verificado exactamente ({len(decoded_byte_op)} bytes): {decoded_byte_op[:45].decode()}...")


def hex_to_bytes_variants(hex_str: str) -> dict:
    out = OrderedDict()
    if not hex_str:
        return out
    variants = [("even" if len(hex_str) % 2 == 0 else "pad0_lead",
                 hex_str if len(hex_str) % 2 == 0 else "0" + hex_str)]
    if len(hex_str) % 2 == 1:
        variants.append(("pad0_trail", hex_str + "0"))
    for label, hx in variants:
        try:
            out[label] = bytes.fromhex(hx)
        except ValueError:
            pass
    return out


def decode_ai_o_segment(name: str, seg: str) -> list:
    """
    Aplica el decodificador exacto de agda/cfob (a=1..i=9, o=0 -> entero -> hex -> bytes)
    y sus variantes invertidas en direccion, base, digitos, hex, bytes y bits #8446.
    Retorna lista de (etiqueta, bytes_resultado).
    """
    results = []
    trans_std = str.maketrans("abcdefghio", "1234567890")
    trans_inv = str.maketrans("abcdefghio", "9876543210")
    trans_b9_zero = str.maketrans("abcdefghio", "0123456789")

    stream_variants = [
        ("fwd", seg),
        ("rev", seg[::-1]),
    ]
    maps = [
        ("std_1_9_o0", trans_std, 10),
        ("inv_9_1_o0", trans_inv, 10),
        ("b9_1_9", trans_std, 9),
        ("b9_0_8", trans_b9_zero, 9),
    ]

    for s_lbl, s_val in stream_variants:
        for m_lbl, tbl, base in maps:
            digits = s_val.translate(tbl)
            if base == 9 and any(c not in "012345678" for c in digits):
                continue
            try:
                val = int(digits, base)
            except ValueError:
                continue
            hx = hex(val)[2:]
            hx_variants = [("hex_fwd", hx), ("hex_rev", hx[::-1])]
            for h_lbl, h_str in hx_variants:
                for p_lbl, b_data in hex_to_bytes_variants(h_str).items():
                    for op_lbl, op_bytes in apply_byte_operators(b_data).items():
                        tag = f"{name}[{s_lbl}|{m_lbl}|{h_lbl}|{p_lbl}|{op_lbl}]"
                        results.append((tag, op_bytes))
    return results


def decode_ab_segment(name: str, seg: str) -> list:
    """
    Decodifica segmentos a/b (abba1, abba2) con polaridad directa (a=0,b=1) e invertida (a=1,b=0),
    y aplica los 4 operadores de bits/bytes (#8446), incluyendo bits[::-1].
    """
    results = []
    for pol_lbl, a_bit, b_bit in [("a0_b1", "0", "1"), ("a1_b0", "1", "0")]:
        bits = seg.replace("a", a_bit).replace("b", b_bit)
        chunks = [bits[i:i + 8] for i in range(0, len(bits), 8)]
        b_direct = bytes(int(c, 2) for c in chunks)
        for op_lbl, op_bytes in apply_byte_operators(b_direct).items():
            results.append((f"{name}[{pol_lbl}|{op_lbl}]", op_bytes))
    return results


def decode_phase0_operators() -> list:
    """Aplica operadores #8446 a la espiral de 196 bits de Fase 0 y a matrixsumlist."""
    lines = list(GENESIS_GRID_LINES)

    def top(arr):
        return reversed(arr[0]), arr[1:]

    def left(arr):
        out, nl = [], []
        for ln in arr:
            out.append(ln[0])
            nl.append(ln[1:])
        return "".join(out), nl

    def bottom(arr):
        return arr[-1], arr[:-1]

    def right(arr):
        out, nl = [], []
        for ln in arr:
            out.append(ln[-1])
            nl.append(ln[:-1])
        return "".join(reversed(out)), nl

    out_bits = []
    work = list(lines)
    while work:
        for fn in (left, bottom, right, top):
            tout, work = fn(work)
            out_bits.extend(tout)
    raw_196 = "".join(out_bits)
    assert len(raw_196) == 196

    results = []
    for pol_lbl, b_val, y_val in [("b1_y0", "1", "0"), ("b0_y1_inv", "0", "1")]:
        bits = raw_196.replace("b", b_val).replace("y", y_val)
        # 24 bytes (192 bits + 4 pad) y alineacion desde el final (4 pad + 192 bits)
        for slice_lbl, bit_slice in [
            ("head192", bits[:192]),
            ("tail192", bits[4:]),
            ("rev196_head192", bits[::-1][:192]),
            ("rev196_tail192", bits[::-1][4:]),
        ]:
            b_arr = bytes(int(bit_slice[i:i + 8], 2) for i in range(0, 192, 8))
            for op_lbl, op_b in apply_byte_operators(b_arr).items():
                results.append((f"phase0[{pol_lbl}|{slice_lbl}|{op_lbl}]", op_b))

    # Tambien matrixsumlist (filas y columnas) con operadores inversos
    row_cat = "".join(str(x) for x in GENESIS_ROW_SUMS)
    col_cat = "".join(str(x) for x in GENESIS_COL_SUMS)
    row_pad = "".join(f"{x:02d}" for x in GENESIS_ROW_SUMS)
    col_pad = "".join(f"{x:02d}" for x in GENESIS_COL_SUMS)
    msl_strings = [
        ("row_cat", row_cat),
        ("col_cat", col_cat),
        ("rowcol_cat", row_cat + col_cat),
        ("colrow_cat", col_cat + row_cat),
        ("rowcol_pad", row_pad + col_pad),
        ("rowcol_bytes_raw", bytes(GENESIS_ROW_SUMS + GENESIS_COL_SUMS)),
    ]
    for lbl, val in msl_strings:
        bval = val.encode() if isinstance(val, str) else val
        for op_lbl, op_b in apply_byte_operators(bval).items():
            results.append((f"msl[{lbl}|{op_lbl}]", op_b))
    return results


def audit_soup_and_phase0():
    print("\n=== 1B. AUDITORIA DE SOPA SALPHASEION Y FASE 0 CON OPERADORES #8446 ===")
    soup_path = os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt")
    with open(soup_path, "r", encoding="utf-8") as f:
        soup = f.read().strip()
    assert len(soup) == 1075, f"Longitud inesperada de sopa: {len(soup)}"

    parts = soup.split("z")
    dbbi = parts[0][:91]
    abba1 = parts[0][91:195]
    faed = parts[0][195:]
    agda = parts[1]
    cfob = parts[2]
    prefix_p1 = "shabefourfirsthintisyourlastcommand"
    assert parts[3].startswith(prefix_p1)
    p1_no_z = parts[3][len(prefix_p1):]
    p1_with_z = p1_no_z + "z"
    abba2 = parts[4][:40]
    p2 = parts[4][40:-12]
    suffix = parts[4][-12:]
    assert suffix == "shabefanstoo"
    assert len(dbbi) == 91 and len(abba1) == 104 and len(faed) == 570
    assert len(agda) == 63 and len(cfob) == 29 and len(p1_with_z) == 64 and len(abba2) == 40 and len(p2) == 64

    # Verificar decodificacion base agda/cfob/abba1/abba2
    raw_buffers_to_test = []

    print("\n-- Decodificaciones a-i/o (agda, cfob, dbbi, faed y sus [::-1]) --")
    for name, seg in [("agda", agda), ("cfob", cfob), ("dbbi", dbbi), ("faed", faed)]:
        decs = decode_ai_o_segment(name, seg)
        raw_buffers_to_test.extend(decs)
        printable_hits = []
        for tag, bdata in decs:
            r = max_printable_run(bdata)
            pr = printable_ratio(bdata)
            if (name in ("agda", "cfob") and ("std_1_9_o0" in tag) and ("even" in tag or "pad0" in tag)) or (r >= 6 or pr >= 0.72):
                printable_hits.append((r, pr, tag, bdata))
        printable_hits.sort(key=lambda x: (x[0], x[1]), reverse=True)
        print(f"  [{name}] total variantes={len(decs)}, legibles/notables={len(printable_hits)}")
        for r, pr, tag, bdata in printable_hits[:8]:
            print(f"    racha={r:2d} ratio={pr:.2f} len={len(bdata):3d} {tag} -> {safe_ascii_preview(bdata, 72)} (hex={bdata[:16].hex()})")

    print("\n-- Decodificaciones a/b (abba1=matrixsumlist, abba2=enter) --")
    for name, seg in [("abba1", abba1), ("abba2", abba2)]:
        decs = decode_ab_segment(name, seg)
        raw_buffers_to_test.extend(decs)
        for tag, bdata in decs:
            r = max_printable_run(bdata)
            pr = printable_ratio(bdata)
            print(f"  {tag:32s} racha={r:2d} ratio={pr:.2f} -> {safe_ascii_preview(bdata, 40)} | hex={bdata.hex()}")

    print("\n-- Operadores #8446 sobre Fase 0 (espiral 196 bits y matrixsumlist) --")
    p0_decs = decode_phase0_operators()
    raw_buffers_to_test.extend(p0_decs)
    for tag, bdata in p0_decs:
        r = max_printable_run(bdata)
        if r >= 5 or "head192|direct" in tag or "rev196" in tag:
            print(f"  {tag:40s} racha={r:2d} -> {safe_ascii_preview(bdata, 48)} | hex={bdata[:16].hex()}")

    print("\n-- Inspeccion de p1, p2 (salph_inner) y sopa[::-1] --")
    soup_rev = soup[::-1]
    print(f"  sopa[::-1][:80]  = {soup_rev[:80]}")
    print(f"  sopa[::-1][-80:] = {soup_rev[-80:]}")
    print(f"  'U2Fsd' en sopa[::-1]? {'U2Fsd' in soup_rev}")
    print(f"  'Salted__' en base64 de p1/p2 invertidos:")
    b64_combos = [
        ("p1+p2", p1_with_z + p2),
        ("p1+nl+p2", p1_with_z + "\n" + p2),
        ("p1_rev+p2_rev", p1_with_z[::-1] + p2[::-1]),
        ("(p1+p2)[::-1]", (p1_with_z + p2)[::-1]),
        ("p2+p1", p2 + p1_with_z),
        ("p2_rev+p1_rev", p2[::-1] + p1_with_z[::-1]),
        ("p1_noz+p2", p1_no_z + p2),
        ("p1_noz_rev+p2_rev", p1_no_z[::-1] + p2[::-1]),
    ]
    for lbl, b64s in b64_combos:
        clean = "".join(b64s.split())
        pad = clean + ("=" * ((4 - len(clean) % 4) % 4))
        try:
            raw = base64.b64decode(pad, validate=False)
            salted_fwd = b"Salted__" in raw
            salted_rev = b"Salted__" in raw[::-1]
            salted_bit = b"Salted__" in op_bitrev_per_byte(raw)
            salted_tot = b"Salted__" in op_total_bitrev(raw)
            print(f"    {lbl:20s}: len={len(raw):3d} head={raw[:12]!r} Salted(fwd/rev/bit/tot)=({salted_fwd}/{salted_rev}/{salted_bit}/{salted_tot})")
            raw_buffers_to_test.append((f"b64_{lbl}_raw", raw))
            raw_buffers_to_test.append((f"b64_{lbl}_rev", raw[::-1]))
            raw_buffers_to_test.append((f"b64_{lbl}_totrev", op_total_bitrev(raw)))
        except Exception as exc:
            print(f"    {lbl:20s}: error base64 ({exc})")

    # Verificar que p1 + "\n" + p2 es identico a ct_salphaseion.txt
    ct_salph = load_b64_file("ct_salphaseion.txt")
    assert base64.b64decode(p1_with_z + "\n" + p2) == ct_salph
    print("  [OK] Confirmado: p1 (64 chars con 'z') + '\\n' (enter) + p2 (64 chars) == ct_salphaseion.txt (96 bytes)")

    # Verificar tambien bytes de ct_salphaseion bajo operadores #8446
    for op_lbl, op_b in apply_byte_operators(ct_salph).items():
        if op_lbl != "direct":
            has_s = b"Salted__" in op_b
            print(f"    ct_salphaseion[{op_lbl}]: head={op_b[:12]!r} Salted__={has_s}")

    return soup, raw_buffers_to_test


# ---------------------------------------------------------------------------
# 2. Inspeccion literal de Dia 1 (theseedisplanted.html / puzzle.png) y #8446
# ---------------------------------------------------------------------------

def parse_theseedisplanted_html() -> dict:
    html_path = os.path.join(BASE_DIR, "theseedisplanted.html")
    with open(html_path, "r", encoding="utf-8") as f:
        html_src = f.read()

    imgs = re.findall(r'<img\s+src="/img/([^"]+\.png)"', html_src)
    comments = re.findall(r'<!--(.*?)-->', html_src, flags=re.DOTALL)
    forms = re.findall(r'<form[^>]*action="([^"]+)"[^>]*>(.*?)</form>', html_src, flags=re.DOTALL)
    return {
        "imgs": imgs,
        "comments": [c.strip() for c in comments],
        "forms": forms,
        "html_src": html_src,
    }


def build_day1_and_8446_candidates(raw_buffers_to_test: list) -> OrderedDict:
    print("\n=== 2. INSPECCION LITERAL DIA 1 (theseedisplanted.html / puzzle.png) Y #8446 ===")
    info = parse_theseedisplanted_html()
    print(f"  Comentarios HTML: {info['comments']}")
    print(f"  Formularios HTML: {info['forms']}")
    print("  8 imagenes exactas en orden HTML:")
    for idx, img in enumerate(info["imgs"], 1):
        print(f"    {idx}. {img}")

    # Mapeo verificado contra theseedisplanted.png y nombre de archivo
    tile_meta = [
        {"file": "black_banking - war.png", "stem": "black_banking - war", "color": "black",
         "visible": ["war", "banking war", "banking - war", "$war", "banking$war"],
         "name_tok": ["banking - war", "bankingwar", "war"]},
        {"file": "blue_ca.png", "stem": "blue_ca", "color": "blue",
         "visible": ["CA", "ca"],
         "name_tok": ["ca"]},
        {"file": "blue_dig_i.png", "stem": "blue_dig_i", "color": "blue",
         "visible": ["dig i +", "digi+", "dig i", "digi"],
         "name_tok": ["dig_i", "digi"]},
        {"file": "blue_lock_lo.png", "stem": "blue_lock_lo", "color": "blue",
         "visible": ["lo", "lO", "LO", "IO"],
         "name_tok": ["lock_lo", "locklo", "lo"]},
        {"file": "red_crypto_gic.png", "stem": "red_crypto_gic", "color": "red",
         "visible": ["crypto gic", "cryptogic"],
         "name_tok": ["crypto_gic", "cryptogic"]},
        {"file": "red_n_you.png", "stem": "red_n_you", "color": "red",
         "visible": ["n you", "nyou"],
         "name_tok": ["n_you", "nyou"]},
        {"file": "red_open_lock_n_ing.png", "stem": "red_open_lock_n_ing", "color": "red",
         "visible": ["n ing", "ning"],
         "name_tok": ["open_lock_n_ing", "openlockning", "n_ing", "ning"]},
        {"file": "red_t.png", "stem": "red_t", "color": "red",
         "visible": ["t -", "t-", "t"],
         "name_tok": ["t"]},
    ]
    assert [t["file"] for t in tile_meta] == info["imgs"], "Discrepancia en nombres de imagen de theseedisplanted.html"

    base_candidates = OrderedDict()

    def add_cand(label: str, val):
        if isinstance(val, str):
            b = val.encode("utf-8")
        else:
            b = bytes(val)
        if b and b not in base_candidates:
            base_candidates[b] = label

    # 2A. Reensamblaje por color y ordenes (HTML, alfabetico, visual)
    color_groups = {
        "blue": [t for t in tile_meta if t["color"] == "blue"],
        "red": [t for t in tile_meta if t["color"] == "red"],
        "black": [t for t in tile_meta if t["color"] == "black"],
        "blue_red": [t for t in tile_meta if t["color"] in ("blue", "red")],
        "black_blue": [t for t in tile_meta if t["color"] in ("black", "blue")],
        "black_red": [t for t in tile_meta if t["color"] in ("black", "red")],
        "all": list(tile_meta),
    }

    for g_name, items in color_groups.items():
        # Orden HTML, orden HTML inverso, alfabetico por archivo, alfabetico por texto visible
        orderings = [
            ("html", items),
            ("html_rev", list(reversed(items))),
            ("alpha_file", sorted(items, key=lambda x: x["file"])),
            ("alpha_file_rev", sorted(items, key=lambda x: x["file"], reverse=True)),
            ("alpha_vis", sorted(items, key=lambda x: x["visible"][0].lower())),
            ("alpha_vis_rev", sorted(items, key=lambda x: x["visible"][0].lower(), reverse=True)),
        ]
        for ord_name, seq in orderings:
            # Variantes de texto visible (primeros tokens con/sin simbolos y stem sin color)
            vis_primary = [x["visible"][0] for x in seq]
            vis_clean = [re.sub(r"[^a-zA-Z0-9]", "", x["visible"][-1]) for x in seq]
            vis_mid = [re.sub(r"[^a-zA-Z0-9]", "", x["visible"][0]) for x in seq]
            stem_only = [x["stem"] for x in seq]
            stem_no_color = [x["name_tok"][-1] for x in seq]
            for v_lbl, toks in [
                ("vis_raw", vis_primary),
                ("vis_clean", vis_clean),
                ("vis_mid", vis_mid),
                ("stem", stem_only),
                ("tok", stem_no_color),
            ]:
                for sep in ("", " "):
                    joined = sep.join(toks)
                    add_cand(f"d1_{g_name}_{ord_name}_{v_lbl}_{repr(sep)}", joined)
                    add_cand(f"d1_{g_name}_{ord_name}_{v_lbl}_{repr(sep)}_rev", joined[::-1])

    # Reensamblajes semanticos / orden de imagen conocidos de Dia 1
    semantic_d1 = [
        "warning", "logic", "warninglogic", "thewarning", "thewarningbylogic",
        "canyoudigit", "can you dig it", "canyoudigitwarninglogic",
        "warninglogiccanyoudigit", "warningcryptologiccanyoudigit",
        "theseedisplanted", "gsmg.io/theseedisplanted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "phaseone", "phasetwo", "phase3",
        "phaseonetheseedisplanted", "itsthesedisplanted",
        "cadigilo", "cadigi+lo", "cryptogicnyouningt-", "warCAgi+lolock",
        "nicedtoseeyouaroundgoodlucklittlebunnyhunter",
        "nicetoseeyouaroundgoodlucklittlebunnyhunter",
        "goodlucklittlebunnyhunter", "littlebunnyhunter",
        "phase1verification",
    ]
    for s in semantic_d1:
        add_cand(f"d1_sem_{s[:20]}", s)
        add_cand(f"d1_sem_rev_{s[:20]}", s[::-1])

    # 2B. Texto visible de puzzle.png + 17ucy... + Dia 1 en directo y al reves
    puzzle_seeds = [
        PUZZLE_IMG_TEXT,
        PUZZLE_IMG_TEXT_DOT,
        PUZZLE_IMG_TEXT_SPACED,
        "GSMGIO5BTCPUZZLECHALLENGE",
        "GSMG.IO5BTCPUZZLECHALLENGE",
        "GSMG.IO 5 BTC PUZZLE CHALLENGE",
        "5BTCPUZZLECHALLENGE",
        ADDR_HALF,
        ADDR_LUCY,
        ADDR_HALF + ADDR_LUCY,
        ADDR_LUCY + ADDR_HALF,
        ADDR_HALF + " " + ADDR_LUCY,
        ADDR_LUCY + " " + ADDR_HALF,
        "GSMGIO5BTCPUZZLECHALLENGE" + ADDR_LUCY,
        "GSMGIO5BTCPUZZLECHALLENGE" + ADDR_HALF + ADDR_LUCY,
        "GSMGIO5BTCPUZZLECHALLENGE" + ADDR_LUCY + ADDR_HALF,
        PUZZLE_IMG_TEXT + "theseedisplanted",
        "theseedisplanted" + PUZZLE_IMG_TEXT,
        PUZZLE_IMG_TEXT + "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        PUZZLE_IMG_TEXT + "warninglogic",
        "GSMG.IO 5 BTC PUZZLE CHALLENGE " + ADDR_HALF + " " + ADDR_LUCY,
        "GSMG.IO 5 BTC PUZZLE CHALLENGE " + ADDR_LUCY,
        "14x14",
        "Globally supporting my generation",
        "globallysupportingmygeneration",
    ]
    for s in puzzle_seeds:
        add_cand(f"puz_fwd_{s[:24]}", s)
        add_cand(f"puz_crev_{s[:24]}", s[::-1])
        if " " in s:
            wrev = " ".join(s.split()[::-1])
            add_cand(f"puz_wrev_{s[:24]}", wrev)
            add_cand(f"puz_wrev_nospace_{s[:24]}", "".join(s.split()[::-1]))
        # Operadores #8446 a nivel de byte sobre texto de puzzle.png
        sb = s.encode("utf-8")
        add_cand(f"puz_bitrev_{s[:20]}", op_bitrev_per_byte(sb))
        add_cand(f"puz_totrev_{s[:20]}", op_total_bitrev(sb))

    # 2C. Variantes literales del mensaje #8446
    h8_tokens = [
        "yellowblueprimes",
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "yinyang",
        "wewontgiveawaythepassword",
        "itsinfrontofyoureyesbutyourenotseeingit",
        "verylaststepisatruegiveaway",
        "promised",
    ]
    h8_first3 = h8_tokens[:3]
    h8_first4 = h8_tokens[:4]
    h8_last4 = h8_tokens[4:]

    h8_literals = [
        "".join(h8_tokens),
        " ".join(h8_tokens),
        "".join(reversed(h8_tokens)),
        " ".join(reversed(h8_tokens)),
        "".join(h8_first3),
        " ".join(h8_first3),
        "".join(reversed(h8_first3)),
        " ".join(reversed(h8_first3)),
        "".join(h8_first4),
        " ".join(h8_first4),
        "".join(reversed(h8_first4)),
        " ".join(reversed(h8_first4)),
        "".join(h8_last4),
        " ".join(h8_last4),
        "".join(reversed(h8_last4)),
        " ".join(reversed(h8_last4)),
        "thepassword",
        "thispassword",
        "atruegiveaway",
        "truegiveaway",
        "giveaway",
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "firsthintisyourlastcommand",
        "shabef",
        "enter",
        "anstoo",
        "salphaseion",
        "SalPhaseIon",
        "cosmicduality",
        "CosmicDuality",
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang"[::-1],
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoice"[::-1],
    ] + h8_tokens

    # Tambien unir los 4 primeros con separadores distintos
    for sep in (":", "-", "_", "\n", "."):
        h8_literals.append(sep.join(h8_first4))
        h8_literals.append(sep.join(reversed(h8_first4)))
        h8_literals.append(sep.join(h8_first3))
        h8_literals.append(sep.join(reversed(h8_first3)))

    for lit in h8_literals:
        add_cand(f"h8_{lit[:28]}", lit)
        add_cand(f"h8_crev_{lit[:24]}", lit[::-1])
        lb = lit.encode("utf-8")
        add_cand(f"h8_bitrev_{lit[:20]}", op_bitrev_per_byte(lb))
        add_cand(f"h8_totrev_{lit[:20]}", op_total_bitrev(lb))

    # 2D. Buffers decodificados de la sopa (dbbi, faed, agda, cfob, abba1, abba2, phase0)
    for tag, bdata in raw_buffers_to_test:
        if 1 <= len(bdata) <= 1024:
            add_cand(f"raw_{tag}", bdata)

    return base_candidates


# ---------------------------------------------------------------------------
# 3. Expansion de candidatos (raw/lower/upper/sha256 + shabef/thispassword/enter/anstoo)
#    y evaluacion en gsmg_oracle.py
# ---------------------------------------------------------------------------

def expand_and_evaluate(base_candidates: OrderedDict) -> dict:
    print("\n=== 3. EXPANSION Y EVALUACION EN ORACULO (SIN ct_urlblob.txt) ===")
    eval_passphrases = OrderedDict()  # passphrase_bytes -> label
    secp_targets = OrderedDict()      # raw_bytes -> label

    def reg_pass(pw: bytes, label: str):
        if pw and pw not in eval_passphrases:
            eval_passphrases[pw] = label

    def reg_secp(buf: bytes, label: str):
        if len(buf) >= 32 and buf not in secp_targets:
            secp_targets[buf] = label

    # Modificadores de combinaciones solicitados
    modifiers = ["shabef", "thispassword", "enter", "anstoo"]
    core_bases = []

    for bval, lbl in base_candidates.items():
        # Registrar buffer directo en secp256k1 si >= 32 bytes
        reg_secp(bval, f"direct:{lbl}")
        reg_pass(bval, f"raw:{lbl}")

        # Intentar decodificar como UTF-8/ASCII para lower/upper
        try:
            txt = bval.decode("ascii")
            variants = [
                ("raw", txt.encode("ascii")),
                ("lower", txt.lower().encode("ascii")),
                ("upper", txt.upper().encode("ascii")),
            ]
            if len(txt) <= 180:
                core_bases.append((lbl, txt))
        except UnicodeDecodeError:
            variants = [("raw_bin", bval)]

        for v_lbl, vb in variants:
            reg_pass(vb, f"{v_lbl}:{lbl}")
            h_obj = hashlib.sha256(vb)
            h_hex = h_obj.hexdigest().encode("ascii")
            h_dig = h_obj.digest()
            reg_pass(h_hex, f"sha256hex({v_lbl}):{lbl}")
            reg_pass(h_dig, f"sha256bin({v_lbl}):{lbl}")
            reg_secp(h_dig, f"sha256bin({v_lbl}):{lbl}")
            # Doble sha256 (por doble aparicion de shabef)
            h2_hex = hashlib.sha256(h_hex).hexdigest().encode("ascii")
            h2_dig_hex = hashlib.sha256(h_dig).hexdigest().encode("ascii")
            reg_pass(h2_hex, f"sha256^2hex({v_lbl}):{lbl}")
            reg_pass(h2_dig_hex, f"sha256bin->hex({v_lbl}):{lbl}")

    # Combinaciones con shabef, thispassword, enter, anstoo sobre las bases textuales principales
    # Seleccionamos bases relevantes (Dia 1, puzzle, #8446, tokens de sopa) para evitar explosion ciega
    focused_prefixes = ("d1_sem_", "d1_blue_", "d1_red_", "d1_all_html", "d1_all_alpha", "puz_fwd", "puz_crev", "puz_wrev", "h8_")
    focused_txts = OrderedDict()
    for lbl, txt in core_bases:
        if lbl.startswith(focused_prefixes) and txt not in focused_txts:
            focused_txts[txt] = lbl

    # Anadir pares directos entre los 4 modificadores y la directiva our/fourfirsthintisyourlastcommand
    pair_seeds = [
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "lastwordsbeforearchichoice",
        "matrixsumlist",
        "yellowblueprimes",
        "yinyang",
        "thispassword",
        "enter",
        "anstoo",
        "shabef",
        "enterthispassword",
        "thispasswordenter",
        "enter this password",
        "shabefthispassword",
        "shabefenter",
        "shabefanstoo",
        "anstoothispassword",
        "thispasswordanstoo",
        "thispasswordenteranstoo",
    ]
    for ps in pair_seeds:
        focused_txts.setdefault(ps, f"pair:{ps}")
        focused_txts.setdefault(ps[::-1], f"pair_rev:{ps}")

    for txt, lbl in list(focused_txts.items()):
        for mod in modifiers:
            for sep in ("", " "):
                for c_lbl, c_str in [
                    (f"{lbl}+{mod}{repr(sep)}", f"{txt}{sep}{mod}"),
                    (f"{mod}+{lbl}{repr(sep)}", f"{mod}{sep}{txt}"),
                ]:
                    cb = c_str.encode("utf-8")
                    reg_pass(cb, f"combo_raw:{c_lbl}")
                    ch = hashlib.sha256(cb).hexdigest().encode("ascii")
                    reg_pass(ch, f"combo_sha256:{c_lbl}")
                    reg_pass(hashlib.sha256(ch).hexdigest().encode("ascii"), f"combo_sha256x2:{c_lbl}")
                    reg_secp(hashlib.sha256(cb).digest(), f"combo_sha256bin:{c_lbl}")

    # Cargar SOLO los 3 candados permitidos (PROHIBIDO ct_urlblob.txt)
    cts = OrderedDict((fn, load_b64_file(fn)) for fn in ORACLE_TARGETS)
    assert "ct_urlblob.txt" not in cts

    print(f"  Bases unicas: {len(base_candidates)}")
    print(f"  Passphrases unicas a evaluar en AES: {len(eval_passphrases)} x {len(cts)} candados = {len(eval_passphrases) * len(cts)} descifrados")
    print(f"  Vectores secp256k1 a verificar: {len(secp_targets)}")

    t0 = time.time()
    aes_evals = 0
    aes_hits = []
    for pw, lbl in eval_passphrases.items():
        for fn, ct_raw in cts.items():
            aes_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md="sha256")
            if res:
                aes_hits.append((fn, lbl, pw, res))
                print(f"  [HIT AES] {fn} | {lbl} | tipo={res['tipo']} | modo={res.get('modo')}")

    secp_evals = 0
    secp_hits = []
    for buf, lbl in secp_targets.items():
        secp_evals += 1
        m = gsmg_oracle.check_secp256k1_matches(buf)
        if m:
            secp_hits.append((lbl, buf.hex(), m))
            print(f"  [HIT SECP256K1] {lbl} -> {m}")

    elapsed = time.time() - t0
    print(f"  Tiempo total de evaluacion: {elapsed:.2f}s")
    print(f"  Resumen: {aes_evals} evaluaciones AES ({len(aes_hits)} hits), {secp_evals} evaluaciones secp256k1 ({len(secp_hits)} hits)")
    return {
        "base_count": len(base_candidates),
        "passphrase_count": len(eval_passphrases),
        "aes_evals": aes_evals,
        "aes_hits": aes_hits,
        "secp_evals": secp_evals,
        "secp_hits": secp_hits,
        "elapsed": elapsed,
    }


def main():
    run_positive_controls()
    verify_8446_operator()
    _, raw_buffers_to_test = audit_soup_and_phase0()
    base_candidates = build_day1_and_8446_candidates(raw_buffers_to_test)
    summary = expand_and_evaluate(base_candidates)
    print("\n=== AUDITORIA FINALIZADA ===")
    print(
        f"Totales -> bases={summary['base_count']}, passphrases={summary['passphrase_count']}, "
        f"aes_evals={summary['aes_evals']}, aes_hits={len(summary['aes_hits'])}, "
        f"secp_evals={summary['secp_evals']}, secp_hits={len(summary['secp_hits'])}"
    )


if __name__ == "__main__":
    main()
