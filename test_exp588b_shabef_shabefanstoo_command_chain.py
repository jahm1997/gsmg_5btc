"""
EXP 588B: Auditoria Forense y Ejecucion Determinista de la Regla Literal
          `shabef` + `ourfirsthintisyourlastcommand` + `enter` + `shabefanstoo`
          en `sopa_salphaseion_cruda.txt`, sobre cadenas de comandos y sobre `dbbi` (91) / `faed` (570).

  [0] Controles Positivos y Ablaciones Contrafactuales (/strict-compliance):
      - ct_phase2 (648), ct_phase3 (4090, con preimagen exacta), ct_phase32 (447), URL Phase 0 (89727c59...), Phase 1 (5ac40783...)
      - Decodificadores nativos de la sopa (AGDA, CFOB, abba1, abba2) y framing literal P3/P4 == ct_salphaseion.txt
      - Ablacion de la regla `shabef` (texto plano crudo, hex mayusculas, digest 32B crudo, MD5 fallan en ct_phase2/ct_phase32)
      - Ablacion de mutacion 1-char y Monte Carlo (200 shuffles aleatorios de longitud 91 y 570) para calibracion nula
  [1] Analisis Forense de las Etiquetas de Encuadre en `sopa_salphaseion_cruda.txt`:
      - Descomposicion exacta de P0..P4, el cruce del char #64 ('z' de H1), simetrias de longitud (29/63/91/128/576)
      - Precedente SHA-before (`sha256(x).hexdigest()`) en todas las fases resueltas
  [2] Ejecucion Determinista del Operador `shabef` / `shabefanstoo`:
      - [2A] Catalogo canonico de tokens de terminal y respuestas del puzzle
      - [2B] Operador par/tupla/cadena `shabef` + `shabefanstoo` (hex+hex, raw32+raw32, asimetricos, envolturas literales,
             cadenas progresivas y XOR de digests 32B de los tokens de la sopa)
      - [2C] Aplicacion de keystreams `shabef`/`shabefanstoo` (digitos hex de 64 chars y decimales BigInt de 77-78 digitos,
             iterados y encadenados a >=91 y >=570 chars) sobre `dbbi` (91) y `faed` (570) en XOR/sub/add byte, mod 16, mod 26,
             mod 10->BigInt->ASCII y mod 10/9->VIC Straddling Checkerboard
  [3] Evaluacion en Oraculo Criptografico (`gsmg_oracle.py`) sobre `ct_salphaseion.txt`, `ct_p32_trailing.txt`,
      `ct_cosmic.txt` (KDF sha256 y md5) + SECP256K1 sobre todos los buffers de >=32 bytes.
"""

from __future__ import annotations

import base64
import hashlib
import itertools
import math
import random
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

TRANS_19 = str.maketrans("abcdefghio", "1234567890")
TRANS_08 = str.maketrans("abcdefghio", "0123456789")

VIC_TABLE_32 = {
    "0": "F", "2": "U", "3": "B", "5": "C", "6": "D", "7": "O", "8": "R", "9": "A",
    "10": ".", "11": "L", "12": "E", "13": "T", "14": "H", "15": "I", "16": "N",
    "17": "G", "18": "K", "19": "Y",
    "40": "M", "41": "V", "42": "P", "43": "S", "44": ".", "45": "J", "46": "Q",
    "47": "Z", "48": "X", "49": "W",
}

PHASE0_TEXT = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
PHASE0_HASH = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
PHASE1_ANS = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
PHASE1_HASH = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
PHASE2_ANS = "causality"
PHASE31_HEXG = (
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
    "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
)
PHASE31_FEN = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
PHASE31_ANS = "causalitySafenetLunaHSM11110" + PHASE31_HEXG + PHASE31_FEN
PHASE31_HASH = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
PHASE32_HASH = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"

M91 = (
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalf"
    "andtheyalsoneedfundstolive"
)
M52 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalf"
MSL_DEC = "6108766549978798108108736759668"
MSL_ROW_DEC = "610876654997879"
MSL_COL_DEC = "8108108736759668"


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


def load_ct(name: str) -> bytes:
    raw = (BASE_DIR / name).read_bytes().strip()
    return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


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


def decode_bigint_ascii(dec_str: str) -> bytes:
    """Decodificador nativo del autor: decimal -> BigInt -> hex -> bytes."""
    clean = dec_str.lstrip("0")
    if not clean:
        return b""
    hx = hex(int(clean))[2:]
    if len(hx) % 2 == 1:
        hx = "0" + hx
    return bytes.fromhex(hx)


def decode_abba(bits_ab: str) -> bytes:
    """Decodificador binario nativo a=0, b=1 en bloques de 8 bits."""
    bits = bits_ab.replace("a", "0").replace("b", "1")
    return bytes(int(bits[j : j + 8], 2) for j in range(0, len(bits), 8))


def decode_vic32(digs: str) -> str:
    """Decodifica digitos bajo la tabla exacta VIC de Fase 3.2 (escapes 1 y 4)."""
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


def load_quadgrams() -> tuple[dict[str, float], float]:
    qg: dict[str, float] = {}
    qfile = BASE_DIR / "quadgrams_generated.tsv"
    if qfile.exists():
        with qfile.open("r", encoding="utf-8") as fh:
            for line in fh:
                parts = line.strip().split("\t")
                if len(parts) == 2:
                    qg[parts[0].upper()] = float(parts[1])
    floor = min(qg.values()) - 1.5 if qg else -12.0
    return qg, floor


def score_qg(text: str, qg: dict[str, float], floor: float) -> float:
    clean = "".join(ch for ch in text.upper() if "A" <= ch <= "Z")
    if len(clean) < 4:
        return floor
    return sum(qg.get(clean[i : i + 4], floor) for i in range(len(clean) - 3)) / (len(clean) - 3)


def ascii_metrics(bs: bytes) -> tuple[float, int, int, int]:
    """Retorna (ratio_imprimible, pr_count, alpha_count, max_racha)."""
    if not bs:
        return 0.0, 0, 0, 0
    pr = sum(32 <= b <= 126 for b in bs)
    lo = sum((97 <= b <= 122) or (65 <= b <= 90) for b in bs)
    run = gsmg_oracle.racha_imprimible(bs)
    return pr / len(bs), pr, lo, run


