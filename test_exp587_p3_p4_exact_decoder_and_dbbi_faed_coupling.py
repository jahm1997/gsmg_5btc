"""
EXP 587: Inspector Forense Exacto de P3 y P4 (sopa_salphaseion_cruda.txt + VIC Fase 3.2)
         y Acoplamiento Determinista sobre dbbi (91) y faed (570) [SIN BigInt->bytes en dbbi].

  [0] Controles Positivos y Ablacion (/strict-compliance):
      - ct_phase2 (648), ct_phase32 (447), ct_phase3 (4090)
      - Verificacion del decodificador exacto de 15 lineas sobre P0, AGDA, CFOB, P3, P4 y VIC149->M91
      - Ablaciones contrafactuales: mutacion 1 char y distribucion Monte Carlo (200 shuffles) de Quadgrams VIC
  [1] Anatomia Forense Exacta de P3 y P4 en sopa_salphaseion_cruda.txt + Codigo Exacto de 15 Lineas:
      - Cadenas literales, longitudes exactas, alfabetos exactos y destino de cada caracter de P3 y P4
      - Aclaracion verificada: M91 ('incaseyoumanagetocrackthistheprivatekeysbelongtohalf...') NO proviene
        de P4 en la sopa (len=116), sino de los 149 digitos VIC dentro de ct_phase32.txt.
  [2] Aplicacion de los Mecanismos Reales de P3/P4/M91 a dbbi (91) y faed (570) + Cruces P0 <-> P3/P4:
      - [2.1] Comparacion estructural P0 (765) vs P3 (98) + P4 (116) vs VIC149 (M91=91)
      - [2.2] Straddling Checkerboard VIC exacto de Fase 3.2 (FUBCDORA.LETHINGKYMVPS.JQZXW) sobre dbbi y faed
      - [2.3] Running-Key / Vigenere / Beaufort / Shift mod 10 & mod 26 (con P3, P4, H1+H2, M91, S91, claves) + VIC
      - [2.4] Decodificacion binaria (mecanismo abba1/abba2: 7b, 8b, 6b-B64) sobre dbbi, faed y XOR de bits
      - [2.5] Cruces byte/Base64/XOR/mod256 (P0 vs P3+P4, dbbi vs P4/H1+H2/ct_salph, faed vs dbbi/P3/P4) + SECP256K1
  [3] Oraculo Criptografico (gsmg_oracle.py) sobre ct_salphaseion.txt, ct_p32_trailing.txt y ct_cosmic.txt.
"""

from __future__ import annotations

import base64
import hashlib
import io
import itertools
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle

M91 = (
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALF"
    "ANDTHEYALSONEEDFUNDSTOLIVE"
).lower()
VIC149 = (
    "151659431219724091691712137589518131415431314124281541913121812194331211716171"
    "37149110916631213131281491109166131412199114371612126021664313711154112"
)
VIC_ALPHA_28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
VIC_TABLE_32 = {
    "0": "F", "2": "U", "3": "B", "5": "C", "6": "D", "7": "O", "8": "R", "9": "A",
    "10": ".", "11": "L", "12": "E", "13": "T", "14": "H", "15": "I", "16": "N",
    "17": "G", "18": "K", "19": "Y",
    "40": "M", "41": "V", "42": "P", "43": "S", "44": ".", "45": "J", "46": "Q",
    "47": "Z", "48": "X", "49": "W",
}
TRANS_19 = str.maketrans("abcdefghio", "1234567890")
TRANS_08 = str.maketrans("abcdefghio", "0123456789")
PRINT_SET = frozenset(range(32, 127))
B64_SET = frozenset(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=")

EXACT_15_LINES = """P0, AGDA, CFOB, P3, P4 = RAW_SOUP.split("z")                       # lens: 765, 63, 29, 98, 116
trans = str.maketrans("abcdefghio", "1234567890")                   # a..i->1..9, o->0
agda_txt = bytes.fromhex(hex(int(AGDA.translate(trans)))[2:]).decode()  # -> lastwordsbeforearchichoice
cfob_txt = bytes.fromhex(hex(int(CFOB.translate(trans)))[2:]).decode()  # -> thispassword
abba_dec = lambda s: bytes(int(s.replace("a","0").replace("b","1")[j:j+8],2) for j in range(0,len(s),8)).decode()
abba1_txt, abba2_txt = abba_dec(P0[91:195]), abba_dec(P4[:40])      # -> matrixsumlist, enter
p3_tag, p3_hint, h1_63 = P3[:6], P3[6:35], P3[35:]                  # -> shabef, ourfirsthintisyourlastcommand, H1[:-1]
h2_64, p4_tag = P4[40:104], P4[104:]                                # -> H2 (64B B64), shabefanstoo (literal)
salph_ct = base64.b64decode(h1_63 + "z" + h2_64)                    # == ct_salphaseion.txt (96B OpenSSL)
# M91 NO esta en P4 (116B): se decodifica de VIC149 (149 digs en ct_phase32.txt) con tablero VIC:
vic = {'0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A',
       '10':'.','11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
       '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W'}
i, m91 = 0, []
while i < len(VIC149): k = VIC149[i:i+2] if VIC149[i] in "14" else VIC149[i]; m91.append(vic[k]); i += len(k)"""


class TeeLogger:
    """Duplica la salida estandar a un archivo UTF-8 sin alterar consola."""

    def __init__(self, out_path: Path):
        self.terminal = sys.stdout
        self.log = out_path.open("w", encoding="utf-8")

    def write(self, message: str) -> None:
        self.terminal.write(message)
        self.log.write(message)

    def flush(self) -> None:
        self.terminal.flush()
        self.log.flush()

    def close(self) -> None:
        self.log.close()


def load_ct(name: str) -> bytes:
    raw = (BASE_DIR / name).read_bytes().strip()
    return raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))


