"""
EXP 592A: Auditoria de Dependencias en Reversa y Paradigma "Ir en Reversa"
          (Abrir `ct_salphaseion.txt` PRIMERO desde las fases/sopa en reversa)

Contexto del Giro en Reversa:
  - AGDA (`lastwordsbeforearchichoice`) + CFOB (`thispassword`) ya correspondian
    a la contrasena que abrio `ct_phase32.txt` (`jacquefrescogiveitjustonesecond`
    + `heisenbergsuncertaintyprinciple`, revelando las ultimas palabras y eleccion del Arquitecto).
  - Por consiguiente, P3+P4 (`shabef` + `ourfirsthintisyourlastcommand` + `enter` + `shabefanstoo`)
    codifica la apertura directa de `ct_salphaseion.txt` PRIMERO leyendo el puzzle EN REVERSA.

Secciones (/strict-compliance):
  [0] Controles positivos reales (ct_phase2=648, ct_phase3=4090, ct_phase32=447, Fases 0/1,
      decodificadores de sopa, control sintetico AES de cadena en reversa) + ablaciones contrafactuales.
  [1] Catalogo verificado de preimagenes, hashes y comandos terminales de todas las fases (0..Cosmic)
      y auditoria forense de las 6 premisas defectuosas historicas.
  [2] Cuatro familias exhaustivas de "Ir en Reversa":
      [2.1] Cadenas de fases en orden cronologico inverso (Fase 3.2 -> 3.1 -> 3 -> 2 -> 1 -> 0 y Cosmic).
      [2.2] Cadenas de la sopa en orden inverso (de abajo hacia arriba: etiquetas literales y valores resueltos).
      [2.3] Inversion de cadenas `[::-1]` antes/despues de `sha256` e involucion H8.
      [2.4] Pares exactos `ourfirsthintisyourlastcommand` (directos y en reversa, bajo `shabef` + `shabefanstoo`).
  [3] Evaluacion en Oraculo (`gsmg_oracle.py`) priorizando `ct_salphaseion.txt`, seguido de
      `ct_p32_trailing.txt` y `ct_cosmic.txt` (KDF sha256 y md5) + SECP256K1 (~5,000 passphrases unicas).
"""

from __future__ import annotations

import base64
import hashlib
import os
import random
import sys
import time
from pathlib import Path

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding as sym_padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

# ==============================================================================
# Constantes Canonicas Verificadas del Puzzle GSMG 5 BTC
# ==============================================================================
PHASE0_TEXT = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
PHASE0_HASH = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
PHASE0_URL = "gsmg.io/theseedisplanted"
PHASE0_SLUG = "theseedisplanted"

MSL_ROW = "610876654997879"
MSL_COL = "8108108736759668"
MSL_DEC = "6108766549978798108108736759668"

PHASE1_ANS = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
PHASE1_HASH = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
PHASE1_REDIRECT = "choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself"

PHASE2_ANS = "causality"
PHASE2_HASH = "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf"

PHASE31_HEXG = (
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
    "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
)
PHASE31_HEXG_ASCII_REV = "sknab rof tuoliab dnoces fo knirb no rollecnahC 9002/naJ/30 semiT ehT"
PHASE31_HEXG_ASCII_FWD = "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks"
PHASE31_FEN = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
PHASE31_FEN_INIT = "B5KR/1r5B/6R1/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 w - - 0 1"
PHASE31_PARTS = [
    "causality",
    "Safenet",
    "Luna",
    "HSM",
    "11110",
    PHASE31_HEXG,
    PHASE31_FEN,
]
PHASE31_ANS = "".join(PHASE31_PARTS)
PHASE31_HASH = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"

PHASE32_PARTS = [
    "jacquefresco",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
]
PHASE32_ANS = "".join(PHASE32_PARTS)
PHASE32_HASH = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"

VIC149 = (
    "151659431219724091691712137589518131415431314124281541913121812194331211716171"
    "37149110916631213131281491109166131412199114371612126021664313711154112"
)
M91 = (
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalf"
    "andtheyalsoneedfundstolive"
)
VIC_ALPHA = "FUBCDORA.LETHINGKYMVPS.JQZXW"
VIC_TABLE_32 = {
    "0": "F", "2": "U", "3": "B", "5": "C", "6": "D", "7": "O", "8": "R", "9": "A",
    "10": ".", "11": "L", "12": "E", "13": "T", "14": "H", "15": "I", "16": "N",
    "17": "G", "18": "K", "19": "Y",
    "40": "M", "41": "V", "42": "P", "43": "S", "44": ".", "45": "J", "46": "Q",
    "47": "Z", "48": "X", "49": "W",
}

TRANS_19 = str.maketrans("abcdefghio", "1234567890")
PRINT_SET = frozenset(range(32, 127))


class TeeLogger:
    """Duplica stdout a un archivo UTF-8 preservando salida por consola."""

    def __init__(self, out_path: Path):
        self.terminal = sys.stdout
        self.log = out_path.open("w", encoding="utf-8")

    def write(self, msg: str) -> None:
        self.terminal.write(msg)
        self.log.write(msg)

    def flush(self) -> None:
        self.terminal.flush()
        self.log.flush()

    def close(self) -> None:
        self.log.close()


def sha_hex(data: str | bytes) -> str:
    b = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(b).hexdigest()


def sha_raw(data: str | bytes) -> bytes:
    b = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(b).digest()


def rev_bits_byte(b: int) -> int:
    return int(f"{b:08b}"[::-1], 2)


def h8_transform(data: bytes) -> bytes:
    return bytes(rev_bits_byte(b) for b in data)[::-1]


