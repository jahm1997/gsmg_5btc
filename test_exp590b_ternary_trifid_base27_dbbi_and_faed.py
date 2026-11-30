"""
EXP 590B: Descomposicion Ternaria Base-3 / Trifid Base-27 / Bifid Base-9 y Aritmetica GF(3)
          sobre `dbbi` (91), `clean70` (70), `faed` (570), `S661` (661) y `M91` (91).

  [0] Controles Positivos y Ablaciones Contrafactuales (/strict-compliance):
      - Oraculo real: ct_phase2 (racha=648), ct_phase3 (4090), ct_phase32 (447 + VIC149)
      - Sopa 1075B: dbbi(91), abba1(104), faed(570), S661(661), clean70(70), M91(91)
      - Roundtrips sinteticos Trifid Base-27 (P=19) y Bifid Base-9 (P=15) con salto real IC_27 >= 0.060
      - Ablaciones contrafactuales (mutacion 1 char, periodo erroneo, KDF erroneo) + Monte Carlo 200x
  [1] Agrupacion Directa de Trits (2 trits/simbolo -> 3 trits = Base-27 in 0..26):
      - faed (570 -> 380 Base-27), dbbi (drop 0/45/90 -> 60 o pad -> 61), clean70 (46/47), S661 (440/441)
      - Modos (v//3, v%3), (v%3, v//3), inversiones (2-t), v19=(c-96)%9, lecturas row/col/rev y fases
      - IC_27 ANTES de cualquier alfabeto, entropia, IC periodico y prueba 5-trit -> bytes (3^5=243)
  [2] Bifid Clasico (Base-9) y Fraccionamiento Trifid (Delastelle):
      - dbbi (7x13): P in {7, 13, 14, 21, 91} row/col (enc & dec) + Trifid sobre 60/61 tripletes
      - faed (570): P in {3, 5, 6, 10, 15, 19, 30, 38, 57, 95, 190, 570} Bifid & Trifid (enc & dec)
      - clean70 & S661: periodos exactos + evaluacion IC_27, Quadgrams sobre alfabetos canonicos/keyword
      - Quadgram Simulated Annealing determinista sobre los mejores candidatos por IC_27
  [3] Aritmetica Ternaria GF(3) entre `dbbi` y `faed` / `M91` / `K91_soup`:
      - Barrido deslizante de dbbi (182 trits) sobre 480 posiciones char y 959 posiciones trit de faed
      - Ciclicos (faed vs cyc(dbbi), faed[24:] vs 6*dbbi, fases de trit 0..181) y autokey GF(3)
      - Acoplamiento GF(3) y mod 27/9 entre dbbi (91) / faed (380 Base-27) y M91 / K91_soup (91)
  [4] Oraculo Criptografico (`gsmg_oracle.py`, ~2,500 candidatos deterministas) + SECP256K1.
"""

from __future__ import annotations

import base64
import hashlib
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

ALPHA_9 = "abcdefghi"
ALPHA_26 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
PHASE2_ANS = "causality"
PHASE31_ANS = (
    "causalitySafenetLunaHSM11110"
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
    "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
    "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
)
PHASE31_HASH = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
VIC149 = (
    "151659431219724091691712137589518131415431314124281541913121812194331211716171"
    "37149110916631213131281491109166131412199114371612126021664313711154112"
)
VIC_ALPHA_28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
M91 = (
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalf"
    "andtheyalsoneedfundstolive"
)
K91_SOUP = (
    "matrixsumlist"
    "lastwordsbeforearchichoice"
    "thispassword"
    "shabef"
    "ourfirsthintisyourlastcommand"
    "enter"
)
TRANS_19 = str.maketrans("abcdefghio", "1234567890")
COMMON_WORDS = (
    "THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "FROM",
    "THEY", "WILL", "WHAT", "ABOUT", "WHICH", "THEIR", "THERE", "WOULD", "OTHER",
    "PRIVATE", "KEY", "KEYS", "HALF", "BETTER", "ENTER", "CHOICE", "LAST", "FIRST",
    "HINT", "COMMAND", "PASSWORD", "WORDS", "BEFORE", "MATRIX", "LIST", "GENESIS",
    "CAUSALITY", "COSMIC", "DUALITY", "PRIME", "PRIMES", "PAGE", "BOOK", "SECRET",
    "HASH", "HEX", "BYTES", "DECIMAL", "BINARY", "SALT", "AES", "SEED", "FLOWER",
    "CONCRETE", "SURFACE", "FUND", "FUNDS", "LIVE", "TRUTH", "LIGHT", "RABBIT",
)


class TeeLogger:
    """Duplica la salida estandar a un archivo UTF-8 preservando consola."""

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


def decode_abba(bits_ab: str) -> bytes:
    bits = bits_ab.replace("a", "0").replace("b", "1")
    return bytes(int(bits[j : j + 8], 2) for j in range(0, len(bits), 8))


def decode_bigint_decimal(dec_str: str) -> bytes:
    clean = dec_str.lstrip("0")
    if not clean:
        return b"\x00"
    hx = hex(int(clean, 10))[2:]
    return bytes.fromhex(("0" + hx) if len(hx) % 2 else hx)


def load_soup() -> dict[str, str]:
    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, agda, cfob, p3, p4 = raw.split("z")
    dbbi, abba1, faed = p0[:91], p0[91:195], p0[195:]
    rows_d = [dbbi[r * 13 : (r + 1) * 13] for r in range(7)]
    canon_walls = [
        (4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 10), (4, 6, 11), (4, 6, 11)
    ]
    bexact_walls = [
        (4, 6, 10), (4, 6, 10), (4, 6, 7), (4, 6, 10), (3, 4, 10), (4, 6, 11), (0, 6, 11)
    ]
    clean70_canon = "".join(
        ch for r, w in zip(rows_d, canon_walls) for i, ch in enumerate(r) if i not in set(w)
    )
    clean70_bexact = "".join(
        ch for r, w in zip(rows_d, bexact_walls) for i, ch in enumerate(r) if i not in set(w)
    )
    return {
        "raw": raw,
        "P0": p0,
        "dbbi": dbbi,
        "abba1": abba1,
        "faed": faed,
        "S661": dbbi + faed,
        "clean70_canon": clean70_canon,
        "clean70_bexact": clean70_bexact,
        "AGDA": agda,
        "CFOB": cfob,
        "P3": p3,
        "P4": p4,
        "H1_64": p3[35:] + "z",
        "H2_64": p4[40:104],
    }


