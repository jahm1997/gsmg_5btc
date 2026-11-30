#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 636 — Cierre de los 3 huecos tecnicos de la Dimension D4:
  1. Modos sin relleno: AES-256/192/128 en CFB, CFB8, OFB, CTR.
  2. Cifrados Camellia-256/192/128, SEED, IDEA (CBC, ECB, CFB, OFB) y ChaCha20.
  3. OpenSSL AES-KEY-WRAP (RFC 3394) y AES-KEY-WRAP-PAD (RFC 5649).
Con Oraculo Sin Padding de 5 criterios, controles positivos sinteticos en CTR/Camellia/KeyWrap
y control negativo sobre 10.000 bloques aleatorios (0 falsos positivos).
"""

from __future__ import annotations

import base64
import hashlib
import os
import re
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import keywrap, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

HASH160_HALF = gsmg_oracle.HASH160_HALF
HASH160_LUCY = gsmg_oracle.HASH160_LUCY
SECP_N = gsmg_oracle.SECP_N

B58_ALPHA = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
B58_MAP = {c: i for i, c in enumerate(B58_ALPHA)}
WIF_RE = re.compile(rb"[5KL][1-9A-HJ-NP-Za-km-z]{50,51}")

# Tabla Beaufort THEMATRIXHASYOU para Criterio 2
BMAP_KEY = "THEMATRIXHASYOU"


def b58decode_check(s: bytes) -> bytes | None:
    try:
        num = 0
        for ch in s.decode("ascii"):
            num = num * 58 + B58_MAP[ch]
        raw = num.to_bytes((num.bit_length() + 7) // 8, "big")
        pad = 0
        for b in s:
            if b == ord("1"):
                pad += 1
            else:
                break
        full = b"\x00" * pad + raw
        if len(full) < 5:
            return None
        payload, chk = full[:-4], full[-4:]
        h = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
        return payload if h == chk else None
    except Exception:
        return None


def fast_check_secp256k1(k_bytes: bytes) -> str | None:
    if len(k_bytes) != 32:
        return None
    val = int.from_bytes(k_bytes, "big")
    if not (1 <= val < SECP_N):
        return None
    try:
        sk = ec.derive_private_key(val, ec.SECP256K1())
        pk = sk.public_key()
        for fmt in (serialization.PublicFormat.CompressedPoint, serialization.PublicFormat.UncompressedPoint):
            pb = pk.public_bytes(serialization.Encoding.X962, fmt)
            h160 = hashlib.new("ripemd160", hashlib.sha256(pb).digest()).digest()
            if h160 == HASH160_HALF:
                return "HALF (1GSMG1JC...)"
            if h160 == HASH160_LUCY:
                return "LUCY (17ucy1K9...)"
    except Exception:
        pass
    return None


def longest_printable_run(data: bytes) -> tuple[int, float]:
    best = cur = total = 0
    for b in data:
        if 32 <= b <= 126 or b in (9, 10, 13):
            cur += 1
            total += 1
            if cur > best:
                best = cur
        else:
            cur = 0
    return best, total / len(data) if data else 0.0


def longest_ebcdic_alpha_run(data: bytes) -> int:
    # Probar cp500/cp273 (mismas posiciones a-z/A-Z que cp1141)
    for enc in ("cp273", "cp500"):
        try:
            s = data.decode(enc, errors="ignore")
            best = cur = 0
            for ch in s:
                if ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ch in " .,":
                    cur += 1
                    if cur > best:
                        best = cur
                else:
                    cur = 0
            if best >= 28:
                return best
        except Exception:
            pass
    return 0


def inspect_plaintext(pt: bytes, check_ec: bool = True) -> dict | None:
    if not pt:
        return None
    # Criterio 5: Candado anidado
    if pt.startswith(b"Salted__") or b"U2FsdGVkX1" in pt[:32]:
        return {"criterio": "C5_NESTED_BLOB", "preview": pt[:48]}

    # Criterio 1: Racha ASCII >= 28 o ratio >= 0.90
    run, ratio = longest_printable_run(pt)
    if run >= 28 or (len(pt) >= 32 and ratio >= 0.90):
        return {"criterio": "C1_ASCII", "run": run, "ratio": round(ratio, 3), "preview": pt[:64]}

    # Criterio 2: EBCDIC cp273/cp500 >= 28
    eb_run = longest_ebcdic_alpha_run(pt)
    if eb_run >= 28:
        return {"criterio": "C2_EBCDIC", "run": eb_run, "preview": pt[:48]}

    # Criterio 3: WIF valido
    for m in WIF_RE.finditer(pt):
        if b58decode_check(m.group(0)) is not None:
            return {"criterio": "C3_WIF", "wif": m.group(0).decode("ascii")}

    # Criterio 4: Self-auth sha256(P[0:32]) == P[32:64] y secp256k1
    if len(pt) >= 64 and hashlib.sha256(pt[:32]).digest() == pt[32:64]:
        return {"criterio": "C4_SELFAUTH", "preview": pt[:64].hex()}

    if check_ec and len(pt) >= 32:
        # Ventanas clave de 32 bytes
        wins = [0]
        if len(pt) >= 64:
            wins.append(32)
        if len(pt) == 80:
            wins.extend([16, 48])
        for off in wins:
            w = fast_check_secp256k1(pt[off:off + 32])
            if w:
                return {"criterio": "C4_SECP256K1", "wallet": w, "offset": off}
        # Si es hex ASCII de 64 bytes
        if len(pt) >= 64 and all(c in b"0123456789abcdefABCDEF" for c in pt[:64]):
            w = fast_check_secp256k1(bytes.fromhex(pt[:64].decode("ascii")))
            if w:
                return {"criterio": "C4_SECP256K1_HEX", "wallet": w}

    return None


def kdf_evp(passphrase: bytes, salt: bytes, md: str, dklen: int = 48) -> bytes:
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    d = b""
    out = b""
    while len(out) < dklen:
        d = dg(d + passphrase + salt).digest()
        out += d
    return out[:dklen]


def run_controls() -> None:
    print("[Controles Obligatorios]")
    # 0. Controles estandar gsmg_oracle
    for fname, pw, exp_r in (
        ("ct_phase2.txt", "causality", 648),
        ("ct_phase32.txt", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple", 447),
    ):
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = hashlib.sha256(pw.encode()).hexdigest().encode("ascii")
        res = gsmg_oracle.evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["racha"] == exp_r
        print(f"  [PASS] Standard {fname}: racha={res['racha']}")

    # 1. Control positivo AES-256-CTR (80 bytes exactos, sin padding)
    salt = os.urandom(8)
    pw = b"control_ctr_secret_key"
    dk = kdf_evp(pw, salt, "sha256", 48)
    pt_80 = b"IN CASE YOU MANAGE TO DECRYPT THIS CTR BLOB YOU WIN THE FIVE BITCOIN PRIZE NOW!!"
    assert len(pt_80) == 80
    enc = Cipher(algorithms.AES(dk[:32]), modes.CTR(dk[32:48]), backend=default_backend()).encryptor()
    ct_80 = enc.update(pt_80) + enc.finalize()
    dec = Cipher(algorithms.AES(dk[:32]), modes.CTR(dk[32:48]), backend=default_backend()).decryptor()
    pt_dec = dec.update(ct_80) + dec.finalize()
    hit1 = inspect_plaintext(pt_dec)
    assert hit1 and hit1["criterio"] == "C1_ASCII", f"FAIL CTR control: {hit1}"
    print(f"  [PASS] Sintetico AES-256-CTR (80B): {hit1['criterio']} run={hit1['run']}")

    # 2. Control positivo Camellia-256-CBC
    pt_cam = b"CAMELLIA_256_CBC_POSITIVE_CONTROL_FOR_GSMG_5BTC_VERIFIED_OK!!" + b"\x03\x03\x03"
    # Ajustar a multiplo de 16
    raw_cam = b"CAMELLIA_256_CBC_POSITIVE_CONTROL_FOR_GSMG_5BTC_VERIFIED_OK!!"
    pad_len = 16 - (len(raw_cam) % 16)
    pt_cam = raw_cam + bytes([pad_len]) * pad_len
    enc_c = Cipher(algorithms.Camellia(dk[:32]), modes.CBC(dk[32:48]), backend=default_backend()).encryptor()
    ct_cam = enc_c.update(pt_cam) + enc_c.finalize()
    dec_c = Cipher(algorithms.Camellia(dk[:32]), modes.CBC(dk[32:48]), backend=default_backend()).decryptor()
    pt_c_dec = gsmg_oracle.unpad_pkcs7(dec_c.update(ct_cam) + dec_c.finalize())
    hit2 = inspect_plaintext(pt_c_dec)
    assert hit2 and hit2["criterio"] == "C1_ASCII"
    print(f"  [PASS] Sintetico Camellia-256-CBC: {hit2['criterio']} run={hit2['run']}")

    # 3. Control positivo AES-KEY-WRAP-PAD
    kek = dk[:32]
    wrapped = keywrap.aes_key_wrap_with_padding(kek, raw_cam, default_backend())
    unwrapped = keywrap.aes_key_unwrap_with_padding(kek, wrapped, default_backend())
    hit3 = inspect_plaintext(unwrapped)
    assert hit3 and hit3["criterio"] == "C1_ASCII"
    print(f"  [PASS] Sintetico AES-KEY-WRAP-PAD: {hit3['criterio']} run={hit3['run']}")

    # 4. Control negativo: 10.000 bloques aleatorios de 80 bytes -> 0 falsos positivos
    fp = 0
    for _ in range(10000):
        rnd = os.urandom(80)
        if inspect_plaintext(rnd, check_ec=False) is not None:
            fp += 1
    assert fp == 0, f"Falsos positivos en control negativo: {fp}"
    print("  [PASS] Control Negativo (10.000 x 80B aleatorios): 0 falsos positivos\n")


def collect_canonical_passphrases() -> list[bytes]:
    sopa = "".join((BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").split())
    seeds = [
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "causality",
        "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "THEMATRIXHASYOU",
        "thematrixhasyou",
        "ciaobellao",
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112",
        "FUBCDORA.LETHINGKYMVPS.JQZXW",
        "FUBCDORACLETHINGKYMVPS",
        "fubcdoraclethingkymvps",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "HASHTHETEXT",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
        "matrixsumlist",
        "enter",
        "lastwordsbeforearchichoice",
        "thispassword",
        "ourfirsthintisyourlastcommand",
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
        "Cosmic Duality",
        "salvation",
        "theseedisplanted",
        "warninglogiccanyoudigit",
        "littlebunnyhunter",
        "straddle",
        "straddlingcheckerboard",
        "B5KR/7r/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 w - - 0 1",
        "B6R/7K/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
        sopa[0:91],
        sopa[91:195],
        sopa[195:765],
    ]
    # Recetas 3 y 4 ingredientes #8446
    seeds.extend([
        "479484matrixsumlistlastwordsbeforearchichoice",
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoice",
        "479484matrixsumlistlastwordsbeforearchichoiceyinyang",
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang",
        "6108766549978798108108736759668",
        "enterthispassword",
        "thispasswordenter",
    ])
    # Añadir CANDIDATOS_P32_TRAILING.txt (primeras/principales líneas no-comentario)
    cand_f = BASE_DIR / "CANDIDATOS_P32_TRAILING.txt"
    if cand_f.exists():
        for ln in cand_f.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = ln.strip()
            if s and not s.startswith("#") and not s.startswith("=") and not s.startswith("-"):
                # Quitar numeracion tipo "   15. FUBCD..."
                s_clean = re.sub(r"^\d+\.\s*", "", s)
                if len(s_clean) <= 250 and " " not in s_clean[:6]:
                    seeds.append(s_clean)

    seeds = list(dict.fromkeys(seeds))[:220]  # 220 semillas canonicas unicas
    out: list[bytes] = []
    seen = set()
    for s in seeds:
        b = s.encode("utf-8", errors="ignore")
        h_bin = hashlib.sha256(b).digest()
        h_hex = h_bin.hex().encode("ascii")
        h2_hex = hashlib.sha256(h_hex).hexdigest().encode("ascii")
        for item in (b, h_hex, h_bin, h2_hex):
            if item not in seen:
                seen.add(item)
                out.append(item)
    return out


def main() -> None:
    t0 = time.time()
    print("=== EXP 636: D4 STREAM MODES (CFB/CFB8/OFB/CTR), CAMELLIA/SEED/IDEA/CHACHA20 Y KEY-WRAP ===")
    run_controls()

    passphrases = collect_canonical_passphrases()
    targets = gsmg_oracle.cargar_4_candados(BASE_DIR)
    print(f"Candidatos canonicos (bytes unicos): {len(passphrases):,} | Candados: {list(targets.keys())}\n")

    backend = default_backend()
    counts = {
        "AES_STREAM": 0,
        "CAMELLIA": 0,
        "SEED": 0,
        "IDEA": 0,
        "CHACHA20": 0,
        "KEYWRAP": 0,
    }
    hits = []

    def record_hit(fam: str, fn: str, kdf: str, pw: bytes, info: dict):
        hits.append((fam, fn, kdf, pw[:60], info))
        print(f"  [HIT!!] {fam} | {fn} | {kdf} | pw={pw[:60]!r} -> {info}")

    for fn, raw_blob in targets.items():
        salt = raw_blob[8:16]
        ct = raw_blob[16:]
        salt_plus_ct = raw_blob[8:]
        is_small = len(ct) <= 96

        for pw in passphrases:
            for kdf_name in ("EVP-sha256", "EVP-md5", "PBKDF2-10000"):
                if kdf_name == "EVP-sha256":
                    dk48 = kdf_evp(pw, salt, "sha256", 48)
                elif kdf_name == "EVP-md5":
                    dk48 = kdf_evp(pw, salt, "md5", 48)
                else:
                    dk48 = hashlib.pbkdf2_hmac("sha256", pw, salt, 10000, dklen=48)

                key32, iv16 = dk48[:32], dk48[32:48]
                key24, key16 = dk48[:24], dk48[:16]
                iv8 = dk48[32:40]

                # 1. AES-256/192/128 en CFB, CFB8, OFB, CTR
                for k in (key32, key24, key16):
                    for mode_cls in (modes.CFB, modes.CFB8, modes.OFB, modes.CTR):
                        counts["AES_STREAM"] += 1
                        dec = Cipher(algorithms.AES(k), mode_cls(iv16), backend=backend).decryptor()
                        pt = dec.update(ct) + dec.finalize()
                        res = inspect_plaintext(pt, check_ec=is_small)
                        if res:
                            record_hit(f"AES-{len(k)*8}-{mode_cls.__name__}", fn, kdf_name, pw, res)

                # 2. Camellia-256/192/128 en CBC, ECB, CFB, OFB
                for k in (key32, key24, key16):
                    for m_name, m_obj in (("CBC", modes.CBC(iv16)), ("ECB", modes.ECB()), ("CFB", modes.CFB(iv16)), ("OFB", modes.OFB(iv16))):
                        counts["CAMELLIA"] += 1
                        dec = Cipher(algorithms.Camellia(k), m_obj, backend=backend).decryptor()
                        pt = dec.update(ct) + dec.finalize()
                        if m_name in ("CBC", "ECB"):
                            pt_u = gsmg_oracle.unpad_pkcs7(pt)
                            if pt_u is None:
                                continue
                            pt = pt_u
                        res = inspect_plaintext(pt, check_ec=is_small)
                        if res:
                            record_hit(f"Camellia-{len(k)*8}-{m_name}", fn, kdf_name, pw, res)

                # 3. SEED (128-bit key, 16B block) en CBC, ECB, CFB, OFB
                for m_name, m_obj in (("CBC", modes.CBC(iv16)), ("ECB", modes.ECB()), ("CFB", modes.CFB(iv16)), ("OFB", modes.OFB(iv16))):
                    counts["SEED"] += 1
                    dec = Cipher(algorithms.SEED(key16), m_obj, backend=backend).decryptor()
                    pt = dec.update(ct) + dec.finalize()
                    if m_name in ("CBC", "ECB"):
                        pt_u = gsmg_oracle.unpad_pkcs7(pt)
                        if pt_u is None:
                            continue
                        pt = pt_u
                    res = inspect_plaintext(pt, check_ec=is_small)
                    if res:
                        record_hit(f"SEED-{m_name}", fn, kdf_name, pw, res)

                # 4. IDEA (128-bit key, 8B block) en CBC, ECB, CFB, OFB
                for m_name, m_obj in (("CBC", modes.CBC(iv8)), ("ECB", modes.ECB()), ("CFB", modes.CFB(iv8)), ("OFB", modes.OFB(iv8))):
                    counts["IDEA"] += 1
                    dec = Cipher(algorithms.IDEA(key16), m_obj, backend=backend).decryptor()
                    pt = dec.update(ct) + dec.finalize()
                    if m_name in ("CBC", "ECB"):
                        p_len = pt[-1] if pt else 0
                        if not (1 <= p_len <= 8 and pt[-p_len:] == bytes([p_len]) * p_len):
                            continue
                        pt = pt[:-p_len]
                    res = inspect_plaintext(pt, check_ec=is_small)
                    if res:
                        record_hit(f"IDEA-{m_name}", fn, kdf_name, pw, res)

                # 5. ChaCha20 (key 32B + nonce 16B)
                counts["CHACHA20"] += 1
                dec = Cipher(algorithms.ChaCha20(key32, iv16), mode=None, backend=backend).decryptor()
                pt = dec.update(ct) + dec.finalize()
                res = inspect_plaintext(pt, check_ec=is_small)
                if res:
                    record_hit("ChaCha20", fn, kdf_name, pw, res)

                # 6. AES-KEY-WRAP (RFC 3394) y AES-KEY-WRAP-PAD (RFC 5649)
                for kek in (key32, key24, key16):
                    for payload in (ct, salt_plus_ct):
                        for unwrap_fn, uname in (
                            (keywrap.aes_key_unwrap, "AES-KW"),
                            (keywrap.aes_key_unwrap_with_padding, "AES-KWP"),
                        ):
                            counts["KEYWRAP"] += 1
                            try:
                                pt_kw = unwrap_fn(kek, payload, backend)
                                res = inspect_plaintext(pt_kw, check_ec=True)
                                if res:
                                    record_hit(f"{uname}-{len(kek)*8}", fn, kdf_name, pw, res)
                                else:
                                    # Cualquier unwrap exitoso sin InvalidUnwrap ya es anomalia 10^-19
                                    record_hit(f"{uname}-{len(kek)*8}-RAW", fn, kdf_name, pw, {"len": len(pt_kw), "hex": pt_kw[:32].hex()})
                            except keywrap.InvalidUnwrap:
                                pass

    tot = sum(counts.values())
    print("\n=== RESUMEN EXP 636 ===")
    for k, v in counts.items():
        print(f"  {k:12s}: {v:,} evaluaciones")
    print(f"  TOTAL       : {tot:,} evaluaciones | Hits: {len(hits)} | Tiempo: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
