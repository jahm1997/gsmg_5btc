#!/usr/bin/env python3
"""
Experimento 356 — Movimiento P: Exploración de tail_64 (dbbi[27:]), Inversión en Reversa y Prime Basics.

Hipótesis:
1. dbbi[:27] fue consumido por 'VIC' y 'youwon'. Lo que queda sin consumir es tail_64 (64 caracteres a..i).
2. Según el monólogo del Arquitecto:
   "The function of the 'you' is now to return to the source codes,
    allowing a temporary dissemination of the code you hopefully carry,
    reinserting the prime basics..."
3. Evaluar tail_64 en reversa (Ready Player One / H8 / reverse stream) y forward:
   - Separación y re-inserción de prime basics (b,c,e,g -> 2,3,5,7 frente a a,d,f,h,i -> 1,4,6,8,9).
   - Longitud 64 como 32 bytes (64 nibbles mod 16 o base 9/10/16).
   - Longitud 64 reducida con DEL 'c' (6 c's) o alineada a 63 chars como agda.
4. Oráculo calibrado contra salph_inner, p32_trailing, cosmic y Wallets Half/Lucy.
"""

import hashlib
import binascii
from Crypto.Cipher import AES
import ecdsa

DBBI_CANONICAL = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
TAIL_64 = DBBI_CANONICAL[27:]
assert len(TAIL_64) == 64

# Candados AES
CANDADOS = {
    'salph_inner': {
        'salt': bytes.fromhex('3ab585348552415d'),
        'ct': bytes.fromhex('8705f013d80921008779953bf68bcfcb2f08575027582b6bca501bca264decd210e3beac94f066b1d44c8cb5f98884d623258ffb4e8c1482ef3b4be289e6eb2d1f435fb0800c73295fc3bbca0c93a0cb')
    },
    'p32_trailing': {
        'salt': bytes.fromhex('b45a5e3d827593ca'),
        'ct': bytes.fromhex('9efd1e4c7d0d0f5ee66b537c35e69e4695079a0b12bc88eb62d8816f5686be6cfb16e4313fa48c26f0eb5e8d8ee29bc1e5f8f822184a45050f22f77c3a078027a00f22ea891041c2c2f688e146eb493f')
    },
    'cosmic': {
        'salt': bytes.fromhex('2d3f6fe06dc950e6'),
        'ct': binascii.unhexlify(
            '35368a33fae68222ebdfaa87da6a60dbfaeb66014ba361f6c77bb32a93fb5f25a7431e2ec2cfa0303ba4128ba741bd3122c366ffef616eb88390c50d53c306d15b2259eb4dfc9497e69f88461fbf41d6b0542ab77f7c461bdca5968233b8214f'
        )
    }
}

TARGET_HASH160 = {
    'Half': bytes.fromhex('a9553269572a317e39f0f518cb87c1a0ee1dbae4'),
    'Lucy': bytes.fromhex('4bc468447fe1b048ad030a2f9a125478eabc4ed6')
}

B58_CHARS = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
def b58encode(b: bytes) -> str:
    n = int.from_bytes(b, 'big')
    res = []
    while n > 0:
        n, r = divmod(n, 58)
        res.append(B58_CHARS[r])
    pad = 0
    for byte in b:
        if byte == 0: pad += 1
        else: break
    return (B58_CHARS[0] * pad) + ''.join(reversed(res))

def privkey_to_addresses(priv_int: int):
    if not (1 <= priv_int < 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141):
        return None, None
    sk = ecdsa.SigningKey.from_secret_exponent(priv_int, curve=ecdsa.SECP256k1)
    vk = sk.verifying_key
    pub_uncomp = b'\x04' + vk.to_string()
    pub_comp = (b'\x02' if vk.to_string()[-1] % 2 == 0 else b'\x03') + vk.to_string()[:32]
    
    def pub_to_addr(pub):
        h = hashlib.new('ripemd160', hashlib.sha256(pub).digest()).digest()
        vh = b'\x00' + h
        cs = hashlib.sha256(hashlib.sha256(vh).digest()).digest()[:4]
        return h, b58encode(vh + cs)

    return pub_to_addr(pub_uncomp), pub_to_addr(pub_comp)

