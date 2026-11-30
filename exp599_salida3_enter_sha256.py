"""
EXP 599 (SALIDA 3): Auditoria del efecto real de `enter` (`\n`, 0x0a) dentro de la preimagen
de SHA-256 en tuberia Linux (`echo "respuesta" | sha256sum`) sobre `salph_inner`
(`ct_salphaseion.txt`), `ct_p32_trailing.txt` y `ct_cosmic.txt`, incluyendo candidatos de
inversion de receta (Exps 590-594) y analisis de anomalia/ablacion.
"""

from __future__ import annotations

import base64
import hashlib
import math
import os
import random
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes, padding as sym_padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

REPO_GSMG = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
if str(REPO_GSMG) not in sys.path:
    sys.path.insert(0, str(REPO_GSMG))

import gsmg_oracle  # noqa: E402

BACKEND = default_backend()
PRINT_RUN12_RE = re.compile(rb"[\x20-\x7e\x09\x0a\x0d]{12,}")
PRINT_RUN24_RE = re.compile(rb"[\x20-\x7e\x09\x0a\x0d]{24,}")


# ==============================================================================
# Constantes Canonicas Verificadas del Puzzle GSMG 5 BTC
# ==============================================================================
PHASE0_TEXT = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
PHASE0_SLUG = "theseedisplanted"
PHASE0_URL = "gsmg.io/theseedisplanted"
PHASE1_ANS = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
PHASE1_REDIRECT = "choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself"
PHASE2_ANS = "causality"
PHASE31_HEXG = (
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
    "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
)
PHASE31_FEN = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
PHASE31_PARTS = ["causality", "Safenet", "Luna", "HSM", "11110", PHASE31_HEXG, PHASE31_FEN]
PHASE31_ANS = "".join(PHASE31_PARTS)
PHASE32_PARTS = ["jacquefresco", "giveitjustonesecond", "heisenbergsuncertaintyprinciple"]
PHASE32_ANS = "".join(PHASE32_PARTS)

MSL_ROW = "610876654997879"
MSL_COL = "8108108736759668"
MSL_DEC = "6108766549978798108108736759668"

VIC149 = (
    "151659431219724091691712137589518131415431314124281541913121812194331211716171"
    "37149110916631213131281491109166131412199114371612126021664313711154112"
)
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
M52 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalf"


def load_ct(name: str) -> bytes:
    raw = (REPO_GSMG / name).read_bytes().strip()
    return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


def load_soup() -> dict[str, str]:
    raw = (REPO_GSMG / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, agda, cfob, p3, p4 = raw.split("z")
    return {
        "raw": raw,
        "P0": p0,
        "dbbi": p0[:91],
        "abba1": p0[91:195],
        "faed": p0[195:],
        "AGDA": agda,
        "CFOB": cfob,
        "P3": p3,
        "P4": p4,
        "abba2": p4[:40],
        "H2_64": p4[40:104],
        "p4_tag": p4[104:],
    }


def encrypt_openssl_salted(pt: bytes, passphrase: bytes, salt: bytes, md: str = "sha256") -> bytes:
    padder = sym_padding.PKCS7(128).padder()
    padded = padder.update(pt) + padder.finalize()
    key, iv = gsmg_oracle.openssl_kdf(passphrase, salt, md=md)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=BACKEND)
    enc = cipher.encryptor()
    return b"Salted__" + salt + enc.update(padded) + enc.finalize()