def check_secp_windows(bs: bytes, label: str, hits: list[tuple[str, int, str]]) -> None:
    if len(bs) < 32:
        return
    offsets = range(len(bs) - 31) if len(bs) <= 128 else sorted(set(list(range(0, len(bs) - 31, 32)) + [len(bs) - 32]))
    for off in offsets:
        ok, wallet = gsmg_oracle.check_secp256k1_privkey(bs[off : off + 32])
        if ok:
            hits.append((label, off, wallet or "?"))


def build_keystream_hex_iter(seed: str, min_len: int) -> str:
    """Genera flujo hex determinista iterando sha256(h_k) sin ciclar."""
    out: list[str] = []
    cur = sha_hex(seed)
    while sum(len(x) for x in out) < min_len:
        out.append(cur)
        cur = sha_hex(cur)
    return "".join(out)[:min_len]


def build_keystream_dec_iter(seed: str, min_len: int) -> str:
    """Genera flujo decimal BigInt determinista iterando sha256(h_k)."""
    out: list[str] = []
    cur = sha_hex(seed)
    while sum(len(x) for x in out) < min_len:
        out.append(str(int(cur, 16)))
        cur = sha_hex(cur)
    return "".join(out)[:min_len]


def build_keystream_raw_iter(seed: str, min_len: int) -> bytes:
    """Genera flujo de bytes crudos iterando sha256(d_k)."""
    out: list[bytes] = []
    cur = sha_raw(seed)
    while sum(len(x) for x in out) < min_len:
        out.append(cur)
        cur = sha_raw(cur)
    return b"".join(out)[:min_len]


def section0_controls_and_ablations(
    soup: dict[str, str], qg: dict[str, float], floor: float
) -> dict[str, float]:
    """[0] Controles positivos reales y ablaciones contrafactuales (/strict-compliance)."""
    print("=" * 94)
    print("=== [0] CONTROLES POSITIVOS Y ABLACION (/strict-compliance) ===")
    print("=" * 94)

    # CTRL 1: Fases resueltas + hashes de entrada
    assert sha_hex(PHASE0_TEXT) == PHASE0_HASH
    assert sha_hex(PHASE1_ANS) == PHASE1_HASH
    assert sha_hex(PHASE31_ANS) == PHASE31_HASH
    assert sha_hex(PHASE32_ANS) == PHASE32_HASH

    ct_p2 = load_ct("ct_phase2.txt")
    ct_p3 = load_ct("ct_phase3.txt")
    ct_p32 = load_ct("ct_phase32.txt")

    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, sha_hex(PHASE2_ANS).encode("ascii"), md="sha256")
    res_p3 = gsmg_oracle.evaluar_candidato_aes(ct_p3, sha_hex(PHASE31_ANS).encode("ascii"), md="sha256")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, sha_hex(PHASE32_ANS).encode("ascii"), md="sha256")

    assert res_p2 is not None and res_p2.get("racha") == 648
    assert res_p3 is not None and res_p3.get("racha") == 4090
    assert res_p32 is not None and res_p32.get("racha") == 447

    print(
        f"  [CTRL 1 PASS] ct_phase2 racha={res_p2['racha']} | "
        f"ct_phase3 racha={res_p3['racha']} (preimagen 7-partes verificada) | "
        f"ct_phase32 racha={res_p32['racha']} | "
        f"Phase0={PHASE0_HASH[:10]}... | Phase1={PHASE1_HASH[:10]}..."
    )

    # CTRL 2: Decodificadores de sopa + encuadre literal P3/P4
    agda_dec = decode_bigint_ascii(soup["AGDA"].translate(TRANS_19)).decode("ascii")
    cfob_dec = decode_bigint_ascii(soup["CFOB"].translate(TRANS_19)).decode("ascii")
    abba1_dec = decode_abba(soup["abba1"]).decode("ascii")
    abba2_dec = decode_abba(soup["abba2"]).decode("ascii")

    assert agda_dec == "lastwordsbeforearchichoice"
    assert cfob_dec == "thispassword"
    assert abba1_dec == "matrixsumlist"
    assert abba2_dec == "enter"
    assert soup["p3_tag"] == "shabef"
    assert soup["p3_hint"] == "ourfirsthintisyourlastcommand"
    assert soup["p4_tag"] == "shabefanstoo"

    salph_rebuilt = base64.b64decode(soup["H1_63"] + "z" + soup["H2_64"])
    salph_disk = load_ct("ct_salphaseion.txt")
    assert salph_rebuilt == salph_disk and len(salph_disk) == 96
    p32t_disk = load_ct("ct_p32_trailing.txt")
    cosmic_disk = load_ct("ct_cosmic.txt")
    assert len(p32t_disk) == 96 and len(cosmic_disk) == 1344

    print(
        f"  [CTRL 2 PASS] Sopa={len(soup['raw'])}B: AGDA->'{agda_dec}', CFOB->'{cfob_dec}', "
        f"abba1->'{abba1_dec}', abba2->'{abba2_dec}', "
        f"tags=({soup['p3_tag']!r}, {soup['p3_hint']!r}, {soup['p4_tag']!r}), "
        f"H1[:-1]+'z'+H2 == ct_salphaseion.txt (96B, salt={salph_disk[8:16].hex()})"
    )

    # ABL 1: Falsabilidad de la regla `shabef` (SHA-before hex lowercase + -md sha256)
    abl_cases = [
        ("raw_plaintext_p2", ct_p2, PHASE2_ANS.encode("ascii"), "sha256"),
        ("upper_sha_p2", ct_p2, sha_hex(PHASE2_ANS).upper().encode("ascii"), "sha256"),
        ("raw32_sha_p2", ct_p2, sha_raw(PHASE2_ANS), "sha256"),
        ("md5_hex_p2", ct_p2, hashlib.md5(PHASE2_ANS.encode()).hexdigest().encode("ascii"), "sha256"),
        ("kdf_md5_p2", ct_p2, sha_hex(PHASE2_ANS).encode("ascii"), "md5"),
        ("raw_plaintext_p32", ct_p32, PHASE32_ANS.encode("ascii"), "sha256"),
        ("raw32_sha_p32", ct_p32, sha_raw(PHASE32_ANS), "sha256"),
        ("kdf_md5_p32", ct_p32, sha_hex(PHASE32_ANS).encode("ascii"), "md5"),
    ]
    for lbl, ct_b, pw_b, md_mode in abl_cases:
        assert gsmg_oracle.evaluar_candidato_aes(ct_b, pw_b, md=md_mode) is None, f"Fallo ablacion {lbl}"

    # Mutacion 1-char en AGDA y 1-bit en abba2
    mut_agda_char = "b" if soup["AGDA"][0] != "b" else "c"
    mut_agda_bytes = decode_bigint_ascii((mut_agda_char + soup["AGDA"][1:]).translate(TRANS_19))
    mut_agda_pr = ascii_metrics(mut_agda_bytes)[1]
    mut_abba2_bit = ("b" if soup["abba2"][0] == "a" else "a") + soup["abba2"][1:]
    mut_abba2_bytes = decode_abba(mut_abba2_bit)
    assert mut_agda_pr < len(mut_agda_bytes) and mut_abba2_bytes != b"enter"

    print(
        f"  [ABL 1 PASS] Falsabilidad `shabef` verificada (8/8 variaciones sin SHA-before/hex-lower/KDF-sha256 fallan); "
        f"mutacion 1-char AGDA rompe 26/26 -> {mut_agda_pr}/{len(mut_agda_bytes)} imprimibles; abba2 -> {mut_abba2_bytes!r}"
    )

    # ABL 2: Baseline nulo Monte Carlo (200 shuffles aleatorios L=91 y L=570 contra keystream hex/dec)
    rng = random.Random(588)
    k_hex_91 = build_keystream_hex_iter("ourfirsthintisyourlastcommand", 91)
    k_dec_91 = build_keystream_dec_iter("ourfirsthintisyourlastcommand", 91)
    k_hex_570 = build_keystream_hex_iter("ourfirsthintisyourlastcommand", 570)
    k_dec_570 = build_keystream_dec_iter("ourfirsthintisyourlastcommand", 570)

    def eval_null(length: int, kh: str, kd: str) -> tuple[list[float], list[int], list[float]]:
        ratios: list[float] = []
        runs: list[int] = []
        qgs: list[float] = []
        for _ in range(200):
            rand_s = "".join(rng.choice("abcdefghi") for _ in range(length))
            rb = rand_s.encode("ascii")
            kb = kh.encode("ascii")
            xor_b = bytes(a ^ b for a, b in zip(rb, kb))
            r, _, _, run = ascii_metrics(xor_b)
            ratios.append(r)
            runs.append(run)
            t19 = [ord(c) - 96 for c in rand_s]
            kd_v = [int(c) for c in kd]
            sub10 = "".join(str((a - b) % 10) for a, b in zip(t19, kd_v))
            qgs.append(score_qg(decode_vic32(sub10), qg, floor))
        return ratios, runs, qgs

    r91, run91, qg91 = eval_null(91, k_hex_91, k_dec_91)
    r570, run570, qg570 = eval_null(570, k_hex_570, k_dec_570)

    null_stats = {
        "r91_mean": sum(r91) / len(r91),
        "r91_max": max(r91),
        "run91_mean": sum(run91) / len(run91),
        "run91_max": float(max(run91)),
        "qg91_mean": sum(qg91) / len(qg91),
        "qg91_max": max(qg91),
        "r570_mean": sum(r570) / len(r570),
        "r570_max": max(r570),
        "run570_mean": sum(run570) / len(run570),
        "run570_max": float(max(run570)),
        "qg570_mean": sum(qg570) / len(qg570),
        "qg570_max": max(qg570),
    }
    print(
        f"  [ABL 2 PASS] Baseline nulo (200x shuffles): "
        f"L=91 XOR ratio mean={null_stats['r91_mean']:.3f} max={null_stats['r91_max']:.3f} "
        f"run_max={int(null_stats['run91_max'])} VIC_QG mean={null_stats['qg91_mean']:.3f} max={null_stats['qg91_max']:.3f} | "
        f"L=570 XOR ratio mean={null_stats['r570_mean']:.3f} max={null_stats['r570_max']:.3f} "
        f"run_max={int(null_stats['run570_max'])} VIC_QG mean={null_stats['qg570_mean']:.3f} max={null_stats['qg570_max']:.3f}"
    )
    return null_stats


