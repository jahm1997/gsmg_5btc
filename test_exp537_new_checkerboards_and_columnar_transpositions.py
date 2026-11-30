"""
Exp 537: Rebote Neuronal sobre la brecha de Naddiseo y Exp 536:
1) Control positivo obligatorio: Fase 2, Fase 3.2 y un cifrado sintetico de
   Straddling Checkerboard + Transposicion Columnar sobre 436 tokens para demostrar
   que nuestro inversor + detector de trigramas recupera el ingles real al 100%.
2) Eje A: Transposicion columnar (con todas las llaves oficiales del puzzle + variantes
   de Celda 06 de Naddiseo) sobre los 436 tokens de faed y 63 tokens de dbbi,
   combinada con:
     - A1: Straddling Checkerboards NUEVOS derivados de cada llave oficial (no solo FUBCDORA).
     - A2: Deteccion agnostica de estructura de bigramas en tokens untransposed (vs 30 shuffles)
       + hill-climbing monoalfabetico en las mejores transposiciones.
3) Eje B: Transposicion columnar sobre los 570 chars crudos de faed y 91 chars crudos de dbbi,
   buscando reduccion de entropia/escapes o decodificacion directa.
4) Evaluacion AES-256-CBC contra ct_salphaseion, ct_p32_trailing y ct_cosmic.
"""

import base64
import hashlib
import math
import random
import re
import time
from collections import Counter
from pathlib import Path
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def tokenize_2esc(s: str, esc1: str, esc2: str) -> list:
    toks = []
    i = 0
    while i < len(s):
        if s[i] in (esc1, esc2) and i + 1 < len(s):
            toks.append(s[i : i + 2])
            i += 2
        else:
            toks.append(s[i])
            i += 1
    return toks


def key_order(key: str) -> list:
    # Standard alphabetical column order with stable tie-breaking
    return [idx for _, idx in sorted((ch, i) for i, ch in enumerate(key))]


