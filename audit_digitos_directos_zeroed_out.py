import base64
import hashlib
import time
from Crypto.Cipher import AES

# ---------------------------------------------------------------------------
# 1. Carga de datos crudos (sopa y oráculos)
# ---------------------------------------------------------------------------
with open('puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt', 'r', encoding='utf-8') as f:
    sopa = f.read().strip()

parte0 = sopa.split('z')[0]
dbbi = parte0[:91]
abba1 = parte0[91:91 + 104]
faed = parte0[91 + 104:]

assert len(dbbi) == 91 and len(abba1) == 104 and len(faed) == 570

MATRIXSUMLIST = "6108766549978798108108736759668"

targets = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt'),
]:
    with open(f'puzzles/gsmg_5btc/{fname}', 'rb') as f:
        raw = base64.b64decode(f.read().strip())
        assert raw[:8] == b'Salted__'
        targets[name] = (raw[8:16], raw[16:])


# ---------------------------------------------------------------------------
# 2. Utilidades criptográficas y de primalidad
# ---------------------------------------------------------------------------
def is_prime(n: int) -> bool:
    return n >= 2 and all(n % d != 0 for d in range(2, int(n ** 0.5) + 1))


def to_digits(s: str, base1: bool = True, zero_chars: set = None) -> str:
    zero_chars = zero_chars or set()
    out = []
    for ch in s:
        if ch in zero_chars:
            out.append('0')
        else:
            v = ord(ch) - ord('a') + (1 if base1 else 0)
            out.append(str(v))
    return ''.join(out)


def zero_by_positions(s: str, zero_pos: set, base1: bool = True) -> str:
    out = []
    for i, ch in enumerate(s):
        if i in zero_pos:
            out.append('0')
        else:
            out.append(str(ord(ch) - ord('a') + (1 if base1 else 0)))
    return ''.join(out)


def evp_openssl(passphrase: bytes, salt: bytes, md: str = 'sha256'):
    d = b''
    d_i = b''
    while len(d) < 48:
        h = hashlib.new(md)
        if d_i:
            h.update(d_i)
        h.update(passphrase)
        h.update(salt)
        d_i = h.digest()
        d += d_i
    return d[:32], d[32:48]


def check_pkcs7_and_ascii(pt: bytes):
    pad = pt[-1]
    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
        unpadded = pt[:-pad]
        if not unpadded:
            return False, 0.0, b''
        printable = sum(1 for b in unpadded if 32 <= b <= 126 or b in (9, 10, 13))
        ratio = printable / len(unpadded)
        if ratio >= 0.80:
            return True, ratio, unpadded
    return False, 0.0, b''


def test_passphrase(pw_str: str, label: str, hits: list, tested_set: set):
    if pw_str in tested_set:
        return 0
    tested_set.add(pw_str)
    variants = [
        ('raw', pw_str.encode('utf-8')),
        ('sha256hex', hashlib.sha256(pw_str.encode('utf-8')).hexdigest().encode('utf-8')),
    ]
    ops = 0
    for vname, pw_bytes in variants:
        for tname, (salt, ct) in targets.items():
            for md in ('md5', 'sha256'):
                key, iv = evp_openssl(pw_bytes, salt, md)
                pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
                ops += 1
                ok, ratio, unpadded = check_pkcs7_and_ascii(pt)
                if ok:
                    hits.append((label, vname, tname, md, ratio, pw_str, unpadded[:120]))
                    print(f"[HIT!] {label} ({vname}, {tname}, {md}) ratio={ratio:.2f} -> {unpadded[:120]}")
    return ops


# ---------------------------------------------------------------------------
# 3. Construcción de Candidatos YBP (desde dbbi)
# ---------------------------------------------------------------------------
y_idx_1b = [5, 9, 10, 15, 18, 19, 21, 22, 24]
b_idx_1b = [1, 2, 3, 4, 6, 7, 8, 11, 12, 13, 14, 16, 17, 20, 23]

primes_dbbi_1b_idx = [i - 1 for i in range(1, len(dbbi) + 1) if is_prime(i)]
primes_dbbi_0b_idx = [i for i in range(len(dbbi)) if is_prime(i)]

pchars_1b = ''.join(dbbi[i] for i in primes_dbbi_1b_idx)
pchars_0b = ''.join(dbbi[i] for i in primes_dbbi_0b_idx)