def load_quadgrams() -> tuple[dict[str, float], float]:
    qg: dict[str, float] = {}
    qfile = BASE_DIR / "quadgrams_generated.tsv"
    if qfile.exists():
        with qfile.open("r", encoding="utf-8") as f:
            for line in f:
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
    """Retorna (ratio_imprimible, pr_count, lo_az_count, max_racha)."""
    if not bs:
        return 0.0, 0, 0, 0
    pr = sum(32 <= b <= 126 for b in bs)
    lo = sum((97 <= b <= 122) or (65 <= b <= 90) for b in bs)
    run = gsmg_oracle.racha_imprimible(bs)
    return pr / len(bs), pr, lo, run


def register_bytes(
    bs: bytes,
    label: str,
    byte_cands: set[bytes],
    str_cands: set[str],
    primary_cands: set[str],
    notable_bytes: list[tuple[float, int, int, str, bytes]],
    secp_hits: list[tuple[str, str, str]],
    keep_raw: bool = False,
) -> None:
    if not bs:
        return
    if keep_raw:
        byte_cands.add(bs)
    if len(bs) >= 32:
        for off in range(len(bs) - 31):
            ok, wallet = gsmg_oracle.check_secp256k1_privkey(bs[off : off + 32])
            if ok:
                secp_hits.append((label, f"off={off}", wallet or "?"))

    ratio, pr, lo, run = ascii_metrics(bs)
    if (ratio >= 0.85 and len(bs) >= 8) or run >= 10 or bs.startswith(b"Salted__"):
        byte_cands.add(bs)
        notable_bytes.append((ratio, run, lo, label, bs))
        if pr == len(bs):
            s_asc = bs.decode("ascii")
            str_cands.add(s_asc)
            if len(s_asc) >= 8:
                primary_cands.add(s_asc)
            if len(s_asc) >= 16 and len(s_asc) % 4 == 0 and all(ord(c) in B64_SET for c in bs):
                try:
                    dec64 = base64.b64decode(s_asc, validate=True)
                    if dec64.startswith(b"Salted__") or ascii_metrics(dec64)[0] >= 0.85:
                        byte_cands.add(dec64)
                        notable_bytes.append((1.0, len(dec64), 0, f"{label}:b64", dec64))
                except Exception:
                    pass


def decode_vic_digits(digs: str, table: dict[str, str], straddles: tuple[str, str]) -> str:
    out: list[str] = []
    i = 0
    s1, s2 = straddles
    while i < len(digs):
        c = digs[i]
        if (c == s1 or c == s2) and i + 1 < len(digs):
            out.append(table.get(digs[i : i + 2], "?"))
            i += 2
        else:
            out.append(table.get(c, "?"))
            i += 1
    return "".join(out)


def build_vic_table_for_straddles(
    s1: str, s2: str, alphabet: str = VIC_ALPHA_28, zero_free: bool = False
) -> dict[str, str]:
    cols = [str(c) for c in range(1 if zero_free else 0, 10)]
    free_cols = [c for c in cols if c not in (s1, s2)]
    tbl: dict[str, str] = {}
    idx = 0
    for c in free_cols:
        if idx < len(alphabet):
            tbl[c] = alphabet[idx]
            idx += 1
    for pref in (s1, s2):
        for c in cols:
            if idx < len(alphabet):
                tbl[f"{pref}{c}"] = alphabet[idx]
                idx += 1
    return tbl


def encode_vic_text(text: str, table: dict[str, str]) -> str:
    inv: dict[str, str] = {}
    for k, v in table.items():
        if v not in inv:
            inv[v] = k
    return "".join(inv.get(ch.upper(), "") for ch in text)