def section1_forensic_framing(soup: dict[str, str]) -> None:
    """[1] Analisis forense de las etiquetas literales alrededor de H1 + abba2 + H2."""
    print("\n" + "=" * 94)
    print("=== [1] ANALISIS FORENSE DE ETIQUETAS LITERALES (`shabef` / `shabefanstoo`) EN LA SOPA ===")
    print("=" * 94)

    raw = soup["raw"]
    p3_start = raw.index(soup["P3"])
    p4_start = raw.index(soup["P4"])
    print(f"  Longitud total sopa_salphaseion_cruda.txt = {len(raw)} chars (5 segmentos separados por 4 'z'):")
    print(f"    [   0..  91] dbbi  (91 chars, a..i)")
    print(f"    [  91.. 195] abba1 (104 bits a/b -> 13B 'matrixsumlist')")
    print(f"    [ 195.. 765] faed  (570 chars, a..i) | [765]='z'")
    print(f"    [ 766.. 829] AGDA  (63 chars, a..i/o -> 26B 'lastwordsbeforearchichoice') | [829]='z'")
    print(f"    [ 830.. 859] CFOB  (29 chars, a..i/o -> 12B 'thispassword') | [859]='z'")
    print(f"    [{p3_start:4d}..{p3_start+6:4d}] P3[0:6]   = {soup['p3_tag']!r} (6 chars: sha + bef [b=2,e=5,f=6 -> sha256])")
    print(f"    [{p3_start+6:4d}..{p3_start+35:4d}] P3[6:35]  = {soup['p3_hint']!r} (29 chars = len(CFOB)!)")
    print(f"    [{p3_start+35:4d}..{p3_start+98:4d}] P3[35:98] = H1[:-1] (63 chars B64) | [{p3_start+98:4d}]='z' (char #64 de H1 Y 4to separador!)")
    print(f"    [{p4_start:4d}..{p4_start+40:4d}] P4[0:40]  = abba2 (40 bits a/b -> 5B 'enter')")
    print(f"    [{p4_start+40:4d}..{p4_start+104:4d}] P4[40:104]= H2 (64 chars B64)")
    print(f"    [{p4_start+104:4d}..{p4_start+116:4d}] P4[104:]  = {soup['p4_tag']!r} (12 chars = 'shabef' + 'anstoo' = SHA before answer too!)")

    print("\n  Simetrias e invariantes estructurales detectados:")
    print(f"    - Frontera 'our'/'four': P3[:35] = 'shabe' + 'f' + 'ourfirsthintisyourlastcommand' (6+29=35 = 5x7)")
    print(f"    - Longitud exacta de encuadre sin B64: 'shabef'(6) + 'ourfirsthintisyourlastcommand'(29) + 'enter'(5) + 'shabefanstoo'(12) = 52 chars = len(M52)!")
    print(f"    - Suma de los 6 tokens nombrados (sin 'shabef'):")
    s6 = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "ourfirsthintisyourlastcommand" + "enter" + "anstoo"
    print(f"      len('matrixsumlist'+'lastwordsbeforearchichoice'+'thispassword'+'ourfirsthintisyourlastcommand'+'enter'+'anstoo') = {len(s6)} == len(dbbi) == len(M91) == 91!")
    print(f"    - Escala SHA-256 hex (64 chars): 2x64=128 >= 91 (dbbi) | 9x64=576 >= 570 (faed, exceso=6 == len('shabef')!)")
    print(f"    - Ley 'SHA before' en todas las fases previas:")
    print(f"      Phase 1: sha256(PHASE1_ANS).hex = {PHASE1_HASH}")
    print(f"      Phase 2: sha256('causality').hex = {sha_hex(PHASE2_ANS)} -> abre ct_phase2")
    print(f"      Phase 3: sha256(7_partes).hex    = {PHASE31_HASH} -> abre ct_phase3")
    print(f"      Phase32: sha256(PHASE32_ANS).hex = {PHASE32_HASH} -> abre ct_phase32")
    print(f"      URL SPh: sha256(PHASE0_TEXT).hex = {PHASE0_HASH} -> gsmg.io/<hash>")


