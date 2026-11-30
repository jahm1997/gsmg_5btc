import sys, json, os, hashlib
sys.path.insert(0, '.')
import gsmg_oracle
from test_exp594_even_odd_hex_bipartition_and_vic_columnar_transposition_faed import (
    disrupted_decrypt,
    disrupted_encrypt,
    columnar_decrypt,
    columnar_encrypt
)

candados = gsmg_oracle.cargar_4_candados()
salph_ct = candados['ct_salphaseion.txt']
p32_ct = candados['ct_p32_trailing.txt']

with open('bloques_salphaseion.json', 'r') as f:
    d = json.load(f)

dbbi = d['dbbi']
faed = d['faed']
M91 = 'incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive'
diff_std = ''.join(chr(ord('a') + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi, M91))
tail_64 = diff_std[27:]
perm_p0 = sorted(range(8), key=lambda i: (tail_64[i], i))

tokens = []
i = 0
while i < len(faed):
    c = faed[i]
    if c in ('g', 'i') and i + 1 < len(faed):
        tokens.append(c + faed[i+1])
        i += 2
    else:
        tokens.append(c)
        i += 1

s3a = tokens[306:370]
s3b = tokens[372:436]

row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f'g{c}' for c in 'abcdefghi']
row2_toks = [f'i{c}' for c in 'abcdefghi']
board_order_toks = row0_toks + row1_toks + row2_toks
tok_to_val25 = {t: i for i, t in enumerate(board_order_toks)}

s3a_str = ''.join(chr(97 + tok_to_val25[t]) for t in s3a)
s3b_str = ''.join(chr(97 + tok_to_val25[t]) for t in s3b)

# Semilla youwon
seed = [ord(c) - 97 for c in 'youwon']
lag = 2
mod = 26
s = list(seed)
while len(s) < 64:
    s.append((s[-lag] + s[-1]) % mod)
ks = s[:64]

print('=== TEST DISRUPTED VIC TRANSPOSITION SOBRE SECTOR 3 ===')
results = []
for sec_name, sec_str in [('Sector 3a', s3a_str), ('Sector 3b', s3b_str)]:
    for variant in ['left', 'right']:
        # 1. Disrupted decrypt
        try:
            d_dec = disrupted_decrypt(sec_str, perm_p0, variant=variant)
            # Aplicar sustracción de keystream ks
            dec_vals = [ord(c) - 97 for c in d_dec]
            res_sub = ''.join(chr(97 + (b - k) % 26) for b, k in zip(dec_vals, ks))
            res_add = ''.join(chr(97 + (b + k) % 26) for b, k in zip(dec_vals, ks))
            results.append((sec_name, variant, 'sub', res_sub))
            results.append((sec_name, variant, 'add', res_add))
            print(f'{sec_name} (disrupted {variant} sub): {res_sub}')
        except Exception as e:
            print(f'Error en {sec_name} {variant}: {e}')

# Evaluar si alguno abre ct_salphaseion.txt
hits = []
for sec_name, variant, op, txt in results:
    for cand in [txt, txt.upper(), hashlib.sha256(txt.encode()).hexdigest()]:
        cand_b = cand.encode('utf-8')
        salt = salph_ct[8:16]
        payload = salph_ct[16:]
        for md in ['sha256', 'md5']:
            k, iv = gsmg_oracle.openssl_kdf(cand_b, salt, md)
            pt = gsmg_oracle.decrypt_aes_cbc(payload, k, iv)
            ev = gsmg_oracle.evaluate_plaintext(pt)
            if ev and ev.get('valido'):
                hits.append((sec_name, variant, op, cand, md, ev))

print(f'\nTotal aciertos en Salvación con transposición disrumpida: {len(hits)}')
if hits:
    for h in hits:
        print(f'¡¡¡HIT EN SALVACIÓN!!!: {h}')