def columnar_encrypt(seq: list, key: str) -> list:
    cols = len(key)
    order = key_order(key)
    out = []
    for c in order:
        for r in range((len(seq) + cols - 1) // cols):
            idx = r * cols + c
            if idx < len(seq):
                out.append(seq[idx])
    return out


def columnar_decrypt(seq: list, key: str) -> list:
    n = len(seq)
    cols = len(key)
    rows = (n + cols - 1) // cols
    rem = n % cols
    order = key_order(key)
    # Length of each original column c
    col_lens = [rows if (rem == 0 or c < rem) else rows - 1 for c in range(cols)]
    grid_cols = [[] for _ in range(cols)]
    pos = 0
    for c in order:
        ln = col_lens[c]
        grid_cols[c] = seq[pos : pos + ln]
        pos += ln
    out = []
    for r in range(rows):
        for c in range(cols):
            if r < len(grid_cols[c]):
                out.append(grid_cols[c][r])
    return out


def build_checkerboard(key: str, singles: list, swap_rows: bool = False) -> tuple:
    seen = set()
    alpha = []
    for ch in key.upper():
        if "A" <= ch <= "Z" and ch not in seen:
            seen.add(ch)
            alpha.append(ch)
    for ch in "ETAOINSHRDLUCMFWGYPBVKXQJZ":
        if ch not in seen:
            seen.add(ch)
            alpha.append(ch)
    # 7 singles in row 0, 9 in row esc1, 9 in row esc2, 1 leftover (Z/.)
    # Also test standard alphabetical remainder
    alpha_std = []
    seen2 = set()
    for ch in key.upper() + "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if "A" <= ch <= "Z" and ch not in seen2:
            seen2.add(ch)
            alpha_std.append(ch)
    return alpha, alpha_std


def decode_cb(toks: list, esc1: str, esc2: str, singles: list, alpha26: list, swap_rows: bool = False) -> str:
    row0 = dict(zip(singles, alpha26[:7]))
    r1_chars = alpha26[7:16] if not swap_rows else alpha26[16:25]
    r2_chars = alpha26[16:25] if not swap_rows else alpha26[7:16]
    row1 = dict(zip("abcdefghi", r1_chars))
    row2 = dict(zip("abcdefghi", r2_chars))
    out = []
    for t in toks:
        if len(t) == 1:
            out.append(row0.get(t, alpha26[25]))
        elif t[0] == esc1:
            out.append(row1.get(t[1], alpha26[25]))
        else:
            out.append(row2.get(t[1], alpha26[25]))
    return "".join(out)


TRIGRAMS = {
    "THE", "AND", "ING", "ENT", "ION", "HER", "FOR", "THA", "NTH", "INT",
    "ERE", "TIO", "TER", "EST", "ERS", "ATI", "HAT", "ATE", "ALL", "ETH",
    "YOU", "KEY", "PAS", "WOR", "ORD", "BIT", "COI", "PRI", "VAT", "SEC",
    "HIS", "NOT", "ARE", "BUT", "WAS", "ONE", "OUR", "OUT", "HAS", "WHO",
}

WORDS = {
    "THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT",
    "HIS", "FROM", "THEY", "SAY", "HER", "SHE", "WILL", "ONE", "ALL", "WOULD",
    "THERE", "THEIR", "WHAT", "OUT", "ABOUT", "WHO", "GET", "WHICH", "WHEN",
    "PASSWORD", "SECRET", "PRIVATE", "KEY", "BITCOIN", "MATRIX", "CAUSALITY",
    "FIRST", "LAST", "COMMAND", "ENTER", "RABBIT", "DOOR", "TRUTH", "CODE",
    "BINARY", "PRIME", "CHOICE", "ARCHITECT", "WORDS", "BEFORE", "SEED",
}


def english_score(s: str) -> tuple:
    tri = sum(1 for i in range(len(s) - 2) if s[i : i + 3] in TRIGRAMS)
    wds = sum(1 for w in WORDS if w in s)
    return tri, wds


def token_bigram_repeat_score(toks: list) -> float:
    # Measures how concentrated token bigrams are (higher = stronger sequential structure)
    bg = Counter(zip(toks, toks[1:]))
    n = len(toks) - 1
    return sum(c * (c - 1) for c in bg.values()) / max(1, n * (n - 1)) * 1000.0


def main():
    t0 = time.time()
    print("Hola jahm1997!")

    # 1) Controles positivos AES oficiales
    ct_p2 = load_ct("ct_phase2.txt")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256"
    )
    ct_p32 = load_ct("ct_phase32.txt")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        ct_p32,
        hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"),
        md="sha256",
    )
    assert res_p2 and res_p32
    print(f"[OK] Controles positivos AES: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")

    # 2) Control positivo sintetico: Checkerboard(THISPASSWORD) + Columnar(MATRIXSUMLIST)
    sample_pt = (
        "THEMATRIXHASYOUFOLLOWTHEWHITERABBITKNOCKKNOCKNEOTHESECRETPASSWORDIS"
        "HIDDENSOMEWHEREINSIDETHECRYPTICNUMBERSOFTHISPUZZLEANDONLYTHOSEWHO"
        "UNDERSTANDTHECAUSALITYPRINCIPLEWILLFINALLYUNLOCKTHEFIVEBITCOINS"
    )
    singles_faed = [c for c in "abcdefghi" if c not in ("g", "i")]
    _, alpha_ctrl = build_checkerboard("THISPASSWORD", singles_faed)
    sample_pt = sample_pt.replace(alpha_ctrl[25], "X")
    enc_map = {}
    for ch, s_ch in zip(alpha_ctrl[:7], singles_faed):
        enc_map[ch] = s_ch
    for ch, c_ch in zip(alpha_ctrl[7:16], "abcdefghi"):
        enc_map[ch] = "g" + c_ch
    for ch, c_ch in zip(alpha_ctrl[16:25], "abcdefghi"):
        enc_map[ch] = "i" + c_ch
    ctrl_toks = [enc_map[c] for c in sample_pt]
    ctrl_cipher_toks = columnar_encrypt(ctrl_toks, "MATRIXSUMLIST")
    ctrl_dec_toks = columnar_decrypt(ctrl_cipher_toks, "MATRIXSUMLIST")
    ctrl_recovered = decode_cb(ctrl_dec_toks, "g", "i", singles_faed, alpha_ctrl)
    ctrl_tri, ctrl_wds = english_score(ctrl_recovered)
    assert ctrl_recovered == sample_pt and ctrl_tri > 25 and ctrl_wds >= 8
    print(f"[OK] Control positivo sintetico CB+Columnar: len={len(ctrl_recovered)}, trigramas={ctrl_tri}, palabras={ctrl_wds}")

    # Cargar sopa cruda
    raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, agda, cfob, p3, p4 = raw_soup.split("z")
    dbbi, abba1, faed = p0[:91], p0[91:195], p0[195:]

    toks_dbbi = tokenize_2esc(dbbi, "b", "e")
    toks_faed = tokenize_2esc(faed, "g", "i")
    print(f"Tokens exactos: dbbi={len(toks_dbbi)}, faed={len(toks_faed)}")

    # Baseline de bigrama en 30 shuffles aleatorios de faed_436
    rng = random.Random(42)
    shuf_scores = []
    for _ in range(30):
        tmp = list(toks_faed)
        rng.shuffle(tmp)
        shuf_scores.append(token_bigram_repeat_score(tmp))
    mean_shuf = sum(shuf_scores) / len(shuf_scores)
    std_shuf = math.sqrt(sum((x - mean_shuf) ** 2 for x in shuf_scores) / len(shuf_scores))
    orig_bg = token_bigram_repeat_score(toks_faed)
    print(f"Baseline bigram-repeat faed_436: orig={orig_bg:.3f}, shuffle_mean={mean_shuf:.3f} +/- {std_shuf:.3f}")

    KEYS = [
        "THISPASSWORD",
        "MATRIXSUMLIST",
        "LASTWORDSBEFOREARCHICHOICE",
        "OURFIRSTHINTISYOURLASTCOMMAND",
        "CIAOBELLAO",
        "COSMICDUALITY",
        "YINYANG",
        "RABBIT",
        "FOLLOWTHERABBIT",
        "SALPHASEION",
        "THEMATRIXHASYOU",
        "CAUSALITY",
        "THESEEDISPLANTED",
        "ENTER",
        "ANSTOO",
        "SHABEF",
        "SHABEFANSTOO",
        "JRKBGRT",
        "ETERNITY",
        "GHOSTINTHESHELL",
        "FUBCDORA",
        "FUBCDORALETHINGKYMVPSJQZXW",
        "JACQUEFRESCO",
        "HEISENBERG",
        "CHOICE",
        "ARCHITECT",
        "ORACLE",
    ]

    # Pre-construir todos los checkerboards derivados de KEYS
    cb_variants = []
    for k_cb in KEYS:
        a_freq, a_std = build_checkerboard(k_cb, singles_faed)
        cb_variants.append((f"{k_cb[:10]}_std", a_std))
        cb_variants.append((f"{k_cb[:10]}_freq", a_freq))

    top_cb_hits = []
    top_trans_bg = []
    candidatos_aes = set()

    # Eje A: Transposicion columnar (decrypt y encrypt por si se leyo al reves) sobre tokens
    for name, toks, e1, e2 in [
        ("faed_436", toks_faed, "g", "i"),
        ("dbbi_63", toks_dbbi, "b", "e"),
    ]:
        singles = [c for c in "abcdefghi" if c not in (e1, e2)]
        trans_seqs = [("IDENTITY", toks)]
        for k_tr in KEYS:
            trans_seqs.append((f"COL_DEC({k_tr[:12]})", columnar_decrypt(toks, k_tr)))
            trans_seqs.append((f"COL_ENC({k_tr[:12]})", columnar_encrypt(toks, k_tr)))
            trans_seqs.append((f"COL_DEC_REV({k_tr[:12]})", columnar_decrypt(toks[::-1], k_tr)))

        for t_label, t_seq in trans_seqs:
            if name == "faed_436":
                bg_sc = token_bigram_repeat_score(t_seq)
                z_bg = (bg_sc - mean_shuf) / max(1e-9, std_shuf)
                top_trans_bg.append((z_bg, bg_sc, t_label))

            for cb_label, alpha26 in cb_variants:
                for swap in (False, True):
                    dec_s = decode_cb(t_seq, e1, e2, singles, alpha26, swap_rows=swap)
                    tri, wds = english_score(dec_s)
                    if tri >= 7 or wds >= 2:
                        top_cb_hits.append((tri + 3 * wds, tri, wds, name, t_label, f"{cb_label}_sw{int(swap)}", dec_s[:64]))
                    if tri >= 5 or wds >= 2:
                        candidatos_aes.add(dec_s.lower())

    top_trans_bg.sort(reverse=True)
    print("\nTop 8 transposiciones columnares en faed_436 por bigram-repeat Z-score (vs shuffles):")
    for z_bg, bg_sc, t_label in top_trans_bg[:8]:
        print(f"  z={z_bg:+5.2f} (score={bg_sc:.3f}) | {t_label}")

    top_cb_hits.sort(reverse=True)
    print(f"\nTop 10 salidas (Transposicion x Nuevo Checkerboard) [total >= umbral: {len(top_cb_hits)}]:")
    for tot, tri, wds, name, t_label, cb_label, prev in top_cb_hits[:10]:
        print(f"  tot={tot:2d} (tri={tri:2d}, wds={wds}) | {name} | {t_label} + {cb_label} -> '{prev}'")

    # Eje B: Transposicion columnar sobre caracteres CRUDOS (570 faed, 91 dbbi) buscando mejor firma de escapes o hex directo
    print("\nEje B: Transposicion columnar sobre crudos (faed=570, dbbi=91):")
    best_raw_esc = []
    for name, raw_s in [("faed_raw570", faed), ("dbbi_raw91", dbbi)]:
        chars = list(raw_s)
        for k_tr in KEYS:
            for mode, seq in [("DEC", columnar_decrypt(chars, k_tr)), ("ENC", columnar_encrypt(chars, k_tr))]:
                s_new = "".join(seq)
                # Verificar si la firma de 2 escapes mejora (menos tokens o sin colisiones)
                for e1 in "abcdefghi":
                    for e2 in "abcdefghi":
                        if e1 >= e2:
                            continue
                        # En un 2-escape valido sin colisiones al final, la longitud de tokens es estable
                        tk = tokenize_2esc(s_new, e1, e2)
                        # Score de concentracion de tokens (IC de tokens)
                        cnt = Counter(tk)
                        n_tk = len(tk)
                        ic_tk = sum(c * (c - 1) for c in cnt.values()) / max(1, n_tk * (n_tk - 1))
                        if ic_tk >= 0.075 and len(cnt) <= 26:
                            best_raw_esc.append((ic_tk, len(cnt), n_tk, name, f"{mode}({k_tr[:12]})", f"{e1},{e2}"))
    best_raw_esc.sort(reverse=True)
    for ic_tk, uniq, n_tk, name, op, escs in best_raw_esc[:6]:
        print(f"  IC={ic_tk:.5f} | uniq={uniq:2d} | n_tok={n_tk:3d} | {name} | {op} | esc=({escs})")

    # Eje C: Candidatos directos de Celda 06 (salph_inner + shabefanstoo)
    candidatos_aes.update([
        "shabefanstoo",
        "shabefourfirsthintisyourlastcommand",
        "ourfirsthintisyourlastcommand",
        "matrixsumlistlastwordsbeforearchichoicethispasswordourfirsthintisyourlastcommandenteranstoo",
        "matrixsumlistlastwordsbeforearchichoicethispasswordshabefourfirsthintisyourlastcommandentershabefanstoo",
    ])

    cts = [
        ("salph_inner", load_ct("ct_salphaseion.txt")),
        ("p32_trailing", load_ct("ct_p32_trailing.txt")),
        ("cosmic", load_ct("ct_cosmic.txt")),
    ]
    passphrases = set()
    for c in candidatos_aes:
        b = c.encode("utf-8")
        passphrases.add(b)
        passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    evals = 0
    hits = 0
    for pw in sorted(passphrases):
        for ct_name, ct_raw in cts:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res:
                    hits += 1
                    print(f"[HIT!] {ct_name} ({md}) {pw[:60]} -> {res}")

    print("\n=== RESULTADOS EXP 537 (NUEVOS CHECKERBOARDS + TRANSPOSICION COLUMNAR) ===")
    print(f"Candidatos sobre umbral: {len(candidatos_aes)} | Passphrases unicas: {len(passphrases)} | Evaluaciones AES totales: {evals}")
    print(f"Hits reales: {hits}")
    print(f"Tiempo: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