def evp_bytes_to_key(password: bytes, salt: bytes, key_len=32, iv_len=16, md='sha256'):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i:
            h.update(d_i)
        h.update(password)
        h.update(salt)
        d_i = h.digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def max_printable_streak(b: bytes) -> int:
    cur = 0
    mx = 0
    for byte in b:
        if 32 <= byte <= 126 or byte in (9, 10, 13):
            cur += 1
            if cur > mx: mx = cur
        else:
            cur = 0
    return mx

def test_aes_candado(candado_name, key, iv, raw_candado):
    try:
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = cipher.decrypt(raw_candado['ct'])
        pad_len = pt[-1]
        if 1 <= pad_len <= 16 and pt[-pad_len:] == bytes([pad_len]) * pad_len:
            clean = pt[:-pad_len]
            streak = max_printable_streak(clean)
            return True, streak, clean
    except Exception:
        pass
    return False, 0, b''

def generar_variantes_tail64():
    candidatos = {}
    
    map_1_9 = {chr(ord('a')+i): str(i+1) for i in range(9)}
    map_0_8 = {chr(ord('a')+i): str(i) for i in range(9)}
    map_mod16 = {chr(ord('a')+i): hex(i)[2:] for i in range(9)} # a=0..i=8
    
    # 1. Directo y Reversa
    for direction, s in [('fwd', TAIL_64), ('rev', TAIL_64[::-1])]:
        candidatos[f"tail64_{direction}_str"] = s
        
        # Base 10 (a=1..i=9)
        d10 = "".join(map_1_9[c] for c in s)
        candidatos[f"tail64_{direction}_d10"] = d10
        n10 = int(d10, 10)
        h10 = hex(n10)[2:]; h10 = '0'*(len(h10)%2) + h10
        candidatos[f"tail64_{direction}_d10_bytes"] = bytes.fromhex(h10)
        
        # Base 9 (a=0..i=8)
        d9 = "".join(map_0_8[c] for c in s)
        n9 = int(d9, 9)
        h9 = hex(n9)[2:]; h9 = '0'*(len(h9)%2) + h9
        candidatos[f"tail64_{direction}_b9_bytes"] = bytes.fromhex(h9)

        # Interpretado como 64 nibbles hex directos (mod 16)
        # a=0..i=8
        hex_64_direct = "".join(map_mod16[c] for c in s)
        candidatos[f"tail64_{direction}_nibbles_64"] = hex_64_direct
        candidatos[f"tail64_{direction}_nibbles_bytes"] = bytes.fromhex(hex_64_direct)

        # a=1..i=9 como nibbles hex
        hex_64_1_9 = "".join(map_1_9[c] for c in s)
        candidatos[f"tail64_{direction}_nibbles_1_9"] = hex_64_1_9
        candidatos[f"tail64_{direction}_nibbles_1_9_bytes"] = bytes.fromhex(hex_64_1_9)

    # 2. "Reinserting the prime basics"
    # Prime basics: {2, 3, 5, 7} = {'b', 'c', 'e', 'g'}
    # No primes: {1, 4, 6, 8, 9} = {'a', 'd', 'f', 'h', 'i'}
    primos_set = {'b', 'c', 'e', 'g'}
    
    # A) Diseminación: separar corriente prima y corriente no prima
    primes_only = "".join(c for c in TAIL_64 if c in primos_set)
    non_primes_only = "".join(c for c in TAIL_64 if c not in primos_set)
    
    for name, s in [('primes_only_43', primes_only), ('non_primes_only_21', non_primes_only)]:
        candidatos[f"tail64_{name}_str"] = s
        d = "".join(map_1_9[c] for c in s)
        n = int(d, 10); h = hex(n)[2:]; h = '0'*(len(h)%2) + h
        candidatos[f"tail64_{name}_bytes"] = bytes.fromhex(h)
        
        # En reversa
        s_rev = s[::-1]
        candidatos[f"tail64_{name}_rev_str"] = s_rev
        d_rev = "".join(map_1_9[c] for c in s_rev)
        n_rev = int(d_rev, 10); h_rev = hex(n_rev)[2:]; h_rev = '0'*(len(h_rev)%2) + h_rev
        candidatos[f"tail64_{name}_rev_bytes"] = bytes.fromhex(h_rev)

    # B) Re-inserción: sustitución de los primos básicos por sus valores canónicos (2,3,5,7)
    # y los no primos por 0
    reinsert_prime = "".join(map_1_9[c] if c in primos_set else '0' for c in TAIL_64)
    candidatos["tail64_reinsert_primes_str"] = reinsert_prime
    n_rp = int(reinsert_prime, 10); h_rp = hex(n_rp)[2:]; h_rp = '0'*(len(h_rp)%2) + h_rp
    candidatos["tail64_reinsert_primes_bytes"] = bytes.fromhex(h_rp)

    # C) Y a la inversa: no-primos conservados, primos a 0
    reinsert_non_prime = "".join('0' if c in primos_set else map_1_9[c] for c in TAIL_64)
    candidatos["tail64_reinsert_non_primes_str"] = reinsert_non_prime
    n_rnp = int(reinsert_non_prime, 10); h_rnp = hex(n_rnp)[2:]; h_rnp = '0'*(len(h_rnp)%2) + h_rnp
    candidatos["tail64_reinsert_non_primes_bytes"] = bytes.fromhex(h_rnp)

    # 3. Alineación con agda (63 caracteres) mediante DEL 'c'
    # 'c' aparece 6 veces en tail_64 (posiciones 26, 31, 32, 33, 43, 47)
    c_indices = [i for i, c in enumerate(TAIL_64) if c == 'c']
    for idx in c_indices:
        s63 = TAIL_64[:idx] + TAIL_64[idx+1:]
        candidatos[f"tail64_del_c_pos{idx}_str"] = s63
        d63 = "".join(map_1_9[c] for c in s63)
        n63 = int(d63, 10); h63 = hex(n63)[2:]; h63 = '0'*(len(h63)%2) + h63
        candidatos[f"tail64_del_c_pos{idx}_bytes"] = bytes.fromhex(h63)
        
        # En reversa
        s63_rev = s63[::-1]
        candidatos[f"tail64_del_c_pos{idx}_rev_str"] = s63_rev
        d63_rev = "".join(map_1_9[c] for c in s63_rev)
        n63_rev = int(d63_rev, 10); h63_rev = hex(n63_rev)[2:]; h63_rev = '0'*(len(h63_rev)%2) + h63_rev
        candidatos[f"tail64_del_c_pos{idx}_rev_bytes"] = bytes.fromhex(h63_rev)

    return candidatos