def sha_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_raw(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()


# ==============================================================================
# 1. Controles Positivos Real y Sintetico
# ==============================================================================
def run_positive_controls() -> None:
    print("=" * 90)
    print("[1] CONTROLES POSITIVOS REAL Y SINTETICO")
    print("=" * 90)

    ct_p2 = load_ct("ct_phase2.txt")
    ct_p32 = load_ct("ct_phase32.txt")
    ct_p3 = load_ct("ct_phase3.txt")

    pw_p2 = sha_hex(PHASE2_ANS.encode("ascii")).encode("ascii")
    pw_p3 = sha_hex(PHASE31_ANS.encode("ascii")).encode("ascii")
    pw_p32 = sha_hex(PHASE32_ANS.encode("ascii")).encode("ascii")

    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2, md="sha256")
    res_p3 = gsmg_oracle.evaluar_candidato_aes(ct_p3, pw_p3, md="sha256")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, pw_p32, md="sha256")

    assert res_p2 is not None and res_p2.get("racha") == 648, f"Fallo ct_phase2: {res_p2}"
    assert res_p3 is not None and res_p3.get("racha") == 4090, f"Fallo ct_phase3: {res_p3}"
    assert res_p32 is not None and res_p32.get("racha") == 447, f"Fallo ct_phase32: {res_p32}"
    print(
        f"  [REAL PASS] ct_phase2 racha={res_p2['racha']} | "
        f"ct_phase3 racha={res_p3['racha']} | ct_phase32 racha={res_p32['racha']}"
    )

    # Control sintetico: echo "causality" | sha256sum | awk '{print $1}'
    synth_pt = b"SYNTH_CTRL_ECHO_NEWLINE_SHA256_PASS_0123456789ABCDEF_SALPHASEION"
    pw_with_nl = sha_hex(b"causality\n").encode("ascii")
    pw_no_nl = sha_hex(b"causality").encode("ascii")
    assert pw_with_nl != pw_no_nl

    synth_ct = encrypt_openssl_salted(synth_pt, pw_with_nl, b"SalPhSlt", md="sha256")
    res_fail = gsmg_oracle.evaluar_candidato_aes(synth_ct, pw_no_nl, md="sha256")
    res_pass = gsmg_oracle.evaluar_candidato_aes(synth_ct, pw_with_nl, md="sha256")
    assert res_fail is None, "sha256(b'causality') debio fallar en el control sintetico"
    assert res_pass is not None and res_pass.get("pt") == synth_pt and res_pass.get("racha") == len(synth_pt)
    print(
        f"  [SYNTH PASS] sha256(b'causality') -> None (FAIL esperado) | "
        f"sha256(b'causality\\n') -> racha={res_pass['racha']} (PASS exacto)"
    )

    # Control sintetico 2: sandwich shabef con \n interno y sha256sum salida "  -\n"
    pw_sand_nl = (sha_hex(b"ourfirsthintisyourlastcommand\n") + sha_hex(b"anstoo\n")).encode("ascii")
    pw_sand_no = (sha_hex(b"ourfirsthintisyourlastcommand") + sha_hex(b"anstoo")).encode("ascii")
    synth_ct2 = encrypt_openssl_salted(synth_pt, pw_sand_nl, b"12345678", md="sha256")
    assert gsmg_oracle.evaluar_candidato_aes(synth_ct2, pw_sand_no, md="sha256") is None
    res_sand = gsmg_oracle.evaluar_candidato_aes(synth_ct2, pw_sand_nl, md="sha256")
    assert res_sand is not None and res_sand.get("pt") == synth_pt
    print(
        f"  [SYNTH2 PASS] sandwich shabef sin \\n -> None | con \\n en ambas mitades -> racha={res_sand['racha']}"
    )