def load_ct(name: str) -> bytes:
    raw = (BASE_DIR / name).read_bytes().strip()
    return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


def decode_bigint_ascii(dec_str: str) -> bytes:
    clean = dec_str.lstrip("0")
    if not clean:
        return b""
    hx = hex(int(clean))[2:]
    if len(hx) % 2 == 1:
        hx = "0" + hx
    return bytes.fromhex(hx)


def decode_abba(bits_ab: str) -> bytes:
    bits = bits_ab.replace("a", "0").replace("b", "1")
    return bytes(int(bits[j : j + 8], 2) for j in range(0, len(bits), 8))


def decode_vic32(digs: str) -> str:
    out: list[str] = []
    i = 0
    while i < len(digs):
        c = digs[i]
        if c in ("1", "4") and i + 1 < len(digs):
            out.append(VIC_TABLE_32.get(digs[i : i + 2], "?"))
            i += 2
        else:
            out.append(VIC_TABLE_32.get(c, "?"))
            i += 1
    return "".join(out)


def load_soup() -> dict[str, str]:
    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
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
        "p3_tag": p3[:6],
        "p3_hint": p3[6:35],
        "H1_63": p3[35:],
        "H1_64": p3[35:] + "z",
        "P4": p4,
        "abba2": p4[:40],
        "H2_64": p4[40:104],
        "p4_tag": p4[104:],
    }


def encrypt_openssl_salted(pt: bytes, passphrase: bytes, salt: bytes, md: str = "sha256") -> bytes:
    padder = sym_padding.PKCS7(128).padder()
    padded = padder.update(pt) + padder.finalize()
    key, iv = gsmg_oracle.openssl_kdf(passphrase, salt, md=md)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    enc = cipher.encryptor()
    return b"Salted__" + salt + enc.update(padded) + enc.finalize()


def check_secp_windows(bs: bytes, label: str, secp_hits: list[tuple[str, int, str]]) -> None:
    if len(bs) < 32:
        return
    offsets = (
        range(len(bs) - 31)
        if len(bs) <= 128
        else sorted(set(list(range(0, len(bs) - 31, 32)) + [len(bs) - 32]))
    )
    for off in offsets:
        ok, wallet = gsmg_oracle.check_secp256k1_privkey(bs[off : off + 32])
        if ok:
            secp_hits.append((label, off, wallet or "?"))


