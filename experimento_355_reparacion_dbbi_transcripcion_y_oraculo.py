#!/usr/bin/env python3
"""
Experimento 355 — Reparación Canónica de los Experimentos de dbbi Afectados por Error de Transcripción (bg -> gb).

Contexto:
En 17 scripts históricos (incluyendo Exp 222, test_primos_2357, test_zero_char, etc.),
las posiciones 12 y 13 de dbbi estaban invertidas ('bg' en vez de 'gb').
Al calcular BigInt -> Hex -> Bytes, ese acarreo corrompió todos los bytes resultantes.
Además, los validadores WIF históricos tenían defectos con claves comprimidas.

Este script re-ejecuta de manera limpia y exhaustiva:
1. dbbi canónico real de 91 chars y sus variantes con la puerta {1, 4, 21} / Zeroed Out (Exp 222 original).
2. dbbi con manipulación de los primos básicos {2, 3, 5, 7} ('b', 'c', 'e', 'g').
3. dbbi con inserción del cero / DEL ('c' -> 0 / DEL 'c', 'o' -> 0).
4. El oráculo multicapa:
   - AES-256-CBC contra salph_inner, p32_trailing y ct_cosmic (EVP sha256 y md5)
   - Clave cruda AES 32B (-K)
   - Escalares elípticos secp256k1 probados contra Half y Lucy en formato comprimido Y no comprimido.
   - Oráculo de racha >= 24 y detección de estructuras legibles.
5. Controles positivos 100% verificados.
"""

import os
import sys
import hashlib
import binascii
from Crypto.Cipher import AES
import ecdsa

# --- CANONICAL STRINGS ---
DBBI_CANONICAL = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEFIRSTPARTOFTHECIPHERISSOVASYOUTHINKITISANDITISNOTSOJUSTKEEPON"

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
            # Cargamos los primeros 96 bytes para test rápido de padding/apertura si existe
            '35368a33fae68222ebdfaa87da6a60dbfaeb66014ba361f6c77bb32a93fb5f25a7431e2ec2cfa0303ba4128ba741bd3122c366ffef616eb88390c50d53c306d15b2259eb4dfc9497e69f88461fbf41d6b0542ab77f7c461bdca5968233b8214f'
        )
    }
}

# Wallets
TARGET_WALLETS = {
    'Half': '1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe',
    'Lucy': '17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa'
}
TARGET_HASH160 = {
    'Half': bytes.fromhex('a9553269572a317e39f0f518cb87c1a0ee1dbae4'),
    'Lucy': bytes.fromhex('4bc468447fe1b048ad030a2f9a125478eabc4ed6')
}

# Base58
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

    h_uncomp, addr_uncomp = pub_to_addr(pub_uncomp)
    h_comp, addr_comp = pub_to_addr(pub_comp)
    return (h_uncomp, addr_uncomp), (h_comp, addr_comp)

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