# ==============================================================================
# 2. Catalogo Completo de Preimagenes y Candidatos de Inversion (Exps 590-594)
# ==============================================================================
def build_catalog(soup: dict[str, str]) -> tuple[list[str], list[str], list[str]]:
    """
    Retorna:
      - all_tokens: catalogo completo de preimagenes unicas (orden determinista)
      - core_sandwich_tokens: subconjunto clave para producto cartesiano (A, B) de Familia 2
      - recipe_rev_tokens: candidatos especificos de inversion de receta (Exps 590-594)
    """
    canonical = [
        # Fase 0
        PHASE0_TEXT,
        PHASE0_SLUG,
        PHASE0_URL,
        # Fase 1
        PHASE1_ANS,
        PHASE1_REDIRECT,
        # Fase 2
        PHASE2_ANS,
        # Fase 3 / 3.1
        PHASE31_ANS,
        PHASE31_HEXG,
        PHASE31_FEN,
        "Safenet",
        "Luna",
        "HSM",
        "11110",
        "lastwordsbeforearchichoice",
        "thispassword",
        # Fase 3.2
        PHASE32_ANS,
        "jacquefresco",
        "giveitjustonesecond",
        "heisenbergsuncertaintyprinciple",
        "jacquefrescogiveitjustonesecond",
        # Cosmic / SalPhaseIon / Sopa
        "matrixsumlist",
        MSL_DEC,
        MSL_ROW,
        MSL_COL,
        "yellowblueprimes",
        "479484",
        "ciaobellao",
        "theone",
        "salvation",
        "yinyang",
        "yingyang",
        "cosmicduality",
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "anstoo",
        "shabef",
        "shabefanstoo",
        "enter",
        "salphaseion",
        "SalPhaseIon",
        "thematrixhasyou",
        "THEMATRIXHASYOU",
        "halfandbetterhalf",
        "hashthetext",
        "HASHTHETEXT",
        "dbbi",
        "faed",
        "abba1",
        "abba2",
        "S0",
        "s0",
        "M91",
        "m91",
        M91,
        M91.upper(),
        M52,
        M52.upper(),
        VIC149,
        soup["dbbi"],
        soup["faed"],
        soup["abba1"],
        soup["abba2"],
        soup["AGDA"],
        soup["CFOB"],
        soup["raw"],
    ]

    # Candidatos de inversion de receta (Exps 590-594)
    rev_full = [PHASE32_ANS, PHASE31_ANS, PHASE2_ANS, PHASE1_ANS, PHASE0_TEXT]
    rev_full_slug = [PHASE32_ANS, PHASE31_ANS, PHASE2_ANS, PHASE1_ANS, PHASE0_SLUG]
    rev_cosmic = ["cosmicduality", "salphaseion", "ciaobellao", M91] + rev_full
    rev_short = [PHASE32_ANS, PHASE2_ANS, PHASE1_ANS, PHASE0_SLUG]
    rev_soup = ["shabefanstoo", "enter", "ourfirsthintisyourlastcommand", "shabef", "thispassword", "lastwordsbeforearchichoice"]

    recipe_rev: list[str] = []
    for seq in (rev_full, rev_full_slug, rev_cosmic, rev_short, rev_soup):
        for sep in ("", "\n", " "):
            recipe_rev.append(sep.join(seq))
            recipe_rev.append(sep.join(s[::-1] for s in seq))

    # Inversion [::-1] de tokens individuales clave
    key_for_rev = [
        PHASE0_TEXT, PHASE0_SLUG, PHASE1_ANS, PHASE2_ANS, PHASE31_ANS, PHASE32_ANS,
        "ourfirsthintisyourlastcommand", "anstoo", "enter", "lastwordsbeforearchichoice",
        "thispassword", "matrixsumlist", MSL_DEC, "ciaobellao", "theone", "salvation",
        "yinyang", "yingyang", "479484", "yellowblueprimes", M91, M91.upper(),
    ]
    for tok in key_for_rev:
        recipe_rev.append(tok[::-1])

    # Pares firsthint + lastcommand (con/sin espacios, con/sin \n)
    first_hints = ["ourfirsthintisyourlastcommand", "theseedisplanted", PHASE0_TEXT, "matrixsumlist", "causality"]
    last_cmds = ["anstoo", "enter", "salvation", "theone", "ciaobellao", PHASE32_ANS, M91, "thispassword", "lastwordsbeforearchichoice"]
    for fh in first_hints:
        for lc in last_cmds:
            for sep in ("", " ", "\n"):
                recipe_rev.append(f"{fh}{sep}{lc}")
                recipe_rev.append(f"{lc}{sep}{fh}")

    # Comandos literales de consola (echo ...)
    echo_targets = [
        "causality", "theseedisplanted", "ourfirsthintisyourlastcommand", "anstoo",
        "enter", "salvation", "yinyang", "ciaobellao", "479484", PHASE32_ANS, M91,
    ]
    for t in echo_targets:
        recipe_rev.append(f'echo "{t}" | sha256sum')
        recipe_rev.append(f"echo '{t}' | sha256sum")
        recipe_rev.append(f"echo {t} | sha256sum")
        recipe_rev.append(f'echo -n "{t}" | sha256sum')
        recipe_rev.append(f"echo {t}")

    # Unificar preservando orden
    seen: set[str] = set()
    all_tokens: list[str] = []
    for item in canonical + recipe_rev:
        if item not in seen:
            seen.add(item)
            all_tokens.append(item)

    core_sandwich = [
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "anstoo",
        "shabef",
        "shabefanstoo",
        "enter",
        "causality",
        "theseedisplanted",
        PHASE0_TEXT,
        PHASE1_ANS,
        PHASE31_ANS,
        PHASE32_ANS,
        "lastwordsbeforearchichoice",
        "thispassword",
        "matrixsumlist",
        MSL_DEC,
        "yellowblueprimes",
        "479484",
        "ciaobellao",
        "theone",
        "salvation",
        "yinyang",
        "yingyang",
        M91,
        M91.upper(),
        "dbbi",
        "faed",
        "abba1",
        "abba2",
    ]
    # Asegurar unicidad en core_sandwich
    core_unique: list[str] = []
    cseen: set[str] = set()
    for t in core_sandwich:
        if t not in cseen:
            cseen.add(t)
            core_unique.append(t)

    return all_tokens, core_unique, list(dict.fromkeys(recipe_rev))


