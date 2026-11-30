import sys, json, os, hashlib
sys.path.insert(0, '.')
import gsmg_oracle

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

# Tokenizar faed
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

assert len(tokens) == 436

# Tokens canónicos a números 0..24
row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f'g{c}' for c in 'abcdefghi']
row2_toks = [f'i{c}' for c in 'abcdefghi']
board_order_toks = row0_toks + row1_toks + row2_toks
tok_to_val25 = {t: i for i, t in enumerate(board_order_toks)}

faed_vals = [tok_to_val25[t] for t in tokens]

VIC149 = (
    '151659431219724091691712137589518131415431314124281541913121812194331211716171'
    '37149110916631213131281491109166131412199114371612126021664313711154112'
)
vic_digits = [int(c) for c in VIC149]

# 1. GENERADORES DE EXTENSIÓN DE VIC149 HASTA 436 ELEMENTOS
# Generador A: Chain Addition (suma consecutiva sin acarreo como en VIC soviético)
def extend_chain_add(digits, target_len, mod=10):
    res = list(digits)
    idx = 0
    while len(res) < target_len:
        val = (res[idx] + res[idx+1]) % mod
        res.append(val)
        idx += 1
    return res[:target_len]

# Generador B: Lagged Fibonacci sobre VIC149
def extend_lagged_fib(digits, target_len, lag, mod=10):
    res = list(digits)
    while len(res) < target_len:
        val = (res[-lag] + res[-1]) % mod
        res.append(val)
    return res[:target_len]

keystreams = {}
# Mod 10 y Mod 26
for mod in [10, 26]:
    keystreams[f'chain_add_m{mod}'] = extend_chain_add(vic_digits, 436, mod)
    for lag in [1, 2, 3, 5, 10]:
        keystreams[f'lag_fib_L{lag}_m{mod}'] = extend_lagged_fib(vic_digits, 436, lag, mod)

print(f'Total flujos extendidos generados: {len(keystreams)}')

# 2. DESENROLLADO Y APLICACIÓN SOBRE SECTOR 3a (306..370) Y SECTOR 3b (372..436)
def transpose_write_rows_read_cols(items, col_order):
    grid = [items[r*8:(r+1)*8] for r in range(8)]
    out = []
    for c in col_order:
        for r in range(8):
            out.append(grid[r][c])
    return out

passphrases_to_test = set()

for ks_name, ks in keystreams.items():
    for op in ['sub', 'add']:
        mod = 26 if '_m26' in ks_name else 25
        # Aplicar sobre todo faed
        if op == 'sub':
            res_all = [(f - k) % mod for f, k in zip(faed_vals, ks)]
        else:
            res_all = [(f + k) % mod for f, k in zip(faed_vals, ks)]
        
        # Extraer Sector 3a y Sector 3b
        res_s3a = res_all[306:370]
        res_s3b = res_all[372:436]
        
        txt_s3a_raw = ''.join(chr(97 + v) for v in res_s3a)
        txt_s3b_raw = ''.join(chr(97 + v) for v in res_s3b)
        
        # Transponer bajo P0
        s3a_trans_vals = transpose_write_rows_read_cols(res_s3a, perm_p0)
        s3b_trans_vals = transpose_write_rows_read_cols(res_s3b, perm_p0)
        
        txt_s3a_trans = ''.join(chr(97 + v) for v in s3a_trans_vals)
        txt_s3b_trans = ''.join(chr(97 + v) for v in s3b_trans_vals)
        
        # Candidatos individuales y combinados
        for t in [txt_s3a_raw, txt_s3b_raw, txt_s3a_trans, txt_s3b_trans]:
            passphrases_to_test.add(t)
            passphrases_to_test.add(t.upper())
            passphrases_to_test.add(hashlib.sha256(t.encode()).hexdigest())
            passphrases_to_test.add(hashlib.sha256(t.upper().encode()).hexdigest())
        
        # Combinaciones Half + BetterHalf
        comb1 = txt_s3a_trans + txt_s3b_trans
        comb2 = txt_s3a_raw + txt_s3b_raw
        for c in [comb1, comb2]:
            passphrases_to_test.add(c)
            passphrases_to_test.add(hashlib.sha256(c.encode()).hexdigest())

print(f'Total passphrases generadas para evaluar en ct_salphaseion: {len(passphrases_to_test)}')

# 3. ATAQUE AL CANDADO ct_salphaseion.txt CON KDF sha256 y md5
hits = []
hits_secp = []

for pw in passphrases_to_test:
    pw_bytes = pw.encode('utf-8')
    # Chequeo SECP256K1
    if len(pw_bytes) >= 32:
        for off in range(len(pw_bytes) - 31):
            k32 = pw_bytes[off:off+32]
            is_hit, w_name = gsmg_oracle.check_secp256k1_privkey(k32)
            if is_hit:
                hits_secp.append((pw[:32], w_name))
    
    # Chequeo AES contra ct_salphaseion.txt
    salt = salph_ct[8:16]
    payload = salph_ct[16:]
    for md in ['sha256', 'md5']:
        k, iv = gsmg_oracle.openssl_kdf(pw_bytes, salt, md)
        pt = gsmg_oracle.decrypt_aes_cbc(payload, k, iv)
        ev = gsmg_oracle.evaluate_plaintext(pt)
        if ev and ev.get('valido'):
            hits.append(('ct_salphaseion.txt', pw, md, ev))

print(f'Evaluación completada.')
print(f'Hits SECP256K1: {len(hits_secp)}')
print(f'Hits AES Salvación: {len(hits)}')

if hits or hits_secp:
    print('¡¡¡VICTORIA CRIPTOGRÁFICA!!!')
    for h in hits:
        print(f'AES HIT: {h}')
    for s in hits_secp:
        print(f'SECP HIT: {s}')
else:
    print('Resultado: 0 hits en la extensión determinista del flujo VIC.')