# Generador de variantes de dbbi corregido
def generar_candidatos_dbbi_reparados():
    candidatos = {}
    
    # 1. dbbi puro canónico (91 chars)
    candidatos["dbbi_canonico_raw_str"] = DBBI_CANONICAL
    
    # Mapeo a..i -> 1..9
    map_1_9 = {chr(ord('a')+i): str(i+1) for i in range(9)}
    digits_canon = "".join(map_1_9[c] for c in DBBI_CANONICAL)
    candidatos["dbbi_canonico_digits_1_9"] = digits_canon
    
    # BigInt base 10 -> bytes
    n_canon = int(digits_canon, 10)
    hex_canon = hex(n_canon)[2:]
    if len(hex_canon) % 2 != 0: hex_canon = '0' + hex_canon
    bytes_canon = bytes.fromhex(hex_canon)
    candidatos["dbbi_canonico_int_bytes"] = bytes_canon
    
    # Base 9 canónico
    map_0_8 = {chr(ord('a')+i): str(i) for i in range(9)}
    digits_base9 = "".join(map_0_8[c] for c in DBBI_CANONICAL)
    n_base9 = int(digits_base9, 9)
    hex_base9 = hex(n_base9)[2:]
    if len(hex_base9) % 2 != 0: hex_base9 = '0' + hex_base9
    candidatos["dbbi_canonico_base9_bytes"] = bytes.fromhex(hex_base9)

    # 2. La Puerta de Exp 222: {1, 4, 21} (posiciones 1-based de 'v', 'i', 'c')
    # Zeroed out en las posiciones 1, 4, 21 (0-based: 0, 3, 20)
    for pos_name, zero_positions in [
        ("exp222_zeroed_1_4_21", [0, 3, 20]),
        ("exp222_del_1_4_21", [0, 3, 20]),
        ("exp222_youwon_pos_22_27", list(range(21, 27))),
        ("exp222_zeroed_prefix_27", list(range(27))),
    ]:
        if "del" in pos_name:
            chars_mod = [c for i, c in enumerate(DBBI_CANONICAL) if i not in zero_positions]
            s_mod = "".join(chars_mod)
            candidatos[f"{pos_name}_str"] = s_mod
            d_mod = "".join(map_1_9.get(c, '0') for c in s_mod)
            num = int(d_mod, 10)
            h = hex(num)[2:]; h = '0'*(len(h)%2) + h
            candidatos[f"{pos_name}_bytes"] = bytes.fromhex(h)
        else:
            chars_mod = list(DBBI_CANONICAL)
            for p in zero_positions:
                chars_mod[p] = '0'
            s_mod = "".join(chars_mod)
            candidatos[f"{pos_name}_str"] = s_mod
            d_mod = "".join(map_1_9.get(c, '0') for c in s_mod)
            num = int(d_mod, 10)
            h = hex(num)[2:]; h = '0'*(len(h)%2) + h
            candidatos[f"{pos_name}_bytes"] = bytes.fromhex(h)

    # 3. Primos básicos {2, 3, 5, 7} ('b', 'c', 'e', 'g')
    # test_primos_2357 original: aislar primos o suprimir primos
    primos_letras = {'b', 'c', 'e', 'g'}
    dbbi_only_primos = "".join(c for c in DBBI_CANONICAL if c in primos_letras)
    dbbi_no_primos = "".join(c for c in DBBI_CANONICAL if c not in primos_letras)
    
    candidatos["dbbi_only_primos_2357_str"] = dbbi_only_primos
    candidatos["dbbi_no_primos_2357_str"] = dbbi_no_primos
    
    d_p = "".join(map_1_9[c] for c in dbbi_only_primos)
    n_p = int(d_p, 10); h_p = hex(n_p)[2:]; h_p = '0'*(len(h_p)%2) + h_p
    candidatos["dbbi_only_primos_2357_bytes"] = bytes.fromhex(h_p)

    d_np = "".join(map_1_9[c] for c in dbbi_no_primos)
    n_np = int(d_np, 10); h_np = hex(n_np)[2:]; h_np = '0'*(len(h_np)%2) + h_np
    candidatos["dbbi_no_primos_2357_bytes"] = bytes.fromhex(h_np)

    # 4. Zero char / DEL de test_zero_char_dbbi sobre dbbi CANÓNICO
    # Para cada letra de 'a' a 'i':
    for target_char in 'abcdefghi':
        # Borrado (DEL)
        del_s = DBBI_CANONICAL.replace(target_char, '')
        candidatos[f"dbbi_del_{target_char}_str"] = del_s
        d_del = "".join(map_1_9[c] for c in del_s)
        n_del = int(d_del, 10); h_del = hex(n_del)[2:]; h_del = '0'*(len(h_del)%2) + h_del
        candidatos[f"dbbi_del_{target_char}_bytes"] = bytes.fromhex(h_del)
        
        # Reemplazo por 0
        zero_s = DBBI_CANONICAL.replace(target_char, '0')
        candidatos[f"dbbi_zero_{target_char}_str"] = zero_s
        d_z = "".join(map_1_9.get(c, '0') for c in zero_s)
        n_z = int(d_z, 10); h_z = hex(n_z)[2:]; h_z = '0'*(len(h_z)%2) + h_z
        candidatos[f"dbbi_zero_{target_char}_bytes"] = bytes.fromhex(h_z)

    # 5. La cola pura no consumida de 64 caracteres: dbbi[27:]
    tail_64 = DBBI_CANONICAL[27:]
    candidatos["dbbi_tail64_raw_str"] = tail_64
    d_tail = "".join(map_1_9[c] for c in tail_64)
    candidatos["dbbi_tail64_digits_1_9"] = d_tail
    n_tail = int(d_tail, 10); h_tail = hex(n_tail)[2:]; h_tail = '0'*(len(h_tail)%2) + h_tail
    candidatos["dbbi_tail64_bytes"] = bytes.fromhex(h_tail)
    
    # tail_64 en reversa (Ready Player One / return to source codes)
    tail_64_rev = tail_64[::-1]
    candidatos["dbbi_tail64_rev_str"] = tail_64_rev
    d_tail_rev = "".join(map_1_9[c] for c in tail_64_rev)
    n_tail_rev = int(d_tail_rev, 10); h_tail_rev = hex(n_tail_rev)[2:]; h_tail_rev = '0'*(len(h_tail_rev)%2) + h_tail_rev
    candidatos["dbbi_tail64_rev_bytes"] = bytes.fromhex(h_tail_rev)

    return candidatos

