import os
import re
import sys
import json
import time
import base64
import hashlib
import itertools
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle

# ---------------------------------------------------------------------------
# Tablas Morse ITU (A..Z, 0..9, signos basicos)
# ---------------------------------------------------------------------------
ITU_MORSE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E",
    "..-.": "F", "--.": "G", "....": "H", "..": "I", ".---": "J",
    "-.-": "K", ".-..": "L", "--": "M", "-.": "N", "---": "O",
    ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y",
    "--..": "Z",
    "-----": "0", ".----": "1", "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7", "---..": "8", "----.": "9",
    ".-.-.-": ".", "--..--": ",", "..--..": "?", ".----.": "'", "-.-.--": "!",
    "-..-.": "/", "-.--.": "(", "-.--.-": ")", ".-...": "&", "---...": ":",
    "-.-.-.": ";", "-...-": "=", ".-.-.": "+", "-....-": "-", "..--.-": "_",
    ".-..-.": '"', "...-..-": "$", ".--.-.": "@",
}
VALID_MORSE_SET = set(ITU_MORSE.keys())
VALID_PREFIXES = {""}
for code in VALID_MORSE_SET:
    for i in range(1, len(code) + 1):
        VALID_PREFIXES.add(code[:i])

MORBIT_DIGRAPHS = ["..", ".-", "./", "-.", "--", "-/", "/.", "/-", "//"]
SYMS = "abcdefghi"
SYM_TO_IDX = {c: i for i, c in enumerate(SYMS)}


# ---------------------------------------------------------------------------
# Oraculo unificado
# ---------------------------------------------------------------------------
_WORKER_TARGETS = None


def _init_oracle_worker():
    global _WORKER_TARGETS
    _WORKER_TARGETS = {}
    for fn in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"):
        p = os.path.join(BASE_DIR, fn)
        with open(p, "rb") as f:
            _WORKER_TARGETS[fn] = base64.b64decode(b"".join(f.read().split()))


def _eval_batch_worker(batch):
    aes_evals = 0
    secp_evals = 0
    hits = []
    for label, v in batch:
        vb = v.encode("utf-8", errors="ignore")
        h_digest = hashlib.sha256(vb).digest()
        h_hex_bytes = h_digest.hex().encode("ascii")

        secp_evals += 1
        ok, w = gsmg_oracle.check_secp256k1_privkey(h_digest)
        if ok:
            hits.append((label, "secp256k1_sha256", v, w))

        if len(vb) == 32:
            secp_evals += 1
            ok, w = gsmg_oracle.check_secp256k1_privkey(vb)
            if ok:
                hits.append((label, "secp256k1_raw32", v, w))
        elif len(v) == 64 and all(c in "0123456789abcdefABCDEF" for c in v):
            secp_evals += 1
            ok, w = gsmg_oracle.check_secp256k1_privkey(bytes.fromhex(v))
            if ok:
                hits.append((label, "secp256k1_hex", v, w))

        for fn, ct in _WORKER_TARGETS.items():
            for mode_name, pw_bytes in (("raw", vb), ("sha256hex", h_hex_bytes)):
                aes_evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw_bytes, md="sha256")
                if res is not None:
                    hits.append((label, f"AES:{fn}:{mode_name}", v, res))
    return aes_evals, secp_evals, hits


class OracleEvaluator:
    def __init__(self):
        self.aes_evals = 0
        self.secp_evals = 0
        self.hits = []
        self.seen_phrases = set()
        self.queue = []

    def enqueue(self, text: str, label: str):
        if not text:
            return
        variants = [text]
        low = text.lower()
        if low != text:
            variants.append(low)
        for v in variants:
            if v not in self.seen_phrases:
                self.seen_phrases.add(v)
                self.queue.append((label, v))

    def run_all(self):
        if not self.queue:
            return
        chunk_size = 200
        batches = [self.queue[i:i + chunk_size] for i in range(0, len(self.queue), chunk_size)]
        workers = min(os.cpu_count() or 4, 16)
        with ProcessPoolExecutor(max_workers=workers, initializer=_init_oracle_worker) as ex:
            for a_cnt, s_cnt, h_list in ex.map(_eval_batch_worker, batches):
                self.aes_evals += a_cnt
                self.secp_evals += s_cnt
                self.hits.extend(h_list)