def load_quadgrams() -> tuple[dict[str, float], float]:
    qg: dict[str, float] = {}
    qfile = BASE_DIR / "quadgrams_generated.tsv"
    with qfile.open("r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) == 2:
                qg[parts[0].upper()] = float(parts[1])
    floor = min(qg.values()) - 1.5
    return qg, floor


def score_qg(text: str, qg: dict[str, float], floor: float) -> float:
    clean = "".join(ch for ch in text.upper() if "A" <= ch <= "Z")
    if len(clean) < 4:
        return floor
    return sum(qg.get(clean[i : i + 4], floor) for i in range(len(clean) - 3)) / (len(clean) - 3)


def find_words(text: str) -> list[str]:
    u = text.upper()
    return [w for w in COMMON_WORDS if len(w) >= 4 and w in u]


def build_b27_alpha(keyword: str, sep_pos: str = "end") -> str:
    """Construye alfabeto de 27 simbolos (26 letras + '_') a partir de una clave."""
    seen: set[str] = set()
    letters: list[str] = []
    for ch in keyword.upper() + ALPHA_26:
        if "A" <= ch <= "Z" and ch not in seen:
            seen.add(ch)
            letters.append(ch)
    s = "".join(letters)
    return (s + "_") if sep_pos == "end" else ("_" + s)


def build_alphabet_suite() -> list[tuple[str, str]]:
    """Catalogo canonico de alfabetos Base-27 (estandar + keywords del puzzle)."""
    vic_dedup = []
    seen = set()
    for ch in VIC_ALPHA_28.replace(".", "_"):
        if ch not in seen:
            seen.add(ch)
            vic_dedup.append(ch)
    vic_embed = "".join(vic_dedup)
    assert len(vic_embed) == 27

    suite = [
        ("AZ_", ALPHA_26 + "_"),
        ("_AZ", "_" + ALPHA_26),
        ("ZA_", ALPHA_26[::-1] + "_"),
        ("_ZA", "_" + ALPHA_26[::-1]),
        ("VIC_EMBED", vic_embed),
        ("VIC_ALPHA_", build_b27_alpha("FUBCDORALETHINGKYMVPSJQZXW", "end")),
        ("_VIC_ALPHA", build_b27_alpha("FUBCDORALETHINGKYMVPSJQZXW", "start")),
        ("VIC149_KW_", build_b27_alpha("VIC", "end")),
        ("_VIC149_KW", build_b27_alpha("VIC", "start")),
        ("CAUSALITY_", build_b27_alpha("CAUSALITY", "end")),
        ("_CAUSALITY", build_b27_alpha("CAUSALITY", "start")),
        ("MATRIXSUMLIST_", build_b27_alpha("MATRIXSUMLIST", "end")),
        ("_MATRIXSUMLIST", build_b27_alpha("MATRIXSUMLIST", "start")),
        ("LASTWORDS_", build_b27_alpha("LASTWORDSBEFOREARCHICHOICE", "end")),
        ("_LASTWORDS", build_b27_alpha("LASTWORDSBEFOREARCHICHOICE", "start")),
        ("THISPASSWORD_", build_b27_alpha("THISPASSWORD", "end")),
        ("OURFIRSTHINT_", build_b27_alpha("OURFIRSTHINTISYOURLASTCOMMAND", "end")),
        ("M91_", build_b27_alpha(M91, "end")),
        ("ETAOIN_", build_b27_alpha("ETAOINSHRDLCUMWFGYPBVKJXQZ", "end")),
        ("_ETAOIN", build_b27_alpha("ETAOINSHRDLCUMWFGYPBVKJXQZ", "start")),
    ]
    for name, alpha in suite:
        assert len(alpha) == 27 and len(set(alpha)) == 27, f"Bad alphabet {name}: {alpha}"
    return suite


ALPHABETS_27 = build_alphabet_suite()

TRIT_MODES = (
    "divmod",           # (v // 3, v % 3)
    "moddiv",           # (v % 3, v // 3)
    "divmod_inv_both",  # (2 - v // 3, 2 - v % 3)
    "divmod_inv_hi",    # (2 - v // 3, v % 3)
    "divmod_inv_lo",    # (v // 3, 2 - v % 3)
    "moddiv_inv_both",  # (2 - v % 3, 2 - v // 3)
    "moddiv_inv_hi",    # (2 - v % 3, v // 3)
    "moddiv_inv_lo",    # (v % 3, 2 - v // 3)
    "v19_divmod",       # a..h->1..8, i->0 -> (v // 3, v % 3)
    "v19_moddiv",       # a..h->1..8, i->0 -> (v % 3, v // 3)
)


def _pair_for_char(c: str, mode: str) -> tuple[int, int]:
    v = (ord(c) - 96) % 9 if mode.startswith("v19_") else (ord(c) - 97)
    base_mode = mode[4:] if mode.startswith("v19_") else mode
    hi, lo = v // 3, v % 3
    if base_mode == "divmod":
        return hi, lo
    if base_mode == "moddiv":
        return lo, hi
    if base_mode == "divmod_inv_both":
        return 2 - hi, 2 - lo
    if base_mode == "divmod_inv_hi":
        return 2 - hi, lo
    if base_mode == "divmod_inv_lo":
        return hi, 2 - lo
    if base_mode == "moddiv_inv_both":
        return 2 - lo, 2 - hi
    if base_mode == "moddiv_inv_hi":
        return 2 - lo, hi
    if base_mode == "moddiv_inv_lo":
        return lo, 2 - hi
    raise ValueError(f"Modo desconocido: {mode}")


def _build_trit_luts() -> dict[str, dict[str, tuple[int, int]]]:
    return {m: {c: _pair_for_char(c, m) for c in ALPHA_9} for m in TRIT_MODES}


TRIT_LUTS = _build_trit_luts()


def encode_trits(s: str, mode: str) -> list[int]:
    """Convierte cadena Base-9 (a..i) a flujo plano de trits {0,1,2}."""
    lut = TRIT_LUTS[mode]
    out: list[int] = []
    for c in s:
        t0, t1 = lut[c]
        out.append(t0)
        out.append(t1)
    return out


def trits_to_b27(trits: list[int], reverse_triplet: bool = False) -> list[int]:
    """Agrupa tripletes consecutivos de trits en enteros Base-27 (0..26)."""
    n3 = (len(trits) // 3) * 3
    if not reverse_triplet:
        return [9 * trits[i] + 3 * trits[i + 1] + trits[i + 2] for i in range(0, n3, 3)]
    return [9 * trits[i + 2] + 3 * trits[i + 1] + trits[i] for i in range(0, n3, 3)]


def trits_to_b9_vals(trits: list[int]) -> list[int]:
    """Agrupa pares consecutivos de trits en enteros Base-9 (0..8)."""
    n2 = (len(trits) // 2) * 2
    return [3 * trits[i] + trits[i + 1] for i in range(0, n2, 2)]


def b9_vals_to_str(vals: list[int]) -> str:
    return "".join(ALPHA_9[v] for v in vals)


def b27_to_str(vals: list[int], alpha: str) -> str:
    return "".join(alpha[v] for v in vals)


def ic_vals(vals: list[int]) -> float:
    """Indice de Coincidencia exacto sobre una secuencia de enteros."""
    n = len(vals)
    if n < 2:
        return 0.0
    cnt = Counter(vals)
    return sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1))


def periodic_best_ic(vals: list[int], max_p: int = 12) -> tuple[int, float]:
    """Mejor IC medio por columnas para periodos 2..max_p."""
    n = len(vals)
    best_p, best_ic = 1, ic_vals(vals)
    upper = min(max_p, n // 4)
    for p in range(2, upper + 1):
        cols = [vals[c::p] for c in range(p)]
        ics = [ic_vals(col) for col in cols if len(col) >= 2]
        if ics:
            mic = sum(ics) / len(ics)
            if mic > best_ic:
                best_ic, best_p = mic, p
    return best_p, best_ic


def shannon_entropy_vals(vals: list[int]) -> float:
    n = len(vals)
    if not n:
        return 0.0
    cnt = Counter(vals)
    return -sum((c / n) * math.log2(c / n) for c in cnt.values())


def mean_std(xs: list[float]) -> tuple[float, float]:
    mu = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - mu) ** 2 for x in xs) / len(xs))
    return mu, sd


def bifid_transform(trits: list[int], period: int, mode: str = "dec") -> list[int]:
    """
    Aplica Delastelle Bifid (2 trits/simbolo) sobre un flujo de 2N trits.
    - 'dec': invierte encriptacion Bifid separando cada bloque de 2L trits en L+L y entrelazando.
    - 'enc': fracciona leyendo todos los t_hi del bloque seguidos de todos los t_lo del bloque.
    """
    n_pairs = len(trits) // 2
    out: list[int] = []
    for start in range(0, n_pairs, period):
        blk_len = min(period, n_pairs - start)
        if mode == "dec":
            blk = trits[2 * start : 2 * (start + blk_len)]
            h0, h1 = blk[:blk_len], blk[blk_len:]
            for k in range(blk_len):
                out.append(h0[k])
                out.append(h1[k])
        else:
            his = [trits[2 * (start + k)] for k in range(blk_len)]
            los = [trits[2 * (start + k) + 1] for k in range(blk_len)]
            out.extend(his)
            out.extend(los)
    return out


def trifid_transform(trits: list[int], period: int, mode: str = "dec") -> list[int]:
    """
    Aplica Delastelle Trifid (3 trits/simbolo) sobre un flujo de 3M trits.
    - 'dec': invierte encriptacion Trifid separando cada bloque de 3K trits en 3 tercios y leyendo columnas.
    - 'enc': fracciona escribiendo filas t0, t1, t2 del bloque de K tripletes y leyendo horizontalmente.
    """
    n_trip = len(trits) // 3
    out: list[int] = []
    for start in range(0, n_trip, period):
        k_len = min(period, n_trip - start)
        blk = trits[3 * start : 3 * (start + k_len)]
        if mode == "dec":
            r0 = blk[:k_len]
            r1 = blk[k_len : 2 * k_len]
            r2 = blk[2 * k_len :]
            for j in range(k_len):
                out.append(r0[j])
                out.append(r1[j])
                out.append(r2[j])
        else:
            r0 = [blk[3 * j] for j in range(k_len)]
            r1 = [blk[3 * j + 1] for j in range(k_len)]
            r2 = [blk[3 * j + 2] for j in range(k_len)]
            out.extend(r0)
            out.extend(r1)
            out.extend(r2)
    return out


def col_read_str(s: str, rows: int, cols: int) -> str:
    """Lee una cadena de longitud rows*cols columna por columna."""
    assert len(s) == rows * cols
    return "".join(s[r * cols + c] for c in range(cols) for r in range(rows))