y_chars_1b = ''.join(pchars_1b[i - 1] for i in y_idx_1b)
b_chars_1b = ''.join(pchars_1b[i - 1] for i in b_idx_1b)
y_chars_0b = ''.join(pchars_0b[i - 1] for i in y_idx_1b)
b_chars_0b = ''.join(pchars_0b[i - 1] for i in b_idx_1b)

yb_1b = y_chars_1b + b_chars_1b
by_1b = b_chars_1b + y_chars_1b
yb_0b = y_chars_0b + b_chars_0b
by_0b = b_chars_0b + y_chars_0b

ybp_candidates = {}

# 3A. 24 posiciones primas de dbbi en dígitos (normal, Y+B, B+Y) y zeroed out b/e
for name, s in [
    ('p24_1b', pchars_1b),
    ('p24_0b', pchars_0b),
    ('p24_YB_1b', yb_1b),
    ('p24_BY_1b', by_1b),
    ('p24_YB_0b', yb_0b),
    ('p24_BY_0b', by_0b),
]:
    for base1, btag in [(True, '1to9'), (False, '0to8')]:
        ybp_candidates[f'{name}_{btag}'] = to_digits(s, base1)
        ybp_candidates[f'{name}_{btag}_z_b'] = to_digits(s, base1, {'b'})
        ybp_candidates[f'{name}_{btag}_z_e'] = to_digits(s, base1, {'e'})
        ybp_candidates[f'{name}_{btag}_z_be'] = to_digits(s, base1, {'b', 'e'})

# 3B. dbbi completo (91) y sub-cortes (64 tail, 59 sin 'x', 86 sin 'x') con zeroed out
x_pos = {27, 36, 56, 69, 78}
dbbi_no_x = ''.join(c for i, c in enumerate(dbbi) if i not in x_pos)
dbbi_tail64 = dbbi[27:]
dbbi_tail59 = ''.join(c for i, c in enumerate(dbbi[27:], 27) if i not in x_pos)
dbbi_tail55 = dbbi_tail59[:44] + dbbi_tail59[48:]  # sin desk aproximado (pos 71..74 en original)

prime_chars = {'b', 'c', 'e', 'g'}
non_prime_chars = {'a', 'd', 'f', 'h', 'i'}

for sname, s in [
    ('dbbi91', dbbi),
    ('dbbi86_nox', dbbi_no_x),
    ('dbbi64_tail', dbbi_tail64),
    ('dbbi59_tail_nox', dbbi_tail59),
]:
    p_pos_1b = {i - 1 for i in range(1, len(s) + 1) if is_prime(i)}
    np_pos_1b = set(range(len(s))) - p_pos_1b
    for base1, btag in [(True, '1to9'), (False, '0to8')]:
        ybp_candidates[f'{sname}_{btag}_raw'] = to_digits(s, base1)
        ybp_candidates[f'{sname}_{btag}_z_ppos'] = zero_by_positions(s, p_pos_1b, base1)
        ybp_candidates[f'{sname}_{btag}_z_nppos'] = zero_by_positions(s, np_pos_1b, base1)
        ybp_candidates[f'{sname}_{btag}_z_pdig'] = to_digits(s, base1, prime_chars)
        ybp_candidates[f'{sname}_{btag}_z_npdig'] = to_digits(s, base1, non_prime_chars)
        ybp_candidates[f'{sname}_{btag}_z_b'] = to_digits(s, base1, {'b'})
        ybp_candidates[f'{sname}_{btag}_z_e'] = to_digits(s, base1, {'e'})
        ybp_candidates[f'{sname}_{btag}_z_a'] = to_digits(s, base1, {'a'})
        ybp_candidates[f'{sname}_{btag}_z_be'] = to_digits(s, base1, {'b', 'e'})


# ---------------------------------------------------------------------------
# 4. Construcción de Candidatos yinyang (desde faed y dbbi)
# ---------------------------------------------------------------------------
yy_candidates = {'empty': '', 'literal_yinyang': 'yinyang'}

primes_faed_1b_idx = [i - 1 for i in range(1, len(faed) + 1) if is_prime(i)]
assert len(primes_faed_1b_idx) == 104
pchars_faed_1b = ''.join(faed[i] for i in primes_faed_1b_idx)