# ==============================================================================
# [0] Controles Positivos y Ablaciones Contrafactuales (/strict-compliance)
# ==============================================================================
def section0_controls_and_ablations(soup: dict[str, str]) -> None:
    print("=" * 94)
    print("=== [0] CONTROLES POSITIVOS Y ABLACION CONTRAFACTUAL (/strict-compliance) ===")
    print("=" * 94)

    # CTRL 1: Fases resueltas 0, 1, 2, 3.1 y 3.2
    assert sha_hex(PHASE0_TEXT) == PHASE0_HASH
    assert sha_hex(PHASE1_ANS) == PHASE1_HASH
    assert sha_hex(PHASE2_ANS) == PHASE2_HASH
    assert sha_hex(PHASE31_ANS) == PHASE31_HASH
    assert sha_hex(PHASE32_ANS) == PHASE32_HASH

    ct_p2 = load_ct("ct_phase2.txt")
    ct_p3 = load_ct("ct_phase3.txt")
    ct_p32 = load_ct("ct_phase32.txt")

    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, PHASE2_HASH.encode("ascii"), md="sha256")
    res_p3 = gsmg_oracle.evaluar_candidato_aes(ct_p3, PHASE31_HASH.encode("ascii"), md="sha256")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, PHASE32_HASH.encode("ascii"), md="sha256")

    assert res_p2 is not None and res_p2.get("racha") == 648
    assert res_p3 is not None and res_p3.get("racha") == 4090
    assert res_p32 is not None and res_p32.get("racha") == 447
    assert VIC149 in res_p32["pt"].decode("latin1")
    assert decode_vic32(VIC149).lower() == M91
    assert bytes.fromhex(PHASE31_HEXG[2:]).decode("ascii") == PHASE31_HEXG_ASCII_REV
    assert PHASE31_HEXG_ASCII_REV[::-1] == PHASE31_HEXG_ASCII_FWD

    print(
        f"  [CTRL 1 PASS] ct_phase2 racha={res_p2['racha']} | ct_phase3 racha={res_p3['racha']} (7-partes) | "
        f"ct_phase32 racha={res_p32['racha']} (VIC149->M91) | P0={PHASE0_HASH[:10]}... | P1={PHASE1_HASH[:10]}..."
    )

    # CTRL 2: Decodificadores nativos de la sopa + shabef = sha256 + reconstruccion exacta ct_salphaseion
    agda_dec = decode_bigint_ascii(soup["AGDA"].translate(TRANS_19)).decode("ascii")
    cfob_dec = decode_bigint_ascii(soup["CFOB"].translate(TRANS_19)).decode("ascii")
    abba1_dec = decode_abba(soup["abba1"]).decode("ascii")
    abba2_dec = decode_abba(soup["abba2"]).decode("ascii")
    assert agda_dec == "lastwordsbeforearchichoice"
    assert cfob_dec == "thispassword"
    assert abba1_dec == "matrixsumlist"
    assert abba2_dec == "enter"
    assert soup["p3_tag"] == "shabef" and soup["p3_tag"][3:].translate(TRANS_19) == "256"
    assert soup["p3_hint"] == "ourfirsthintisyourlastcommand"
    assert soup["p4_tag"] == "shabefanstoo"
    assert len(soup["P4"]) == 116
    salph_disk = load_ct("ct_salphaseion.txt")
    assert base64.b64decode(soup["H1_63"] + "z" + soup["H2_64"]) == salph_disk
    assert len(salph_disk) == 96
    print(
        f"  [CTRL 2 PASS] Sopa={len(soup['raw'])}B: AGDA->'{agda_dec}', CFOB->'{cfob_dec}', "
        f"abba1->'{abba1_dec}', abba2->'{abba2_dec}', shabef[3:]->'{soup['p3_tag'][3:].translate(TRANS_19)}', "
        f"len(P4)=116, H1[:-1]+'z'+H2 == ct_salphaseion.txt (96B)"
    )

    # CTRL 3: Control sintetico plantado de cadena en reversa `shabef` + `shabefanstoo`
    synth_pt = b"SALVATION_REVERSE_CHAIN_CTRL_OK_0123456789ABCDEF_SALPHASEION_YES"
    synth_pw = (sha_hex("enter"[::-1]) + sha_hex("causality"[::-1])).encode("ascii")
    synth_ct = encrypt_openssl_salted(synth_pt, synth_pw, b"12345678", md="sha256")
    synth_res = gsmg_oracle.evaluar_candidato_aes(synth_ct, synth_pw, md="sha256")
    assert synth_res is not None and synth_res.get("racha") == 64 and synth_res.get("pt") == synth_pt
    print(
        f"  [CTRL 3 PASS] Control sintetico AES OpenSSL (reverse shabef pair): "
        f"racha={synth_res['racha']}/64 recuperada exactamente."
    )

    # ABL 1: Ablacion de reversion en candados reales y mutacion 1-char en sopa
    abl_rev_cases = [
        ("p2_rev_plain", ct_p2, PHASE2_ANS[::-1].encode("ascii")),
        ("p2_rev_sha_of_rev", ct_p2, sha_hex(PHASE2_ANS[::-1]).encode("ascii")),
        ("p2_rev_hex_str", ct_p2, PHASE2_HASH[::-1].encode("ascii")),
        ("p3_rev_7parts", ct_p3, sha_hex("".join(reversed(PHASE31_PARTS))).encode("ascii")),
        ("p32_rev_3parts", ct_p32, sha_hex("".join(reversed(PHASE32_PARTS))).encode("ascii")),
        ("p32_rev_sha_of_rev", ct_p32, sha_hex(PHASE32_ANS[::-1]).encode("ascii")),
        ("p32_rev_hex_str", ct_p32, PHASE32_HASH[::-1].encode("ascii")),
    ]
    for lbl, ct_b, pw_b in abl_rev_cases:
        assert gsmg_oracle.evaluar_candidato_aes(ct_b, pw_b, md="sha256") is None, f"Fallo ablacion {lbl}"

    mut_agda = decode_bigint_ascii(("b" + soup["AGDA"][1:]).translate(TRANS_19))
    mut_pr = sum(32 <= b <= 126 for b in mut_agda)
    assert mut_pr < len(mut_agda)

    # ABL 2: Baseline nulo (200 passphrases aleatorias de 128 hex sobre ct_salphaseion) -> 0 falsos positivos racha>=24
    rng = random.Random(592)
    fp_racha = 0
    for _ in range(200):
        rand_pw = "".join(rng.choice("0123456789abcdef") for _ in range(128)).encode("ascii")
        r_null = gsmg_oracle.evaluar_candidato_aes(salph_disk, rand_pw, md="sha256")
        if r_null is not None and r_null.get("racha", 0) >= 24:
            fp_racha += 1
    assert fp_racha == 0
    print(
        f"  [ABL 1/2 PASS] 7/7 inversiones sobre Fases 2/3/3.2 fallan; mutacion AGDA[0] rompe "
        f"26/26->{mut_pr}/{len(mut_agda)}; MC nulo 200x128hex en ct_salphaseion FP(racha>=24)={fp_racha}/200."
    )


# ==============================================================================
# [1] Grafo de Dependencias en Reversa y Auditoria de Premisas Historicas
# ==============================================================================
def section1_reverse_dependency_graph(soup: dict[str, str]) -> None:
    print("\n" + "=" * 94)
    print("=== [1] GRAFO DE DEPENDENCIAS EN REVERSA Y AUDITORIA HISTORICA ===")
    print("=" * 94)
    print("  Inventario cronologico verificado (Fase 0 -> Cosmic):")
    print(f"    [F0 ] Texto portada (58c) -> SHA256={PHASE0_HASH} (URL SalPhaseIon)")
    print(f"    [F0b] Espiral 14x14       -> '{PHASE0_URL}' | sumas='{MSL_DEC}' (31d)")
    print(f"    [F1 ] Respuesta (53c)     -> '{PHASE1_ANS}' -> SHA256={PHASE1_HASH}")
    print(f"    [F2 ] Respuesta (9c)      -> '{PHASE2_ANS}' -> SHA256={PHASE2_HASH} (ct_phase2=648)")
    print(f"    [F3 ] 7 partes (227c)     -> causality+Safenet+Luna+HSM+11110+0x736B..+FEN -> SHA256={PHASE31_HASH}")
    print(f"          Nota F3 parte 6     -> hex ya invertido: '{PHASE31_HEXG_ASCII_REV}' <-> '{PHASE31_HEXG_ASCII_FWD}'")
    print(f"    [F32] 3 partes (62c)      -> '{PHASE32_ANS}' -> SHA256={PHASE32_HASH} (ct_phase32=447)")
    print(f"          Salida F32          -> Monologo(...'ciaobellao') + VIC149(149d)->M91(91c) + ct_p32_trailing(96B)")
    print(f"    [SPH] Sopa (1075c)        -> P0(765=dbbi+abba1+faed) | AGDA(63) | CFOB(29) | P3(98) | P4(116)")
    print(f"          Reversa P4 -> P3    -> shabefanstoo + H2(64B) + enter + H1(64B) + ourfirsthintisyourlastcommand + shabef")
    print(f"    [COS] Cosmic Duality      -> 479484 | matrixsumlist | lastwordsbeforearchichoice/ciaobellao | yinyang")

    print("\n  Auditoria de las 6 premisas defectuosas previas y Giro en Reversa:")
    print("    1. Exps 1-353: Oraculo por ratio >=0.60-0.80 ciego a planos mixtos (ct_phase32 ratio=0.598, racha=447) y sin KDF exacto.")
    print("    2. Falso split('z'): indice 958 ('z') es char #64 de H1 Base64 de ct_salphaseion.txt, no un separador de bloque.")
    print("    3. Origen de M91: P4 mide 116 chars (no 91); M91 sale de VIC149 (149d en ct_phase32.txt), no de P4.")
    print("    4. shabef != palabra desconocida: b=2, e=5, f=6 => shabef='sha256', shabefanstoo='sha256 ans too'.")
    print("    5. BigInt->ASCII y Hill-Climbing en dbbi: refutados al 100% (EXP 582, EXP 586, EXP 591).")
    print("    6. Orden invertido: AGDA+CFOB apuntan a la clave que ya abrio ct_phase32; P3+P4 apunta a abrir ct_salphaseion PRIMERO en reversa.")