# ==============================================================================
# 3. Generacion de Familias 1, 2 y 3 (con trazabilidad por familia)
# ==============================================================================
def generate_families(
    all_tokens: list[str],
    core_tokens: list[str],
) -> tuple[dict[bytes, set[str]], dict[str, int], list[bytes]]:
    """
    Genera todas las passphrases candidatas mapeadas a sus familias de origen.
    Retorna:
      - cand_to_fams: dict[passphrase_bytes, set[family_label]]
      - fam_counts: conteo bruto generado por cada familia
      - pbkdf2_top: lista curada de ~240 passphrases clave para PBKDF2-10000
    """
    cand_to_fams: dict[bytes, set[str]] = defaultdict(set)
    fam_counts: dict[str, int] = defaultdict(int)
    pbkdf2_top: list[bytes] = []
    pbkdf2_seen: set[bytes] = set()

    def add_cand(pw: bytes, fam: str, is_top: bool = False) -> None:
        cand_to_fams[pw].add(fam)
        fam_counts[fam] += 1
        if is_top and pw not in pbkdf2_seen:
            pbkdf2_seen.add(pw)
            pbkdf2_top.append(pw)

    top_set = set(core_tokens)

    # --- FAMILIA 1: H = sha256(X + sep) en hex (lower/upper) y raw 32B ---
    for tok in all_tokens:
        b_tok = tok.encode("utf-8")
        is_top = tok in top_set
        for sep_lbl, sep_b in (("nl", b"\n"), ("crlf", b"\r\n"), ("none", b"")):
            dg = hashlib.sha256(b_tok + sep_b)
            hx = dg.hexdigest()
            raw = dg.digest()
            add_cand(hx.encode("ascii"), f"F1_hex_lower_{sep_lbl}", is_top=(is_top and sep_lbl == "nl"))
            add_cand(hx.upper().encode("ascii"), f"F1_hex_upper_{sep_lbl}", is_top=False)
            add_cand(raw, f"F1_raw32_{sep_lbl}", is_top=(is_top and sep_lbl == "nl"))

    # --- FAMILIA 2: Sandwich shabef: H1(A+sepA) + sepMid + H2(B+sepB) ---
    # 29 x 29 = 841 pares; con foco en combinaciones de sepA, sepB in ("", "\n", "\r\n") y sepMid in ("", "\n", " ")
    # Para mantener ejecucion agil y completa:
    # - Para los 12 tokens ultra-core: las 27 combinaciones de (sepA, sepB, sepMid) x 3 modos (direct, sha256, sha256+nl)
    # - Para todos los 29 x 29 pares: las 4 combinaciones principales de (sepA, sepB) in {(nl,nl), (nl,none), (none,nl), (crlf,crlf)} x sepMid in ("", "\n", " ") x 3 modos
    ultra_core = core_tokens[:12]
    ultra_set = set(ultra_core)

    seps_ab_full = [(b"", "0"), (b"\n", "n"), (b"\r\n", "rn")]
    seps_ab_main = [(b"\n", "n"), (b"", "0"), (b"\r\n", "rn")]

    # Precomputar hashes por (tok, sep_b)
    pre_hex: dict[tuple[str, bytes], str] = {}
    for tok in core_tokens:
        bt = tok.encode("utf-8")
        for sb in (b"", b"\n", b"\r\n"):
            pre_hex[(tok, sb)] = sha_hex(bt + sb)

    for a in core_tokens:
        for b in core_tokens:
            both_ultra = (a in ultra_set) and (b in ultra_set)
            ab_pairs = (
                [(sa, sb) for sa, _ in seps_ab_full for sb, _ in seps_ab_full]
                if both_ultra
                else [
                    (b"\n", b"\n"),
                    (b"\n", b""),
                    (b"", b"\n"),
                    (b"\r\n", b"\r\n"),
                ]
            )
            for sa, sb in ab_pairs:
                h1 = pre_hex[(a, sa)]
                h2 = pre_hex[(b, sb)]
                for sep_mid in ("", "\n", " "):
                    joined = f"{h1}{sep_mid}{h2}"
                    jb = joined.encode("ascii")
                    is_t = both_ultra and (sa == b"\n" and sb == b"\n" and sep_mid in ("", "\n"))
                    add_cand(jb, "F2_sandwich_direct", is_top=is_t)
                    add_cand(joined.upper().encode("ascii"), "F2_sandwich_direct_upper", is_top=False)
                    add_cand(sha_hex(jb).encode("ascii"), "F2_sandwich_sha256", is_top=is_t)
                    add_cand(sha_hex(jb + b"\n").encode("ascii"), "F2_sandwich_sha256_nl", is_top=is_t)

    # --- FAMILIA 3: Salida cruda de sha256sum (`<hex>  -` y `<hex>  -\n`) y doble-hash ---
    for tok in all_tokens:
        b_tok = tok.encode("utf-8")
        is_top = tok in top_set
        for sep_b, sep_lbl in ((b"\n", "nl"), (b"", "none"), (b"\r\n", "crlf")):
            hx = sha_hex(b_tok + sep_b)
            # Salidas literales de sha256sum
            out_dash = f"{hx}  -".encode("ascii")
            out_dash_nl = f"{hx}  -\n".encode("ascii")
            out_dash_crlf = f"{hx}  -\r\n".encode("ascii")
            out_nl = f"{hx}\n".encode("ascii")

            add_cand(out_dash, f"F3_sha256sum_dash_{sep_lbl}", is_top=(is_top and sep_lbl == "nl"))
            add_cand(out_dash_nl, f"F3_sha256sum_dash_nl_{sep_lbl}", is_top=(is_top and sep_lbl == "nl"))
            add_cand(out_dash_crlf, f"F3_sha256sum_dash_crlf_{sep_lbl}", is_top=False)
            add_cand(out_nl, f"F3_hex_nl_{sep_lbl}", is_top=(is_top and sep_lbl == "nl"))

            # Doble hash: echo $(echo X | sha256sum) | sha256sum
            # 1) echo "$(echo X | sha256sum)" | sha256sum -> sha256(out_dash + b"\n")
            add_cand(sha_hex(out_dash + b"\n").encode("ascii"), f"F3_double_echo_dash_nl_{sep_lbl}", is_top=(is_top and sep_lbl == "nl"))
            add_cand(sha_hex(out_dash).encode("ascii"), f"F3_double_dash_no_nl_{sep_lbl}", is_top=False)
            # 2) echo X | sha256sum | sha256sum -> sha256(out_dash_nl)
            add_cand(sha_hex(out_dash_nl).encode("ascii"), f"F3_pipe_sha256sum_twice_{sep_lbl}", is_top=(is_top and sep_lbl == "nl"))
            # 3) echo $(echo X | sha256sum | awk '{print $1}') | sha256sum -> sha256(hx + "\n")
            add_cand(sha_hex(out_nl).encode("ascii"), f"F3_double_hex_nl_{sep_lbl}", is_top=(is_top and sep_lbl == "nl"))

    return cand_to_fams, dict(fam_counts), pbkdf2_top