def build_token_catalog() -> dict[str, list[str]]:
    """[2A] Construye el catalogo canonico de comandos, pistas y respuestas del puzzle."""
    first_hints = [
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        PHASE1_HASH,
        "theseedisplanted",
        "gsmg.io/theseedisplanted",
        "causality",
        PHASE0_TEXT,
        PHASE0_HASH,
        "matrixsumlist",
        MSL_DEC,
        "lastwordsbeforearchichoice",
        "thispassword",
        "enter",
        "choice",
        "archichoice",
        "thechoice",
        "HASHTHETEXT",
        "hashthetext",
    ]
    answers_and_cmds = [
        "causality",
        "enter",
        "choice",
        "archichoice",
        "thechoice",
        "matrixsumlist",
        MSL_DEC,
        MSL_ROW_DEC,
        MSL_COL_DEC,
        "lastwordsbeforearchichoice",
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "thispassword",
        "shabef",
        "shabefanstoo",
        "anstoo",
        "salphaseion",
        "cosmicduality",
        "479484",
        "484479",
        "963",
        "ciaobellao",
        "yinyang",
        "8686",
        "half",
        "betterhalf",
        "halfandbetterhalf",
        "youwon",
        "desk",
        "quit",
        "seedsquick",
        "yellowblueprimes",
        "thematrixhasyou",
        "THEMATRIXHASYOU",
        PHASE1_ANS,
        PHASE31_ANS,
        PHASE32_ANS,
        M52,
        M91,
        PHASE0_TEXT,
        PHASE0_HASH,
        PHASE1_HASH,
        PHASE31_HASH,
        PHASE32_HASH,
        sha_hex(PHASE2_ANS),
    ]
    return {"hints": first_hints, "answers": answers_and_cmds}