# ==============================================================================
# [2] Generadores Exhaustivos del Paradigma "Ir en Reversa"
# ==============================================================================
def add_chain_candidates(
    toks: list[str],
    label: str,
    str_cands: set[str],
    byte_cands: set[bytes],
    secp_hits: list[tuple[str, int, str]],
    include_seps: tuple[str, ...] = ("", "\n", "enter"),
) -> None:
    """Genera variantes raw, shabef (sha-before), iteradas y XOR para una cadena ordenada de tokens."""
    if not toks:
        return
    for sep in include_seps:
        raw_cat = sep.join(toks)
        sha_cat = sep.join(sha_hex(t) for t in toks)
        str_cands.add(raw_cat)
        str_cands.add(sha_hex(raw_cat))
        str_cands.add(sha_cat)
        str_cands.add(sha_hex(sha_cat))

    # Concatenacion de digests crudos 32B y XOR acumulativo
    raw32_cat = b"".join(sha_raw(t) for t in toks)
    byte_cands.add(raw32_cat)
    str_cands.add(sha_hex(raw32_cat))

    xor32 = bytes(32)
    for t in toks:
        tr = sha_raw(t)
        xor32 = bytes(a ^ b for a, b in zip(xor32, tr))
    byte_cands.add(xor32)
    str_cands.add(xor32.hex())
    str_cands.add(sha_hex(xor32))
    check_secp_windows(xor32, f"xor32:{label}", secp_hits)

    # Encadenamiento progresivo (iterado paso a paso)
    p1 = sha_hex(toks[0])
    p2 = sha_hex(toks[0])
    for t in toks[1:]:
        p1 = sha_hex(p1 + t)
        p2 = sha_hex(p2 + sha_hex(t))
    str_cands.update([p1, sha_hex(p1), p2, sha_hex(p2)])