def decode_morse_modes(morse_str: str):
    """
    Devuelve (modo_espacio, modo_separador, all_valid_itu)
    - modo_espacio: '//' -> ' ', '/' -> separador de letra
    - modo_separador: '//' -> separador de letra (sin espacios)
    """
    all_valid = True
    # Modo 1: '//' como espacio
    words_out = []
    for word in morse_str.split("//"):
        letters = []
        for tok in word.split("/"):
            if not tok:
                continue
            ch = ITU_MORSE.get(tok)
            if ch is None:
                all_valid = False
                letters.append("?")
            else:
                letters.append(ch)
        if letters:
            words_out.append("".join(letters))
    s_space = " ".join(words_out)

    # Modo 2: '//' como separador
    letters_sep = []
    for tok in morse_str.split("/"):
        if not tok:
            continue
        ch = ITU_MORSE.get(tok)
        if ch is None:
            letters_sep.append("?")
        else:
            letters_sep.append(ch)
    s_sep = "".join(letters_sep)
    return s_space, s_sep, all_valid


# ---------------------------------------------------------------------------
# Tarea 2: Prueba virgen Morbit con poda por matriz de transicion y primeros 20c
# ---------------------------------------------------------------------------
def check_morse_prefix_valid(morse_prefix: str) -> bool:
    if "///" in morse_prefix:
        return False
    # Quitar '/' iniciales opcionales si los hay (sin permitir '///')
    s = morse_prefix.lstrip("/")
    if not s:
        return True
    parts = s.split("/")
    # Todos los segmentos completos antes del ultimo '/' deben existir en ITU
    for i in range(len(parts) - 1):
        tok = parts[i]
        if tok and tok not in VALID_MORSE_SET:
            return False
    # El ultimo segmento puede estar en progreso -> debe ser prefijo valido ITU
    last = parts[-1]
    if last not in VALID_PREFIXES:
        return False
    return True