# ==============================================================================
# 4. Evaluador Multi-KDF + Detector de Anomalias (racha >= 12 o entropia < 7.2)
# ==============================================================================
def inspect_plaintext_anomalies(
    pt: bytes,
    target_name: str,
    kdf_name: str,
    pw: bytes,
    anomalies: list[dict],
    hits: list[dict],
) -> None:
    pt_unpad = gsmg_oracle.unpad_pkcs7(pt)
    # 1. Chequeo estricto con gsmg_oracle-equivalente (SECP256K1 + racha >= 24)
    if pt_unpad is not None and len(pt_unpad) >= 32:
        offs = range(len(pt_unpad) - 31) if len(pt_unpad) <= 128 else [0, len(pt_unpad) - 32]
        for off in offs:
            ok, wallet = gsmg_oracle.check_secp256k1_privkey(pt_unpad[off : off + 32])
            if ok:
                hits.append({
                    "target": target_name, "kdf": kdf_name, "tipo": "SECP256K1_UNPAD",
                    "wallet": wallet, "offset": off, "pw": pw[:80], "pt": pt_unpad,
                })
    if len(pt) >= 32:
        offs = range(len(pt) - 31) if len(pt) <= 64 else [0, len(pt) - 32]
        for off in offs:
            ok, wallet = gsmg_oracle.check_secp256k1_privkey(pt[off : off + 32])
            if ok:
                hits.append({
                    "target": target_name, "kdf": kdf_name, "tipo": "SECP256K1_NOPAD",
                    "wallet": wallet, "offset": off, "pw": pw[:80], "pt": pt,
                })

    if PRINT_RUN24_RE.search(pt) is not None or (pt_unpad is not None and PRINT_RUN24_RE.search(pt_unpad) is not None):
        r = gsmg_oracle.racha_imprimible(pt_unpad if pt_unpad else pt)
        hits.append({
            "target": target_name, "kdf": kdf_name, "tipo": "ASCII_RUN24",
            "racha": r, "pw": pw[:80], "pt": (pt_unpad if pt_unpad else pt)[:120],
        })

    # 2. Chequeo de anomalias suaves para inspeccion (racha >= 12 o entropia < 7.2)
    r_raw = gsmg_oracle.racha_imprimible(pt)
    ent_raw = gsmg_oracle.entropia_shannon(pt)
    if r_raw >= 12 or ent_raw < 7.2:
        anomalies.append({
            "target": target_name, "kdf": kdf_name, "racha": r_raw,
            "entropia": round(ent_raw, 4), "pkcs7": pt_unpad is not None,
            "pw": pw[:80], "sample": pt[:48].hex(),
        })