def section2_1_reverse_phase_chains(
    str_cands: set[str],
    byte_cands: set[bytes],
    secp_hits: list[tuple[str, int, str]],
) -> int:
    """[2.1] Cadenas de fases y subpartes en orden cronologico inverso."""
    before = len(str_cands) + len(byte_cands)

    # Secuencias maestras en orden inverso (Cosmic / 3.2 -> 3.1 -> 3 -> 2 -> 1 -> 0)
    rev_full_ans = [PHASE32_ANS, PHASE31_ANS, PHASE2_ANS, PHASE1_ANS, PHASE0_TEXT]
    rev_full_slug = [PHASE32_ANS, PHASE31_ANS, PHASE2_ANS, PHASE1_ANS, PHASE0_SLUG]
    rev_full_url = [PHASE32_ANS, PHASE31_ANS, PHASE2_ANS, PHASE1_ANS, PHASE0_URL]
    rev_with_0_both = [PHASE32_ANS, PHASE31_ANS, PHASE2_ANS, PHASE1_ANS, PHASE0_SLUG, PHASE0_TEXT]
    rev_with_cosmic_a = ["cosmicduality", "salphaseion", "ciaobellao", M91] + rev_full_ans
    rev_with_cosmic_b = ["479484", MSL_DEC, "ciaobellao", "yinyang"] + rev_full_ans
    rev_with_dcl = ["ciaobellao", PHASE32_ANS, "HASHTHETEXT", PHASE31_ANS, PHASE2_ANS, PHASE1_ANS, PHASE0_TEXT]
    rev_parts_all = list(reversed(PHASE32_PARTS)) + list(reversed(PHASE31_PARTS)) + [PHASE1_ANS, PHASE0_SLUG, PHASE0_TEXT]
    rev_parts_32_31 = list(reversed(PHASE32_PARTS)) + list(reversed(PHASE31_PARTS))
    rev_parts_31 = list(reversed(PHASE31_PARTS))
    rev_parts_32 = list(reversed(PHASE32_PARTS))

    named_seqs = [
        ("rev_full_ans", rev_full_ans),
        ("rev_full_slug", rev_full_slug),
        ("rev_full_url", rev_full_url),
        ("rev_with_0_both", rev_with_0_both),
        ("rev_cosmic_a", rev_with_cosmic_a),
        ("rev_cosmic_b", rev_with_cosmic_b),
        ("rev_with_dcl", rev_with_dcl),
        ("rev_parts_all", rev_parts_all),
        ("rev_parts_32_31", rev_parts_32_31),
        ("rev_parts_31", rev_parts_31),
        ("rev_parts_32", rev_parts_32),
        # Enlaces clave con AGDA+CFOB -> Phase 3.2 en reversa
        ("agda_cfob_p32", ["lastwordsbeforearchichoice", "thispassword", PHASE32_ANS]),
        ("p32_cfob_agda", [PHASE32_ANS, "thispassword", "lastwordsbeforearchichoice"]),
        ("p32_p31_p2", [PHASE32_ANS, PHASE31_ANS, PHASE2_ANS]),
        ("ciaobellao_to_p0", ["ciaobellao", PHASE32_ANS, PHASE31_ANS, PHASE2_ANS, PHASE1_ANS, PHASE0_TEXT]),
        ("m91_to_p0", [M91, PHASE32_ANS, PHASE31_ANS, PHASE2_ANS, PHASE1_ANS, PHASE0_TEXT]),
        # Con el hex invertido de F3 parte 6 restaurado a orden directo ASCII
        ("rev_p31_ascii_fwd", list(reversed(PHASE31_PARTS[:5] + [PHASE31_HEXG_ASCII_FWD, PHASE31_FEN]))),
        ("rev_p31_ascii_rev", list(reversed(PHASE31_PARTS[:5] + [PHASE31_HEXG_ASCII_REV, PHASE31_FEN]))),
    ]

    for lbl, seq in named_seqs:
        add_chain_candidates(seq, lbl, str_cands, byte_cands, secp_hits, include_seps=("", "\n", "enter"))

    # Todas las subcadenas contiguas de longitud >= 2 dentro del spine inverso extendido
    rev_spine = [
        "cosmicduality", "salphaseion", "ciaobellao", M91,
        PHASE32_ANS, "HASHTHETEXT", PHASE31_ANS, PHASE2_ANS,
        PHASE1_ANS, PHASE0_SLUG, PHASE0_TEXT,
    ]
    for i in range(len(rev_spine)):
        for j in range(i + 2, len(rev_spine) + 1):
            sub = rev_spine[i:j]
            add_chain_candidates(sub, f"spine_{i}_{j}", str_cands, byte_cands, secp_hits, include_seps=("", "\n"))

    # Tambien con hashes precalculados en orden inverso (incluyendo variantes de parte 6 sin 0x)
    p31_no0x = "".join(PHASE31_PARTS[:5] + [PHASE31_HEXG[2:], PHASE31_FEN])
    for extra in (p31_no0x, "".join(reversed(PHASE31_PARTS)), "".join(reversed(PHASE32_PARTS))):
        str_cands.add(extra)
        str_cands.add(sha_hex(extra))

    added = (len(str_cands) + len(byte_cands)) - before
    print(f"  [2.1 Reverse Phase Chains] Secuencias maestras={len(named_seqs)} + subcadenas spine -> +{added} cands")
    return added