def run_morbit_on_target(name: str, text: str, oracle: OracleEvaluator):
    n = len(text)
    idx_seq = [SYM_TO_IDX[c] for c in text]
    # Matriz de transicion 9x9
    adj = [[False] * 9 for _ in range(9)]
    for i in range(n - 1):
        adj[idx_seq[i]][idx_seq[i + 1]] = True

    # Identificamos simbolos presentes y orden de asignacion:
    # primero los que aparecen en los primeros 20 caracteres por orden de aparicion,
    # luego el resto.
    order = []
    seen = set()
    for c in text[:20]:
        ci = SYM_TO_IDX[c]
        if ci not in seen:
            seen.add(ci)
            order.append(ci)
    for ci in range(9):
        if ci not in seen:
            seen.add(ci)
            order.append(ci)

    # Longitud del prefijo continuo de text[:20] cubierto al llegar a cada profundidad
    pos_in_order = {sym_idx: depth for depth, sym_idx in enumerate(order)}
    prefix_depth_20 = [pos_in_order[idx_seq[k]] for k in range(min(20, n))]
    cover_at_depth = []
    for d in range(9):
        k = 0
        while k < len(prefix_depth_20) and prefix_depth_20[k] <= d:
            k += 1
        cover_at_depth.append(k)

    # Precomputar propiedades de digrafos para poda '///' en matriz de transicion
    ends_slash = [dg[1] == "/" for dg in MORBIT_DIGRAPHS]
    starts_slash = [dg[0] == "/" for dg in MORBIT_DIGRAPHS]
    is_dbl = [dg == "//" for dg in MORBIT_DIGRAPHS]

    # Precomputar compatibilidad entre pares de digrafos (dg_u, dg_v) para adj[u][v]=True
    # incompatible si dg_u termina en '/' y dg_v == '//', o dg_u == '//' y dg_v empieza en '/'
    pair_ok = [[True] * 9 for _ in range(9)]
    for du in range(9):
        for dv in range(9):
            if (ends_slash[du] and is_dbl[dv]) or (is_dbl[du] and starts_slash[dv]):
                pair_ok[du][dv] = False

    assign = [-1] * 9
    used = [False] * 9

    surv_poda = 0
    surv_full_itu = 0
    decoded_full_itu = set()
    decoded_poda_all = set()

    def backtrack(depth: int):
        nonlocal surv_poda, surv_full_itu
        if depth == 9:
            morse_full = "".join(MORBIT_DIGRAPHS[assign[ci]] for ci in idx_seq)
            if "///" in morse_full:
                return
            surv_poda += 1
            s_space, s_sep, all_valid = decode_morse_modes(morse_full)
            if all_valid:
                surv_full_itu += 1
                if s_space:
                    decoded_full_itu.add(s_space)
                if s_sep:
                    decoded_full_itu.add(s_sep)
            if s_space:
                decoded_poda_all.add(s_space)
            if s_sep:
                decoded_poda_all.add(s_sep)
            return

        u = order[depth]
        cov = cover_at_depth[depth]
        prev_cov = cover_at_depth[depth - 1] if depth > 0 else 0

        for d in range(9):
            if used[d]:
                continue
            # 1) Poda '///' contra si mismo si adj[u][u]
            if adj[u][u] and not pair_ok[d][d]:
                continue
            # 2) Poda '///' contra ya asignados usando la matriz de transicion adj
            ok_adj = True
            for prev_d_idx in range(depth):
                v = order[prev_d_idx]
                dv = assign[v]
                if adj[u][v] and not pair_ok[d][dv]:
                    ok_adj = False
                    break
                if adj[v][u] and not pair_ok[dv][d]:
                    ok_adj = False
                    break
            if not ok_adj:
                continue

            assign[u] = d
            # 3) Si aumento la cobertura continua de los primeros 20 caracteres, podar tokens inexistentes
            if cov > prev_cov:
                m_pre = "".join(MORBIT_DIGRAPHS[assign[idx_seq[k]]] for k in range(cov))
                if not check_morse_prefix_valid(m_pre):
                    assign[u] = -1
                    continue

            used[d] = True
            backtrack(depth + 1)
            used[d] = False
            assign[u] = -1

    t_bt = time.time()
    backtrack(0)
    dt_bt = time.time() - t_bt
    print(
        f"  [Morbit {name} ({n}c)] backtrack={dt_bt:.2f}s | surv_poda={surv_poda} | "
        f"surv_full_itu={surv_full_itu} | uniq_itu={len(decoded_full_itu)} | uniq_poda={len(decoded_poda_all)}",
        flush=True,
    )
    return {
        "target": name,
        "len": n,
        "surv_poda": surv_poda,
        "surv_full_itu": surv_full_itu,
        "unique_decoded": len(decoded_poda_all),
        "unique_itu": len(decoded_full_itu),
        "cands_itu": decoded_full_itu,
        "cands_poda": decoded_poda_all,
        "sample_itu": list(decoded_full_itu)[:5],
    }