def evp_bytes_to_key(pw: bytes, salt: bytes, md: str) -> tuple[bytes, bytes]:
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    d = b""
    out = b""
    while len(out) < 48:
        d = dg(d + pw + salt).digest()
        out += d
    return out[:32], out[32:48]


def evaluate_targets(
    unique_pws: list[bytes],
    pbkdf2_top: list[bytes],
    targets: dict[str, bytes],
) -> tuple[dict[str, float], list[dict], list[dict], dict[str, int]]:
    timings: dict[str, float] = {}
    hits: list[dict] = []
    anomalies: list[dict] = []
    eval_counts: dict[str, int] = defaultdict(int)

    # Preextraer salt y body
    parsed_targets = {name: (ct[8:16], ct[16:]) for name, ct in targets.items()}

    # 4A. EVP_BytesToKey (sha256 y md5)
    t0 = time.perf_counter()
    for tname, (salt, body) in parsed_targets.items():
        for md in ("sha256", "md5"):
            kdf_label = f"EVP_{md}"
            for pw in unique_pws:
                key, iv = evp_bytes_to_key(pw, salt, md)
                dec = Cipher(algorithms.AES(key), modes.CBC(iv), backend=BACKEND).decryptor()
                pt = dec.update(body) + dec.finalize()
                eval_counts[kdf_label] += 1
                inspect_plaintext_anomalies(pt, tname, kdf_label, pw, anomalies, hits)
    timings["EVP_sha256_and_md5"] = time.perf_counter() - t0

    # 4B. Raw -K / -iv: key = sha256(pw).digest(), iv in (salt*2, 0*16, md5(pw), sha256(pw)[:16])
    t1 = time.perf_counter()
    zeros16 = b"\x00" * 16
    for pw in unique_pws:
        k_sha = hashlib.sha256(pw).digest()
        iv_md5 = hashlib.md5(pw).digest()
        iv_sha16 = k_sha[:16]
        for tname, (salt, body) in parsed_targets.items():
            iv_variants = (
                ("K_sha256_iv_salt2", salt + salt),
                ("K_sha256_iv_zeros", zeros16),
                ("K_sha256_iv_md5pw", iv_md5),
                ("K_sha256_iv_sha16", iv_sha16),
            )
            for klabel, iv in iv_variants:
                dec = Cipher(algorithms.AES(k_sha), modes.CBC(iv), backend=BACKEND).decryptor()
                pt = dec.update(body) + dec.finalize()
                eval_counts[klabel] += 1
                inspect_plaintext_anomalies(pt, tname, klabel, pw, anomalies, hits)
    timings["Raw_K_iv"] = time.perf_counter() - t1

    # 4C. PBKDF2-HMAC-SHA256 (10,000 iters) sobre pbkdf2_top
    t2 = time.perf_counter()
    for tname, (salt, body) in parsed_targets.items():
        for pw in pbkdf2_top:
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=48,
                salt=salt,
                iterations=10000,
                backend=BACKEND,
            )
            km = kdf.derive(pw)
            dec = Cipher(algorithms.AES(km[:32]), modes.CBC(km[32:48]), backend=BACKEND).decryptor()
            pt = dec.update(body) + dec.finalize()
            eval_counts["PBKDF2_SHA256_10000"] += 1
            inspect_plaintext_anomalies(pt, tname, "PBKDF2_SHA256_10000", pw, anomalies, hits)
    timings["PBKDF2_10000"] = time.perf_counter() - t2

    return timings, hits, anomalies, dict(eval_counts)