def section2_2_reverse_soup_chains(
    soup: dict[str, str],
    str_cands: set[str],
    byte_cands: set[bytes],
    secp_hits: list[tuple[str, int, str]],
) -> int:
    """[2.2] Cadenas de la sopa en reversa (etiquetas literales y valores resueltos)."""
    before = len(str_cands) + len(byte_cands)

    # 1. Etiquetas literales de abajo hacia arriba (P4 -> P3 -> CFOB -> AGDA -> P0)
    soup_rev_seqs = [
        ("soup_lit_7", ["shabefanstoo", "enter", "ourfirsthintisyourlastcommand", "shabef", "thispassword", "lastwordsbeforearchichoice", "matrixsumlist"]),
        ("soup_lit_6", ["anstoo", "enter", "ourfirsthintisyourlastcommand", "thispassword", "lastwordsbeforearchichoice", "matrixsumlist"]),
        ("soup_lit_5", ["enter", "ourfirsthintisyourlastcommand", "thispassword", "lastwordsbeforearchichoice", "matrixsumlist"]),
        ("soup_lit_p4p3", ["shabefanstoo", "enter", "ourfirsthintisyourlastcommand", "shabef"]),
        ("soup_lit_p4p3_four", ["shabefanstoo", "enter", "fourfirsthintisyourlastcommand", "shabe"]),
        ("soup_lit_with_blocks", ["shabefanstoo", soup["H2_64"], "enter", soup["H1_64"], "ourfirsthintisyourlastcommand", "shabef", "thispassword", "lastwordsbeforearchichoice", soup["faed"], "matrixsumlist", soup["dbbi"]]),
        ("soup_lit_p4_p3_cfob_agda_p0", [soup["P4"], soup["P3"], soup["CFOB"], soup["AGDA"], soup["P0"]]),
        ("soup_lit_p4_p3_raw", [soup["P4"], soup["P3"]]),
        ("soup_h2_enter_h1", [soup["H2_64"], "enter", soup["H1_64"]]),
        ("soup_h2_h1", [soup["H2_64"], soup["H1_64"]]),
    ]
    for lbl, seq in soup_rev_seqs:
        add_chain_candidates(seq, lbl, str_cands, byte_cands, secp_hits, include_seps=("", "\n", "enter"))

    # 2. Valores resueltos del puzzle sustituyendo cada etiqueta en orden inverso
    #    anstoo -> [respuesta], enter -> sep, ourfirsthintisyourlastcommand -> [hint/cmd],
    #    thispassword -> [clave F3.2/F3.1/F2], lastwordsbeforearchichoice -> [ciaobellao/F32/M91],
    #    matrixsumlist -> [MSL_DEC/MSL_ROW/MSL_COL]
    anstoo_vals = [
        "ciaobellao", M91, PHASE32_ANS, PHASE31_ANS, PHASE2_ANS, PHASE1_ANS,
        PHASE0_TEXT, PHASE0_SLUG, "HASHTHETEXT", "479484", "yinyang",
        "salvation", "halfandbetterhalf", "quit", "desk", "seedsquick",
    ]
    hint_vals = [
        "ourfirsthintisyourlastcommand",
        PHASE0_TEXT,
        PHASE0_SLUG,
        PHASE1_ANS,
        "HASHTHETEXT",
        "479484",
    ]
    thispw_vals = [
        PHASE32_ANS,
        "thispassword",
        PHASE31_ANS,
        "causality",
        PHASE1_ANS,
    ]
    lastwords_vals = [
        "ciaobellao",
        "lastwordsbeforearchichoice",
        PHASE32_ANS,
        M91,
    ]
    msl_vals = [
        MSL_DEC,
        "matrixsumlist",
        MSL_ROW,
        MSL_COL,
    ]

    # Producto acotado representativo de sustituciones resueltas en orden inverso
    for a_v in anstoo_vals:
        for h_v in hint_vals[:4]:
            for tp_v in thispw_vals[:3]:
                for sep in ("", "\n", "enter"):
                    # Forma compacta P4->P3->CFOB: anstoo + enter + hint + thispassword
                    s_raw = f"{a_v}{sep}{h_v}{sep}{tp_v}"
                    s_sha = f"{sha_hex(a_v)}{sep}{sha_hex(h_v)}{sep}{sha_hex(tp_v)}"
                    str_cands.update([s_raw, sha_hex(s_raw), s_sha, sha_hex(s_sha)])

    # Cadena resuelta completa 6-bloques en reversa (anstoo + enter + hint + thispw + lastwords + msl)
    for a_v in ("ciaobellao", M91, PHASE32_ANS, "yinyang", "salvation", PHASE1_ANS, PHASE0_TEXT):
        for h_v in ("ourfirsthintisyourlastcommand", PHASE0_TEXT, PHASE1_ANS, "HASHTHETEXT"):
            for tp_v in (PHASE32_ANS, "thispassword", "causality"):
                for lw_v in ("ciaobellao", "lastwordsbeforearchichoice"):
                    for m_v in (MSL_DEC, "matrixsumlist"):
                        seq_res = [a_v, h_v, tp_v, lw_v, m_v]
                        raw_cat = "".join(seq_res)
                        sha_cat = "".join(sha_hex(x) for x in seq_res)
                        str_cands.update([raw_cat, sha_hex(raw_cat), sha_cat, sha_hex(sha_cat)])

    # Lecturas fisicas invertidas de segmentos de la sopa
    for raw_seg in (
        soup["raw"][::-1],
        (soup["P3"] + "z" + soup["P4"])[::-1],
        soup["P4"][::-1] + soup["P3"][::-1],
        soup["H2_64"][::-1] + soup["H1_64"][::-1],
        soup["P3"] + "z" + soup["P4"],
    ):
        str_cands.add(raw_seg)
        str_cands.add(sha_hex(raw_seg))

    added = (len(str_cands) + len(byte_cands)) - before
    print(f"  [2.2 Reverse Soup Chains] Etiquetas + sustituciones resueltas en orden inverso -> +{added} cands")
    return added