def section0_controls(raw_soup: str, qg: dict[str, float], floor: float) -> dict[str, object]:
    """[0] Controles positivos reales y ablaciones contrafactuales (/strict-compliance)."""
    print("=" * 92)
    print("=== [0] CONTROLES POSITIVOS Y ABLACION (/strict-compliance) ===")
    print("=" * 92)

    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p2 is not None and res_p2.get("racha") == 648
    pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"), hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p32 is not None and res_p32.get("racha") == 447
    pw_p3 = b"1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
    res_p3 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase3.txt"), pw_p3, md="sha256")
    assert res_p3 is not None and res_p3.get("racha", 0) >= 100
    assert VIC149 in res_p32["pt"].decode("latin1")
    print(
        f"  [CTRL 1 PASS] ct_phase2 racha={res_p2['racha']} | ct_phase32 racha={res_p32['racha']} "
        f"(contiene VIC149 exacto) | ct_phase3 racha={res_p3['racha']}"
    )

    ns: dict[str, object] = {"RAW_SOUP": raw_soup, "VIC149": VIC149, "base64": base64}
    exec(EXACT_15_LINES, ns)
    assert ns["agda_txt"] == "lastwordsbeforearchichoice"
    assert ns["cfob_txt"] == "thispassword"
    assert ns["abba1_txt"] == "matrixsumlist"
    assert ns["abba2_txt"] == "enter"
    assert ns["p3_hint"] == "ourfirsthintisyourlastcommand"
    assert ns["p4_tag"] == "shabefanstoo"
    assert ns["salph_ct"] == load_ct("ct_salphaseion.txt")
    assert ns["m91"] and "".join(ns["m91"]).lower() == M91
    m91_qg = score_qg(M91, qg, floor)
    print(
        f"  [CTRL 2 PASS] Bloque exacto de 15 lineas ejecutado: agda->'{ns['agda_txt']}', "
        f"cfob->'{ns['cfob_txt']}', abba1->'{ns['abba1_txt']}', abba2->'{ns['abba2_txt']}', "
        f"p3_hint->'{ns['p3_hint']}', salph_ct==ct_salphaseion.txt (96B), "
        f"VIC149->M91 (len=91, QG={m91_qg:.3f})"
    )

    # Ablacion contrafactual: mutar abba2[0], shuffle VIC149 y baseline aleatorio VIC (200 shuffles)
    rng = random.Random(42)
    mut_abba2 = ("b" if raw_soup.split("z")[4][0] == "a" else "a") + raw_soup.split("z")[4][1:40]
    mut_abba2_bytes = bytes(int(mut_abba2.replace("a", "0").replace("b", "1")[j : j + 8], 2) for j in range(0, 40, 8))
    assert mut_abba2_bytes != b"enter" and ascii_metrics(mut_abba2_bytes)[1] < 5

    shuf_vic = list(VIC149)
    rng.shuffle(shuf_vic)
    shuf_dec = decode_vic_digits("".join(shuf_vic), VIC_TABLE_32, ("1", "4"))
    shuf_qg = score_qg(shuf_dec, qg, floor)
    assert shuf_qg < m91_qg - 1.5

    vic_shuf_91 = [score_qg(decode_vic_digits("".join(rng.choice("123456789") for _ in range(91)), VIC_TABLE_32, ("1", "4")), qg, floor) for _ in range(200)]
    vic_shuf_570 = [score_qg(decode_vic_digits("".join(rng.choice("123456789") for _ in range(570)), VIC_TABLE_32, ("1", "4")), qg, floor) for _ in range(200)]
    mean91 = sum(vic_shuf_91) / len(vic_shuf_91)
    mean570 = sum(vic_shuf_570) / len(vic_shuf_570)
    print(
        f"  [ABL 1 PASS] Mutacion abba2[0] rompe 'enter'->{mut_abba2_bytes!r}; shuffle VIC149 cae QG {m91_qg:.3f} -> {shuf_qg:.3f}; "
        f"Baseline aleatorio VIC (200x): L=91 mean={mean91:.3f} max={max(vic_shuf_91):.3f} | "
        f"L=570 mean={mean570:.3f} max={max(vic_shuf_570):.3f}"
    )
    return ns


def section1_forensic_p3_p4(raw_soup: str, ns: dict[str, object]) -> None:
    """[1] Anatomia Forense Exacta de P3 y P4 y Codigo de 15 Lineas."""
    print("\n" + "=" * 92)
    print("=== [1] INSPECCION FORENSE EXACTA DE P3 Y P4 + CODIGO EXACTO DE 15 LINEAS ===")
    print("=" * 92)
    parts = raw_soup.split("z")
    labels = ["P0 (dbbi+abba1+faed)", "AGDA (P1)", "CFOB (P2)", "P3", "P4"]
    print(f"  sopa_salphaseion_cruda.txt total={len(raw_soup)} chars | splits('z')={len(parts)}:")
    for lbl, seg in zip(labels, parts):
        alpha = "".join(sorted(set(seg)))
        print(f"    - {lbl:22s}: len={len(seg):3d} | alpha({len(alpha):2d})={alpha!r}")
        if lbl in ("P3", "P4"):
            print(f"      RAW {lbl}: {seg!r}")

    p3, p4 = str(ns["P3"]), str(ns["P4"])
    print("\n  Descomposicion verificada de P3 y P4 (y aclaracion sobre M91):")
    print(f"    P3 (len={len(p3)}): P3[0:6]={p3[:6]!r} | P3[6:35]={p3[6:35]!r} (ASCII plano, sin cifrar) | P3[35:98]={p3[35:]!r} (H1[:-1], el char #64 es 'z' separador)")
    print(f"    P4 (len={len(p4)}): P4[0:40]=abba2 (a=0,b=1 -> 'enter') | P4[40:104]={p4[40:104]!r} (H2, 64B Base64) | P4[104:116]={p4[104:]!r} (ASCII plano)")
    print(f"    Union Base64: len(H1[:-1] + 'z' + H2) = {len(p3[35:] + 'z' + p4[40:104])} -> b64decode == ct_salphaseion.txt (96B: Salted__ + salt 3ab585348552415d + 80B CT)")
    print("    ACLARACION FORENSE CRITICA: P4 en sopa_salphaseion_cruda.txt NO mide 91 chars (mide 116) y NO contiene M91.")
    print("      'incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive' (91 chars)")
    print("      proviene exclusivamente de ct_phase32.txt (linea 6: VIC149, 149 digitos) mediante Straddling Checkerboard VIC (FUBCDORA.LETHINGKYMVPS.JQZXW, escapes 1 y 4).")

    print("\n  --- EXACTAS 15 LINEAS DE PYTHON (DECODER P0..P4 + M91) ---")
    for idx, line in enumerate(EXACT_15_LINES.splitlines(), 1):
        print(f"  {idx:02d}: {line}")