# ==============================================================================
# 5. Ablacion Estadistica (Baseline Nulo vs Observado)
# ==============================================================================
def run_ablation_baseline(ct_salph: bytes, n_trials: int = 1000) -> dict[str, float]:
    rng = random.Random(599)
    salt = ct_salph[8:16]
    body = ct_salph[16:]
    pkcs7_ok = 0
    racha_ge12 = 0
    racha_ge24 = 0
    ent_lt72 = 0
    max_racha = 0
    min_ent = 8.0

    for _ in range(n_trials):
        pw = "".join(rng.choice("0123456789abcdef") for _ in range(64)).encode("ascii")
        key, iv = evp_bytes_to_key(pw, salt, "sha256")
        dec = Cipher(algorithms.AES(key), modes.CBC(iv), backend=BACKEND).decryptor()
        pt = dec.update(body) + dec.finalize()
        if gsmg_oracle.unpad_pkcs7(pt) is not None:
            pkcs7_ok += 1
        r = gsmg_oracle.racha_imprimible(pt)
        ent = gsmg_oracle.entropia_shannon(pt)
        if r > max_racha:
            max_racha = r
        if ent < min_ent:
            min_ent = ent
        if r >= 12:
            racha_ge12 += 1
        if r >= 24:
            racha_ge24 += 1
        if ent < 7.2:
            ent_lt72 += 1

    return {
        "trials": n_trials,
        "pkcs7_rate": pkcs7_ok / n_trials,
        "racha_ge12": racha_ge12,
        "racha_ge24": racha_ge24,
        "ent_lt72": ent_lt72,
        "max_racha": max_racha,
        "min_ent": round(min_ent, 4),
    }