def section2_3_string_reversals(
    soup: dict[str, str],
    str_cands: set[str],
    byte_cands: set[bytes],
    secp_hits: list[tuple[str, int, str]],
) -> int:
    """[2.3] Reversion exacta de cadenas `[::-1]` antes/despues de `sha256` e involucion H8."""
    before = len(str_cands) + len(byte_cands)

    core_tokens = [
        PHASE0_TEXT, PHASE0_HASH, PHASE0_URL, PHASE0_SLUG,
        MSL_DEC, MSL_ROW, MSL_COL,
        PHASE1_ANS, PHASE1_HASH, PHASE1_REDIRECT,
        PHASE2_ANS, PHASE2_HASH,
        PHASE31_ANS, PHASE31_HASH, PHASE31_HEXG, PHASE31_HEXG_ASCII_REV, PHASE31_HEXG_ASCII_FWD, PHASE31_FEN, PHASE31_FEN_INIT,
        "Safenet", "Luna", "HSM", "11110",
        PHASE32_ANS, PHASE32_HASH, "jacquefresco", "giveitjustonesecond", "heisenbergsuncertaintyprinciple",
        VIC149, M91, "half", "betterhalf", "halfandbetterhalf",
        "ciaobellao", "ciao bella o", "theone", "THEMATRIXHASYOU",
        "HASHTHETEXT", "hashthetext",
        "matrixsumlist", "lastwordsbeforearchichoice", "thispassword",
        "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
        "enter", "shabef", "shabefanstoo", "anstoo", "febahs", "ootsnafebahs",
        "479484", "484479", "salphaseion", "cosmicduality", "yellowblueprimes", "yinyang", "yingyang",
        "youwon", "quit", "desk", "seeds", "seedsquick", "fead", "voz", "exit", "del", "127",
        "WARNING: carrier anomaly", "Trace program: running", "SYSTEM FAILURE", "Follow the white rabbit",
        soup["dbbi"], soup["faed"], soup["AGDA"], soup["CFOB"],
    ]
    core_tokens = list(dict.fromkeys(core_tokens))

    for s in core_tokens:
        sr = s[::-1]
        hs = sha_hex(s)
        hs_rev = hs[::-1]
        h_sr = sha_hex(sr)
        h_sr_rev = h_sr[::-1]
        raw_s_rev = sha_raw(s)[::-1]
        raw_sr = sha_raw(sr)

        str_cands.update([sr, h_sr, hs_rev, sha_hex(hs_rev), h_sr_rev, sha_hex(h_sr_rev), raw_s_rev.hex()])
        byte_cands.update([raw_s_rev, raw_sr])
        check_secp_windows(raw_s_rev, f"rev_sha_raw({s[:18]})", secp_hits)
        check_secp_windows(raw_sr, f"sha_raw(rev:{s[:18]})", secp_hits)

        # Involucion H8 (bit-reverse cada byte + reverse de bytes)
        b_s = s.encode("utf-8")
        if len(b_s) <= 256:
            hb = h8_transform(b_s)
            byte_cands.add(hb)
            str_cands.add(sha_hex(hb))

    # Cadenas de fases con cada componente invertido `[::-1]` antes y despues de sha256
    phase_ans = [PHASE0_TEXT, PHASE1_ANS, PHASE2_ANS, PHASE31_ANS, PHASE32_ANS]
    phase_ans_rev = list(reversed(phase_ans))
    for seq in (phase_ans, phase_ans_rev):
        # Invertir cada string individualmente
        seq_str_rev = [x[::-1] for x in seq]
        add_chain_candidates(seq_str_rev, "phases_each_rev", str_cands, byte_cands, secp_hits, include_seps=("", "\n"))
        # Invertir cada sha256 hex individualmente
        hex_rev_cat = "".join(sha_hex(x)[::-1] for x in seq)
        str_cands.update([hex_rev_cat, sha_hex(hex_rev_cat)])

    added = (len(str_cands) + len(byte_cands)) - before
    print(f"  [2.3 String Reversals] {len(core_tokens)} tokens (`[::-1]` antes/despues de sha256 + H8) -> +{added} cands")
    return added


def section2_4_first_hint_last_command_pairs(
    str_cands: set[str],
    byte_cands: set[bytes],
    secp_hits: list[tuple[str, int, str]],
) -> int:
    """[2.4] Pares exactos `ourfirsthintisyourlastcommand` (directos y en reversa, bajo shabef+shabefanstoo)."""
    before = len(str_cands) + len(byte_cands)

    first_hints_base = [
        PHASE0_TEXT,
        PHASE0_HASH,
        PHASE0_URL,
        PHASE0_SLUG,
        "the seed is planted",
        "Follow the white rabbit",
        "followthewhiterabbit",
        "WARNING: carrier anomaly",
        "Trace program: running",
        "SYSTEM FAILURE",
        "GSMG.IO5BTCPUZZLECHALLENGE",
        PHASE1_ANS,
        PHASE1_HASH,
        PHASE1_REDIRECT,
        PHASE2_ANS,
        PHASE2_HASH,
        PHASE31_ANS,
        PHASE31_HASH,
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "HASHTHETEXT",
        "479484",
        "matrixsumlist",
        MSL_DEC,
        "lastwordsbeforearchichoice",
        "thispassword",
    ]
    last_cmds_base = [
        "enter",
        "ENTER",
        "\n",
        "quit",
        "desk",
        "seeds",
        "seedsquick",
        "youwon",
        "fead",
        "voz",
        "exit",
        "del",
        "127",
        "heisenbergsuncertaintyprinciple",
        "jacquefrescogiveitjustonesecond",
        "giveitjustonesecond",
        "jacquefresco",
        PHASE32_ANS,
        PHASE32_HASH,
        "ciaobellao",
        "ciao bella o",
        M91,
        "halfandbetterhalf",
        "theone",
        "HASHTHETEXT",
        "hashthetext",
        "sha256",
        "shabef",
        "anstoo",
        "shabefanstoo",
        "Trace program: running",
        "SYSTEM FAILURE",
        "Follow the white rabbit",
        PHASE0_SLUG,
        PHASE0_TEXT,
        PHASE1_ANS,
        PHASE2_ANS,
        "salphaseion",
        "cosmicduality",
    ]

    # Expandir cada conjunto con sus formas en reversa `[::-1]`
    hints_expanded: list[str] = []
    for h in first_hints_base:
        hints_expanded.append(h)
        if h[::-1] != h:
            hints_expanded.append(h[::-1])
    hints_expanded = list(dict.fromkeys(hints_expanded))

    cmds_expanded: list[str] = []
    for c in last_cmds_base:
        cmds_expanded.append(c)
        if c[::-1] != c:
            cmds_expanded.append(c[::-1])
    cmds_expanded = list(dict.fromkeys(cmds_expanded))

    # Precomputar digests para velocidad
    h_hex = {x: sha_hex(x) for x in set(hints_expanded) | set(cmds_expanded)}
    h_raw = {x: sha_raw(x) for x in set(hints_expanded) | set(cmds_expanded)}

    # A. Todos los pares (hint, cmd) con `sha256(hint) + sha256(cmd)` y orden inverso `sha256(cmd) + sha256(hint)`
    #    Control de presupuesto: todos (52 x 74 = 3,848 pares) pero seleccionando formas clave para mantener ~5,000-7,500 totales
    core_hints = hints_expanded[:30]   # top 15 base x (fwd, rev)
    core_cmds = cmds_expanded[:36]     # top 18 base x (fwd, rev)

    pair_count = 0
    for h in hints_expanded:
        hh = h_hex[h]
        for c in cmds_expanded:
            hc = h_hex[c]
            pair_count += 1
            # Operador literal: shabef(hint) + shabef(cmd)
            str_cands.add(hh + hc)
            # Orden en reversa: shabef(cmd) + shabef(hint)
            if h in core_hints and c in core_cmds:
                str_cands.add(hc + hh)
                str_cands.add(sha_hex(hh + hc))
                str_cands.add(sha_hex(hc + hh))

    # B. Separadores (`\n`, `enter`) y formas planas/asimetricas/raw32/XOR en el nucleo prioritario (16 x 24)
    prio_hints = hints_expanded[:16]
    prio_cmds = cmds_expanded[:24]
    for h in prio_hints:
        hh = h_hex[h]
        hr = h_raw[h]
        for c in prio_cmds:
            hc = h_hex[c]
            cr = h_raw[c]
            for sep in ("\n", "enter"):
                str_cands.add(f"{hh}{sep}{hc}")
                str_cands.add(f"{hc}{sep}{hh}")
            for sep in ("", "\n", "enter"):
                str_cands.add(f"{h}{sep}{c}")
                str_cands.add(f"{c}{sep}{h}")
                str_cands.add(sha_hex(f"{h}{sep}{c}"))
                str_cands.add(sha_hex(f"{c}{sep}{h}"))
                str_cands.add(f"{hh}{sep}{c}")
                str_cands.add(f"{h}{sep}{hc}")
            rr = hr + cr
            rr_rev = cr + hr
            xr = bytes(a ^ b for a, b in zip(hr, cr))
            byte_cands.update([rr, rr_rev, xr])
            check_secp_windows(rr, f"pair_raw:{h[:10]}+{c[:10]}", secp_hits)
            check_secp_windows(xr, f"pair_xor:{h[:10]}+{c[:10]}", secp_hits)

    added = (len(str_cands) + len(byte_cands)) - before
    print(
        f"  [2.4 FirstHint<->LastCmd Pairs] Hints(fwd+rev)={len(hints_expanded)} x Cmds(fwd+rev)={len(cmds_expanded)} "
        f"({pair_count} pares) -> +{added} cands"
    )
    return added