# ---------------------------------------------------------------------------
# Tarea 3: Prueba virgen Pollux (3^9 = 19.683 asignaciones)
# ---------------------------------------------------------------------------
def run_pollux_on_target(name: str, text: str, oracle: OracleEvaluator):
    idx_seq = [SYM_TO_IDX[c] for c in text]
    pollux_syms = (".", "-", "/")
    surv_80 = 0
    surv_100 = 0
    surv_80_all3 = 0
    decoded_unique = set()

    t_p = time.time()
    for tup in itertools.product(pollux_syms, repeat=9):
        morse = "".join(tup[i] for i in idx_seq)
        if "///" in morse:
            continue
        tokens = [t for t in morse.split("/") if t]
        if not tokens:
            continue
        valid_cnt = sum(1 for t in tokens if t in VALID_MORSE_SET)
        rate = valid_cnt / len(tokens)
        if rate >= 0.80:
            surv_80 += 1
            if len(set(tup)) == 3:
                surv_80_all3 += 1
            if valid_cnt == len(tokens):
                surv_100 += 1
            s_space, s_sep, _ = decode_morse_modes(morse)
            for cand in (s_space, s_sep):
                if cand:
                    decoded_unique.add(cand)
                cand_clean = cand.replace("?", "")
                if cand_clean:
                    decoded_unique.add(cand_clean)
    dt_p = time.time() - t_p
    print(
        f"  [Pollux {name} ({len(text)}c)] scan={dt_p:.2f}s | surv_80={surv_80} (all3={surv_80_all3}) | "
        f"surv_100={surv_100} | uniq={len(decoded_unique)}",
        flush=True,
    )
    return {
        "target": name,
        "len": len(text),
        "surv_80": surv_80,
        "surv_80_all3": surv_80_all3,
        "surv_100": surv_100,
        "unique_decoded": len(decoded_unique),
        "cands": decoded_unique,
    }


# ---------------------------------------------------------------------------
# Tarea 4: Isomorfismo de 16 pares en f32 y f32[::-1] + Polybius 7x7
# ---------------------------------------------------------------------------
def canonical_pattern(seq):
    mp = {}
    out = []
    alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for x in seq:
        if x not in mp:
            mp[x] = alpha[len(mp)]
        out.append(mp[x])
    return "".join(out)


def find_iso_in_text(text: str, mode_f32: bool = True):
    """
    Busca subcadenas de longitud 16 con isomorfismo exacto:
    - mode_f32=True:  ABCDEEDFGHIJKLMN (s[3]==s[6], s[4]==s[5], 14 unicos)
    - mode_f32=False: ABCDEFGHIJKKJLMN (s[9]==s[12], s[10]==s[11], 14 unicos)
    Usa regex sobre el palindromo central XY Y X de longitud 4 para O(N) rapido.
    """
    hits = []
    n = len(text)
    if n < 16:
        return hits
    # Palindromo central de 4 caracteres donde c1 != c2 y c1 c2 c2 c1
    for m in re.finditer(r"(.)(.)\2\1", text):
        if m.group(1) == m.group(2):
            continue
        p = m.start()
        if mode_f32:
            start = p - 3
        else:
            start = p - 9
        end = start + 16
        if start < 0 or end > n:
            continue
        sub = text[start:end]
        if len(set(sub)) == 14:
            hits.append(sub)
    return hits