def main() -> None:
    t_start = time.perf_counter()
    print("=" * 90)
    print("EXP 599 (SALIDA 3): AUDITORIA `enter` (\\n) EN PREIMAGEN SHA-256 PIPELINE LINUX")
    print("=" * 90)

    # 1. Controles positivos
    run_positive_controls()

    # 2. Catalogo
    soup = load_soup()
    all_tokens, core_tokens, recipe_rev = build_catalog(soup)
    print("\n" + "=" * 90)
    print("[2] CATALOGO DE PREIMAGENES Y CANDIDATOS DE INVERSION (EXPS 590-594)")
    print("=" * 90)
    print(f"  Total preimagenes unicas: {len(all_tokens)}")
    print(f"  Tokens core para sandwich shabef (Familia 2): {len(core_tokens)}")
    print(f"  Candidatos especificos de inversion de receta: {len(recipe_rev)}")

    # 3. Generacion de familias
    t_gen = time.perf_counter()
    cand_to_fams, fam_counts, pbkdf2_top = generate_families(all_tokens, core_tokens)
    unique_pws = list(cand_to_fams.keys())
    print("\n" + "=" * 90)
    print("[3] CONTEOS EXACTOS POR FAMILIA DE PASSPHRASES")
    print("=" * 90)
    for fam, cnt in sorted(fam_counts.items()):
        print(f"  {fam:<34s}: {cnt:>7d}")
    print(f"  {'TOTAL_BRUTO_GENERADO':<34s}: {sum(fam_counts.values()):>7d}")
    print(f"  {'PASSPHRASES_UNICAS_DEDUP':<34s}: {len(unique_pws):>7d}")
    print(f"  {'PBKDF2_TOP_CURADO':<34s}: {len(pbkdf2_top):>7d}")
    print(f"  Tiempo generacion: {time.perf_counter() - t_gen:.2f}s")

    # 4. Evaluacion contra los 3 objetivos
    targets = {
        "ct_salphaseion.txt": load_ct("ct_salphaseion.txt"),
        "ct_p32_trailing.txt": load_ct("ct_p32_trailing.txt"),
        "ct_cosmic.txt": load_ct("ct_cosmic.txt"),
    }
    print("\n" + "=" * 90)
    print("[4] EVALUACION CONTRA OBJETIVOS (EVP sha256/md5, -K/-iv, PBKDF2-10000)")
    print("=" * 90)
    for tname, tb in targets.items():
        print(f"  Objetivo: {tname:<22s} | len={len(tb)}B | salt={tb[8:16].hex()}")

    timings, hits, anomalies, eval_counts = evaluate_targets(unique_pws, pbkdf2_top, targets)
    print("\n  Evaluaciones ejecutadas por KDF:")
    for klabel, cnt in sorted(eval_counts.items()):
        print(f"    {klabel:<26s}: {cnt:>9d}")
    print(f"    {'TOTAL_EVALUACIONES':<26s}: {sum(eval_counts.values()):>9d}")
    print("  Tiempos por etapa:")
    for k, v in timings.items():
        print(f"    {k:<26s}: {v:.2f}s")

    print(f"\n  HITS ESTRICTOS (SECP256K1 / racha>=24): {len(hits)}")
    for h in hits:
        print(f"    [HIT] {h}")

    print(f"\n  ANOMALIAS SUAVES DETECTADAS (racha>=12 o entropia<7.2): {len(anomalies)}")
    by_type = defaultdict(int)
    for a in anomalies:
        by_type[(a["target"], a["kdf"], a["racha"] >= 12, a["entropia"] < 7.2)] += 1
    for (tname, kdf_n, is_r12, is_e72), cnt in sorted(by_type.items()):
        print(f"    ({tname}, {kdf_n}, racha>=12={is_r12}, ent<7.2={is_e72}): {cnt}")
    if anomalies:
        print("  Muestra top-10 anomalias (ordenadas por mayor racha / menor entropia):")
        top_anom = sorted(anomalies, key=lambda x: (-x["racha"], x["entropia"]))[:10]
        for a in top_anom:
            print(f"    {a}")

    # 5. Ablacion Estadistica
    print("\n" + "=" * 90)
    print("[5] ABLACION ESTADISTICA (BASELINE NULO 1000x RAND-64HEX EN ct_salphaseion)")
    print("=" * 90)
    base = run_ablation_baseline(targets["ct_salphaseion.txt"], n_trials=1000)
    print(f"  Baseline nulo (1000 ensayos): {base}")
    print(f"  Tiempo total del script: {time.perf_counter() - t_start:.2f}s")


if __name__ == "__main__":
    main()