def section2_apply_mechanisms_and_couplings(
    ns: dict[str, object],
    qg: dict[str, float],
    floor: float,
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    notable_bytes: list[tuple[float, int, int, str, bytes]],
    secp_hits: list[tuple[str, str, str]],
) -> None:
    """[2] Aplica mecanismos reales (VIC, Running-Key, Binario abba, XOR/Base64) a dbbi y faed."""
    print("\n" + "=" * 92)
    print("=== [2] MECANISMOS DE P3/P4/M91 APLICADOS A dbbi (91) Y faed (570) + CRUCES ===")
    print("=" * 92)

    p0 = str(ns["P0"])
    agda = str(ns["AGDA"])
    cfob = str(ns["CFOB"])
    p3 = str(ns["P3"])
    p4 = str(ns["P4"])
    dbbi, abba1, faed = p0[:91], p0[91:195], p0[195:]
    h1_64 = p3[35:] + "z"
    h2_64 = p4[40:104]
    h12_128 = h1_64 + h2_64
    abba2 = p4[:40]
    salph_raw = load_ct("ct_salphaseion.txt")  # 96B
    salph_ct = salph_raw[16:]                  # 80B
    p32_raw = load_ct("ct_p32_trailing.txt")   # 96B
    p32_ct = p32_raw[16:]                      # 80B
    S91_A = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "ourfirsthintisyourlastcommand" + "enter" + "anstoo"
    S91_B = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "shabefourfirsthintisyourlastcommand" + "enter"
    S91_C = "matrixsumlist" + "lastwordsbeforearchichoice" + "shabef" + "ourfirsthintisyourlastcommand" + "enter" + "shabef" + "anstoo"
    assert len(S91_A) == 91 and len(S91_B) == 91 and len(S91_C) == 91

    # --- [2.1] Comparacion estructural de longitudes y alfabetos ---
    print("\n  [2.1] Comparacion Estructural P0 vs P3+P4 vs VIC149 (M91):")
    print(f"    P0=765 (dbbi=91, abba1=104, faed=570) | P3+z+P4=215 (shabef=6, hint=29, H1=64, abba2=40, H2=64, shabefanstoo=12)")
    print(f"    Espejos de longitud: len(dbbi)=len(M91)=len(S91)=91 | len(H1[:-1])=len(agda)=len(tok63)=63 | len(cfob)=len(p3_hint)=29")

    # Codificacion VIC de textos del puzzle bajo tabla exacta de Fase 3.2
    vic_enc_pieces = {
        "VIC(ourfirsthint)": encode_vic_text("ourfirsthintisyourlastcommand", VIC_TABLE_32),
        "VIC(fourfirsthint)": encode_vic_text("fourfirsthintisyourlastcommand", VIC_TABLE_32),
        "VIC(lastwords)": encode_vic_text("lastwordsbeforearchichoice", VIC_TABLE_32),
        "VIC(thispassword)": encode_vic_text("thispassword", VIC_TABLE_32),
        "VIC(matrixsumlist)": encode_vic_text("matrixsumlist", VIC_TABLE_32),
        "VIC(enter)": encode_vic_text("enter", VIC_TABLE_32),
        "VIC(anstoo)": encode_vic_text("anstoo", VIC_TABLE_32),
        "VIC(S91_A)": encode_vic_text(S91_A, VIC_TABLE_32),
    }
    print("    Longitudes al codificar piezas con VIC Fase 3.2:", {k: len(v) for k, v in vic_enc_pieces.items()})
    for k, v in vic_enc_pieces.items():
        str_cands.add(v)

    # --- [2.2] VIC Straddling Checkerboard exacto sobre dbbi (91) y faed (570) ---
    print("\n  [2.2] VIC Straddling Checkerboard (FUBCDORA.LETHINGKYMVPS.JQZXW) sobre dbbi y faed:")
    dbbi_19 = dbbi.translate(TRANS_19)
    dbbi_08 = dbbi.translate(TRANS_08)
    faed_19 = faed.translate(TRANS_19)
    faed_08 = faed.translate(TRANS_08)

    dbbi_col19 = "".join(dbbi_19[r * 13 + c] for c in range(13) for r in range(7))
    faed_col19 = "".join(faed_19[r * 30 + c] for c in range(30) for r in range(19))
    faed_3019c = "".join(faed_19[r * 19 + c] for c in range(19) for r in range(30))

    vic_results: list[tuple[float, str, str]] = []
    streams_91 = [
        ("dbbi_19", dbbi_19), ("dbbi_08", dbbi_08),
        ("dbbi_19_rev", dbbi_19[::-1]), ("dbbi_col19", dbbi_col19),
    ]
    streams_570 = [
        ("faed_19", faed_19), ("faed_08", faed_08),
        ("faed_19_rev", faed_19[::-1]), ("faed_col19", faed_col19), ("faed_3019c", faed_3019c),
    ]

    for sname, digs in streams_91 + streams_570:
        is_08 = "08" in sname
        # Tabla exacta 3.2 (escapes 1,4) + todos los 36 pares de escapes en 1..9 (y 0..8)
        pairs = [("1", "4")] + [(str(a), str(b)) for a in range(1, 10) for b in range(a + 1, 10)]
        seen_cfg: set[tuple[str, str, bool]] = set()
        for s1, s2 in pairs:
            for zfree in (True, False):
                if (s1, s2, zfree) in seen_cfg:
                    continue
                seen_cfg.add((s1, s2, zfree))
                if not zfree and s1 == "1" and s2 == "4":
                    tbl = VIC_TABLE_32
                    tag = "vic32(1,4)"
                else:
                    tbl = build_vic_table_for_straddles(s1, s2, VIC_ALPHA_28, zero_free=zfree)
                    tag = f"vic{'9' if zfree else '10'}({s1},{s2})"
                dec = decode_vic_digits(digs, tbl, (s1, s2))
                qval = score_qg(dec, qg, floor)
                vic_results.append((qval, f"{sname}:{tag}", dec))
                if qval > -5.5 or ("1" == s1 and "4" == s2) or (s1 == "2" and s2 == "5") or (s1 == "7" and s2 == "9"):
                    str_cands.add(dec.lower())
                    str_cands.add(dec.replace(".", "").lower())

    vic_results.sort(key=lambda t: t[0], reverse=True)
    for _, _, dec in vic_results[:25]:
        str_cands.add(dec.lower())
        str_cands.add(dec.replace(".", "").lower())
    print(f"    Total decodificaciones VIC evaluadas: {len(vic_results)} | Top 8 por Quadgram Score:")
    for qval, lbl, dec in vic_results[:8]:
        print(f"      QG={qval:7.3f} [{lbl:26s}] -> {dec[:64]!r}")

    # --- [2.3] Running-Key / Vigenere / Beaufort / Shift mod 10 & mod 26 + VIC ---
    print("\n  [2.3] Running-Key (P3, P4, H1+H2, M91, S91, abba2, claves) sobre dbbi y faed:")
    keys_alpha = {
        "P3": p3, "P4": p4, "P3zP4": p3 + "z" + p4, "H12": h12_128, "abba2": abba2,
        "M91": M91, "S91_A": S91_A, "S91_B": S91_B, "S91_C": S91_C,
        "fhint": "ourfirsthintisyourlastcommand", "fourhint": "fourfirsthintisyourlastcommand",
        "lastwords": "lastwordsbeforearchichoice", "thispw": "thispassword",
        "msl": "matrixsumlist", "shabefanstoo": "shabefanstoo", "thematrixhasyou": "thematrixhasyou",
        "vic_alpha": "fubcdoralethingkymvpsjqzxw", "agda": agda, "cfob": cfob,
        "msl_digits": "6108766549978798108108736759668", "479484": "479484",
        "VIC149": VIC149,
    }
    rk_alpha_top: list[tuple[float, str, str]] = []
    rk_vic_top: list[tuple[float, str, str]] = []

    for tgt_name, tgt_str in [("dbbi", dbbi), ("faed", faed)]:
        t_len = len(tgt_str)
        t_08 = [ord(c) - 97 for c in tgt_str]
        t_19 = [ord(c) - 96 for c in tgt_str]
        for kname, kraw in keys_alpha.items():
            # A) Mod 26 sobre letras (si la clave tiene letras/alnum)
            k_az = [(ord(kraw[i % len(kraw)].lower()) - 97) % 26 for i in range(t_len)]
            for tmode, tvec in [("08", t_08), ("19", t_19)]:
                for op_lbl, res_v in [
                    ("sub26", [(a - b) % 26 for a, b in zip(tvec, k_az)]),
                    ("rev26", [(b - a) % 26 for a, b in zip(tvec, k_az)]),
                    ("add26", [(a + b) % 26 for a, b in zip(tvec, k_az)]),
                ]:
                    txt = "".join(chr(97 + v) for v in res_v)
                    qval = score_qg(txt, qg, floor)
                    rk_alpha_top.append((qval, f"{tgt_name}({tmode}):{op_lbl}:{kname}", txt))
                    if qval > -5.5 or tgt_name == "dbbi" and kname in ("P3", "P4", "M91", "H12"):
                        str_cands.add(txt)

            # B) Mod 10 y Mod 9 -> VIC Straddling Checkerboard (inyecta '0's!)
            k_dig = [
                (int(c) if "0" <= c <= "9" else (ord(c.lower()) - 96 if "a" <= c.lower() <= "i" else ord(c) % 10))
                for c in kraw
            ]
            k_rep = [k_dig[i % len(k_dig)] for i in range(t_len)]
            for tmode, tvec in [("19", t_19), ("08", t_08)]:
                for op_lbl, dv in [
                    ("sub10", [(a - b) % 10 for a, b in zip(tvec, k_rep)]),
                    ("rev10", [(b - a) % 10 for a, b in zip(tvec, k_rep)]),
                    ("add10", [(a + b) % 10 for a, b in zip(tvec, k_rep)]),
                    ("sub9p1", [((a - b) % 9) + 1 for a, b in zip(tvec, k_rep)]),
                ]:
                    dstr = "".join(str(x) for x in dv)
                    for strad in (("1", "4"), ("2", "5"), ("7", "9")):
                        tbl = VIC_TABLE_32 if strad == ("1", "4") else build_vic_table_for_straddles(*strad, zero_free=False)
                        dec = decode_vic_digits(dstr, tbl, strad)
                        qval = score_qg(dec, qg, floor)
                        rk_vic_top.append((qval, f"{tgt_name}({tmode}):{op_lbl}:{kname}:vic{strad[0]}{strad[1]}", dec))
                        if qval > -5.5:
                            str_cands.add(dec.lower())

    # Tambien faed (ventanas de 91) contra dbbi (91)
    for off in range(0, len(faed) - 91 + 1, 1):
        sub_f = faed[off : off + 91]
        f19 = [ord(c) - 96 for c in sub_f]
        d19 = [ord(c) - 96 for c in dbbi]
        for op_lbl, dv in [
            ("faed-dbbi_m10", [(a - b) % 10 for a, b in zip(f19, d19)]),
            ("dbbi-faed_m10", [(b - a) % 10 for a, b in zip(f19, d19)]),
        ]:
            dec = decode_vic_digits("".join(str(x) for x in dv), VIC_TABLE_32, ("1", "4"))
            qval = score_qg(dec, qg, floor)
            rk_vic_top.append((qval, f"win{off}:{op_lbl}:vic14", dec))
            if qval > -5.0:
                str_cands.add(dec.lower())

    rk_alpha_top.sort(key=lambda t: t[0], reverse=True)
    rk_vic_top.sort(key=lambda t: t[0], reverse=True)
    for _, _, txt in rk_alpha_top[:25]:
        str_cands.add(txt)
    for _, _, dec in rk_vic_top[:25]:
        str_cands.add(dec.lower())
        str_cands.add(dec.replace(".", "").lower())
    print("    Top 6 Running-Key mod 26:")
    for qval, lbl, txt in rk_alpha_top[:6]:
        print(f"      QG={qval:7.3f} [{lbl:32s}] -> {txt[:64]!r}")
    print("    Top 6 Running-Key mod 10/9 -> VIC:")
    for qval, lbl, dec in rk_vic_top[:6]:
        print(f"      QG={qval:7.3f} [{lbl:36s}] -> {dec[:64]!r}")

    # --- [2.4] Mecanismo Binario abba1/abba2 sobre dbbi (91) y faed (570) ---
    print("\n  [2.4] Proyecciones Binarias (mecanismo abba1/abba2: 8b, 7b, 6b-Base64) sobre dbbi y faed:")
    bin_projections = {
        "par%2": lambda s: [(ord(c) - 96) % 2 for c in s],
        "par08%2": lambda s: [(ord(c) - 97) % 2 for c in s],
        "primes": lambda s: [1 if c in "bceg" else 0 for c in s],
        "gt4": lambda s: [1 if (ord(c) - 96) > 4 else 0 for c in s],
        "eq_b": lambda s: [1 if c == "b" else 0 for c in s],
        "in_be": lambda s: [1 if c in "be" else 0 for c in s],
        "in_gi": lambda s: [1 if c in "gi" else 0 for c in s],
    }
    abba1_bits = [0 if c == "a" else 1 for c in abba1]
    abba2_bits = [0 if c == "a" else 1 for c in abba2]
    salph_bits = [(b >> k) & 1 for b in salph_raw for k in range(7, -1, -1)]
    p32_bits = [(b >> k) & 1 for b in p32_raw for k in range(7, -1, -1)]

    bin_top: list[tuple[float, int, int, str, bytes]] = []
    for tname, tstr in [("dbbi", dbbi), ("faed", faed)]:
        for pname, pfn in bin_projections.items():
            bits0 = pfn(tstr)
            for inv_flag, bits in [("pos", bits0), ("inv", [1 - b for b in bits0])]:
                bit_streams = [(f"{tname}:{pname}:{inv_flag}", bits)]
                for xname, xbits in [("abba1", abba1_bits), ("abba2", abba2_bits), ("salph", salph_bits), ("p32", p32_bits)]:
                    bit_streams.append((f"{tname}:{pname}:{inv_flag}^{xname}", [bits[i] ^ xbits[i % len(xbits)] for i in range(len(bits))]))
                for bname, bs_bits in bit_streams:
                    for width in (8, 7, 6):
                        n_chunks = len(bs_bits) // width
                        vals = [sum(bs_bits[j * width + k] << (width - 1 - k) for k in range(width)) for j in range(n_chunks)]
                        if width in (7, 8):
                            raw_b = bytes(vals)
                            register_bytes(raw_b, f"{bname}:{width}b", byte_cands, str_cands, primary_cands, notable_bytes, secp_hits)
                            r, pr, lo, run = ascii_metrics(raw_b)
                            bin_top.append((r, run, lo, f"{bname}:{width}b", raw_b))
                        elif width == 6:
                            B64A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
                            b64_s = "".join(B64A[v] for v in vals)
                            str_cands.add(b64_s)
                            try:
                                pad_s = b64_s + "=" * ((4 - len(b64_s) % 4) % 4)
                                dec = base64.b64decode(pad_s)
                                register_bytes(dec, f"{bname}:6b_b64dec", byte_cands, str_cands, primary_cands, notable_bytes, secp_hits)
                            except Exception:
                                pass

    bin_top.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    print("    Top 6 lecturas binarias 7b/8b:")
    for r, run, lo, lbl, bs in bin_top[:6]:
        print(f"      {r*100:5.1f}% run={run:2d} lo={lo:2d} len={len(bs):2d} [{lbl:34s}] -> {bs[:42]!r}")

    # --- [2.5] Cruces Byte / Base64 / XOR / Modular (P0 vs P3+P4, dbbi vs P4, faed vs P3+P4) ---
    print("\n  [2.5] Cruces Byte/XOR/Base64 (P0 vs P3+P4, dbbi vs P4/H12/CT, faed vs P3+P4/dbbi):")
    cross_pairs: list[tuple[str, bytes, bytes]] = [
        ("dbbi_raw vs P4[:91]", dbbi.encode(), p4[:91].encode()),
        ("dbbi_raw vs P4[-91:]", dbbi.encode(), p4[-91:].encode()),
        ("dbbi_raw vs P3[:91]", dbbi.encode(), p3[:91].encode()),
        ("dbbi_raw vs H12[:91]", dbbi.encode(), h12_128[:91].encode()),
        ("dbbi_raw vs salph_raw[:91]", dbbi.encode(), salph_raw[:91]),
        ("dbbi_raw vs salph_ct(cyc91)", dbbi.encode(), (salph_ct * 2)[:91]),
        ("dbbi_raw vs p32_raw[:91]", dbbi.encode(), p32_raw[:91]),
        ("dbbi_raw vs M91", dbbi.encode(), M91.encode()),
        ("dbbi_raw vs S91_A", dbbi.encode(), S91_A.encode()),
        ("faed_raw vs (P3+z+P4)*", faed.encode(), ((p3 + "z" + p4) * 3)[:570].encode()),
        ("faed_raw vs P3*", faed.encode(), (p3 * 6)[:570].encode()),
        ("faed_raw vs P4*", faed.encode(), (p4 * 5)[:570].encode()),
        ("faed_raw vs H12*", faed.encode(), (h12_128 * 5)[:570].encode()),
        ("faed_raw vs salph_raw*", faed.encode(), (salph_raw * 6)[:570]),
        ("faed_raw vs salph_ct*", faed.encode(), (salph_ct * 8)[:570]),
        ("faed_raw vs dbbi*", faed.encode(), (dbbi * 7)[:570].encode()),
        ("P0_raw vs (P3+z+P4)*", p0.encode(), ((p3 + "z" + p4) * 4)[:765].encode()),
        ("P0_raw vs H12*", p0.encode(), (h12_128 * 6)[:765].encode()),
        ("P0_raw vs salph_raw*", p0.encode(), (salph_raw * 8)[:765]),
        ("H1_bytes vs H2_bytes", base64.b64decode(h1_64), base64.b64decode(h2_64)),
        ("salph_ct vs faed_48..128", salph_ct, faed[:80].encode()),
        ("salph_ct vs dbbi[:80]", salph_ct, dbbi[:80].encode()),
    ]
    cross_top: list[tuple[float, int, int, str, bytes]] = []
    for cname, a_b, b_b in cross_pairs:
        assert len(a_b) == len(b_b)
        ops = [
            ("xor", bytes(x ^ y for x, y in zip(a_b, b_b))),
            ("sub", bytes((x - y) % 256 for x, y in zip(a_b, b_b))),
            ("add", bytes((x + y) % 256 for x, y in zip(a_b, b_b))),
        ]
        for oname, res_b in ops:
            register_bytes(res_b, f"{cname}:{oname}", byte_cands, str_cands, primary_cands, notable_bytes, secp_hits, keep_raw=(len(res_b) <= 128))
            r, pr, lo, run = ascii_metrics(res_b)
            cross_top.append((r, run, lo, f"{cname}:{oname}", res_b))

    cross_top.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
    print(f"    Cruces byte evaluados: {len(cross_top)} | Top 6:")
    for r, run, lo, lbl, bs in cross_top[:6]:
        print(f"      {r*100:5.1f}% run={run:2d} lo={lo:2d} len={len(bs):3d} [{lbl:32s}] -> {bs[:44]!r}")