def search_corpus_isomorphisms(f32: str):
    pairs_fwd = [f32[i:i + 2] for i in range(0, 32, 2)]
    f32_rev = f32[::-1]
    pairs_rev = [f32_rev[i:i + 2] for i in range(0, 32, 2)]
    pat_fwd = canonical_pattern(pairs_fwd)
    pat_rev = canonical_pattern(pairs_rev)

    # Archivos de texto, codigo y diccionarios del workspace
    scan_exts = {".txt", ".md", ".html", ".js", ".json", ".tsv", ".csv", ".py"}
    skip_dirs = {"__pycache__", "scratch", "scratch_oficina", "respuestas_re_evaluacion", "naddiseo_audit"}
    dict_files = {
        "bip39_english.txt",
        "wordlist_bip39.txt",
        "count_2w.txt",
        "english_ngrams_candidate.txt",
        "quadgrams_generated.tsv",
    }

    files_to_scan = []
    for root, dirs, files in os.walk(BASE_DIR):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for fn in files:
            ext = os.path.splitext(fn)[1].lower()
            if ext in scan_exts and ".bak" not in fn:
                files_to_scan.append(os.path.join(root, fn))

    # Tambien incluir archivos .py clave de formulas/ si existen (ya cubierto por os.walk)
    results_fwd_space = []
    results_fwd_nospace = []
    results_rev_space = []
    results_rev_nospace = []

    files_scanned = 0
    for fpath in files_to_scan:
        fn = os.path.basename(fpath)
        try:
            with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except Exception:
            continue
        files_scanned += 1
        rel = os.path.relpath(fpath, BASE_DIR)

        if fn in ("count_2w.txt", "english_ngrams_candidate.txt", "quadgrams_generated.tsv"):
            # Cada linea tiene "<texto>\t<frecuencia>"
            lines = [ln.split("\t", 1)[0].lower() for ln in content.splitlines() if ln]
            # Buscar dentro de cada entrada (con espacio y sin espacio)
            for ln in lines:
                if len(ln) >= 16:
                    for h in find_iso_in_text(ln, True):
                        results_fwd_space.append((rel, h))
                    for h in find_iso_in_text(ln, False):
                        results_rev_space.append((rel, h))
                ln_ns = ln.replace(" ", "")
                if len(ln_ns) >= 16:
                    for h in find_iso_in_text(ln_ns, True):
                        results_fwd_nospace.append((rel, h))
                    for h in find_iso_in_text(ln_ns, False):
                        results_rev_nospace.append((rel, h))
            continue

        # Texto normal (normalizamos saltos/tabs a espacio simple para version con espacios)
        txt_low = content.lower()
        txt_space = re.sub(r"\s+", " ", txt_low)
        txt_nospace = re.sub(r"\s+", "", txt_low)
        txt_alnum = re.sub(r"[^a-z0-9]", "", txt_low)

        for h in find_iso_in_text(txt_space, True):
            results_fwd_space.append((rel, h))
        for h in find_iso_in_text(txt_nospace, True):
            results_fwd_nospace.append((rel, h))
        for h in find_iso_in_text(txt_alnum, True):
            results_fwd_nospace.append((rel + "[alnum]", h))

        for h in find_iso_in_text(txt_space, False):
            results_rev_space.append((rel, h))
        for h in find_iso_in_text(txt_nospace, False):
            results_rev_nospace.append((rel, h))
        for h in find_iso_in_text(txt_alnum, False):
            results_rev_nospace.append((rel + "[alnum]", h))

    return {
        "pairs_fwd": pairs_fwd,
        "pairs_rev": pairs_rev,
        "pat_fwd": pat_fwd,
        "pat_rev": pat_rev,
        "files_scanned": files_scanned,
        "fwd_space": results_fwd_space,
        "fwd_nospace": results_fwd_nospace,
        "rev_space": results_rev_space,
        "rev_nospace": results_rev_nospace,
    }


def make_keyed_alphabet(keyword: str, base_alphabet: str) -> str:
    seen = set()
    out = []
    for ch in keyword + base_alphabet:
        if ch not in seen and ch in base_alphabet:
            seen.add(ch)
            out.append(ch)
    return "".join(out[:49])