def trits_5pack_bytes(trits: list[int]) -> bytes:
    """Empaqueta grupos de 5 trits (3^5 = 243 <= 255) en bytes crudos."""
    n5 = (len(trits) // 5) * 5
    out = bytearray()
    for i in range(0, n5, 5):
        v = 0
        for t in trits[i : i + 5]:
            v = v * 3 + t
        out.append(v)
    return bytes(out)


def check_secp_windows(bs: bytes, label: str, secp_hits: list[tuple[str, int, str]]) -> None:
    if len(bs) < 32:
        return
    for off in range(len(bs) - 31):
        ok, wallet = gsmg_oracle.check_secp256k1_privkey(bs[off : off + 32])
        if ok:
            secp_hits.append((label, off, wallet or "?"))


def ascii_metrics(bs: bytes) -> tuple[float, int, int]:
    if not bs:
        return 0.0, 0, 0
    pr = sum(32 <= b <= 126 for b in bs)
    run = gsmg_oracle.racha_imprimible(bs)
    return pr / len(bs), pr, run


def eval_b27_alphabets(
    vals: list[int], qg: dict[str, float], floor: float, alphabets: list[tuple[str, str]] | None = None
) -> tuple[float, str, str, list[str]]:
    """Evalua una secuencia Base-27 contra el catalogo de alfabetos y retorna el mejor QG."""
    best_qg = -99.0
    best_aname = ""
    best_txt = ""
    best_words: list[str] = []
    for aname, alpha in (alphabets or ALPHABETS_27):
        txt = b27_to_str(vals, alpha)
        qv = score_qg(txt, qg, floor)
        words = find_words(txt.replace("_", " "))
        if qv > best_qg or (len(words) > len(best_words) and qv >= best_qg - 0.3):
            best_qg, best_aname, best_txt, best_words = qv, aname, txt, words
    return best_qg, best_aname, best_txt, best_words


def solve_b27_sa(
    vals: list[int], qg: dict[str, float], floor: float, seed: int = 590, steps: int = 8000
) -> tuple[float, str]:
    """Simulated Annealing determinista para verificar si un flujo Base-27 es monoalfabetico ingles."""
    rng = random.Random(seed)
    cnt = Counter(vals)
    most_freq_sym = cnt.most_common(1)[0][0]
    syms = list(range(27))
    letters = list("ETAOINSHRDLCUMWFGYPBVKJXQZ")
    best_overall_qg = -99.0
    best_overall_txt = ""

    for use_space in (True, False):
        mapping = ["_"] * 27
        if use_space:
            mapping[most_freq_sym] = " "
            rem_syms = [s for s in syms if s != most_freq_sym]
            rem_syms.sort(key=lambda s: -cnt[s])
            for s, ch in zip(rem_syms, letters):
                mapping[s] = ch
            swappable = rem_syms
        else:
            all_syms = sorted(syms, key=lambda s: -cnt[s])
            for s, ch in zip(all_syms[:26], letters):
                mapping[s] = ch
            mapping[all_syms[26]] = "_"
            swappable = all_syms

        cur_txt = "".join(mapping[v] for v in vals)
        cur_sc = score_qg(cur_txt, qg, floor)
        best_sc, best_txt = cur_sc, cur_txt

        for step in range(steps):
            temp = max(0.02, 0.8 * (1.0 - step / steps))
            a, b = rng.sample(swappable, 2)
            mapping[a], mapping[b] = mapping[b], mapping[a]
            cand_txt = "".join(mapping[v] for v in vals)
            cand_sc = score_qg(cand_txt, qg, floor)
            if cand_sc >= cur_sc or rng.random() < math.exp((cand_sc - cur_sc) / temp):
                cur_sc = cand_sc
                if cand_sc > best_sc:
                    best_sc, best_txt = cand_sc, cand_txt
            else:
                mapping[a], mapping[b] = mapping[b], mapping[a]

        if best_sc > best_overall_qg:
            best_overall_qg, best_overall_txt = best_sc, best_txt

    return best_overall_qg, best_overall_txt


def register_b27_variants(
    vals: list[int],
    label: str,
    qg: dict[str, float],
    floor: float,
    priority_cands: list[str],
    extra_cands: set[str],
    secp_hits: list[tuple[str, int, str]],
    include_all_alphas: bool = False,
) -> None:
    """Registra cadenas candidatas deterministicas derivadas de una secuencia Base-27."""
    # Alfabetos principales (o todos si el resultado destaco)
    alphas = ALPHABETS_27 if include_all_alphas else ALPHABETS_27[:12]
    for aname, alpha in alphas:
        s = b27_to_str(vals, alpha)
        s_sp = s.replace("_", " ").strip()
        s_no = s.replace("_", "")
        if include_all_alphas:
            priority_cands.extend([s, s.lower(), s_sp, s_sp.lower(), s_no, s_no.lower()])
        else:
            extra_cands.update([s, s.lower(), s_sp, s_sp.lower(), s_no, s_no.lower()])
    # Tambien el mejor alfabeto evaluado y su inverso
    _, _, best_txt, _ = eval_b27_alphabets(vals, qg, floor)
    if best_txt:
        priority_cands.extend([best_txt, best_txt.lower(), best_txt.replace("_", ""), best_txt.replace("_", "").lower()])
    # Chequeo BigInt Base-27 -> bytes
    val_big = 0
    for v in vals:
        val_big = val_big * 27 + v
    if val_big > 0:
        bs_big = val_big.to_bytes((val_big.bit_length() + 7) // 8, "big")
        check_secp_windows(bs_big, f"{label}:bigint27", secp_hits)
        if ascii_metrics(bs_big)[0] >= 0.90:
            priority_cands.append(bs_big.decode("ascii", errors="ignore"))


def section0_controls(
    soup: dict[str, str], qg: dict[str, float], floor: float
) -> dict[str, tuple[float, float, float]]:
    """[0] Controles positivos, roundtrips Trifid/Bifid, ablaciones y baseline Monte Carlo 200x."""
    print("=" * 96)
    print("=== [0] CONTROLES POSITIVOS, ROUNDTRIPS TRIFID/BIFID Y MONTE CARLO 200X (/strict-compliance) ===")
    print("=" * 96)

    # 1. Oraculo real sobre fases resueltas
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), sha_hex(PHASE2_ANS).encode("ascii"), md="sha256"
    )
    res_p3 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase3.txt"), sha_hex(PHASE31_ANS).encode("ascii"), md="sha256"
    )
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"), sha_hex(PHASE32_ANS).encode("ascii"), md="sha256"
    )
    assert res_p2 and res_p2.get("racha") == 648
    assert res_p3 and res_p3.get("racha") == 4090 and sha_hex(PHASE31_ANS) == PHASE31_HASH
    assert res_p32 and res_p32.get("racha") == 447 and VIC149 in res_p32["pt"].decode("latin1")
    assert gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), PHASE2_ANS.encode(), md="sha256") is None
    assert gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), sha_hex(PHASE2_ANS).encode(), md="md5") is None
    print(
        f"  [CTRL 1 PASS] Oraculo AES: p2={res_p2['racha']} | p3={res_p3['racha']} | "
        f"p32={res_p32['racha']} | ablaciones raw/MD5 -> None"
    )

    # 2. Sopa y particiones exactas
    assert len(soup["raw"]) == 1075
    assert len(soup["dbbi"]) == 91 and len(soup["faed"]) == 570 and len(soup["S661"]) == 661
    assert set(soup["S661"]) == set(ALPHA_9)
    assert len(soup["clean70_canon"]) == 70 and Counter(soup["clean70_canon"])["b"] == 8
    assert len(soup["clean70_bexact"]) == 70 and Counter(soup["clean70_bexact"])["b"] == 5
    assert decode_abba(soup["abba1"]) == b"matrixsumlist"
    assert decode_bigint_decimal(soup["AGDA"].translate(TRANS_19)) == b"lastwordsbeforearchichoice"
    assert decode_bigint_decimal(soup["CFOB"].translate(TRANS_19)) == b"thispassword"
    assert base64.b64decode(soup["H1_64"] + soup["H2_64"]) == load_ct("ct_salphaseion.txt")
    print(
        "  [CTRL 2 PASS] Sopa 1075B: dbbi=91 (182 trits), faed=570 (1140 trits = 380 Base-27), "
        "S661=661, clean70=70 (b=8/5)"
    )

    # 3. Control Positivo Trifid Base-27 (P=19) y Bifid Base-9 (P=15)
    alpha_caus = build_b27_alpha("CAUSALITY", "end")
    pt_380 = (
        (
            "THE_FLOWER_BLOSSOMS_THROUGH_WHAT_SEEMS_TO_BE_A_CONCRETE_SURFACE_"
            "THE_PRIVATE_KEYS_BELONG_TO_HALF_AND_BETTER_HALF_AND_THEY_ALSO_NEED_FUNDS_TO_LIVE_"
            "IN_CASE_YOU_MANAGE_TO_CRACK_THIS_OUR_FIRST_HINT_IS_YOUR_LAST_COMMAND_"
            "LAST_WORDS_BEFORE_ARCHICHOICE_MATRIX_SUM_LIST_THIS_PASSWORD_ENTER_SALPHASEION_"
            "CAUSALITY_JACQUE_FRESCO_HEISENBERG_UNCERTAINTY_PRINCIPLE_YIN_YANG_DUALITY_END_"
        )
        * 2
    )[:380]
    assert len(pt_380) == 380
    pt_vals = [alpha_caus.index(c) for c in pt_380]
    pt_trits = [t for v in pt_vals for t in (v // 9, (v // 3) % 3, v % 3)]
    syn_trifid_trits = trifid_transform(pt_trits, period=19, mode="enc")
    syn_faed = b9_vals_to_str(trits_to_b9_vals(syn_trifid_trits))
    assert len(syn_faed) == 570

    raw_ic_syn = ic_vals(trits_to_b27(encode_trits(syn_faed, "divmod")))
    rec_trits = trifid_transform(encode_trits(syn_faed, "divmod"), period=19, mode="dec")
    rec_vals = trits_to_b27(rec_trits)
    rec_ic = ic_vals(rec_vals)
    rec_txt = b27_to_str(rec_vals, alpha_caus)
    rec_qg = score_qg(rec_txt, qg, floor)
    # Ablaciones de control Trifid: periodo incorrecto y 1 char mutado
    wrong_p_ic = ic_vals(trits_to_b27(trifid_transform(encode_trits(syn_faed, "divmod"), period=15, mode="dec")))
    mut_syn_full = syn_faed[:10] + ("a" if syn_faed[10] != "a" else "b") + syn_faed[11:]
    mut_txt = b27_to_str(trits_to_b27(trifid_transform(encode_trits(mut_syn_full, "divmod"), period=19, mode="dec")), alpha_caus)
    assert raw_ic_syn < 0.045 and rec_ic >= 0.060 and rec_txt == pt_380 and wrong_p_ic < 0.045 and mut_txt != pt_380

    # Control Positivo Bifid Base-9 (P=15) sobre 60 chars Base-27 -> 90 chars Base-9
    pt_60 = pt_380[:60]
    pt60_vals = [alpha_caus.index(c) for c in pt_60]
    pt60_trits = [t for v in pt60_vals for t in (v // 9, (v // 3) % 3, v % 3)]
    syn_b9_enc = bifid_transform(pt60_trits, period=15, mode="enc")
    syn_dbbi90 = b9_vals_to_str(trits_to_b9_vals(syn_b9_enc))
    assert len(syn_dbbi90) == 90
    bif_raw_ic = ic_vals(trits_to_b27(encode_trits(syn_dbbi90, "divmod")))
    bif_rec_vals = trits_to_b27(bifid_transform(encode_trits(syn_dbbi90, "divmod"), period=15, mode="dec"))
    bif_rec_ic = ic_vals(bif_rec_vals)
    bif_wrong_ic = ic_vals(trits_to_b27(bifid_transform(encode_trits(syn_dbbi90, "divmod"), period=10, mode="dec")))
    assert bif_rec_vals == pt60_vals and bif_rec_ic >= 0.060 and bif_wrong_ic < 0.050

    print(
        f"  [CTRL 3 PASS] Roundtrip Trifid P=19: raw_IC27={raw_ic_syn:.4f} -> rec_IC27={rec_ic:.4f} "
        f"(QG={rec_qg:.2f}, exact=380/380; abl P=15 -> {wrong_p_ic:.4f}) | "
        f"Bifid P=15: raw={bif_raw_ic:.4f} -> rec={bif_rec_ic:.4f} (abl P=10 -> {bif_wrong_ic:.4f})"
    )

    # 4. Calibracion Monte Carlo 200x preservando histogramas reales de faed, dbbi, clean70, S661
    rng = random.Random(590)
    faed_l = list(soup["faed"])
    dbbi_l = list(soup["dbbi"])
    c70_l = list(soup["clean70_canon"])
    s661_l = list(soup["S661"])

    faed_periods = (3, 4, 5, 6, 10, 15, 19, 20, 30, 38, 57, 76, 95, 190, 380)
    dbbi_periods = (2, 3, 4, 5, 6, 7, 10, 12, 13, 14, 15, 20, 21, 30, 60)

    mc_faed_dir, mc_faed_maxp, mc_faed_qg = [], [], []
    mc_dbbi_dir, mc_dbbi_maxp, mc_dbbi_qg = [], [], []
    mc_c70_dir, mc_s661_dir, mc_gf3_90 = [], [], []

    for _ in range(200):
        rng.shuffle(faed_l)
        f_sh = "".join(faed_l)
        t_f = encode_trits(f_sh, "divmod")
        v_f = trits_to_b27(t_f)
        mc_faed_dir.append(ic_vals(v_f))
        mc_faed_maxp.append(max(ic_vals(trits_to_b27(trifid_transform(t_f, p, "dec"))) for p in faed_periods))
        mc_faed_qg.append(max(score_qg(b27_to_str(v_f, a), qg, floor) for _, a in ALPHABETS_27[:6]))

        rng.shuffle(dbbi_l)
        d_sh = "".join(dbbi_l)
        t_d = encode_trits(d_sh[:90], "divmod")
        v_d = trits_to_b27(t_d)
        mc_dbbi_dir.append(ic_vals(v_d))
        mc_dbbi_maxp.append(max(ic_vals(trits_to_b27(trifid_transform(t_d, p, "dec"))) for p in dbbi_periods))
        mc_dbbi_qg.append(max(score_qg(b27_to_str(v_d, a), qg, floor) for _, a in ALPHABETS_27[:6]))

        # GF(3) null entre faed[:90] shuffled y dbbi[:90] shuffled
        t_gf = [(a - b) % 3 for a, b in zip(t_f[:180], t_d)]
        mc_gf3_90.append(ic_vals(trits_to_b27(t_gf)))

        rng.shuffle(c70_l)
        t_c = encode_trits("".join(c70_l[:69]), "divmod")
        mc_c70_dir.append(ic_vals(trits_to_b27(t_c)))

        rng.shuffle(s661_l)
        t_s = encode_trits("".join(s661_l[1:]), "divmod")
        mc_s661_dir.append(ic_vals(trits_to_b27(t_s)))

    stats = {
        "faed_dir": (*mean_std(mc_faed_dir), max(mc_faed_dir)),
        "faed_maxp": (*mean_std(mc_faed_maxp), max(mc_faed_maxp)),
        "faed_qg": (*mean_std(mc_faed_qg), max(mc_faed_qg)),
        "dbbi_dir": (*mean_std(mc_dbbi_dir), max(mc_dbbi_dir)),
        "dbbi_maxp": (*mean_std(mc_dbbi_maxp), max(mc_dbbi_maxp)),
        "dbbi_qg": (*mean_std(mc_dbbi_qg), max(mc_dbbi_qg)),
        "c70_dir": (*mean_std(mc_c70_dir), max(mc_c70_dir)),
        "s661_dir": (*mean_std(mc_s661_dir), max(mc_s661_dir)),
        "gf3_90": (*mean_std(mc_gf3_90), max(mc_gf3_90)),
    }
    print(
        f"  [MC 200x] Theo random IC_27=0.0370 | "
        f"faed_dir={stats['faed_dir'][0]:.4f}+/-{stats['faed_dir'][1]:.4f} (max={stats['faed_dir'][2]:.4f}), "
        f"faed_maxP={stats['faed_maxp'][0]:.4f} (max={stats['faed_maxp'][2]:.4f}), "
        f"faed_QG={stats['faed_qg'][0]:.3f} (max={stats['faed_qg'][2]:.3f})"
    )
    print(
        f"            dbbi60_dir={stats['dbbi_dir'][0]:.4f}+/-{stats['dbbi_dir'][1]:.4f} (max={stats['dbbi_dir'][2]:.4f}), "
        f"dbbi60_maxP={stats['dbbi_maxp'][0]:.4f} (max={stats['dbbi_maxp'][2]:.4f}), "
        f"c70={stats['c70_dir'][0]:.4f} (max={stats['c70_dir'][2]:.4f}), "
        f"s661={stats['s661_dir'][0]:.4f} (max={stats['s661_dir'][2]:.4f}), "
        f"gf3_90={stats['gf3_90'][0]:.4f} (max={stats['gf3_90'][2]:.4f})"
    )
    return stats


def _build_direct_variants(soup: dict[str, str]) -> list[tuple[str, str, list[int]]]:
    """Construye todas las variantes de flujo de trits para agrupacion directa Base-27."""
    dbbi = soup["dbbi"]
    faed = soup["faed"]
    s661 = soup["S661"]
    c70_c = soup["clean70_canon"]
    c70_b = soup["clean70_bexact"]

    dbbi_col = col_read_str(dbbi, 7, 13)
    c70_c_col = col_read_str(c70_c, 7, 10)
    c70_b_col = col_read_str(c70_b, 7, 10)

    variants: list[tuple[str, str, list[int]]] = []  # (group, label, trits_divisible_by_3)

    # 1) faed (570 chars = 1140 trits = 380 Base-27) + lecturas 2D exactas + fases
    faed_reads = [
        ("faed_row", faed),
        ("faed_rev", faed[::-1]),
        ("faed_3x190_col", col_read_str(faed, 3, 190)),
        ("faed_190x3_col", col_read_str(faed, 190, 3)),
        ("faed_5x114_col", col_read_str(faed, 5, 114)),
        ("faed_6x95_col", col_read_str(faed, 6, 95)),
        ("faed_10x57_col", col_read_str(faed, 10, 57)),
        ("faed_15x38_col", col_read_str(faed, 15, 38)),
        ("faed_19x30_col", col_read_str(faed, 19, 30)),
        ("faed_30x19_col", col_read_str(faed, 30, 19)),
    ]
    for rname, rstr in faed_reads:
        for mode in TRIT_MODES:
            tr = encode_trits(rstr, mode)
            variants.append(("faed", f"{rname}:{mode}", tr))
            if rname == "faed_row" and mode in ("divmod", "moddiv"):
                variants.append(("faed", f"{rname}:{mode}:sh1", tr[1:1138]))
                variants.append(("faed", f"{rname}:{mode}:sh2", tr[2:1139]))

    # 2) dbbi (91 chars = 182 trits): drop idx 0, 45, 90 (60 triplet) + pad 1 trit (61 triplet) + col
    dbbi_drops = [
        ("dbbi_drop0", dbbi[1:]),
        ("dbbi_drop45", dbbi[:45] + dbbi[46:]),
        ("dbbi_drop90", dbbi[:-1]),
        ("dbbi_col_drop0", dbbi_col[1:]),
        ("dbbi_col_drop45", dbbi_col[:45] + dbbi_col[46:]),
        ("dbbi_col_drop90", dbbi_col[:-1]),
        ("dbbi_rev_drop0", dbbi[::-1][1:]),
    ]
    for dname, dstr in dbbi_drops:
        for mode in TRIT_MODES:
            variants.append(("dbbi", f"{dname}:{mode}", encode_trits(dstr, mode)))

    for cname, cstr in [("dbbi_row", dbbi), ("dbbi_col", dbbi_col)]:
        for mode in ("divmod", "moddiv", "divmod_inv_both", "moddiv_inv_both", "v19_divmod", "v19_moddiv"):
            tr = encode_trits(cstr, mode)
            variants.append(("dbbi", f"{cname}:{mode}:mid180", tr[1:181]))
            for pad in (0, 1, 2):
                variants.append(("dbbi", f"{cname}:{mode}:padE{pad}", tr + [pad]))
                variants.append(("dbbi", f"{cname}:{mode}:padS{pad}", [pad] + tr))

    # 3) clean70 (70 chars = 140 trits -> 46 o 47 tripletes)
    for cname, cstr in [
        ("c70_canon", c70_c),
        ("c70_bexact", c70_b),
        ("c70_canon_col", c70_c_col),
        ("c70_bexact_col", c70_b_col),
    ]:
        for mode in ("divmod", "moddiv", "divmod_inv_both", "moddiv_inv_both", "v19_divmod", "v19_moddiv"):
            tr = encode_trits(cstr, mode)
            variants.append(("clean70", f"{cname}:{mode}:dropE", tr[:138]))
            variants.append(("clean70", f"{cname}:{mode}:dropS", tr[2:]))
            variants.append(("clean70", f"{cname}:{mode}:mid138", tr[1:139]))
            for pad in (0, 1, 2):
                variants.append(("clean70", f"{cname}:{mode}:padE{pad}", tr + [pad]))
                variants.append(("clean70", f"{cname}:{mode}:padS{pad}", [pad] + tr))

    # 4) S661 (661 chars = 1322 trits -> drop frontera = 440 o pad = 441 tripletes)
    s661_drops = [
        ("s661_drop0", s661[1:]),
        ("s661_drop90", dbbi[:-1] + faed),
        ("s661_drop91", dbbi + faed[1:]),
        ("s661_drop660", s661[:-1]),
        ("s661_rev_drop0", s661[::-1][1:]),
    ]
    for sname, sstr in s661_drops:
        for mode in TRIT_MODES:
            variants.append(("S661", f"{sname}:{mode}", encode_trits(sstr, mode)))

    for mode in ("divmod", "moddiv", "divmod_inv_both", "moddiv_inv_both"):
        tr = encode_trits(s661, mode)
        variants.append(("S661", f"s661:{mode}:mid1320", tr[1:1321]))
        for pad in (0, 1, 2):
            variants.append(("S661", f"s661:{mode}:padE{pad}", tr + [pad]))
            variants.append(("S661", f"s661:{mode}:padS{pad}", [pad] + tr))

    return variants


def section1_direct_trits(
    soup: dict[str, str],
    qg: dict[str, float],
    floor: float,
    stats: dict[str, tuple[float, float, float]],
    priority_cands: list[str],
    extra_cands: set[str],
    byte_cands: set[bytes],
    secp_hits: list[tuple[str, int, str]],
) -> list[tuple[float, str, list[int]]]:
    """[1] Agrupacion directa de 3 trits -> Base-27 (0..26) y chequeo 5-trit -> bytes."""
    print("\n" + "=" * 96)
    print("=== [1] AGRUPACION DIRECTA DE TRITS (3 TRITS -> BASE-27) SOBRE faed, dbbi, clean70, S661 ===")
    print("=" * 96)

    variants = _build_direct_variants(soup)
    results_by_grp: dict[str, list[tuple[float, int, float, int, float, str, str, list[str], list[int]]]] = {
        "faed": [], "dbbi": [], "clean70": [], "S661": []
    }
    mc_map = {
        "faed": stats["faed_dir"],
        "dbbi": stats["dbbi_dir"],
        "clean70": stats["c70_dir"],
        "S661": stats["s661_dir"],
    }

    for grp, lbl, trits in variants:
        assert len(trits) % 3 == 0, f"{lbl} len={len(trits)}"
        for rev_tri in (False, True):
            vals = trits_to_b27(trits, reverse_triplet=rev_tri)
            ic27 = ic_vals(vals)
            best_p, p_ic = periodic_best_ic(vals, max_p=12)
            ent = shannon_entropy_vals(vals)
            # Evitar evaluar los 20 alfabetos en variantes casi duplicadas salvo las relevantes
            qv, aname, txt, words = eval_b27_alphabets(vals, qg, floor)
            full_lbl = f"{lbl}{':rev3' if rev_tri else ''}"
            results_by_grp[grp].append((ic27, best_p, p_ic, len(set(vals)), qv, aname, full_lbl, words, vals))
            if not rev_tri and ("divmod" in lbl or "moddiv" in lbl):
                register_b27_variants(vals, full_lbl, qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=False)

        # Chequeo 5-trit -> bytes (3^5 = 243)
        bs5 = trits_5pack_bytes(trits)
        if bs5:
            check_secp_windows(bs5, f"5trit:{lbl}", secp_hits)
            r_pr, _, run = ascii_metrics(bs5)
            if r_pr >= 0.85 or run >= 12:
                byte_cands.add(bs5)

    top_for_sa: list[tuple[float, str, list[int]]] = []
    for grp in ("faed", "dbbi", "clean70", "S661"):
        res = results_by_grp[grp]
        res.sort(key=lambda t: t[0], reverse=True)
        mu, sd, mx = mc_map[grp]
        print(
            f"\n  [{grp}] Evaluadas {len(res)} configs | MC_200x IC_27={mu:.4f}+/-{sd:.4f} (max={mx:.4f}) | "
            f"Random=0.0370 | Ingles~0.0650:"
        )
        for row in res[:6]:
            ic27, bp, pic, nuniq, qv, aname, full_lbl, words, vals = row
            z = (ic27 - mu) / max(1e-9, sd)
            wtag = f" words={words}" if words else ""
            print(
                f"    IC27={ic27:.4f} (z={z:+5.2f}) | p{bp:2d}={pic:.4f} | uniq={nuniq:2d}/27 | "
                f"QG={qv:6.2f} [{aname:13s}] {full_lbl:36s} -> {b27_to_str(vals, ALPHABETS_27[0][1])[:36]!r}{wtag}"
            )
            register_b27_variants(vals, full_lbl, qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=True)
            top_for_sa.append((ic27, f"sec1:{grp}:{full_lbl}", vals))

        # Tambien reportar top por Quadgram en ese grupo
        by_qg = sorted(res, key=lambda t: t[4], reverse=True)
        best_q = by_qg[0]
        print(
            f"    Top QG [{grp}]: QG={best_q[4]:.3f} [{best_q[5]}] IC27={best_q[0]:.4f} "
            f"({best_q[6]}) -> {b27_to_str(best_q[8], dict(ALPHABETS_27)[best_q[5]])[:44]!r}"
        )
        register_b27_variants(best_q[8], f"topqg:{best_q[6]}", qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=True)

    return top_for_sa


def section2_bifid_trifid(
    soup: dict[str, str],
    qg: dict[str, float],
    floor: float,
    stats: dict[str, tuple[float, float, float]],
    priority_cands: list[str],
    extra_cands: set[str],
    secp_hits: list[tuple[str, int, str]],
) -> list[tuple[float, str, list[int]]]:
    """[2] Bifid Clasico (Base-9) y Trifid Fraccionado (Delastelle) + Quadgram SA."""
    print("\n" + "=" * 96)
    print("=== [2] BIFID CLASICO (BASE-9) Y TRIFID FRACCIONADO (DELASTELLE) SOBRE dbbi, faed, clean70, S661 ===")
    print("=" * 96)

    dbbi = soup["dbbi"]
    faed = soup["faed"]
    c70_c = soup["clean70_canon"]
    c70_b = soup["clean70_bexact"]
    s661_d0 = soup["S661"][1:]
    s661_d91 = dbbi + faed[1:]

    # 2A. BIFID (Base-9): dbbi (7x13), faed (570), clean70 (70), S661 (660)
    bifid_targets = [
        ("dbbi_row", dbbi, (7, 13, 14, 21, 91), stats["dbbi_dir"]),
        ("dbbi_col", col_read_str(dbbi, 7, 13), (7, 13, 14, 21, 91), stats["dbbi_dir"]),
        ("dbbi_drop90", dbbi[:-1], (2, 3, 5, 6, 9, 10, 15, 18, 30, 45, 90), stats["dbbi_dir"]),
        ("faed", faed, (3, 5, 6, 10, 15, 19, 30, 38, 57, 95, 190, 570), stats["faed_dir"]),
        ("c70_canon", c70_c, (5, 7, 10, 14, 35, 70), stats["c70_dir"]),
        ("c70_bexact", c70_b, (5, 7, 10, 14, 35, 70), stats["c70_dir"]),
        ("s661_drop91", s661_d91, (3, 5, 6, 10, 11, 15, 20, 22, 30, 33, 60, 66, 110, 220, 330, 660), stats["s661_dir"]),
    ]

    bifid_hits: list[tuple[float, float, float, str, str, str, list[int], str]] = []
    for tname, tstr, periods, mc_t in bifid_targets:
        for mode in ("divmod", "moddiv", "divmod_inv_both", "v19_divmod"):
            tr = encode_trits(tstr, mode)
            for per in periods:
                for bdir in ("dec", "enc"):
                    b_trits = bifid_transform(tr, period=per, mode=bdir)
                    b9_str = b9_vals_to_str(trits_to_b9_vals(b_trits))
                    ic9 = ic_vals(trits_to_b9_vals(b_trits))
                    # Agrupar flujo Bifid en tripletes Base-27
                    b27_vals = trits_to_b27(b_trits)
                    ic27 = ic_vals(b27_vals)
                    qv, aname, txt, words = eval_b27_alphabets(b27_vals, qg, floor)
                    z = (ic27 - mc_t[0]) / max(1e-9, mc_t[1])
                    lbl = f"{tname}:{mode}:P{per}:{bdir}"
                    bifid_hits.append((ic27, z, ic9, qv, aname, lbl, b27_vals, b9_str))
                    if bdir == "dec" and mode in ("divmod", "moddiv"):
                        extra_cands.update([b9_str, b9_str.translate(str.maketrans("abcdefghi", "012345678"))])
                        register_b27_variants(b27_vals, f"bif:{lbl}", qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=False)

    bifid_hits.sort(key=lambda t: t[1], reverse=True)
    print("\n  [2.1] Top 10 Bifid Base-9 -> Re-emparejado Base-9 & Base-27 (por z-score IC_27 vs MC nulo):")
    for ic27, z, ic9, qv, aname, lbl, vals, b9_str in bifid_hits[:10]:
        print(
            f"    IC27={ic27:.4f} (z={z:+5.2f}) | IC9={ic9:.4f} | QG={qv:6.2f} [{aname:13s}] "
            f"{lbl:34s} -> b9={b9_str[:24]!r}"
        )
        priority_cands.append(b9_str)
        register_b27_variants(vals, f"topbif:{lbl}", qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=True)

    # Reporte especifico de los periodos de dbbi y faed solicitados (muestra representativa divmod dec/enc)
    print("\n  [2.2] Resumen Bifid por periodo pedido (divmod, dec vs enc):")
    for tname, tstr, periods, mc_t in (bifid_targets[0], bifid_targets[1], bifid_targets[3]):
        tr = encode_trits(tstr, "divmod")
        parts = []
        for per in periods:
            ic_dec = ic_vals(trits_to_b27(bifid_transform(tr, per, "dec")))
            ic_enc = ic_vals(trits_to_b27(bifid_transform(tr, per, "enc")))
            parts.append(f"P{per}:{ic_dec:.4f}/{ic_enc:.4f}")
        print(f"    {tname:10s} (MC={mc_t[0]:.4f}, max={mc_t[2]:.4f}): " + " | ".join(parts))

    # 2B. TRIFID (Base-27): periodos P sobre Base-27 y correspondencias Base-9
    trifid_targets = [
        ("faed", faed, (2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 19, 20, 30, 38, 57, 76, 95, 190, 380), stats["faed_maxp"]),
        ("faed_rev", faed[::-1], (3, 5, 6, 10, 15, 19, 20, 30, 38, 57, 95, 190, 380), stats["faed_maxp"]),
        ("dbbi_drop0", dbbi[1:], (2, 3, 4, 5, 6, 7, 10, 12, 13, 14, 15, 20, 21, 30, 60), stats["dbbi_maxp"]),
        ("dbbi_drop45", dbbi[:45] + dbbi[46:], (2, 3, 4, 5, 6, 7, 10, 13, 14, 15, 20, 21, 30, 60), stats["dbbi_maxp"]),
        ("dbbi_drop90", dbbi[:-1], (2, 3, 4, 5, 6, 7, 10, 12, 13, 14, 15, 20, 21, 30, 60), stats["dbbi_maxp"]),
        ("dbbi_col90", col_read_str(dbbi, 7, 13)[:-1], (3, 5, 6, 7, 10, 13, 14, 15, 21, 30, 60), stats["dbbi_maxp"]),
        ("dbbi_pad0", dbbi, (7, 13, 14, 21, 61), stats["dbbi_maxp"]),
        ("c70_canon", c70_c[:69], (2, 3, 5, 7, 10, 14, 23, 46), stats["c70_dir"]),
        ("c70_bexact", c70_b[:69], (2, 3, 5, 7, 10, 14, 23, 46), stats["c70_dir"]),
        ("s661_drop0", s661_d0, (2, 4, 5, 8, 10, 11, 20, 22, 40, 44, 55, 88, 110, 220, 440), stats["s661_dir"]),
        ("s661_drop91", s661_d91, (2, 4, 5, 8, 10, 11, 20, 22, 40, 44, 55, 88, 110, 220, 440), stats["s661_dir"]),
    ]

    trifid_hits: list[tuple[float, float, float, str, str, list[str], list[int]]] = []
    faed_period_table: dict[int, tuple[float, float]] = {}

    for tname, tstr, periods, mc_t in trifid_targets:
        modes = ("divmod", "moddiv", "divmod_inv_both", "v19_divmod") if tname in ("faed", "dbbi_drop90", "s661_drop91") else ("divmod", "moddiv")
        for mode in modes:
            tr = encode_trits(tstr, mode)
            if tname == "dbbi_pad0":
                tr = tr + [0]
            for per in periods:
                for tdir in ("dec", "enc"):
                    t_trits = trifid_transform(tr, period=per, mode=tdir)
                    vals = trits_to_b27(t_trits)
                    ic27 = ic_vals(vals)
                    z = (ic27 - mc_t[0]) / max(1e-9, mc_t[1])
                    qv, aname, txt, words = eval_b27_alphabets(vals, qg, floor)
                    lbl = f"{tname}:{mode}:P{per}:{tdir}"
                    trifid_hits.append((ic27, z, qv, aname, lbl, words, vals))
                    if tname == "faed" and mode == "divmod":
                        prev = faed_period_table.get(per, (0.0, 0.0))
                        faed_period_table[per] = (ic27 if tdir == "dec" else prev[0], ic27 if tdir == "enc" else prev[1])
                    if tdir == "dec" and mode in ("divmod", "moddiv"):
                        register_b27_variants(vals, f"tri:{lbl}", qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=False)

    trifid_hits.sort(key=lambda t: t[1], reverse=True)
    print("\n  [2.3] Top 10 Trifid Base-27 (por z-score IC_27 vs MC max-over-periods):")
    for ic27, z, qv, aname, lbl, words, vals in trifid_hits[:10]:
        wtag = f" words={words}" if words else ""
        print(
            f"    IC27={ic27:.4f} (z={z:+5.2f}) | QG={qv:6.2f} [{aname:13s}] {lbl:34s} -> "
            f"{b27_to_str(vals, ALPHABETS_27[0][1])[:36]!r}{wtag}"
        )
        register_b27_variants(vals, f"toptri:{lbl}", qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=True)

    print(
        f"\n  [2.4] Barrido completo Trifid sobre faed (380 Base-27, divmod dec/enc; "
        f"MC maxP={stats['faed_maxp'][0]:.4f}, max={stats['faed_maxp'][2]:.4f}):"
    )
    f_line = [f"P{p}:{ic_d:.4f}/{ic_e:.4f}" for p, (ic_d, ic_e) in sorted(faed_period_table.items())]
    for i in range(0, len(f_line), 5):
        print("    " + " | ".join(f_line[i : i + 5]))

    by_qg_tri = sorted(trifid_hits, key=lambda t: t[2], reverse=True)
    print("\n  [2.5] Top 5 Trifid por Quadgram Score across alfabetos:")
    for ic27, z, qv, aname, lbl, words, vals in by_qg_tri[:5]:
        alpha = dict(ALPHABETS_27)[aname]
        print(f"    QG={qv:6.3f} [{aname:13s}] IC27={ic27:.4f} ({lbl}) -> {b27_to_str(vals, alpha)[:48]!r}")
        register_b27_variants(vals, f"triqg:{lbl}", qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=True)

    top_sa_inputs: list[tuple[float, str, list[int]]] = []
    for _, _, _, _, lbl, _, vals in trifid_hits[:6]:
        top_sa_inputs.append((ic_vals(vals), f"tri:{lbl}", vals))
    for _, _, _, _, _, lbl, vals, _ in bifid_hits[:4]:
        top_sa_inputs.append((ic_vals(vals), f"bif:{lbl}", vals))
    return top_sa_inputs


def section3_gf3_arithmetic(
    soup: dict[str, str],
    qg: dict[str, float],
    floor: float,
    stats: dict[str, tuple[float, float, float]],
    priority_cands: list[str],
    extra_cands: set[str],
    secp_hits: list[tuple[str, int, str]],
) -> list[tuple[float, str, list[int]]]:
    """[3] Aritmetica ternaria GF(3) entre dbbi, faed, M91 y K91_soup."""
    print("\n" + "=" * 96)
    print("=== [3] ARITMETICA TERNARIA GF(3) ENTRE dbbi (182 trits), faed (1140 trits) Y M91 / K91_soup ===")
    print("=" * 96)

    dbbi = soup["dbbi"]
    faed = soup["faed"]
    c70 = soup["clean70_canon"]
    mu90, sd90, mx90 = stats["gf3_90"]

    # 3A. Barrido deslizante dbbi (182 trits) sobre 480 posiciones char y 959 posiciones trit de faed
    slide_hits: list[tuple[float, float, float, str, list[int], str]] = []
    max_zero_trit = (0.0, "")

    for mode_f, mode_d in [("divmod", "divmod"), ("moddiv", "moddiv"), ("divmod", "moddiv")]:
        tf = encode_trits(faed, mode_f)
        td = encode_trits(dbbi, mode_d)
        step = 2 if (mode_f == "divmod" and mode_d == "moddiv") else 1  # todos los 959 offsets para divmod/divmod y moddiv/moddiv
        for toff in range(0, len(tf) - len(td) + 1, step):
            seg = tf[toff : toff + 182]
            for op_name, op_fn in (
                ("add3", lambda a, b: (a + b) % 3),
                ("sub3", lambda a, b: (a - b) % 3),
                ("rev3", lambda a, b: (b - a) % 3),
            ):
                res_tr = [op_fn(a, b) for a, b in zip(seg, td)]
                z_frac = res_tr.count(0) / 182.0
                if z_frac > max_zero_trit[0]:
                    max_zero_trit = (z_frac, f"toff={toff}({mode_f}/{mode_d}):{op_name}")
                b27 = trits_to_b27(res_tr[:180])
                ic27 = ic_vals(b27)
                ic9 = ic_vals(trits_to_b9_vals(res_tr))
                if ic27 > mx90 or ic9 > 0.145 or toff in (0, 182, 364, 546, 728, 910, 958):
                    lbl = f"toff={toff:3d}({'char' if toff%2==0 else 'odd'}):{mode_f}/{mode_d}:{op_name}"
                    b9s = b9_vals_to_str(trits_to_b9_vals(res_tr))
                    slide_hits.append((ic27, ic9, z_frac, lbl, b27, b9s))

    slide_hits.sort(key=lambda t: t[0], reverse=True)
    print(
        f"  [3.1] Barrido deslizante dbbi(182 trits) vs faed(1140 trits) | "
        f"MC_90={mu90:.4f}+/-{sd90:.4f} (max={mx90:.4f}) | Max zero-trit={max_zero_trit[0]*100:.1f}% ({max_zero_trit[1]})"
    )
    for ic27, ic9, zf, lbl, b27, b9s in slide_hits[:8]:
        z = (ic27 - mu90) / max(1e-9, sd90)
        qv, aname, txt, words = eval_b27_alphabets(b27, qg, floor)
        print(
            f"    IC27={ic27:.4f} (z={z:+5.2f}) | IC9={ic9:.4f} | z0={zf*100:4.1f}% | "
            f"QG={qv:6.2f} [{aname:12s}] {lbl:38s} -> {txt[:32]!r}"
        )
        register_b27_variants(b27, f"gf3slide:{lbl}", qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=True)
        priority_cands.append(b9s)

    # 3B. Ciclicos sobre faed completo (570 chars = 1140 trits) y autokey GF(3)
    tf_full = encode_trits(faed, "divmod")
    td_full = encode_trits(dbbi, "divmod")
    td_90 = encode_trits(dbbi[:-1], "divmod")
    tc70 = encode_trits(c70, "divmod")

    cyc_cases: list[tuple[str, list[int], list[int]]] = [
        ("faed_570_vs_dbbi_cyc91", tf_full, (td_full * 7)[:1140]),
        ("faed_570_vs_dbbi_cyc90", tf_full, (td_90 * 7)[:1140]),
        ("faed_570_vs_c70_cyc70", tf_full, (tc70 * 9)[:1140]),
        ("faed_24_570_vs_6xdbbi", tf_full[48:], td_full * 6),
        ("faed_0_546_vs_6xdbbi", tf_full[:1092], td_full * 6),
    ]
    # Agregar mejores fases de desplazamiento trit 0..181 de dbbi ciclico sobre faed
    best_phase_ic = (0.0, 0, "")
    for ph in range(182):
        k_ph = ((td_full[ph:] + td_full[:ph]) * 7)[:1140]
        for op_lbl, res in [
            ("add3", [(a + b) % 3 for a, b in zip(tf_full, k_ph)]),
            ("sub3", [(a - b) % 3 for a, b in zip(tf_full, k_ph)]),
        ]:
            ic_ph = ic_vals(trits_to_b27(res))
            if ic_ph > best_phase_ic[0]:
                best_phase_ic = (ic_ph, ph, op_lbl)
    ph_b = best_phase_ic[1]
    cyc_cases.append((f"faed_vs_dbbi_bestph{ph_b}", tf_full, ((td_full[ph_b:] + td_full[:ph_b]) * 7)[:1140]))

    cyc_hits: list[tuple[float, float, str, list[str], list[int]]] = []
    for clbl, t_src, t_key in cyc_cases:
        for op_lbl, res in [
            ("add3", [(a + b) % 3 for a, b in zip(t_src, t_key)]),
            ("sub3", [(a - b) % 3 for a, b in zip(t_src, t_key)]),
            ("rev3", [(b - a) % 3 for a, b in zip(t_src, t_key)]),
        ]:
            b27 = trits_to_b27(res)
            ic27 = ic_vals(b27)
            qv, aname, txt, words = eval_b27_alphabets(b27, qg, floor)
            cyc_hits.append((ic27, qv, f"{clbl}:{op_lbl}", words, b27))
            register_b27_variants(b27, f"gf3cyc:{clbl}:{op_lbl}", qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=False)

    # Autokey GF(3) lag k = 1..182 sobre faed
    best_auto = (0.0, 0, "", [])
    for lag in range(1, 183):
        for op_lbl, res in [
            ("sub", [(tf_full[i] - tf_full[i - lag]) % 3 for i in range(lag, len(tf_full))]),
            ("add", [(tf_full[i] + tf_full[i - lag]) % 3 for i in range(lag, len(tf_full))]),
        ]:
            b27 = trits_to_b27(res)
            ic27 = ic_vals(b27)
            if ic27 > best_auto[0]:
                best_auto = (ic27, lag, op_lbl, b27)

    cyc_hits.sort(key=lambda t: t[0], reverse=True)
    mu_f, sd_f, mx_f = stats["faed_dir"]
    print(f"\n  [3.2] GF(3) Ciclico sobre faed completo (MC={mu_f:.4f}+/-{sd_f:.4f}, max={mx_f:.4f}):")
    for ic27, qv, lbl, words, b27 in cyc_hits[:6]:
        z = (ic27 - mu_f) / max(1e-9, sd_f)
        print(f"    IC27={ic27:.4f} (z={z:+5.2f}) | QG={qv:6.2f} | {lbl:32s} -> {b27_to_str(b27, ALPHABETS_27[0][1])[:36]!r}")
        register_b27_variants(b27, f"gf3top:{lbl}", qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=True)
    print(
        f"    Autokey GF(3) faed max (lag 1..182): IC27={best_auto[0]:.4f} "
        f"(lag={best_auto[1]}, {best_auto[2]})"
    )
    if best_auto[3]:
        register_b27_variants(best_auto[3], f"gf3auto:{best_auto[1]}", qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=True)

    # 3C. Acoplamiento dbbi (91) / faed (380 Base-27) <-> M91 (91) & K91_soup (91) en GF(3) y mod 27
    print("\n  [3.3] Acoplamiento GF(3) y mod 27: dbbi(91) / faed(380) <-> M91(91) & K91_soup(91):")
    m91_hits: list[tuple[float, float, str, str, str, list[int]]] = []
    d_08 = [ord(c) - 97 for c in dbbi]
    d_19 = [ord(c) - 96 for c in dbbi]
    d_tr182 = encode_trits(dbbi, "divmod")

    for kname, kstr in [("M91", M91), ("K91_soup", K91_SOUP)]:
        k_025 = [ord(c) - 97 for c in kstr]  # 0..25
        k_126 = [ord(c) - 96 for c in kstr]  # 1..26
        k_tr273 = [t for v in k_025 for t in (v // 9, (v // 3) % 3, v % 3)]

        # 1) dbbi 182 trits incrustado a 273 trits ((0,hi,lo), (hi,lo,0), cyc) vs k_tr273 en GF(3)
        d_pad0h = [t for v in d_08 for t in (0, v // 3, v % 3)]
        d_pad0l = [t for v in d_08 for t in (v // 3, v % 3, 0)]
        d_cyc273 = (d_tr182 * 2)[:273]
        for emb_lbl, d_tr273 in [("pad0hi", d_pad0h), ("pad0lo", d_pad0l), ("cyc273", d_cyc273)]:
            for op_lbl, res_tr in [
                ("add3", [(a + b) % 3 for a, b in zip(k_tr273, d_tr273)]),
                ("sub3", [(a - b) % 3 for a, b in zip(k_tr273, d_tr273)]),
                ("rev3", [(b - a) % 3 for a, b in zip(k_tr273, d_tr273)]),
            ]:
                b27 = trits_to_b27(res_tr)
                ic27 = ic_vals(b27)
                qv, aname, txt, words = eval_b27_alphabets(b27, qg, floor)
                m91_hits.append((qv, ic27, aname, f"{kname}273:{emb_lbl}:{op_lbl}", txt, b27))

        # 2) mod 27 directo con valores d_08 / d_19
        for v_lbl, kv, dv in [("a0_d08", k_025, d_08), ("a1_d19", k_126, d_19)]:
            for op_lbl, b27 in [
                ("add27", [(a + b) % 27 for a, b in zip(kv, dv)]),
                ("sub27", [(a - b) % 27 for a, b in zip(kv, dv)]),
                ("rev27", [(b - a) % 27 for a, b in zip(kv, dv)]),
            ]:
                qv, aname, txt, words = eval_b27_alphabets(b27, qg, floor)
                m91_hits.append((qv, ic_vals(b27), aname, f"{kname}m27:{v_lbl}:{op_lbl}", txt, b27))

        # 3) dbbi (182 trits) vs k_tr273[:182] / k_tr273[91:] / mod9(2 trits)
        k_m9_tr = [t for v in k_025 for t in ((v % 9) // 3, (v % 9) % 3)]
        for seg_lbl, k_182 in [
            ("head182", k_tr273[:182]),
            ("tail182", k_tr273[91:]),
            ("mod9_182", k_m9_tr),
        ]:
            for op_lbl, res_tr in [
                ("add3", [(a + b) % 3 for a, b in zip(k_182, d_tr182)]),
                ("sub3", [(a - b) % 3 for a, b in zip(k_182, d_tr182)]),
            ]:
                b27 = trits_to_b27(res_tr[:180])
                qv, aname, txt, words = eval_b27_alphabets(b27, qg, floor)
                m91_hits.append((qv, ic_vals(b27), aname, f"{kname}182:{seg_lbl}:{op_lbl}", txt, b27))

        # 4) faed (380 tripletes Base-27) +/- M91/K91 ciclico (en GF(3) y mod 27)
        f_b27 = trits_to_b27(tf_full)
        k_273_cyc = (k_tr273 * 5)[:1140]
        k_b27_cyc = (k_025 * 5)[:380]
        for op_lbl, res_tr in [
            ("gf3_add", [(a + b) % 3 for a, b in zip(tf_full, k_273_cyc)]),
            ("gf3_sub", [(a - b) % 3 for a, b in zip(tf_full, k_273_cyc)]),
            ("gf3_rev", [(b - a) % 3 for a, b in zip(tf_full, k_273_cyc)]),
        ]:
            b27 = trits_to_b27(res_tr)
            qv, aname, txt, words = eval_b27_alphabets(b27, qg, floor)
            m91_hits.append((qv, ic_vals(b27), aname, f"faed380_{kname}:{op_lbl}", txt, b27))
        for op_lbl, b27 in [
            ("add27", [(a + b) % 27 for a, b in zip(f_b27, k_b27_cyc)]),
            ("sub27", [(a - b) % 27 for a, b in zip(f_b27, k_b27_cyc)]),
        ]:
            qv, aname, txt, words = eval_b27_alphabets(b27, qg, floor)
            m91_hits.append((qv, ic_vals(b27), aname, f"faed380_{kname}:{op_lbl}", txt, b27))

    m91_hits.sort(key=lambda t: t[0], reverse=True)
    for qv, ic27, aname, lbl, txt, b27 in m91_hits[:6]:
        print(f"    QG={qv:6.3f} [{aname:13s}] IC27={ic27:.4f} | {lbl:28s} -> {txt[:44]!r}")
        register_b27_variants(b27, f"m91:{lbl}", qg, floor, priority_cands, extra_cands, secp_hits, include_all_alphas=True)

    # Top por IC_27 en M91/faed
    by_ic = sorted(m91_hits, key=lambda t: t[1], reverse=True)
    print(f"    Top IC27 en acoplamientos M91/K91: IC27={by_ic[0][1]:.4f} ({by_ic[0][3]}) -> {by_ic[0][4][:40]!r}")

    sa_inputs: list[tuple[float, str, list[int]]] = []
    for ic27, _, _, lbl, b27, _ in slide_hits[:3]:
        sa_inputs.append((ic27, f"gf3sl:{lbl}", b27))
    for ic27, _, lbl, _, b27 in cyc_hits[:2]:
        sa_inputs.append((ic27, f"gf3cy:{lbl}", b27))
    return sa_inputs


def section_sa_check(
    candidates: list[tuple[float, str, list[int]]],
    qg: dict[str, float],
    floor: float,
    priority_cands: list[str],
) -> None:
    """Ejecuta Quadgram SA determinista sobre los flujos Base-27 de mayor IC_27."""
    print("\n" + "=" * 96)
    print("=== [2.6/3.4] VERIFICACION MONOALFABETICA (QUADGRAM SA DETERMINISTA SOBRE TOP IC_27) ===")
    print("=" * 96)

    seen_seqs: set[tuple[int, ...]] = set()
    unique_cands: list[tuple[float, str, list[int]]] = []
    for ic27, lbl, vals in sorted(candidates, key=lambda t: t[0], reverse=True):
        key = tuple(vals)
        if key not in seen_seqs and len(vals) >= 40:
            seen_seqs.add(key)
            unique_cands.append((ic27, lbl, vals))
        if len(unique_cands) >= 12:
            break

    for idx, (ic27, lbl, vals) in enumerate(unique_cands):
        sc_sa, txt_sa = solve_b27_sa(vals, qg, floor, seed=590 + idx, steps=6000)
        words = find_words(txt_sa)
        wtag = f" words={words}" if words else ""
        print(f"  IC27={ic27:.4f} | len={len(vals):3d} | SA_QG={sc_sa:6.3f} | {lbl:38s} -> {txt_sa[:44]!r}{wtag}")
        clean_sa = txt_sa.replace("_", "").strip()
        priority_cands.extend([txt_sa, txt_sa.lower(), clean_sa, clean_sa.lower()])


def section4_oracle(
    priority_cands: list[str],
    extra_cands: set[str],
    byte_cands: set[bytes],
    secp_hits: list[tuple[str, int, str]],
    target_pws: int = 2500,
) -> tuple[int, int, int, int, float]:
    """[4] Evalua ~2,500 passphrases unicas deterministas en gsmg_oracle.py + SECP256K1."""
    print("\n" + "=" * 96)
    print("=== [4] ORACULO CRIPTOGRAFICO (`gsmg_oracle.py`) Y VERIFICACION SECP256K1 ===")
    print("=" * 96)

    pws: list[bytes] = []
    seen: set[bytes] = set()

    def add_pw(b: bytes, with_sha: bool = True) -> None:
        if not (1 <= len(b) <= 800) or len(pws) >= target_pws:
            return
        if b not in seen:
            seen.add(b)
            pws.append(b)
        if with_sha and len(pws) < target_pws:
            sh = sha_hex(b).encode("ascii")
            if sh not in seen:
                seen.add(sh)
                pws.append(sh)

    for s in priority_cands:
        if len(pws) >= target_pws:
            break
        add_pw(s.encode("utf-8", errors="ignore"), with_sha=True)

    for bs in sorted(byte_cands):
        if len(pws) >= target_pws:
            break
        add_pw(bs, with_sha=True)
        check_secp_windows(bs, "byte_cand", secp_hits)

    for s in sorted(extra_cands):
        if len(pws) >= target_pws:
            break
        add_pw(s.encode("utf-8", errors="ignore"), with_sha=True)

    # Revisar digests crudos de 32B contra SECP256K1
    for pw in pws[:500]:
        check_secp_windows(sha_raw(pw), "sha_raw_pw", secp_hits)

    cts = [
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
    ]
    n_evals = len(pws) * len(cts) * 2
    print(
        f"  Pool priority={len(priority_cands)} | extra={len(extra_cands)} | bytes={len(byte_cands)}"
    )
    print(f"  Passphrases unicas evaluadas: {len(pws)} -> {n_evals} evals AES (3 CTs x 2 KDFs)")

    hits = 0
    t0 = time.time()
    for pw in pws:
        for cname, ct_raw in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res is not None:
                    hits += 1
                    print(f"  [ORACLE HIT!] {cname} | KDF={md} | pw={pw[:72]!r} -> {res}")
    dt = time.time() - t0
    print(f"  Oraculo finalizado en {dt:.2f}s | AES Hits={hits} | SECP256K1 Hits={len(secp_hits)}")
    for sh in secp_hits:
        print(f"  [SECP256K1 HIT!] {sh}")
    return len(pws), n_evals, hits, len(secp_hits), dt


def main() -> None:
    out_path = BASE_DIR / "out_exp590b.txt"
    tee = TeeLogger(out_path)
    sys.stdout = tee  # type: ignore[assignment]
    t0 = time.time()
    try:
        soup = load_soup()
        qg, floor = load_quadgrams()
        stats = section0_controls(soup, qg, floor)

        priority_cands: list[str] = []
        extra_cands: set[str] = set()
        byte_cands: set[bytes] = set()
        secp_hits: list[tuple[str, int, str]] = []

        sa1 = section1_direct_trits(soup, qg, floor, stats, priority_cands, extra_cands, byte_cands, secp_hits)
        sa2 = section2_bifid_trifid(soup, qg, floor, stats, priority_cands, extra_cands, secp_hits)
        sa3 = section3_gf3_arithmetic(soup, qg, floor, stats, priority_cands, extra_cands, secp_hits)
        section_sa_check(sa1 + sa2 + sa3, qg, floor, priority_cands)
        n_pws, n_evals, hits, n_secp, dt_eval = section4_oracle(
            priority_cands, extra_cands, byte_cands, secp_hits, target_pws=2500
        )

        print("\n" + "=" * 96)
        print(
            f"EXP 590B FINALIZADO en {time.time() - t0:.2f}s | Passphrases={n_pws} "
            f"| Evals={n_evals} ({dt_eval:.2f}s) | AES_Hits={hits} | SECP_Hits={n_secp}"
        )
        print("=" * 96)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