def generate_shabef_command_candidates(
    soup: dict[str, str],
    catalog: dict[str, list[str]],
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, int, str]],
) -> dict[str, int]:
    """[2B] Ejecuta sistematicamente el operador `shabef` + `shabefanstoo` sobre pares y cadenas."""
    print("\n" + "=" * 94)
    print("=== [2A/2B] CATALOGO Y OPERADOR `shabef` + `shabefanstoo` SOBRE PARES Y CADENAS ===")
    print("=" * 94)

    all_tokens = list(dict.fromkeys(catalog["hints"] + catalog["answers"]))
    h_hex_map = {t: sha_hex(t) for t in all_tokens}
    h_raw_map = {t: sha_raw(t) for t in all_tokens}

    # 1. Tokens individuales y literales shabef
    for t in all_tokens:
        str_cands.add(t)
        primary_cands.add(t)
        str_cands.add(h_hex_map[t])
        str_cands.add(sha_hex(h_hex_map[t]))
        check_secp_windows(h_raw_map[t], f"sha_raw({t[:24]})", secp_hits)

    # 2. Pares (hint, ans): `sha256(hint) + sha256(ans)` y variantes exactas del operador
    hints_core = catalog["hints"]  # 19 items
    ans_core = catalog["answers"]  # 45 items

    count_pairs = 0
    for h in hints_core:
        hh = h_hex_map[h]
        hr = h_raw_map[h]
        for a in ans_core:
            ha = h_hex_map[a]
            ar = h_raw_map[a]
            count_pairs += 1
            # A) Ambos con SHA antes (hex+hex -> y sha256 del resultado)
            c_hh = hh + ha
            str_cands.add(c_hh)
            str_cands.add(sha_hex(c_hh))

            # B) En subconjunto principal (12 x 26), probar separadores, raw32+raw32, asimetricos y prefijos literales
            if h in hints_core[:12] and a in ans_core[:26]:
                for sep in ("\n", "enter", ":"):
                    c_sep = f"{hh}{sep}{ha}"
                    str_cands.add(c_sep)
                    str_cands.add(sha_hex(c_sep))
                # Raw 32B + Raw 32B -> 64B directos y sha256
                rr = hr + ar
                byte_cands.add(rr)
                str_cands.add(sha_hex(rr))
                check_secp_windows(rr, f"rawpair({h[:12]}+{a[:12]})", secp_hits)
                xr = bytes(x ^ y for x, y in zip(hr, ar))
                byte_cands.add(xr)
                str_cands.add(xr.hex())
                str_cands.add(sha_hex(xr))
                check_secp_windows(xr, f"xorpair({h[:12]}+{a[:12]})", secp_hits)

                # Asimetricos / literales "sha" / "shabef" / planos (h+a)
                for asym in (
                    h + a,
                    h + "enter" + a,
                    hh + a,
                    h + ha,
                    "sha" + h,
                    "sha" + h + "sha" + a,
                    "shabef" + h + "shabefanstoo",
                    "shabef" + h + "enter" + a + "shabefanstoo",
                    "shabef" + hh + "enter" + ha + "shabefanstoo",
                    "shabef" + a + "shabefanstoo",
                ):
                    str_cands.add(asym)
                    str_cands.add(sha_hex(asym))

    # 3. Cadenas multi-token de la sopa y fases (SHA-before individual -> concatenacion -> SHA final)
    chains = [
        ("SOUP5", ["matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "ourfirsthintisyourlastcommand", "enter"]),
        ("SOUP5_REV", ["enter", "ourfirsthintisyourlastcommand", "thispassword", "lastwordsbeforearchichoice", "matrixsumlist"]),
        ("SOUP6", ["matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "ourfirsthintisyourlastcommand", "enter", "anstoo"]),
        ("SOUP6_TAG", ["matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "shabef", "ourfirsthintisyourlastcommand", "enter", "shabefanstoo"]),
        ("SOUP_FRAME", ["shabef", "ourfirsthintisyourlastcommand", "enter", "shabefanstoo"]),
        ("TERM4", ["ourfirsthintisyourlastcommand", "thispassword", "enter", "anstoo"]),
        ("TERM4_FOUR", ["fourfirsthintisyourlastcommand", "thispassword", "enter", "anstoo"]),
        ("SOUP9_576", [
            "matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "shabef",
            "ourfirsthintisyourlastcommand", "enter", "shabefanstoo", MSL_DEC, "ciaobellao",
        ]),
        ("SOUP9_ALT", [
            "matrixsumlist", "lastwordsbeforearchichoice", "thispassword",
            "ourfirsthintisyourlastcommand", "enter", "anstoo", "causality", "half", "betterhalf",
        ]),
        ("RECIPE_NAMES", ["yellowblueprimes", "matrixsumlist", "lastwordsbeforearchichoice", "yinyang"]),
        ("RECIPE_VALS", ["479484", MSL_DEC, "ciaobellao", "8686"]),
        ("RECIPE_VALS_COSMIC", ["479484", MSL_DEC, "ciaobellao", "cosmicduality"]),
        ("PHASES_ALL", [PHASE0_TEXT, PHASE1_ANS, PHASE2_ANS, PHASE31_ANS, PHASE32_ANS]),
        ("PHASES_ANS", [PHASE1_ANS, PHASE2_ANS, PHASE31_ANS, PHASE32_ANS]),
        ("PHASES_URLS", ["theseedisplanted", PHASE1_ANS, PHASE2_ANS, PHASE31_ANS, PHASE32_ANS]),
        ("CMD_QUIT", ["ourfirsthintisyourlastcommand", "thispassword", "enter", "quit"]),
        ("CMD_DESK", ["desk", "seedsquick", "enter", "youwon"]),
    ]

    for cname, toks in chains:
        for sep in ("", "\n", "enter", ":"):
            raw_cat = sep.join(toks)
            sha_cat = sep.join(sha_hex(t) for t in toks)
            str_cands.add(raw_cat)
            str_cands.add(sha_hex(raw_cat))
            str_cands.add(sha_cat)
            str_cands.add(sha_hex(sha_cat))
        # Raw 32B concatenation + progressive SHA + XOR fold
        raw32_cat = b"".join(sha_raw(t) for t in toks)
        byte_cands.add(raw32_cat)
        str_cands.add(sha_hex(raw32_cat))

        xor32 = bytes([0] * 32)
        for t in toks:
            tr = sha_raw(t)
            xor32 = bytes(a ^ b for a, b in zip(xor32, tr))
        byte_cands.add(xor32)
        str_cands.add(xor32.hex())
        str_cands.add(sha_hex(xor32))
        check_secp_windows(xor32, f"chain_xor32:{cname}", secp_hits)

        # Iterated / progressive hash folding
        prog_hex = sha_hex(toks[0])
        prog_h2 = sha_hex(toks[0])
        for t in toks[1:]:
            prog_hex = sha_hex(prog_hex + t)
            prog_h2 = sha_hex(prog_h2 + sha_hex(t))
        str_cands.update([prog_hex, sha_hex(prog_hex), prog_h2, sha_hex(prog_h2)])

    # Incluir variantes de H1/H2 enmarcadas con shabef/shabefanstoo
    h12_64 = soup["H1_64"] + soup["H2_64"]
    for s in (
        soup["P3"],
        soup["P4"],
        soup["P3"] + "z" + soup["P4"],
        h12_64,
        "shabef" + h12_64 + "shabefanstoo",
        sha_hex(soup["H1_64"]) + sha_hex(soup["H2_64"]),
    ):
        str_cands.add(s)
        str_cands.add(sha_hex(s))

    stats = {
        "tokens": len(all_tokens),
        "pairs_evaluated": count_pairs,
        "chains_evaluated": len(chains),
        "cands_after_2b": len(str_cands) + len(byte_cands),
    }
    print(f"  Tokens canonicos: {stats['tokens']} | Pares (hint, ans): {stats['pairs_evaluated']} | Cadenas multi-token: {stats['chains_evaluated']}")
    print(f"  Candidatos acumulados tras [2B]: str={len(str_cands)}, bytes={len(byte_cands)}")
    return stats


def section2c_unlock_dbbi_faed(
    soup: dict[str, str],
    qg: dict[str, float],
    floor: float,
    null_stats: dict[str, float],
    str_cands: set[str],
    byte_cands: set[bytes],
    secp_hits: list[tuple[str, int, str]],
) -> None:
    """[2C] Aplica keystreams `shabef`/`shabefanstoo` (64 hex / ~77 dec / iterados / 9x64=576) sobre dbbi (91) y faed (570)."""
    print("\n" + "=" * 94)
    print("=== [2C] DESBLOQUEO DE `dbbi` (91) Y `faed` (570) CON KEYSTREAMS SHA-256 HEX/DEC ===")
    print("=" * 94)

    dbbi = soup["dbbi"]
    faed = soup["faed"]

    key_seeds = [
        ("matrixsumlist", "matrixsumlist"),
        ("lastwords", "lastwordsbeforearchichoice"),
        ("thispassword", "thispassword"),
        ("ourfirsthint", "ourfirsthintisyourlastcommand"),
        ("fourfirsthint", "fourfirsthintisyourlastcommand"),
        ("enter", "enter"),
        ("shabef", "shabef"),
        ("shabefanstoo", "shabefanstoo"),
        ("anstoo", "anstoo"),
        ("msl_dec", MSL_DEC),
        ("causality", "causality"),
        ("ciaobellao", "ciaobellao"),
        ("theseed", "theseedisplanted"),
        ("flower", PHASE1_ANS),
        ("jacque", PHASE32_ANS),
        ("phase0", PHASE0_TEXT),
        ("phase31", PHASE31_ANS),
    ]

    # Construccion de keystreams exactos (>=91 y >=570)
    # 1. Cadenas multi-hash (2x64=128 >= 91; 9x64=576 >= 570)
    soup9_tokens = [
        "matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "shabef",
        "ourfirsthintisyourlastcommand", "enter", "shabefanstoo", MSL_DEC, "ciaobellao",
    ]
    soup9_alt = [
        "matrixsumlist", "lastwordsbeforearchichoice", "thispassword",
        "ourfirsthintisyourlastcommand", "enter", "anstoo", "causality", "half", "betterhalf",
    ]
    soup9_phases = [
        "theseedisplanted", PHASE1_ANS, "causality", PHASE31_ANS, PHASE32_ANS,
        "matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "ourfirsthintisyourlastcommand",
    ]
    soup9_hex_a = "".join(sha_hex(t) for t in soup9_tokens)  # 576 hex
    soup9_hex_b = "".join(sha_hex(t) for t in soup9_alt)     # 576 hex
    soup9_hex_p = "".join(sha_hex(t) for t in soup9_phases)  # 576 hex
    soup9_dec_a = "".join(str(int(sha_hex(t), 16)) for t in soup9_tokens)  # ~696 dec
    soup9_dec_b = "".join(str(int(sha_hex(t), 16)) for t in soup9_alt)     # ~696 dec
    soup9_dec_p = "".join(str(int(sha_hex(t), 16)) for t in soup9_phases)  # ~696 dec
    assert len(soup9_hex_a) == 576 and len(soup9_hex_b) == 576 and len(soup9_hex_p) == 576

    # Keystreams (label, hex_576, dec_576, raw_576)
    keystreams: list[tuple[str, str, str, bytes]] = [
        ("chain9_soupA", soup9_hex_a, soup9_dec_a[:576], b"".join(sha_raw(t) for t in soup9_tokens) * 2),
        ("chain9_soupA_off6", soup9_hex_a[6:], soup9_dec_a[6:582], (b"".join(sha_raw(t) for t in soup9_tokens) * 2)[6:]),
        ("chain9_soupB", soup9_hex_b, soup9_dec_b[:576], b"".join(sha_raw(t) for t in soup9_alt) * 2),
        ("chain9_phases", soup9_hex_p, soup9_dec_p[:576], b"".join(sha_raw(t) for t in soup9_phases) * 2),
    ]

    for lbl, seed in key_seeds:
        h1 = sha_hex(seed)
        d1 = str(int(h1, 16))
        r1 = sha_raw(seed)
        keystreams.append((f"cyc_{lbl}", (h1 * 10)[:576], (d1 * 9)[:576], (r1 * 19)[:576]))
        keystreams.append((
            f"iter_{lbl}",
            build_keystream_hex_iter(seed, 576),
            build_keystream_dec_iter(seed, 576),
            build_keystream_raw_iter(seed, 576),
        ))

    # Anadir pares especificos 2x64=128 >= 91: sha256(hint)+sha256(ans)
    for h_lbl, h_val in [("ourfirsthint", "ourfirsthintisyourlastcommand"), ("thispw", "thispassword"), ("lastwords", "lastwordsbeforearchichoice"), ("msl", "matrixsumlist")]:
        for a_lbl, a_val in [("enter", "enter"), ("shabefanstoo", "shabefanstoo"), ("anstoo", "anstoo"), ("causality", "causality"), ("ciaobellao", "ciaobellao"), ("msl_dec", MSL_DEC)]:
            hh = sha_hex(h_val) + sha_hex(a_val)  # 128 hex
            dd = str(int(sha_hex(h_val), 16)) + str(int(sha_hex(a_val), 16))
            rr = sha_raw(h_val) + sha_raw(a_val)
            keystreams.append((f"pair_{h_lbl}+{a_lbl}", (hh * 5)[:576], (dd * 5)[:576], (rr * 10)[:576]))

    byte_xor_results: list[tuple[float, int, int, str, bytes]] = []
    byte_sub_results: list[tuple[float, int, int, str, bytes]] = []
    vic_results: list[tuple[float, str, str]] = []
    mod26_results: list[tuple[float, str, str]] = []
    bigint_hits: list[tuple[float, int, str, bytes]] = []
    nibble_hits: list[tuple[float, int, str, bytes]] = []

    for tgt_name, tgt_str in [("dbbi", dbbi), ("faed", faed)]:
        L = len(tgt_str)
        t_bytes = tgt_str.encode("ascii")
        t_19 = [ord(c) - 96 for c in tgt_str]
        t_08 = [ord(c) - 97 for c in tgt_str]
        t_dig_bytes = "".join(str(v) for v in t_19).encode("ascii")

        for klbl, khex_full, kdec_full, kraw_full in keystreams:
            kh_b = khex_full[:L].encode("ascii")
            kd_b = kdec_full[:L].encode("ascii")
            kr_b = kraw_full[:L]

            # 1. Byte XOR / sub / add contra hex-ascii, dec-ascii y raw-sha-bytes
            for kmode, kb in [("hex", kh_b), ("dec", kd_b), ("raw", kr_b)]:
                for tmode, tb in [("ltr", t_bytes), ("dig", t_dig_bytes)]:
                    if kmode == "raw" and tmode == "dig":
                        continue
                    for op_name, out_b in [
                        ("xor", bytes(x ^ y for x, y in zip(tb, kb))),
                        ("sub", bytes((x - y) % 256 for x, y in zip(tb, kb))),
                        ("revsub", bytes((y - x) % 256 for x, y in zip(tb, kb))),
                        ("add", bytes((x + y) % 256 for x, y in zip(tb, kb))),
                    ]:
                        # Evitar artefacto trivial ascii('1'..'9') + ascii('0'..'9') -> 'a'..'r'
                        if tmode == "dig" and op_name == "add" and kmode in ("dec", "hex"):
                            continue
                        full_lbl = f"{tgt_name}({tmode}):{op_name}:{kmode}:{klbl}"
                        check_secp_windows(out_b, full_lbl, secp_hits)
                        ratio, pr, lo, run = ascii_metrics(out_b)
                        entry = (ratio, run, lo, full_lbl, out_b)
                        if op_name == "xor":
                            byte_xor_results.append(entry)
                        else:
                            byte_sub_results.append(entry)
                        if (ratio >= 0.85 and lo >= 8) or run >= 14:
                            byte_cands.add(out_b)
                            if pr == len(out_b):
                                s_asc = out_b.decode("ascii")
                                str_cands.add(s_asc)
                                str_cands.add(sha_hex(s_asc))

            # 2. Nibbles mod 16 -> bytes.fromhex (solo sobre 1..9 y 0..8 contra hex digits)
            kh_vals = [int(c, 16) for c in khex_full[:L]]
            for tmode, tvec in [("19", t_19), ("08", t_08)]:
                for op_name, nvec in [
                    ("sub16", [(a - b) % 16 for a, b in zip(tvec, kh_vals)]),
                    ("xor16", [(a ^ b) & 0xF for a, b in zip(tvec, kh_vals)]),
                    ("add16", [(a + b) % 16 for a, b in zip(tvec, kh_vals)]),
                ]:
                    hx_s = "".join(f"{v:x}" for v in nvec)
                    if len(hx_s) % 2 == 1:
                        hx_s = hx_s[:-1]
                    if hx_s:
                        hb = bytes.fromhex(hx_s)
                        hlbl = f"{tgt_name}({tmode}):{op_name}:{klbl}"
                        check_secp_windows(hb, hlbl, secp_hits)
                        r, pr, lo, run = ascii_metrics(hb)
                        if r >= 0.72 or run >= 8:
                            nibble_hits.append((r, run, hlbl, hb))
                            byte_cands.add(hb)

            # 3. Mod 26 letras -> Quadgrams
            for tmode, tvec in [("19", t_19), ("08", t_08)]:
                for op_name, lvec in [
                    ("sub26", [(a - b) % 26 for a, b in zip(tvec, kh_vals)]),
                    ("rev26", [(b - a) % 26 for a, b in zip(tvec, kh_vals)]),
                    ("add26", [(a + b) % 26 for a, b in zip(tvec, kh_vals)]),
                ]:
                    txt26 = "".join(chr(97 + v) for v in lvec)
                    qv = score_qg(txt26, qg, floor)
                    mod26_results.append((qv, f"{tgt_name}({tmode}):{op_name}:{klbl}", txt26))

            # 4. Mod 10 y Mod 9 contra hex%10 y decimal-digits -> BigInt->ASCII (Base10 & Base9) y VIC Straddling Checkerboard
            kd_vals = [int(c) for c in kdec_full[:L]]
            kh_m10 = [v % 10 for v in kh_vals]
            for kmode, kv in [("dec", kd_vals), ("hex10", kh_m10)]:
                for tmode, tvec in [("19", t_19), ("08", t_08)]:
                    for op_name, dv in [
                        ("sub10", [(a - b) % 10 for a, b in zip(tvec, kv)]),
                        ("rev10", [(b - a) % 10 for a, b in zip(tvec, kv)]),
                        ("add10", [(a + b) % 10 for a, b in zip(tvec, kv)]),
                        ("sub9p1", [((a - b) % 9) + 1 for a, b in zip(tvec, kv)]),
                    ]:
                        dstr = "".join(str(x) for x in dv)
                        # 4a) BigInt base-10 -> Hex -> ASCII (mecanismo nativo AGDA/CFOB!)
                        try:
                            bi_b = decode_bigint_ascii(dstr)
                            check_secp_windows(bi_b, f"{tgt_name}({tmode}):{op_name}:{kmode}:{klbl}:BigInt10", secp_hits)
                            r, pr, lo, run = ascii_metrics(bi_b)
                            if (r >= 0.80 and len(bi_b) >= 8) or run >= 10:
                                bigint_hits.append((r, run, f"{tgt_name}({tmode}):{op_name}:{kmode}:{klbl}:b10", bi_b))
                                byte_cands.add(bi_b)
                                if pr == len(bi_b):
                                    s_asc = bi_b.decode("ascii")
                                    str_cands.add(s_asc)
                                    str_cands.add(sha_hex(s_asc))
                        except Exception:
                            pass
                        # 4b) VIC Straddling Checkerboard (escapes 1,4)
                        dec_v = decode_vic32(dstr)
                        qv = score_qg(dec_v, qg, floor)
                        vic_results.append((qv, f"{tgt_name}({tmode}):{op_name}:{kmode}:{klbl}", dec_v))

                    # 4c) Base-9 modular -> BigInt base-9 -> Hex -> ASCII
                    for op9, dv9 in [
                        ("sub9", [(a - b) % 9 for a, b in zip(tvec, kv)]),
                        ("add9", [(a + b) % 9 for a, b in zip(tvec, kv)]),
                    ]:
                        d9_str = "".join(str(x) for x in dv9)
                        try:
                            b9_val = int(d9_str, 9)
                            if b9_val > 0:
                                hx9 = hex(b9_val)[2:]
                                if len(hx9) % 2 == 1:
                                    hx9 = "0" + hx9
                                b9_b = bytes.fromhex(hx9)
                                check_secp_windows(b9_b, f"{tgt_name}({tmode}):{op9}:{kmode}:{klbl}:BigInt9", secp_hits)
                                r, pr, lo, run = ascii_metrics(b9_b)
                                if (r >= 0.80 and len(b9_b) >= 8) or run >= 10:
                                    bigint_hits.append((r, run, f"{tgt_name}({tmode}):{op9}:{kmode}:{klbl}:b9", b9_b))
                                    byte_cands.add(b9_b)
                                    if pr == len(b9_b):
                                        s_asc = b9_b.decode("ascii")
                                        str_cands.add(s_asc)
                                        str_cands.add(sha_hex(s_asc))
                        except Exception:
                            pass

    byte_xor_results.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    byte_sub_results.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    vic_results.sort(key=lambda t: t[0], reverse=True)
    mod26_results.sort(key=lambda t: t[0], reverse=True)
    bigint_hits.sort(key=lambda t: (t[0], t[1]), reverse=True)
    nibble_hits.sort(key=lambda t: (t[0], t[1]), reverse=True)

    # Anadir top decodes de VIC y mod26 (crudo + sha256) a candidatos del oraculo
    for _, _, dec in vic_results[:20]:
        dl = dec.lower()
        dl_nodot = dl.replace(".", "")
        str_cands.update([dl, sha_hex(dl), dl_nodot, sha_hex(dl_nodot)])
    for _, _, txt in mod26_results[:15]:
        str_cands.update([txt, sha_hex(txt)])

    print(
        f"  Keystreams evaluados: {len(keystreams)} | Byte XOR={len(byte_xor_results)} Sub/Add={len(byte_sub_results)} "
        f"| VIC ops={len(vic_results)} | Mod26 ops={len(mod26_results)}"
    )
    print(
        "  Top 5 Byte XOR (vs nulo L=91 max={:.3f}, L=570 max={:.3f}):".format(
            null_stats["r91_max"], null_stats["r570_max"]
        )
    )
    for r, run, lo, lbl, bs in byte_xor_results[:5]:
        print(f"    {r*100:5.1f}% run={run:2d} alpha={lo:2d} [{lbl:44s}] -> {bs[:44]!r}")

    print("  Top 5 Byte Sub/RevSub/Add (no-triviales):")
    for r, run, lo, lbl, bs in byte_sub_results[:5]:
        print(f"    {r*100:5.1f}% run={run:2d} alpha={lo:2d} [{lbl:44s}] -> {bs[:44]!r}")

    print("  Top 6 VIC Straddling Checkerboard (dbbi/faed +/- keystream) [nulo max L91={:.3f}, L570={:.3f}]:".format(
        null_stats["qg91_max"], null_stats["qg570_max"]
    ))
    for qv, lbl, dec in vic_results[:6]:
        print(f"    QG={qv:7.3f} [{lbl:46s}] -> {dec[:58]!r}")

    print("  Top 4 Mod26:")
    for qv, lbl, txt in mod26_results[:4]:
        print(f"    QG={qv:7.3f} [{lbl:46s}] -> {txt[:58]!r}")

    print(f"  BigInt(b10/b9)->Hex->ASCII hits (ratio>=0.80 o run>=10): {len(bigint_hits)}")
    for r, run, lbl, bs in bigint_hits[:5]:
        print(f"    {r*100:5.1f}% run={run:2d} [{lbl:44s}] -> {bs[:44]!r}")

    print(f"  Nibble mod16->Hex->Bytes hits (ratio>=0.72 o run>=8): {len(nibble_hits)}")
    for r, run, lbl, bs in nibble_hits[:5]:
        print(f"    {r*100:5.1f}% run={run:2d} [{lbl:44s}] -> {bs[:44]!r}")


def section3_oracle_eval(
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, int, str]],
) -> tuple[int, int, int, int, float]:
    """[3] Evaluacion en gsmg_oracle.py contra ct_salphaseion, ct_p32_trailing, ct_cosmic (sha256 & md5) + SECP256K1."""
    print("\n" + "=" * 94)
    print("=== [3] EVALUACION EN ORACULO AES (`gsmg_oracle.py`) Y SECP256K1 ===")
    print("=" * 94)

    pws: set[bytes] = set()
    for s in sorted(str_cands):
        if 1 <= len(s) <= 800:
            b = s.encode("utf-8", errors="ignore")
            pws.add(b)
    for b in sorted(byte_cands):
        if 1 <= len(b) <= 800:
            pws.add(b)
            pws.add(sha_hex(b).encode("ascii"))
    for s in sorted(primary_cands):
        if 1 <= len(s) <= 400:
            b = s.encode("utf-8", errors="ignore")
            pws.add(hashlib.md5(b).hexdigest().encode("ascii"))
            pws.add(sha_hex(b).upper().encode("ascii"))

    pw_list = sorted(pws)
    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]

    print(f"  Strings base: {len(str_cands)} | Byte buffers: {len(byte_cands)} | Primary: {len(primary_cands)}")
    print(f"  Passphrases unicas en oraculo: {len(pw_list)}")
    n_evals = len(pw_list) * len(cts) * 2
    print(f"  Evaluaciones AES totales: {n_evals} (3 CTs x 2 KDFs sha256/md5)")

    hits = 0
    t0 = time.time()
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:72]!r} -> {res}")
    dt = time.time() - t0
    print(f"  Oraculo completado en {dt:.2f}s | AES Hits={hits} | SECP256K1 Hits={len(secp_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), n_evals, hits, len(secp_hits), dt


def main() -> None:
    out_path = BASE_DIR / "out_exp588b.txt"
    tee = TeeLogger(out_path)
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        soup = load_soup()
        qg, floor = load_quadgrams()

        null_stats = section0_controls_and_ablations(soup, qg, floor)
        section1_forensic_framing(soup)

        str_cands: set[str] = set()
        byte_cands: set[bytes] = set()
        primary_cands: set[str] = set()
        secp_hits: list[tuple[str, int, str]] = []

        catalog = build_token_catalog()
        generate_shabef_command_candidates(
            soup, catalog, str_cands, byte_cands, primary_cands, secp_hits
        )
        section2c_unlock_dbbi_faed(
            soup, qg, floor, null_stats, str_cands, byte_cands, secp_hits
        )

        n_pws, n_evals, hits, n_secp, dt_eval = section3_oracle_eval(
            str_cands, byte_cands, primary_cands, secp_hits
        )

        print("\n" + "=" * 94)
        print(
            f"EXP 588B FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} "
            f"| Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={n_secp}"
        )
        print("=" * 94)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