def run_polybius_7x7(f32: str, oracle: OracleEvaluator):
    coords = "abcdfhi"
    pairs_fwd = [f32[i:i + 2] for i in range(0, 32, 2)]
    f32_rev = f32[::-1]
    pairs_rev = [f32_rev[i:i + 2] for i in range(0, 32, 2)]

    # Alfabetos base de 49 caracteres
    base_lower_49 = "abcdefghijklmnopqrstuvwxyz0123456789 .,!?-_:;/+=@"
    base_upper_49 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,!?-_:;/+=@"
    base_lower_compact = "abcdefghijklmnopqrstuvwxyz0123456789.,-_:;/+=?!@#"
    base_upper_compact = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,-_:;/+=?!@#"
    # 7x7 ascii imprimible empezando en a-z
    assert len(base_lower_49) == 49 and len(base_upper_49) == 49

    keywords = [
        "",
        "causality",
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "thispassword",
        "enter",
        "theseedisplanted",
        "salphaseion",
        "cosmicduality",
        "yinyang",
        "yingyang",
        "sowut",
        "jacquefresco",
        "heisenberg",
        "safenet",
        "shabef",
        "shabefanstoo",
        "yellowblueprimes",
        "gsmgio",
        "halfinney",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "choiceisanillusion",
    ]

    alphabets = []
    for kw in keywords:
        alphabets.append((f"low49:{kw or 'std'}", make_keyed_alphabet(kw.lower(), base_lower_49)))
        alphabets.append((f"comp49:{kw or 'std'}", make_keyed_alphabet(kw.lower(), base_lower_compact)))
        alphabets.append((f"up49:{kw or 'std'}", make_keyed_alphabet(kw.upper(), base_upper_49)))

    # Permutaciones de los 7 simbolos (7! = 5040)
    all_perms_7 = list(itertools.permutations(coords))
    canonical_orders = {
        tuple("abcdfhi"),
        tuple("ihfdcba"),
        tuple("bcahidf"),
        tuple("fdihcba"),
    }

    poly_evals = 0
    alpha_only_cands = []
    canon_cands = []
    for p7 in all_perms_7:
        c_map = {ch: idx for idx, ch in enumerate(p7)}
        is_canon = p7 in canonical_orders
        for p_name, pair_list in (("fwd", pairs_fwd), ("rev", pairs_rev)):
            rc_idx = [(c_map[p[0]], c_map[p[1]]) for p in pair_list]
            for a_name, alpha49 in alphabets:
                for transpose in (False, True):
                    if transpose:
                        dec = "".join(alpha49[c * 7 + r] for r, c in rc_idx)
                    else:
                        dec = "".join(alpha49[r * 7 + c] for r, c in rc_idx)
                    poly_evals += 1
                    if all(ch.isalpha() or ch == " " for ch in dec):
                        alpha_only_cands.append((f"Poly7x7:{p_name}:{a_name}:T={transpose}:{''.join(p7)}", dec))
                    elif is_canon:
                        canon_cands.append((f"Poly7x7_canon:{p_name}:{a_name}:T={transpose}:{''.join(p7)}", dec))

    return {
        "poly_evals": poly_evals,
        "alpha_only_count": len(alpha_only_cands),
        "alpha_only_cands": alpha_only_cands,
        "canon_cands": canon_cands,
    }