# ==============================================================================
# [3] Evaluacion en Oraculo Criptografico (Abriendo ct_salphaseion.txt PRIMERO)
# ==============================================================================
def section3_oracle_eval(
    str_cands: set[str],
    byte_cands: set[bytes],
    secp_hits: list[tuple[str, int, str]],
) -> tuple[int, int, int, int, float]:
    print("\n" + "=" * 94)
    print("=== [3] EVALUACION EN ORACULO AES (`gsmg_oracle.py`) — ct_salphaseion.txt PRIMERO ===")
    print("=" * 94)

    pws: set[bytes] = set()
    for s in sorted(str_cands):
        if 1 <= len(s) <= 1024:
            pws.add(s.encode("utf-8", errors="ignore"))
    for b in sorted(byte_cands):
        if 1 <= len(b) <= 1024:
            pws.add(b)
            pws.add(sha_hex(b).encode("ascii"))

    pw_list = sorted(pws)
    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]

    print(f"  Strings base: {len(str_cands)} | Byte buffers: {len(byte_cands)}")
    print(f"  Passphrases unicas en oraculo: {len(pw_list)}")
    n_evals = len(pw_list) * len(cts) * 2
    print(f"  Evaluaciones AES totales: {n_evals} (3 CTs [ct_salphaseion PRIMERO] x 2 KDFs sha256/md5)")

    hits = 0
    low_ent_hits = 0
    t0 = time.time()
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    tipo = res.get("tipo", "")
                    if tipo == "BAJA_ENTROPIA_ESTRUCTURADA":
                        low_ent_hits += 1
                        print(
                            f"  [BAJA_ENTROPIA] {cname} | KDF={md} | pw={pw[:72]!r} | "
                            f"ent={res.get('entropia', 0):.3f} | pt[:48]={res.get('pt', b'')[:48]!r}"
                        )
                    else:
                        hits += 1
                        print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:90]!r} -> {res}")
    dt = time.time() - t0
    print(
        f"  Oraculo completado en {dt:.2f}s | Hits Reales (Texto/SECP)={hits} | "
        f"Baja-Entropia={low_ent_hits} | SECP256K1 Directos={len(secp_hits)}"
    )
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), n_evals, hits, len(secp_hits), dt


def main() -> None:
    out_path = BASE_DIR / "out_exp592a.txt"
    tee = TeeLogger(out_path)
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        soup = load_soup()
        section0_controls_and_ablations(soup)
        section1_reverse_dependency_graph(soup)

        print("\n" + "=" * 94)
        print("=== [2] EJECUCION DE LOS 4 FRENTES 'IR EN REVERSA' ===")
        print("=" * 94)
        str_cands: set[str] = set()
        byte_cands: set[bytes] = set()
        secp_hits: list[tuple[str, int, str]] = []

        section2_1_reverse_phase_chains(str_cands, byte_cands, secp_hits)
        section2_2_reverse_soup_chains(soup, str_cands, byte_cands, secp_hits)
        section2_3_string_reversals(soup, str_cands, byte_cands, secp_hits)
        section2_4_first_hint_last_command_pairs(str_cands, byte_cands, secp_hits)

        n_pws, n_evals, hits, n_secp, dt_eval = section3_oracle_eval(
            str_cands, byte_cands, secp_hits
        )

        print("\n" + "=" * 94)
        print(
            f"EXP 592A FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} "
            f"| Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={n_secp}"
        )
        print("=" * 94)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