def run_experiment():
    print("=" * 80)
    print("EXPERIMENTO 356: TAIL_64 (dbbi[27:]), INVERSIÓN READY PLAYER ONE Y PRIME BASICS")
    print("=" * 80)
    
    # Controles Positivos
    # Formula 2: agda -> lastwordsbeforearchichoice
    agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
    map_digs = {'o': '0'}
    for i in range(1, 10): map_digs[chr(ord('a') + i - 1)] = str(i)
    agda_d = "".join(map_digs[c] for c in agda)
    agda_h = hex(int(agda_d))[2:]
    if len(agda_h)%2: agda_h = '0' + agda_h
    agda_pt = bytes.fromhex(agda_h).decode('ascii')
    assert agda_pt == "lastwordsbeforearchichoice"
    print(f"  [+] Control Positivo (agda -> lastwordsbeforearchichoice): 100% OK")
    
    candidatos = generar_variantes_tail64()
    print(f"Total candidatos de tail_64 generados: {len(candidatos)}")

    total_aes_tests = 0
    padding_hits = 0
    real_aes_hits = 0
    wallet_hits = 0

    print("\n--- EVALUACIÓN CRIPTOGRÁFICA MULTICAPA ---")

    for name, cand in candidatos.items():
        if isinstance(cand, str):
            pw_bytes = cand.encode('utf-8')
            passwords_to_test = [pw_bytes, hashlib.sha256(pw_bytes).hexdigest().encode('utf-8')]
            raw_32 = None
            if len(cand) == 64:
                try:
                    raw_32 = bytes.fromhex(cand)
                except ValueError:
                    pass
        elif isinstance(cand, bytes):
            pw_bytes = cand
            passwords_to_test = [pw_bytes, hashlib.sha256(pw_bytes).hexdigest().encode('utf-8'), cand.hex().encode('utf-8')]
            raw_32 = cand[:32] if len(cand) >= 32 else None
        else:
            continue

        # 1. Clave privada secp256k1 contra wallets Half y Lucy
        ints_to_check = []
        if isinstance(cand, bytes) and len(cand) == 32:
            ints_to_check.append(int.from_bytes(cand, 'big'))
        if isinstance(cand, str) and len(cand) == 64:
            try:
                ints_to_check.append(int(cand, 16))
            except ValueError:
                pass
        ints_to_check.append(int.from_bytes(hashlib.sha256(pw_bytes).digest(), 'big'))

        for p_int in ints_to_check:
            res = privkey_to_addresses(p_int)
            if res:
                (h_uncomp, addr_uncomp), (h_comp, addr_comp) = res
                for target_name, target_h160 in TARGET_HASH160.items():
                    if h_uncomp == target_h160 or h_comp == target_h160:
                        wallet_hits += 1
                        print(f"\n[🚨 WALLET HIT DIRECTO! 🚨] {name} coincide con {target_name}!")
                        print(f"PrivKey Int: {p_int}")

        # 2. Candados AES
        for cname, cdata in CANDADOS.items():
            # KDF EVP
            for pw in passwords_to_test:
                for md in ['sha256', 'md5']:
                    key, iv = evp_bytes_to_key(pw, cdata['salt'], key_len=32, iv_len=16, md=md)
                    total_aes_tests += 1
                    ok, streak, pt = test_aes_candado(cname, key, iv, cdata)
                    if ok:
                        padding_hits += 1
                        if streak >= 24 or b'gsmg' in pt.lower() or b'bitcoin' in pt.lower() or b'private' in pt.lower():
                            real_aes_hits += 1
                            print(f"\n[🚨 AES HIT EN CANDADO {cname}! 🚨]")
                            print(f"Candidato: {name} (KDF {md})")
                            print(f"Plaintext (streak {streak}): {pt[:64]}")

            # Clave cruda de 32B (-K <32B>)
            if raw_32:
                for iv_cand in [b'\x00' * 16, cdata['salt'] * 2]:
                    total_aes_tests += 1
                    ok, streak, pt = test_aes_candado(cname, raw_32, iv_cand, cdata)
                    if ok:
                        padding_hits += 1
                        if streak >= 24:
                            real_aes_hits += 1
                            print(f"\n[🚨 AES RAW HIT EN CANDADO {cname}! 🚨]")
                            print(f"Candidato: {name}")
                            print(f"Plaintext: {pt[:64]}")

    print("\n--- RESULTADOS EXPERIMENTO 356 ---")
    print(f"Total de operaciones AES ejecutadas: {total_aes_tests}")
    print(f"Eventos de padding PKCS#7 estocástico: {padding_hits} (esperado por azar: ~{total_aes_tests // 256})")
    print(f"Aciertos reales en candados AES: {real_aes_hits}")
    print(f"Colisiones con Wallets Bitcoin (Half / Lucy): {wallet_hits}")
    print("=" * 80)

if __name__ == '__main__':
    run_experiment()