for base1, btag in [(True, '1to9'), (False, '0to8')]:
    # 104 primas de faed completas
    yy_candidates[f'faed_p104_{btag}'] = to_digits(pchars_faed_1b, base1)
    # Filtradas por abba1 (104 bits): zeroed out donde abba1=='a' o 'b', y seleccionadas
    yy_candidates[f'faed_p104_{btag}_abba_za'] = ''.join(
        '0' if abba1[i] == 'a' else to_digits(pchars_faed_1b[i], base1) for i in range(104)
    )
    yy_candidates[f'faed_p104_{btag}_abba_zb'] = ''.join(
        '0' if abba1[i] == 'b' else to_digits(pchars_faed_1b[i], base1) for i in range(104)
    )
    yy_candidates[f'faed_p104_{btag}_sel_b'] = to_digits(
        ''.join(pchars_faed_1b[i] for i in range(104) if abba1[i] == 'b'), base1
    )
    yy_candidates[f'faed_p104_{btag}_sel_a'] = to_digits(
        ''.join(pchars_faed_1b[i] for i in range(104) if abba1[i] == 'a'), base1
    )
    # faed completo 570 con zeroed out
    faed_p_pos = set(primes_faed_1b_idx)
    faed_np_pos = set(range(len(faed))) - faed_p_pos
    yy_candidates[f'faed570_{btag}_z_g'] = to_digits(faed, base1, {'g'})
    yy_candidates[f'faed570_{btag}_z_i'] = to_digits(faed, base1, {'i'})
    yy_candidates[f'faed570_{btag}_z_gi'] = to_digits(faed, base1, {'g', 'i'})
    yy_candidates[f'faed570_{btag}_z_pdig'] = to_digits(faed, base1, prime_chars)
    yy_candidates[f'faed570_{btag}_z_npdig'] = to_digits(faed, base1, non_prime_chars)
    yy_candidates[f'faed570_{btag}_z_ppos'] = zero_by_positions(faed, faed_p_pos, base1)
    yy_candidates[f'faed570_{btag}_z_nppos'] = zero_by_positions(faed, faed_np_pos, base1)


# ---------------------------------------------------------------------------
# 5. Ejecución de auditoría
# ---------------------------------------------------------------------------
def main():
    t0 = time.time()
    hits = []
    tested = set()
    total_ops = 0

    # Deduplicar valores manteniendo etiqueta representativa
    uniq_ybp = {}
    for k, v in ybp_candidates.items():
        if v not in uniq_ybp.values():
            uniq_ybp[k] = v

    uniq_yy = {}
    for k, v in yy_candidates.items():
        if v not in uniq_yy.values():
            uniq_yy[k] = v

    print(f"Candidatos YBP únicos: {len(uniq_ybp)} (de {len(ybp_candidates)})")
    print(f"Candidatos YY únicos:  {len(uniq_yy)} (de {len(yy_candidates)})")
    print(f"Muestra YBP YB 1..9: {ybp_candidates['p24_YB_1b_1to9']}")
    print(f"Muestra YBP YB 0..8: {ybp_candidates['p24_YB_1b_0to8']}")

    # 5A. Prueba individual directa contra los 3 oráculos
    for k, v in uniq_ybp.items():
        total_ops += test_passphrase(v, f"INDIV_YBP:{k}", hits, tested)
    for k, v in uniq_yy.items():
        if v:
            total_ops += test_passphrase(v, f"INDIV_YY:{k}", hits, tested)

    # 5B. Cruce en Receta Cósmica: [YBP] + MATRIXSUMLIST + ciaobellao + [YY]
    for yk, yv in uniq_ybp.items():
        for yyk, yyv in uniq_yy.items():
            for ciao in ('ciaobellao', 'CIAOBELLAO'):
                pw = f"{yv}{MATRIXSUMLIST}{ciao}{yyv}"
                total_ops += test_passphrase(pw, f"COSMIC:{yk}+{yyk}+{ciao}", hits, tested)

    dt = time.time() - t0
    print("\n=== RESUMEN AUDITORIA DIGITOS DIRECTOS ZEROED OUT ===")
    print(f"Llaves únicas probadas: {len(tested)}")
    print(f"Operaciones AES totales: {total_ops}")
    print(f"Tiempo: {dt:.2f}s")
    print(f"Hits: {len(hits)}")


if __name__ == '__main__':
    main()