def section3_oracle(
    ns: dict[str, object],
    str_cands: set[str],
    byte_cands: set[bytes],
    primary_cands: set[str],
    secp_hits: list[tuple[str, str, str]],
) -> tuple[int, int, int, int, float]:
    """[3] Evaluacion criptografica en gsmg_oracle.py + SECP256K1."""
    print("\n" + "=" * 92)
    print("=== [3] VERIFICACION CRIPTOGRAFICA EN ORACULO AES (gsmg_oracle.py) Y SECP256K1 ===")
    print("=" * 92)

    p0 = str(ns["P0"])
    p3 = str(ns["P3"])
    p4 = str(ns["P4"])
    dbbi, faed = p0[:91], p0[195:]

    # Candidatos estructurales directos de P3, P4, P0 y M91 (shabef = sha256)
    seed_strs = [
        p3, p4, p3 + p4, p3 + "z" + p4, p0, dbbi, faed, M91, M91.upper(),
        "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
        "shabefourfirsthintisyourlastcommand", "shabefanstoo", "anstoo",
        "lastwordsbeforearchichoice", "thispassword", "matrixsumlist", "enter",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalf",
        VIC149, p3[35:], p4[40:104], p3[35:] + "z" + p4[40:104],
    ]
    for s in seed_strs:
        str_cands.add(s)
        primary_cands.add(s)

    shabef_inputs = [
        "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
        "thispassword", "lastwordsbeforearchichoice", "matrixsumlist",
        "6108766549978798108108736759668", "enter", "anstoo", M91, dbbi, faed,
        "theseedisplanted", "gsmg.io/theseedisplanted", "HASHTHETEXT",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
        "ciaobellao", "yellowblueprimes", "479484",
    ]
    h_map = {x: hashlib.sha256(x.encode()).hexdigest() for x in shabef_inputs}
    for a, b in itertools.product(shabef_inputs[:10], shabef_inputs):
        for sep in ("", "\n", "enter"):
            combo1 = f"{h_map[a]}{sep}{h_map[b]}"
            str_cands.add(combo1)
            str_cands.add(hashlib.sha256(combo1.encode()).hexdigest())
            combo2 = f"{a}{sep}{b}"
            str_cands.add(combo2)

    pws: set[bytes] = set()
    for b in sorted(byte_cands):
        if 1 <= len(b) <= 800:
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
    for s in sorted(str_cands):
        if 1 <= len(s) <= 800:
            b = s.encode("utf-8", errors="ignore")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
    for s in sorted(primary_cands):
        if 1 <= len(s) <= 300:
            b = s.encode("utf-8", errors="ignore")
            pws.add(hashlib.md5(b).hexdigest().encode("ascii"))

    pw_list = sorted(pws)
    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]
    print(f"  Strings unicos: {len(str_cands)} | Bytes unicos: {len(byte_cands)} | Primary: {len(primary_cands)}")
    print(f"  Passphrases unicas en oraculo: {len(pw_list)}")
    print(f"  Evaluaciones AES totales: {len(pw_list) * len(cts) * 2} (3 CTs x 2 KDFs sha256/md5)")

    hits = 0
    t_eval0 = time.time()
    for pw in pw_list:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:64]} -> {res}")
    dt_eval = time.time() - t_eval0
    print(f"  Oraculo completado en {dt_eval:.2f}s | AES Hits={hits} | SECP256K1 Hits={len(secp_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pw_list), len(pw_list) * len(cts) * 2, hits, len(secp_hits), dt_eval


def main() -> None:
    out_path = BASE_DIR / "out_exp587.txt"
    tee = TeeLogger(out_path)
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
        qg, floor = load_quadgrams()

        ns = section0_controls(raw_soup, qg, floor)
        section1_forensic_p3_p4(raw_soup, ns)

        str_cands: set[str] = set()
        byte_cands: set[bytes] = set()
        primary_cands: set[str] = set()
        notable_bytes: list[tuple[float, int, int, str, bytes]] = []
        secp_hits: list[tuple[str, str, str]] = []

        section2_apply_mechanisms_and_couplings(
            ns, qg, floor, str_cands, byte_cands, primary_cands, notable_bytes, secp_hits
        )
        n_pws, n_evals, hits, n_secp, dt_eval = section3_oracle(
            ns, str_cands, byte_cands, primary_cands, secp_hits
        )

        print("\n" + "=" * 92)
        print(
            f"EXP 587 FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} "
            f"| Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={n_secp}"
        )
        print("=" * 92)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