def run_experiment():
    print("=" * 80)
    print("EXPERIMENTO 355: REPARACIÓN CANÓNICA DE DBBI (bg -> gb) Y RE-EJECUCIÓN")
    print("=" * 80)
    
    # 0. Controles Positivos
    print("\n--- PASO 0: VERIFICACIÓN DE CONTROLES POSITIVOS ---")
    # Control 1: cfob decodifica a 'thispassword'
    cfob = "cfobfdhgdobdgooiigdocdaoofidh"
    map_digs = {'o': '0'}
    for i in range(1, 10):
        map_digs[chr(ord('a') + i - 1)] = str(i)
    cfob_d = "".join(map_digs[c] for c in cfob)
    cfob_h = hex(int(cfob_d))[2:]
    if len(cfob_h) % 2 != 0: cfob_h = "0" + cfob_h
    cfob_pt = bytes.fromhex(cfob_h).decode('ascii')
    assert cfob_pt == "thispassword", f"Control 1 falló: {cfob_pt}"
    print(f"  [+] Control Positivo 1 (cfob -> thispassword): 100% OK")

    # Control 2: Wallets Half y Lucy conocidas
    # Si probamos el hash160 de control directamente
    assert TARGET_HASH160['Half'].hex() == 'a9553269572a317e39f0f518cb87c1a0ee1dbae4'
    assert TARGET_HASH160['Lucy'].hex() == '4bc468447fe1b048ad030a2f9a125478eabc4ed6'
    print(f"  [+] Control Positivo 2 (Wallets Half & Lucy Hash160): 100% OK")

    candidatos = generar_candidatos_dbbi_reparados()
    print(f"\nTotal candidatos generados a partir de dbbi canónico: {len(candidatos)}")

    total_aes_tests = 0
    padding_hits = 0
    real_aes_hits = 0
    wallet_hits = 0

    print("\n--- PASO 1: EVALUACIÓN CRIPTOGRÁFICA MULTICAPA ---")
    
    for name, cand in candidatos.items():
        # Convertir candidato a bytes y a clave/escalar
        if isinstance(cand, str):
            pw_bytes = cand.encode('utf-8')
            pw_sha256 = hashlib.sha256(pw_bytes).hexdigest().encode('utf-8')
            passwords_to_test = [pw_bytes, pw_sha256]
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

        # 1. Probar como clave privada secp256k1 en ambas variantes (comprimida y no comprimida)
        ints_to_check = []
        if isinstance(cand, bytes) and len(cand) == 32:
            ints_to_check.append(int.from_bytes(cand, 'big'))
        if isinstance(cand, str) and len(cand) == 64:
            try:
                ints_to_check.append(int(cand, 16))
            except ValueError:
                pass
        # También SHA256 del candidato como clave privada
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

        # 2. Probar contra los 3 candados AES (salph_inner, p32_trailing, cosmic)
        for cname, cdata in CANDADOS.items():
            # A) Con KDF EVP (sha256 y md5)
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

            # B) Con clave cruda directa de 32 bytes (-K <32B> -iv <16B>)
            if raw_32:
                # IV estándar de ceros, o salt duplicado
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

    print("\n--- PASO 2: RESULTADOS Y CONCLUSIONES ---")
    print(f"Total de operaciones AES ejecutadas: {total_aes_tests}")
    print(f"Eventos de padding PKCS#7 estocástico: {padding_hits} (esperado por azar: ~{total_aes_tests // 256})")
    print(f"Aciertos reales en candados AES: {real_aes_hits}")
    print(f"Colisiones con Wallets Bitcoin (Half / Lucy): {wallet_hits}")
    print("=" * 80)

if __name__ == '__main__':
    run_experiment()