def main():
    t0 = time.time()
    # 1. Cargar sopa y verificar control positivo del oraculo
    sopa_path = os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt")
    with open(sopa_path, "r", encoding="utf-8") as f:
        sopa = f.read().strip()

    dbbi = sopa[:91]
    faed = sopa[195:765]
    f538 = faed[:538]
    f32 = faed[538:570]

    assert len(dbbi) == 91
    assert len(faed) == 570
    assert len(f538) == 538
    assert len(f32) == 32

    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, pw_p2, md="sha256")
    assert res_p2 and res_p2["valido"] and res_p2["tipo"] == "ASCII_TEXT"

    oracle = OracleEvaluator()

    print("=== TAREA 1: CARGA Y CONTROL POSITIVO ===")
    print(f"len(sopa)={len(sopa)}, dbbi={len(dbbi)}, faed={len(faed)}, f538={len(f538)}, f32={len(f32)}")
    print(f"Control positivo ct_phase2.txt: OK ({res_p2['tipo']}, racha={res_p2['racha']})")

    # 2. Morbit
    print("\n=== TAREA 2: MORBIT (9! = 362880) ===", flush=True)
    morbit_targets = [
        ("dbbi", dbbi),
        ("dbbi_rev", dbbi[::-1]),
        ("faed", faed),
        ("faed_rev", faed[::-1]),
        ("f32", f32),
    ]
    morbit_stats = []
    for tname, tstr in morbit_targets:
        st = run_morbit_on_target(tname, tstr, oracle)
        morbit_stats.append(st)

    # 3. Pollux
    print("\n=== TAREA 3: POLLUX (3^9 = 19683) ===", flush=True)
    pollux_targets = [
        ("dbbi", dbbi),
        ("dbbi_rev", dbbi[::-1]),
        ("faed_120", faed[:120]),
        ("f32", f32),
    ]
    pollux_stats = []
    for tname, tstr in pollux_targets:
        st = run_pollux_on_target(tname, tstr, oracle)
        pollux_stats.append(st)

    # 4. Isomorfismo f32 + Polybius 7x7
    print("\n=== TAREA 4: ISOMORFISMO f32 Y POLYBIUS 7x7 ===", flush=True)
    iso_res = search_corpus_isomorphisms(f32)
    print(f"pares f32: {iso_res['pairs_fwd']} -> patron: {iso_res['pat_fwd']}", flush=True)
    print(f"pares f32[::-1]: {iso_res['pairs_rev']} -> patron: {iso_res['pat_rev']}", flush=True)
    print(f"Archivos escaneados: {iso_res['files_scanned']}", flush=True)
    print(
        f"Isomorfismos f32: con_espacios={len(iso_res['fwd_space'])}, sin_espacios={len(iso_res['fwd_nospace'])}",
        flush=True,
    )
    print(
        f"Isomorfismos f32[::-1]: con_espacios={len(iso_res['rev_space'])}, sin_espacios={len(iso_res['rev_nospace'])}",
        flush=True,
    )

    iso_cands = []
    prose_exts = (".txt", ".md", ".html", ".js")
    for grp_name, grp in (
        ("fwd_space", iso_res["fwd_space"]),
        ("fwd_nospace", iso_res["fwd_nospace"]),
        ("rev_space", iso_res["rev_space"]),
        ("rev_nospace", iso_res["rev_nospace"]),
    ):
        uniq_subs = []
        prose_subs = []
        seen_s = set()
        for rel, sub in grp:
            if sub not in seen_s:
                seen_s.add(sub)
                uniq_subs.append((rel, sub))
                iso_cands.append((f"Iso16:{grp_name}:{rel}", sub))
                if any(rel.endswith(ext) or ext + "[" in rel for ext in prose_exts):
                    prose_subs.append((rel, sub))
        print(f"  Ejemplos unicos {grp_name} (total={len(grp)}, unicos={len(uniq_subs)}): {uniq_subs[:5]}", flush=True)
        print(f"    -> en textos/diccs/html/js (unicos={len(prose_subs)}): {prose_subs[:8]}", flush=True)

    poly_res = run_polybius_7x7(f32, oracle)
    print(
        f"Polybius 7x7: evals_combinatorias={poly_res['poly_evals']}, "
        f"cands_alfabeticos={poly_res['alpha_only_count']}, canon={len(poly_res['canon_cands'])}",
        flush=True,
    )
    print(f"  Ejemplos Polybius alfabeticos: {poly_res['alpha_only_cands'][:8]}", flush=True)

    # Encolar todos los candidatos y ejecutar en paralelo en el oraculo
    print("\n=== EVALUACION EN ORACULO (PARALELO) ===", flush=True)
    for st in morbit_stats:
        for c in st["cands_poda"]:
            oracle.enqueue(c, f"Morbit:{st['target']}")
    for st in pollux_stats:
        for c in st["cands"]:
            oracle.enqueue(c, f"Pollux:{st['target']}")
    for lbl, sub in iso_cands:
        oracle.enqueue(sub, lbl)
    for lbl, dec in poly_res["alpha_only_cands"]:
        oracle.enqueue(dec, lbl)
    for lbl, dec in poly_res["canon_cands"]:
        oracle.enqueue(dec, lbl)

    print(f"Variantes unicas en cola (incl. lowercase): {len(oracle.queue)}", flush=True)
    t_or = time.time()
    oracle.run_all()
    print(f"Oraculo completado en {time.time() - t_or:.2f}s", flush=True)

    print("\n=== RESUMEN ORACULO ===")
    print(f"Total evaluaciones AES: {oracle.aes_evals}")
    print(f"Total evaluaciones secp256k1: {oracle.secp_evals}")
    print(f"Frases unicas evaluadas: {len(oracle.seen_phrases)}")
    print(f"Total HITS: {len(oracle.hits)}")
    for h in oracle.hits:
        print("  HIT:", h)
    print(f"Tiempo total: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
