#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_naddiseo_full_and_kdfs.py - Frente 3:
1) Barrido de KDFs faltantes (no cubiertos por sweep_compuerta2.py):
   - EVP_BytesToKey con sha512, sha1, sha384, ripemd160 en:
     AES-256-CBC, AES-128-CBC, BF-CBC, DES-EDE3-CBC, Camellia-256-CBC, AES-256-CTR.
   - PBKDF2-HMAC-SHA256 (iters 1, 1000, 2048, 4096, 100000; y 10000 en semillas nuevas)
     y PBKDF2-HMAC-SHA512 (iters 1, 1000, 2048, 4096, 10000, 100000) en AES-256-CBC y AES-256-CTR.
2) Implementación literal de "Seven intertwined passwords" sobre colecciones canónicas de 7 claves/tokens.
3) Hipótesis #66573 (números amigos / close friends), Theory of Everything (42, E8, hawking) y primos gemelos
   combinadas con respuestas de SalPhaseIon y Cosmic (con/sin espacios, raw y sha256 hex).
4) Evaluación contra ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt y secp256k1 (GSMG y Lucy).
"""

import os
import sys
import hmac
import json
import time
import math
import base64
import hashlib
import warnings
import itertools
from concurrent.futures import ProcessPoolExecutor

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import ecdsa

warnings.filterwarnings("ignore", category=DeprecationWarning)
try:
    from cryptography.utils import CryptographyDeprecationWarning
    warnings.filterwarnings("ignore", category=CryptographyDeprecationWarning)
except Exception:
    pass

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import gsmg_oracle as oracle

# ==============================================================================
# CONSTANTES CANÓNICAS DEL PUZZLE Y NUEVAS PISTAS DE naddiseo_audit
# ==============================================================================

PHASE2_PW = "causality"
PHASE31_PARTS = [
    "causality",
    "Safenet",
    "Luna",
    "HSM",
    "11110",
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854",
    "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
]
PHASE31_PW = "".join(PHASE31_PARTS)
PHASE32_PARTS = [
    "jacquefresco",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
]
PHASE32_PW = "".join(PHASE32_PARTS)

SALPH_INPUT = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
SALPH_HASH = hashlib.sha256(SALPH_INPUT.encode()).hexdigest()

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
TAIL64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
HEAD21 = "VOZIJBDTIQBRGVEOMZNBC"
VIC149 = "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112"

DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
ABBA1 = "abbabbababbaaaababbbaaabbbaabaabbaababbbaaaabbbaabbabbbabababbabbababbbaaabbaabaabbbaabbabbabaa"
AGDA = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
CFOB = "cfobfdhgdobdgooiigdocdaoofidh"
ABBA2 = "abbaabababbabbbaabbbaaabbaababbbbaaba"

def _load_salph_faed_and_monologue():
    nb_path = os.path.join(BASE_DIR, "naddiseo_audit", "salphaseion.ipynb")
    nb = json.load(open(nb_path, encoding="utf-8"))
    raw = "".join(nb["cells"][0]["source"])
    s = raw.split("```")[1].strip().replace(" ", "").replace("\n", "")
    idx_faed = s.find("faed")
    idx_z = s.find("z", idx_faed)
    faed_str = s[idx_faed:idx_z]
    mono_path = os.path.join(BASE_DIR, "architect_full_monologue.txt")
    mono_str = open(mono_path, encoding="utf-8").read().strip()
    return faed_str, mono_str

FAED, ARCHITECT_MONOLOGUE = _load_salph_faed_and_monologue()
S1141 = ARCHITECT_MONOLOGUE[1141:]

# ==============================================================================
# UTILIDADES CRIPTOGRÁFICAS (EVP_BytesToKey, PBKDF2, CIFRADOS Y ORÁCULO)
# ==============================================================================

def evp_bytes_to_key(passphrase: bytes, salt: bytes, md_name: str, key_len: int, iv_len: int):
    d = b""
    out = b""
    need = key_len + iv_len
    while len(out) < need:
        h = hashlib.new(md_name)
        h.update(d + passphrase + salt)
        d = h.digest()
        out += d
    return out[:key_len], out[key_len:need]


# Especificación de cifrados OpenSSL faltantes
CIPHER_SPECS = {
    "AES-256-CBC":      (algorithms.AES,       32, 16, "CBC"),
    "AES-128-CBC":      (algorithms.AES,       16, 16, "CBC"),
    "BF-CBC":           (algorithms.Blowfish,  16,  8, "CBC"),
    "DES-EDE3-CBC":     (algorithms.TripleDES, 24,  8, "CBC"),
    "Camellia-256-CBC": (algorithms.Camellia,  32, 16, "CBC"),
    "AES-256-CTR":      (algorithms.AES,       32, 16, "CTR"),
}


def decrypt_with_spec(ct_enc: bytes, cipher_name: str, key: bytes, iv: bytes) -> bytes:
    alg_cls, klen, ivlen, mode_name = CIPHER_SPECS[cipher_name]
    mode = modes.CBC(iv) if mode_name == "CBC" else modes.CTR(iv)
    c = Cipher(alg_cls(key), mode, backend=default_backend())
    dec = c.decryptor()
    return dec.update(ct_enc) + dec.finalize()


def decrypt_aes_raw_mode(ct_enc: bytes, key32: bytes, iv16: bytes, mode_name: str) -> bytes:
    if mode_name == "CBC":
        m = modes.CBC(iv16)
    elif mode_name == "CTR":
        m = modes.CTR(iv16)
    elif mode_name == "OFB":
        m = modes.OFB(iv16)
    else:
        raise ValueError(mode_name)
    dec = Cipher(algorithms.AES(key32), m, backend=default_backend()).decryptor()
    return dec.update(ct_enc) + dec.finalize()


def unpad_pkcs7_bs(pt: bytes, bs: int):
    if not pt or len(pt) % bs != 0:
        return None
    p = pt[-1]
    if 1 <= p <= bs and pt[-p:] == bytes([p]) * p:
        return pt[:-p]
    return None


def eval_plaintext_strict(pt_nopad: bytes, block_size: int = 16, check_entropy: bool = False):
    """
    Evalúa pt_nopad contra:
    - secp256k1 (unpadded PKCS#7 y nopad)
    - racha imprimible >= 24 en ASCII (unpadded y nopad)
    - EBCDIC cp037 y cp500 (racha >= 24)
    Si block_size == 8 (BF/3DES), también prueba unpadding PKCS#7 con bloque de 8 bytes.
    """
    if not pt_nopad:
        return None

    pt_unpad = unpad_pkcs7_bs(pt_nopad, block_size) if block_size in (8, 16) else None

    # 1. ASCII racha >= 24 (rápido)
    if pt_unpad is not None:
        r = oracle.racha_imprimible(pt_unpad)
        if r >= 24:
            return {"tipo": "ASCII_TEXT", "modo": f"unpad_{block_size}", "racha": r, "preview": pt_unpad[:96]}
    r_np = oracle.racha_imprimible(pt_nopad)
    if r_np >= 24:
        return {"tipo": "ASCII_TEXT", "modo": "nopad", "racha": r_np, "preview": pt_nopad[:96]}

    # 2. EBCDIC cp037 / cp500
    target_p = pt_unpad if pt_unpad is not None else pt_nopad
    for enc in ("cp037", "cp500"):
        try:
            dec_b = target_p.decode(enc, errors="ignore").encode("latin1")
            r_eb = oracle.racha_imprimible(dec_b)
            if r_eb >= 24:
                return {"tipo": f"EBCDIC_{enc.upper()}_TEXT", "modo": "ebcdic", "racha": r_eb, "preview": dec_b[:96]}
        except Exception:
            pass

    # 3. secp256k1 en unpadded y nopad (escaneo completo si <=64B o baja entropía; extremos si >64B)
    if pt_unpad and len(pt_unpad) >= 32:
        if len(pt_unpad) <= 64 or oracle.racha_imprimible(pt_unpad) >= 16 or oracle.entropia_shannon(pt_unpad) < 7.2:
            hit = oracle.check_secp256k1_matches(pt_unpad)
            if hit:
                return {"tipo": "SECP256K1_HIT", "modo": f"unpad_{block_size}", **hit}
        else:
            for off in {0, len(pt_unpad) - 32}:
                ok, w = oracle.check_secp256k1_privkey(pt_unpad[off:off + 32])
                if ok:
                    return {"tipo": "SECP256K1_HIT", "modo": f"unpad_{block_size}", "offset": off, "wallet": w}
    if len(pt_nopad) >= 32:
        offsets = [0, len(pt_nopad) - 32] if len(pt_nopad) > 64 else range(len(pt_nopad) - 31)
        for off in set(offsets):
            ok, w = oracle.check_secp256k1_privkey(pt_nopad[off:off + 32])
            if ok:
                return {"tipo": "SECP256K1_HIT", "modo": "nopad", "offset": off, "wallet": w}

    if check_entropy and pt_unpad is not None and len(pt_unpad) >= 32:
        ent = oracle.entropia_shannon(pt_unpad)
        umbral = min(6.8, math.log2(len(pt_unpad)) - 0.8)
        if ent < umbral:
            return {"tipo": "BAJA_ENTROPIA_ESTRUCTURADA", "entropia": ent, "modo": f"unpad_{block_size}", "preview": pt_unpad[:64]}

    return None


# ==============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS
# ==============================================================================

def verify_positive_controls():
    """Verifica controles positivos reales de gsmg_oracle.py y controles sintéticos de los nuevos KDFs/cifrados."""
    # Control real 1: ct_phase2.txt
    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    pw_p2 = hashlib.sha256(PHASE2_PW.encode()).hexdigest().encode("ascii")
    res_p2 = oracle.evaluar_candidato_aes(ct_p2, pw_p2, md="sha256")
    assert res_p2 and res_p2["valido"] and res_p2["accepted"] and res_p2["tipo"] == "ASCII_TEXT", f"Fallo control phase2: {res_p2}"

    # Control real 2: ct_phase3.txt
    with open(os.path.join(BASE_DIR, "ct_phase3.txt"), "rb") as f:
        ct_p3 = base64.b64decode(b"".join(f.read().split()))
    pw_p3 = hashlib.sha256(PHASE31_PW.encode()).hexdigest().encode("ascii")
    res_p3 = oracle.evaluar_candidato_aes(ct_p3, pw_p3, md="sha256")
    assert res_p3 and res_p3["valido"] and res_p3["accepted"] and res_p3["tipo"] == "ASCII_TEXT", f"Fallo control phase3: {res_p3}"

    # Control real 3: ct_phase32.txt
    with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
        ct_p32 = base64.b64decode(b"".join(f.read().split()))
    pw_p32 = hashlib.sha256(PHASE32_PW.encode()).hexdigest().encode("ascii")
    res_p32 = oracle.evaluar_candidato_aes(ct_p32, pw_p32, md="sha256")
    assert res_p32 and res_p32["valido"] and res_p32["accepted"] and res_p32["tipo"] == "ASCII_TEXT", f"Fallo control phase32: {res_p32}"

    # Control sintético 4: todos los 6 cifrados x 4 hashes EVP_BytesToKey
    salt_syn = b"SALTSYN8"
    pw_syn = b"gsmg_positive_control_passphrase_2026"
    pt_syn = b"CONTROL_POSITIVO_GSMG_KDF_CIPHERS_VERIFICATION_STRING_123456"
    for md_name in ("sha512", "sha1", "sha384", "ripemd160"):
        for cname, (alg_cls, klen, ivlen, mname) in CIPHER_SPECS.items():
            k, iv = evp_bytes_to_key(pw_syn, salt_syn, md_name, klen, ivlen)
            bs = 8 if cname in ("BF-CBC", "DES-EDE3-CBC") else 16
            if mname == "CBC":
                pad_n = bs - (len(pt_syn) % bs)
                pt_in = pt_syn + bytes([pad_n]) * pad_n
                mode_obj = modes.CBC(iv)
            else:
                pt_in = pt_syn
                mode_obj = modes.CTR(iv)
            enc = Cipher(alg_cls(k), mode_obj, backend=default_backend()).encryptor()
            ct_syn = enc.update(pt_in) + enc.finalize()
            pt_out = decrypt_with_spec(ct_syn, cname, k, iv)
            res = eval_plaintext_strict(pt_out, block_size=(bs if mname == "CBC" else 0))
            assert res and res["tipo"] == "ASCII_TEXT" and pt_syn in pt_out, f"Fallo control sintético {cname}/{md_name}: {res}"

    # Control sintético 5: PBKDF2-HMAC-SHA256 / SHA512 y AES raw -K (CBC/CTR/OFB)
    for md_name in ("sha256", "sha512"):
        dk = hashlib.pbkdf2_hmac(md_name, pw_syn, salt_syn, 1000, 48)
        k, iv = dk[:32], dk[32:48]
        pad_n = 16 - (len(pt_syn) % 16)
        enc = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).encryptor()
        ct_syn = enc.update(pt_syn + bytes([pad_n]) * pad_n) + enc.finalize()
        pt_out = decrypt_aes_raw_mode(ct_syn, k, iv, "CBC")
        res = eval_plaintext_strict(pt_out, block_size=16)
        assert res and res["tipo"] == "ASCII_TEXT", f"Fallo control PBKDF2 {md_name}"

    for mname in ("CBC", "CTR", "OFB"):
        k32 = hashlib.sha256(b"raw_k_control").digest()
        iv16 = b"\x00" * 16
        pt_in = pt_syn + bytes([16 - (len(pt_syn) % 16)]) * (16 - (len(pt_syn) % 16)) if mname == "CBC" else pt_syn
        m_obj = modes.CBC(iv16) if mname == "CBC" else (modes.CTR(iv16) if mname == "CTR" else modes.OFB(iv16))
        enc = Cipher(algorithms.AES(k32), m_obj, backend=default_backend()).encryptor()
        ct_syn = enc.update(pt_in) + enc.finalize()
        pt_out = decrypt_aes_raw_mode(ct_syn, k32, iv16, mname)
        res = eval_plaintext_strict(pt_out, block_size=(16 if mname == "CBC" else 0))
        assert res and res["tipo"] == "ASCII_TEXT", f"Fallo control AES raw {mname}"

    # Control sintético 6: secp256k1 con escalar = 1 (punto generador G)
    sk1 = ecdsa.SigningKey.from_secret_exponent(1, curve=ecdsa.SECP256k1)
    vk1 = sk1.verifying_key
    x1 = vk1.pubkey.point.x()
    y1 = vk1.pubkey.point.y()
    comp1 = (b"\x02" if y1 % 2 == 0 else b"\x03") + x1.to_bytes(32, "big")
    assert comp1.hex() == "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"
    ok1, _ = oracle.check_secp256k1_privkey((1).to_bytes(32, "big"))
    assert ok1 is False

    print(
        f"[CONTROLES POSITIVOS PASS] "
        f"phase2(racha={res_p2['racha']}) | phase3(racha={res_p3['racha']}) | phase32(racha={res_p32['racha']}) | "
        f"24 sintéticos EVP + 2 PBKDF2 + 3 raw-K + secp256k1 G OK"
    )


# ==============================================================================
# 2. CORPUS MAESTRO DE SEMILLAS + NADDISEO_AUDIT
# ==============================================================================

def build_master_corpus():
    seen = set()
    seeds = []

    def add_seed(val):
        b = val.encode("utf-8") if isinstance(val, str) else val
        if b and b not in seen:
            seen.add(b)
            seeds.append(b)

    canonical = [
        # Fase 0 & 1
        "gsmg.io/theseedisplanted",
        "theseedisplanted",
        "followthewhiterabbit",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself",
        # Fase 2 / 3.1
        PHASE2_PW,
        *PHASE31_PARTS,
        PHASE31_PW,
        hashlib.sha256(PHASE31_PW.encode()).hexdigest(),
        # Fase 3.2
        *PHASE32_PARTS,
        PHASE32_PW,
        hashlib.sha256(PHASE32_PW.encode()).hexdigest(),
        "thematrixhasyou",
        "THEMATRIXHASYOU",
        "oneforonefourforone",
        "fubcdora/lethingkymvpszjqwx.",
        "fubcdoracletingkymvps",
        # Decentraland & SalPhaseIon entrada
        "HASHTHETEXT",
        "hashthetext",
        SALPH_INPUT,
        SALPH_HASH,
        # SalPhaseIon tokens canónicos
        "thispassword",
        "ourfirsthintisyourlastcommand",
        "enter",
        "anstoo",
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "shabef",
        "shabefanstoo",
        "ciaobellao",
        "enterthispassword",
        "thispasswordenter",
        "thispasswordanstoo",
        "enterthispasswordanstoo",
        "matrixsumlistlastwordsbeforearchichoicethispasswordenter",
        "matrixsumlistlastwordsbeforearchichoicethispasswordenteranstoo",
        "matrixsumlistlastwordsbeforearchichoiceourfirsthintisyourlastcommandthispasswordenteranstoo",
        "lastwordsbeforearchichoice",
        M91,
        M91.lower(),
        TAIL64,
        TAIL64.lower(),
        HEAD21,
        HEAD21.lower(),
        VIC149,
        DBBI,
        FAED,
        AGDA,
        CFOB,
        ABBA1,
        ABBA2,
        ARCHITECT_MONOLOGUE,
        S1141,
        # Combinaciones directas SalPhaseIon
        "thispasswordenterciaobellao",
        "matrixsumlistciaobellao",
        "yinyang",
        "yingyang",
        "ying yang",
        "cosmicduality",
        "CosmicDuality",
        "cosmic duality",
        "salphaseion",
        "SalPhaseIon",
        "salphation",
        # Nuevas pistas extraídas de naddiseo_audit/ (unverified__*.md y PNGs)
        "EO11110",
        "0xf7",
        "f7",
        "11110111",
        "111101110011110110010010",
        "5binary",
        "fefefe",
        "FEFEFE",
        "101010",
        "101 010",
        "42",
        "104",
        "163",
        "111000",
        "110000",
        "fff200",
        "3f48cc",
        "9",
        "15",
        "915",
        "159",
        "yellowblueprimes",
        "2357",
        "2,3,5,7",
        "primepart",
        "theprimepart",
        "primenumber",
        "R=18A=1B=2",
        "1812",
        "1812bit",
        "21",
        "RAB",
        "rab",
        "There is Another DOOR",
        "thereisanotherdoor",
        "anotherdoor",
        "omikron",
        "zeroedout",
        "zeroed out",
        "theoryofeverything",
        "thetheoryofeverything",
        "sqrt(-1)",
        "light",
        "3rddoor",
        "thehardestpartisdone",
        "1357",
        "obscureintel",
        "tinyhint",
        "atinyhint",
        "myclosefriends",
        "closefriends",
        "66573",
        "secretinmyhead",
        "tinyfraction",
        "140",
        "hundredfourty",
        # Nuevos cruces naddiseo_audit x SalPhaseIon
        "thispassword42",
        "42thispassword",
        "enter42",
        "matrixsumlist42",
        "thispassword1812",
        "thispassword2357",
        "thispasswordanotherdoor",
        "thispasswordtheoryofeverything",
        "thispasswordmyclosefriends",
        "thispasswordyinyang",
        "matrixsumlistyinyang",
        "yinyangmatrixsumlist",
        "lastwordsbeforearchichoiceciaobellao",
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang",
        PHASE32_PW + "thispassword",
        PHASE32_PW + "thispasswordenter",
        PHASE32_PW + "ciaobellao",
        PHASE32_PW + M91,
        PHASE32_PW + M91.lower(),
    ]

    for s in canonical:
        add_seed(s)

    # Añadir también sha256 hex de cada semilla base (sin duplicar si ya es hex)
    base_list = list(seeds)
    for b in base_list:
        hx = hashlib.sha256(b).hexdigest().encode("ascii")
        add_seed(hx)

    return seeds, base_list


# ==============================================================================
# 3. "SEVEN INTERTWINED PASSWORDS" (colecciones canónicas de 7 claves/tokens)
# ==============================================================================

SEVEN_COLLECTIONS = {
    "P31_7tokens": PHASE31_PARTS,
    "PHASES_7answers": [
        "theseedisplanted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "causality",
        PHASE31_PW,
        PHASE32_PW,
        SALPH_HASH,
        M91,
    ],
    "SALPH_7decoded": [
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "thispassword",
        "ourfirsthintisyourlastcommand",
        "enter",
        "anstoo",
        "ciaobellao",
    ],
    "SALPH_7segments_raw": [
        DBBI,
        ABBA1,
        FAED,
        AGDA,
        CFOB,
        ABBA2,
        "shabefanstoo",
    ],
    "KEYWORDS_7master": [
        "theseedisplanted",
        "causality",
        "THEMATRIXHASYOU",
        "jacquefresco",
        "matrixsumlist",
        "yellowblueprimes",
        "ciaobellao",
    ],
    "P32_SALPH_7": [
        "jacquefresco",
        "giveitjustonesecond",
        "heisenbergsuncertaintyprinciple",
        "THEMATRIXHASYOU",
        "thispassword",
        "enter",
        "matrixsumlist",
    ],
    "M91_7x13": [M91[i * 13:(i + 1) * 13] for i in range(7)],
    "DBBI_7x13": [DBBI[i * 13:(i + 1) * 13] for i in range(7)],
    "SALPH_COSMIC_7": [
        "yellow",
        "blue",
        "primes",
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "yinyang",
        "thispassword",
    ],
}


def build_intertwined7():
    """
    Genera variantes de entrelazado sobre cada colección de 7:
    - string_candidates: entrelazados carácter a carácter (corto, completo, cíclico max_len),
      palabra a palabra / concatenaciones ordenadas, y representaciones hex ASCII de XOR/HMAC/Merkle.
    - raw_keys_32: llaves binarias de 32 bytes (XOR de 7 SHA256, cadenas HMAC-SHA256, árboles Merkle SHA256)
      para probar directamente como -K en AES-256-CBC/CTR/OFB y contra secp256k1.
    """
    str_seen = set()
    str_cands = []
    raw32_seen = set()
    raw32_cands = []  # list of (label, bytes32)

    def add_str(s: str):
        b = s.encode("utf-8")
        if b and b not in str_seen:
            str_seen.add(b)
            str_cands.append(b)
        hx = hashlib.sha256(b).hexdigest().encode("ascii")
        if hx not in str_seen:
            str_seen.add(hx)
            str_cands.append(hx)

    def add_raw32(lbl: str, b32: bytes):
        assert len(b32) == 32
        if b32 not in raw32_seen:
            raw32_seen.add(b32)
            raw32_cands.append((lbl, b32))
        add_str(b32.hex())
        if b32 not in str_seen:
            str_seen.add(b32)
            str_cands.append(b32)

    for cname, items in SEVEN_COLLECTIONS.items():
        assert len(items) == 7
        min_l = min(len(x) for x in items)
        max_l = max(len(x) for x in items)

        # a) Entrelazado carácter a carácter corto (hasta min_len)
        rr_short = "".join("".join(p[i] for p in items) for i in range(min_l))
        add_str(rr_short)
        add_str(rr_short.lower())

        # b) Entrelazado carácter a carácter completo (sin relleno)
        rr_full = "".join("".join(ch for ch in tup if ch) for tup in itertools.zip_longest(*items, fillvalue=""))
        add_str(rr_full)
        add_str(rr_full.lower())

        # c) Entrelazado carácter a carácter cíclico/módulo hasta max_len
        rr_cyc = "".join("".join(p[i % len(p)] for p in items) for i in range(max_l))
        add_str(rr_cyc)
        add_str(rr_cyc.lower())

        # d) Entrelazado palabra a palabra / token a token (directo, alternado pares/impares, reverso, espiral)
        add_str("".join(items))
        add_str(" ".join(items))
        add_str("".join(items[i] for i in [0, 2, 4, 6, 1, 3, 5]))
        add_str("".join(items[i] for i in [0, 6, 1, 5, 2, 4, 3]))
        add_str("".join(reversed(items)))
        # Si los elementos tienen palabras separadas por espacio (ej. FEN o phrases)
        word_lists = [x.split() for x in items]
        w_rr = " ".join(w for tup in itertools.zip_longest(*word_lists, fillvalue=None) for w in tup if w is not None)
        add_str(w_rr)

        # Hashes SHA256 individuales de las 7 piezas
        h_list = [hashlib.sha256(x.encode("utf-8")).digest() for x in items]

        # e) XOR binario de los 7 SHA256
        xor32 = bytearray(32)
        for h in h_list:
            for j in range(32):
                xor32[j] ^= h[j]
        add_raw32(f"{cname}:xor7", bytes(xor32))

        # f) Cadena HMAC-SHA256 secuencial (adelante, reversa, semilla inicial 0 y semilla inicial sha256(p0))
        cur = h_list[0]
        for x in items[1:]:
            cur = hmac.new(cur, x.encode("utf-8"), hashlib.sha256).digest()
        add_raw32(f"{cname}:hmac_fwd_h", cur)

        cur_rev = h_list[-1]
        for x in reversed(items[:-1]):
            cur_rev = hmac.new(cur_rev, x.encode("utf-8"), hashlib.sha256).digest()
        add_raw32(f"{cname}:hmac_rev_h", cur_rev)

        cur_k = b"\x00" * 32
        for x in items:
            cur_k = hmac.new(x.encode("utf-8"), cur_k, hashlib.sha256).digest()
        add_raw32(f"{cname}:hmac_key_msg", cur_k)

        cur_m = hashlib.sha256(items[0].encode("utf-8")).digest()
        for h in h_list[1:]:
            cur_m = hmac.new(cur_m, h, hashlib.sha256).digest()
        add_raw32(f"{cname}:hmac_hash_chain", cur_m)

        # g) Árbol Merkle SHA256 (duplicando hoja impar vs promoción directa)
        # Variante 1: estándar Bitcoin (duplicar último nodo si impar)
        lvl = list(h_list)
        while len(lvl) > 1:
            if len(lvl) % 2 == 1:
                lvl.append(lvl[-1])
            lvl = [hashlib.sha256(lvl[i] + lvl[i + 1]).digest() for i in range(0, len(lvl), 2)]
        add_raw32(f"{cname}:merkle_dup", lvl[0])

        # Variante 2: promoción directa sin duplicar
        lvl2 = list(h_list)
        while len(lvl2) > 1:
            nxt = []
            for i in range(0, len(lvl2), 2):
                if i + 1 < len(lvl2):
                    nxt.append(hashlib.sha256(lvl2[i] + lvl2[i + 1]).digest())
                else:
                    nxt.append(lvl2[i])
            lvl2 = nxt
        add_raw32(f"{cname}:merkle_promo", lvl2[0])

    return str_cands, raw32_cands


# ==============================================================================
# 4. HIPÓTESIS #66573 (AMIGOS) + THEORY OF EVERYTHING (42) + PRIMOS GEMELOS
# ==============================================================================

def build_66573_toe_candidates():
    seen = set()
    cands = []

    def add_cand(s: str):
        b = s.encode("utf-8")
        if b and b not in seen:
            seen.add(b)
            cands.append(b)
        hx = hashlib.sha256(b).hexdigest().encode("ascii")
        if hx not in seen:
            seen.add(hx)
            cands.append(hx)

    amicable_tokens = [
        "220", "284", "220284", "284220", "220 284", "220,284",
        "1184", "1210", "11841210", "12101184", "1184 1210",
        "2620", "2924", "5020", "5564", "6232", "6368",
        "amicable", "amicablenumbers", "closefriends", "myclosefriends",
    ]
    toe_tokens = [
        "42", "E8", "e8", "hawking", "stephenhawking", "theoryofeverything",
        "thetheoryofeverything", "mtheory", "stringtheory", "sqrt(-1)", "104", "140", "fefefe",
    ]
    twin_primes = [
        "35", "57", "1113", "1719", "2931", "4143",
        "3 5", "5 7", "11 13", "17 19", "29 31",
        "3,5", "5,7", "11,13", "17,19", "29,31",
        "357", "2357", "3557111317192931",
    ]
    specials = amicable_tokens + toe_tokens + twin_primes

    anchors = [
        "thispassword",
        "enter",
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "ourfirsthintisyourlastcommand",
        "anstoo",
        "ciaobellao",
        "thispasswordenter",
        "matrixsumlistlastwordsbeforearchichoice",
        "yinyang",
        "yingyang",
        "cosmicduality",
        "cosmic",
        "yellowblueprimes",
        M91,
        M91.lower(),
        PHASE32_PW,
        SALPH_HASH,
    ]

    for sp in specials:
        add_cand(sp)
        for anc in anchors:
            add_cand(f"{anc}{sp}")
            add_cand(f"{sp}{anc}")
            add_cand(f"{anc} {sp}")
            add_cand(f"{sp} {anc}")

    # Pares (220, 284) y (42) con múltiples anclas SalPhaseIon/Cosmic
    for a, b in [("220", "284"), ("284", "220"), ("1184", "1210"), ("42", "E8"), ("3", "5"), ("5", "7"), ("11", "13"), ("17", "19"), ("29", "31")]:
        for anc in ["thispassword", "enter", "matrixsumlist", "lastwordsbeforearchichoice", "yinyang", "cosmicduality", M91.lower()]:
            add_cand(f"{a}{anc}{b}")
            add_cand(f"{a} {anc} {b}")
            add_cand(f"{anc}{a}{b}")
            add_cand(f"{anc} {a} {b}")

    return cands


# ==============================================================================
# WORKER MULTIPROCESO PARA PBKDF2 (para cubrir hasta iter=100000 rápidamente)
# ==============================================================================

_WORKER_TARGETS = None

def _init_pbkdf2_worker(targets_dict):
    global _WORKER_TARGETS
    _WORKER_TARGETS = targets_dict


def _evp_worker_task(args):
    mds, ciphers, cands_chunk, tag = args
    hits = []
    evals = 0
    pkcs7_noise = 0
    for pw in cands_chunk:
        for fn, ct_raw in _WORKER_TARGETS.items():
            salt = ct_raw[8:16]
            ct_enc = ct_raw[16:]
            for md_name in mds:
                for cname in ciphers:
                    evals += 1
                    _, klen, ivlen, mname = CIPHER_SPECS[cname]
                    key, iv = evp_bytes_to_key(pw, salt, md_name, klen, ivlen)
                    pt = decrypt_with_spec(ct_enc, cname, key, iv)
                    bs = (8 if cname in ("BF-CBC", "DES-EDE3-CBC") else 16) if mname == "CBC" else 0
                    if bs and unpad_pkcs7_bs(pt, bs) is not None:
                        pkcs7_noise += 1
                    res = eval_plaintext_strict(pt, block_size=bs)
                    if res:
                        hits.append((f"{tag}-{md_name}", cname, fn, res, pw[:48]))
    return evals, pkcs7_noise, hits


def _pbkdf2_worker_task(args):
    md_name, iterations, cands_chunk = args
    hits = []
    evals = 0
    pkcs7_noise = 0
    for pw in cands_chunk:
        for fn, ct_raw in _WORKER_TARGETS.items():
            salt = ct_raw[8:16]
            ct_enc = ct_raw[16:]
            dk = hashlib.pbkdf2_hmac(md_name, pw, salt, iterations, 48)
            k, iv = dk[:32], dk[32:48]
            for mname in ("CBC", "CTR"):
                evals += 1
                pt = decrypt_aes_raw_mode(ct_enc, k, iv, mname)
                if mname == "CBC" and unpad_pkcs7_bs(pt, 16) is not None:
                    pkcs7_noise += 1
                res = eval_plaintext_strict(pt, block_size=(16 if mname == "CBC" else 0))
                if res:
                    hits.append((f"PBKDF2-{md_name}-iter{iterations}", f"AES-256-{mname}", fn, res, pw[:48]))
    return evals, pkcs7_noise, hits


# ==============================================================================
# EJECUCIÓN PRINCIPAL
# ==============================================================================

def load_targets():
    targets = {}
    for fn in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"):
        with open(os.path.join(BASE_DIR, fn), "rb") as f:
            targets[fn] = base64.b64decode(b"".join(f.read().split()))
    return targets


def check_secp_batch(cands, label_prefix, hits_list):
    secp_evals = 0
    for k in cands:
        secp_evals += 1
        ok_d, w_d = oracle.check_secp256k1_privkey(hashlib.sha256(k).digest())
        if ok_d:
            hits_list.append((label_prefix, "secp256k1_sha256", w_d, k[:48]))
        if len(k) == 32:
            secp_evals += 1
            ok_r, w_r = oracle.check_secp256k1_privkey(k)
            if ok_r:
                hits_list.append((label_prefix, "secp256k1_raw32", w_r, k[:48]))
        elif len(k) == 64:
            try:
                raw32 = bytes.fromhex(k.decode("ascii"))
                secp_evals += 1
                ok_h, w_h = oracle.check_secp256k1_privkey(raw32)
                if ok_h:
                    hits_list.append((label_prefix, "secp256k1_hex32", w_h, k[:48]))
            except Exception:
                pass
    return secp_evals


def main():
    t_start = time.perf_counter()
    print("=== FRENTE 3: AUDITORÍA DE KDFs FALTANTES + 7 INTERTWINED + #66573 / ToE ===")
    verify_positive_controls()
    targets = load_targets()

    # 1. Construir corpus
    master_seeds, master_base = build_master_corpus()
    inter_str, inter_raw32 = build_intertwined7()
    friends_toe_cands = build_66573_toe_candidates()

    # Unión deduplicada para barrido EVP_BytesToKey faltante
    all_seen = set()
    all_cands = []
    for lst in (master_seeds, inter_str, friends_toe_cands):
        for x in lst:
            if x not in all_seen:
                all_seen.add(x)
                all_cands.append(x)

    # Semillas nuevas (no estaban en los básicos de compuerta2) para completar PBKDF2-SHA256 iter=10000 sobre ellas
    new_only_seen = set()
    new_only_cands = []
    for lst in (inter_str, friends_toe_cands):
        for x in lst:
            if x not in new_only_seen:
                new_only_seen.add(x)
                new_only_cands.append(x)

    print(
        f"Corpus construido: master_base={len(master_base)}, master_full={len(master_seeds)}, "
        f"intertwined7_str={len(inter_str)}, intertwined7_raw32={len(inter_raw32)}, "
        f"#66573+ToE={len(friends_toe_cands)} | UNION UNICA={len(all_cands)}"
    )

    real_hits = []
    secp_evals = 0
    evp_evals = 0
    evp_pkcs7_noise = 0
    rawk_evals = 0
    pbkdf2_evals = 0
    pbkdf2_pkcs7_noise = 0

    # 2. Chequeo directo secp256k1 sobre todo el corpus + raw32
    secp_evals += check_secp_batch(all_cands, "all_cands", real_hits)
    for lbl, r32 in inter_raw32:
        secp_evals += 1
        ok_r, w_r = oracle.check_secp256k1_privkey(r32)
        if ok_r:
            real_hits.append(("intertwined7_raw32", lbl, w_r, r32.hex()))
        secp_evals += 1
        ok_h, w_h = oracle.check_secp256k1_privkey(hashlib.sha256(r32).digest())
        if ok_h:
            real_hits.append(("intertwined7_sha256_raw32", lbl, w_h, r32.hex()))
    print(f"[FASE A] secp256k1 directo completado: {secp_evals} evaluaciones, hits={len(real_hits)}")

    # 3. Barrido raw -K (AES-256-CBC/CTR/OFB con IV=0, IV=salt+salt, IV=salt+0) sobre las llaves de 32 bytes de "7 intertwined"
    #    y también sobre sha256(seed).digest() de todo el corpus base + intertwined + #66573
    raw32_pool = list(inter_raw32)
    raw32_pool_set = {r for _, r in raw32_pool}
    for b in master_base + new_only_cands[:300]:
        d = hashlib.sha256(b).digest()
        if d not in raw32_pool_set:
            raw32_pool_set.add(d)
            raw32_pool.append((f"sha256({b[:24]!r})", d))

    for lbl, k32 in raw32_pool:
        for fn, ct_raw in targets.items():
            salt = ct_raw[8:16]
            ct_enc = ct_raw[16:]
            ivs = [b"\x00" * 16, salt + salt, salt + b"\x00" * 8]
            for iv16 in ivs:
                for mname in ("CBC", "CTR", "OFB"):
                    rawk_evals += 1
                    pt = decrypt_aes_raw_mode(ct_enc, k32, iv16, mname)
                    res = eval_plaintext_strict(pt, block_size=(16 if mname == "CBC" else 0))
                    if res:
                        real_hits.append(("RAW_KEY_32", mname, fn, lbl, res))
    print(f"[FASE B] Barrido RAW -K (AES-256-CBC/CTR/OFB): {rawk_evals} evaluaciones, hits={len(real_hits)}")

    # 4. Barrido EVP_BytesToKey FALTANTES: sha512, sha1, sha384, ripemd160 x 6 cifrados x 3 candados
    #    (NO repite sha256 ni md5 de sweep_compuerta2.py)
    workers = min(12, os.cpu_count() or 4)

    def chunk_list(lst, n_chunks):
        sz = max(1, (len(lst) + n_chunks - 1) // n_chunks)
        return [lst[i:i + sz] for i in range(0, len(lst), sz)]

    t_evp = time.perf_counter()
    missing_mds = ("sha512", "sha1", "sha384", "ripemd160")
    all_ciphers = tuple(CIPHER_SPECS.keys())
    evp_tasks = [(missing_mds, all_ciphers, ch, "EVP") for ch in chunk_list(all_cands, workers)]
    with ProcessPoolExecutor(max_workers=workers, initializer=_init_pbkdf2_worker, initargs=(targets,)) as ex:
        for ev, p7n, hts in ex.map(_evp_worker_task, evp_tasks):
            evp_evals += ev
            evp_pkcs7_noise += p7n
            real_hits.extend(hts)
    print(
        f"[FASE C] EVP_BytesToKey faltante ({len(all_cands)} semillas x 4 MDs x 6 cifrados x 3 candados, workers={workers}): "
        f"{evp_evals} evaluaciones en {time.perf_counter()-t_evp:.2f}s | pkcs7_ruido={evp_pkcs7_noise} | hits={len(real_hits)}"
    )

    # 5. También probar EVP sha256 y md5 sobre el subconjunto NUEVO de "7 intertwined" + "#66573/ToE"
    t_evp2 = time.perf_counter()
    extra_evp_evals = 0
    extra_tasks = [(("sha256", "md5"), all_ciphers, ch, "EVP-NEW") for ch in chunk_list(new_only_cands, workers)]
    with ProcessPoolExecutor(max_workers=workers, initializer=_init_pbkdf2_worker, initargs=(targets,)) as ex:
        for ev, _, hts in ex.map(_evp_worker_task, extra_tasks):
            extra_evp_evals += ev
            real_hits.extend(hts)
    print(f"[FASE D] EVP sha256/md5 sobre semillas nuevas (intertwined7 + #66573/ToE): {extra_evp_evals} evaluaciones en {time.perf_counter()-t_evp2:.2f}s | hits={len(real_hits)}")

    # 6. Barrido PBKDF2-HMAC-SHA256 y PBKDF2-HMAC-SHA512 con iteraciones alternativas
    #    Iteraciones rápidas (1, 1000, 2048, 4096) sobre TODAS las semillas únicas (all_cands)
    #    Iteraciones altas (10000, 100000) sobre el núcleo canónico + intertwined7 + #66573/ToE (curado sin repetir sha256 iter=10000 en master básico)
    t_pb = time.perf_counter()
    tasks = []

    # Fast iters: 1, 1000, 2048, 4096 en sha256 y sha512 sobre all_cands
    for md_name in ("sha256", "sha512"):
        for iters in (1, 1000, 2048, 4096):
            for ch in chunk_list(all_cands, workers):
                tasks.append((md_name, iters, ch))

    # Núcleo curado para iter=10000 y iter=100000 (~180 semillas clave)
    core_high_iter = []
    chi_seen = set()
    core_priority = (
        master_base[:80]
        + [x for x in new_only_cands if len(x) <= 256][:120]
    )
    for x in core_priority:
        if x not in chi_seen:
            chi_seen.add(x)
            core_high_iter.append(x)
    core_high_iter = core_high_iter[:160]

    # sha512 @ 10000 y 100000; sha256 @ 10000 (solo nuevas) y 100000
    for ch in chunk_list(core_high_iter, workers):
        tasks.append(("sha512", 10000, ch))
        tasks.append(("sha512", 100000, ch))
        tasks.append(("sha256", 100000, ch))
    new_high = [x for x in new_only_cands if len(x) <= 256][:100]
    for ch in chunk_list(new_high, workers):
        tasks.append(("sha256", 10000, ch))

    with ProcessPoolExecutor(max_workers=workers, initializer=_init_pbkdf2_worker, initargs=(targets,)) as ex:
        for ev, p7n, hts in ex.map(_pbkdf2_worker_task, tasks):
            pbkdf2_evals += ev
            pbkdf2_pkcs7_noise += p7n
            real_hits.extend(hts)

    print(
        f"[FASE E] PBKDF2-HMAC-SHA256/SHA512 (workers={workers}): {pbkdf2_evals} evaluaciones en "
        f"{time.perf_counter()-t_pb:.2f}s | pkcs7_ruido={pbkdf2_pkcs7_noise} | hits={len(real_hits)}"
    )

    total_ops = secp_evals + rawk_evals + evp_evals + extra_evp_evals + pbkdf2_evals
    print("\n=== RESUMEN FINAL FRENTE 3 ===")
    print(f"Tiempo total: {time.perf_counter() - t_start:.2f}s")
    print(f"Operaciones totales: {total_ops:,}")
    print(f"  - secp256k1 directo: {secp_evals:,}")
    print(f"  - RAW -K (AES-256 CBC/CTR/OFB): {rawk_evals:,}")
    print(f"  - EVP_BytesToKey faltantes (sha512/sha1/sha384/ripemd160 x 6 cifrados): {evp_evals:,}")
    print(f"  - EVP sha256/md5 sobre semillas nuevas: {extra_evp_evals:,}")
    print(f"  - PBKDF2-HMAC-SHA256/512 (1, 1000, 2048, 4096, 10000, 100000): {pbkdf2_evals:,}")
    print(f"Hits reales encontrados: {len(real_hits)}")
    for h in real_hits[:50]:
        print("  HIT:", h)


if __name__ == "__main__":
    main()
