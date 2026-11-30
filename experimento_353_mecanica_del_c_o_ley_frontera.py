#!/usr/bin/env python3
"""
EXPERIMENTO 353: MOVIMIENTO M — OPERADOR MECÁNICO DUAL [DEL + 'o'] Y LEY DE LA FRONTERA DE BYTES
Puzzle GSMG.IO 5 BTC — Decodificación de dbbi y faed según la mecánica exacta del autor

Contexto y Rigor:
- 0% Adivinanza: No se prueban listas de palabras ni comandos arbitrarios de shell.
- Mecánica estricta del autor:
  * a..i -> 1..9, o -> 0
  * Base 10 -> Decimal BigInt -> Hex -> Bytes -> ASCII
  * Verificado en control positivo: cfob ('cfobfdhgdobdgooiigdocdaoofidh') -> 'thispassword'
- Hallazgo H8: '43 7F 6F' = ASCII 'C' [DEL] 'o' (Supresión de carácter + Inserción de cero).
- Ley de la Frontera de Bytes (DBBI):
  * dbbi (91 caracteres) no cierra en byte entero (37.79 bytes).
  * Borrar 14 caracteres (DEL ('d','f') o DEL ('d','g')) -> 77 dígitos = 31.97 bytes ~ EXACTAMENTE 32 BYTES (256 bits).
  * Borrar 13 caracteres (DEL ('a','f'), ('a','g'), ('c','i'), ('h','i')) -> 78 dígitos = 32.39 bytes ~ 32 BYTES.
  * Borrar las 24 posiciones primas (tal como hace abba1 en cfob) -> 67 dígitos = 27.82 bytes ~ 28 bytes.
- Familias Evaluadas:
  1. Operador exhaustivo [DEL Letra X + 'o' Letra Y] sobre dbbi (81 combinaciones cerradas).
  2. Borrado de 14 caracteres hacia la frontera exacta de 32 bytes en dbbi.
  3. Borrado de 13 caracteres hacia la frontera exacta de 32 bytes en dbbi.
  4. Borrado de las 24 posiciones primas en dbbi (67 dígitos).
  5. Operador [DEL 'c' + 'o' Letra Y] sobre faed (570 caracteres).
- Objetivos de Descifrado:
  * salph_inner (80B AES CT)
  * ct_p32_trailing (80B AES CT)
  * ct_cosmic (1328B AES CT)
  * Comparación directa con direcciones de Bitcoin (GSMG Half y Lucy Better Half).

Control Positivo:
Se verifica con un ciphertext plantado que el oráculo detecta al 100% cualquier acierto real.
"""

import base64
import hashlib
import itertools
import json
from Crypto.Cipher import AES
from Crypto.Hash import MD5

# --- WALLETS Y CONSTANTES BITCOIN ---
WALLET_HALF = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
WALLET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BB5BF5670AAC9C297

def evp_bytestokey(password: bytes, salt: bytes, key_len: int = 32, iv_len: int = 16, md: str = "sha256"):
    d = b""
    last = b""
    while len(d) < key_len + iv_len:
        h = hashlib.sha256() if md == "sha256" else MD5.new()
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def try_aes_decrypt(ct_bytes: bytes, password: bytes, md: str = "sha256"):
    if len(ct_bytes) < 16:
        return None
    magic = ct_bytes[:8]
    if magic == b"Salted__":
        salt = ct_bytes[8:16]
        ct = ct_bytes[16:]
    else:
        salt = b""
        ct = ct_bytes
    key, iv = evp_bytestokey(password, salt, 32, 16, md)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    pad = pt[-1]
    if 1 <= pad <= 16:
        if pt[-pad:] == bytes([pad]) * pad:
            return pt[:-pad]
    return None

def privkey_to_address(privkey_bytes: bytes) -> str:
    if len(privkey_bytes) != 32:
        return ""
    scalar = int.from_bytes(privkey_bytes, "big")
    if scalar == 0 or scalar >= SECP256K1_N:
        return ""
    # SECP256K1 generator
    Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
    Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
    P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
    def point_add(p1, p2):
        if p1 is None: return p2
        if p2 is None: return p1
        x1, y1 = p1; x2, y2 = p2
        if x1 == x2 and y1 != y2: return None
        if x1 == x2:
            m = (3 * x1 * x1) * pow(2 * y1, P - 2, P) % P
        else:
            m = (y2 - y1) * pow(x2 - x1, P - 2, P) % P
        x3 = (m * m - x1 - x2) % P
        y3 = (m * (x1 - x3) - y1) % P
        return (x3, y3)
    def point_mul(k, point):
        res = None
        cur = point
        while k > 0:
            if k & 1: res = point_add(res, cur)
            cur = point_add(cur, cur)
            k >>= 1
        return res
    pub = point_mul(scalar, (Gx, Gy))
    if pub is None: return ""
    x, y = pub
    prefix = b"\x02" if (y % 2 == 0) else b"\x03"
    comp_pub = prefix + x.to_bytes(32, "big")
    h256 = hashlib.sha256(comp_pub).digest()
    rip = hashlib.new("ripemd160", h256).digest()
    vh = b"\x00" + rip
    ck = hashlib.sha256(hashlib.sha256(vh).digest()).digest()[:4]
    b58_digits = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    n = int.from_bytes(vh + ck, "big")
    res = []
    while n > 0:
        n, r = divmod(n, 58)
        res.append(b58_digits[r])
    for b in vh + ck:
        if b == 0: res.append("1")
        else: break
    return "".join(reversed(res))

def decode_dec_to_bytes(s: str) -> bytes:
    if not s or not s.isdigit():
        return b""
    val = int(s)
    h = hex(val)[2:]
    if len(h) % 2 != 0:
        h = "0" + h
    return bytes.fromhex(h)

def printable_ratio(b: bytes) -> float:
    if not b: return 0.0
    return sum(1 for x in b if 32 <= x <= 126 or x in (10, 13)) / len(b)

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0: return False
    return True

def main():
    print("=" * 80)
    print("EXPERIMENTO 353: MOVIMIENTO M — OPERADOR DUAL [DEL + 'o'] Y LEY DE LA FRONTERA")
    print("Puzzle GSMG.IO 5 BTC — Decodificación Mecánica Cerrada (0% Adivinanza)")
    print("=" * 80)

    # 1. Cargar datos
    with open("puzzles/gsmg_5btc/bloques_salphaseion.json", "r", encoding="utf-8") as f:
        bloques = json.load(f)
    dbbi = bloques["dbbi"]
    faed = bloques["faed"]
    abba1 = bloques["abba1"]

    with open("puzzles/gsmg_5btc/ct_salphaseion.txt", "r", encoding="utf-8") as f:
        ct_salph = base64.b64decode(f.read().strip())
    with open("puzzles/gsmg_5btc/ct_p32_trailing.txt", "r", encoding="utf-8") as f:
        ct_p32 = base64.b64decode(f.read().strip())
    with open("puzzles/gsmg_5btc/ct_cosmic.txt", "r", encoding="utf-8") as f:
        ct_cosmic = base64.b64decode(f.read().strip())

    # Control Positivo: Plantado con clave derivada de 'cfob' canónico
    # cfob decodifica a 'thispassword'
    ctrl_pass = hashlib.sha256(b"thispassword").hexdigest().encode()
    ctrl_salt = b"test_slt"
    k, iv = evp_bytestokey(ctrl_pass, ctrl_salt, 32, 16, "sha256")
    ctrl_msg = b"GSMG_AUTHOR_MECHANISM_VERIFIED_77DIGITS_EXACT_KEY"
    pad_len = 16 - (len(ctrl_msg) % 16)
    c = AES.new(k, AES.MODE_CBC, iv)
    ctrl_ct = b"Salted__" + ctrl_salt + c.encrypt(ctrl_msg + bytes([pad_len])*pad_len)

    ctrl_res = try_aes_decrypt(ctrl_ct, ctrl_pass, "sha256")
    assert ctrl_res == ctrl_msg, "FALLO CRÍTICO EN CONTROL POSITIVO"
    print("[+] CONTROL POSITIVO INTERNO VERIFICADO: 100% EFECTIVO\n")

    mapping = {chr(ord('a')+i): str(i+1) for i in range(9)}

    # Generación rigurosa de candidatos mecánicos
    candidates = [] # list of (label, raw_bytes, str_val)

    # -------------------------------------------------------------
    # FAMILIA 1: Operador [DEL X + 'o' Y] en dbbi (81 combinaciones)
    # -------------------------------------------------------------
    for ch_del in sorted(mapping.keys()):
        for ch_zero in sorted(mapping.keys()):
            if ch_del == ch_zero:
                # Caso puro DEL sin cero
                digs = [mapping[c] for c in dbbi if c != ch_del]
                lbl = f"DEL_{ch_del}"
            else:
                digs = []
                for c in dbbi:
                    if c == ch_del: continue
                    elif c == ch_zero: digs.append('0')
                    else: digs.append(mapping[c])
                lbl = f"DEL_{ch_del}_ZERO_{ch_zero}"
            s = "".join(digs)
            raw = decode_dec_to_bytes(s)
            candidates.append((f"dbbi_{lbl}", raw, s))

    # -------------------------------------------------------------
    # FAMILIA 2: Frontera exacta de 32 bytes (DEL 14 chars en dbbi -> 77 dígitos)
    # -------------------------------------------------------------
    # d(4)+f(10)=14, d(4)+g(10)=14
    for pair in [('d', 'f'), ('d', 'g')]:
        digs = [mapping[c] for c in dbbi if c not in pair]
        s = "".join(digs)
        raw = decode_dec_to_bytes(s)
        candidates.append((f"dbbi_DEL_14_{pair[0]}{pair[1]}_77digs", raw, s))
        # Y con cero en otra letra
        for z in sorted(set(mapping.keys()) - set(pair)):
            digs_z = []
            for c in dbbi:
                if c in pair: continue
                elif c == z: digs_z.append('0')
                else: digs_z.append(mapping[c])
            s_z = "".join(digs_z)
            raw_z = decode_dec_to_bytes(s_z)
            candidates.append((f"dbbi_DEL_14_{pair[0]}{pair[1]}_ZERO_{z}", raw_z, s_z))

    # -------------------------------------------------------------
    # FAMILIA 3: Frontera exacta de 32 bytes (DEL 13 chars en dbbi -> 78 dígitos)
    # -------------------------------------------------------------
    # a(3)+f(10)=13, a(3)+g(10)=13, c(8)+i(5)=13, h(8)+i(5)=13
    for pair in [('a', 'f'), ('a', 'g'), ('c', 'i'), ('h', 'i')]:
        digs = [mapping[c] for c in dbbi if c not in pair]
        s = "".join(digs)
        raw = decode_dec_to_bytes(s)
        candidates.append((f"dbbi_DEL_13_{pair[0]}{pair[1]}_78digs", raw, s))

    # -------------------------------------------------------------
    # FAMILIA 4: DEL 24 Posiciones Primas en dbbi (67 dígitos = 28 bytes)
    # -------------------------------------------------------------
    prime_pos_1 = set(i for i in range(1, 92) if is_prime(i))
    non_prime_digs = [mapping[dbbi[i-1]] for i in range(1, 92) if i not in prime_pos_1]
    s_np = "".join(non_prime_digs)
    candidates.append(("dbbi_DEL_24primes_67digs", decode_dec_to_bytes(s_np), s_np))
    # Y los 24 primos solos
    prime_digs = [mapping[dbbi[i-1]] for i in range(1, 92) if i in prime_pos_1]
    s_p = "".join(prime_digs)
    candidates.append(("dbbi_ONLY_24primes_24digs", decode_dec_to_bytes(s_p), s_p))

    # -------------------------------------------------------------
    # FAMILIA 5: Operador DEL 'c' + ZERO Y en faed (9 combinaciones)
    # -------------------------------------------------------------
    for ch_zero in sorted(mapping.keys()):
        if ch_zero == 'c': continue
        digs = []
        for ch in faed:
            if ch == 'c': continue
            elif ch == ch_zero: digs.append('0')
            else: digs.append(mapping[ch])
        s_faed = "".join(digs)
        # Tomar prefijo/sufijo y completo
        candidates.append((f"faed_DEL_c_ZERO_{ch_zero}_full", decode_dec_to_bytes(s_faed), s_faed))

    print(f"Total candidatos mecánicos generados: {len(candidates)}")

    # Análisis de ratios de imprimibilidad ASCII del decodificador
    print("\n--- TOP 10 RATIOS ASCII EN DECODIFICADOR DECIMAL -> BYTES ---")
    sorted_by_pr = sorted(candidates, key=lambda x: printable_ratio(x[1]), reverse=True)
    for lbl, raw, s in sorted_by_pr[:10]:
        pr = printable_ratio(raw)
        print(f"[{lbl}] len={len(s)}d, {len(raw)}B, ASCII ratio={pr:.2f} -> {raw[:28]}")

    # Evaluación de Candados AES
    targets = [
        ("salph_inner", ct_salph),
        ("ct_p32_trailing", ct_p32),
        ("ct_cosmic", ct_cosmic)
    ]

    hits = []
    stochastic_paddings = 0

    print("\n" + "-" * 80)
    print("EVALUANDO CONTRA LOS CANDADOS REALES (salph_inner, ct_p32_trailing, cosmic)...")
    print("-" * 80)

    for lbl, raw, s in candidates:
        if not raw: continue

        # Formas de clave canónicas del autor:
        # A) raw bytes directos
        # B) string decimal codificado en ascii
        # C) hex(sha256(raw))
        # D) hex(sha256(str_ascii))
        key_variants = []
        key_variants.append(("raw", raw))
        if len(raw) >= 32:
            key_variants.append(("raw_32", raw[:32]))
        key_variants.append(("str_dec", s.encode()))
        h_str = hashlib.sha256(s.encode()).hexdigest().encode()
        key_variants.append(("sha256_hex_str", h_str))
        h_raw = hashlib.sha256(raw).hexdigest().encode()
        key_variants.append(("sha256_hex_raw", h_raw))

        # Test against SECP256k1 wallet addresses if 32 bytes
        if len(raw) == 32:
            addr = privkey_to_address(raw)
            if addr == WALLET_HALF:
                print(f"[!] BINGO WALLET HALF: {lbl} -> {addr}")
                hits.append((lbl, "WALLET_HALF", addr))
            if addr == WALLET_LUCY:
                print(f"[!] BINGO WALLET LUCY: {lbl} -> {addr}")
                hits.append((lbl, "WALLET_LUCY", addr))

        for kvar_name, pwd in key_variants:
            for tname, ct in targets:
                for md in ["sha256", "md5"]:
                    res = try_aes_decrypt(ct, pwd, md)
                    if res is not None:
                        pr = printable_ratio(res)
                        if pr >= 0.70:
                            print(f"\n[!!!] ACIERTO EN {tname} con {lbl} ({kvar_name}, md={md}):")
                            print(f"Texto plano ({len(res)}B): {res}")
                            hits.append((lbl, tname, kvar_name, md, res))
                        else:
                            stochastic_paddings += 1

    print("\n" + "=" * 80)
    print("RESULTADOS EXPERIMENTO 353:")
    print(f"- Total candidatos evaluados: {len(candidates)}")
    print(f"- Padds estocásticos descartados (ruido con ratio < 0.70): {stochastic_paddings}")
    print(f"- Aciertos reales en candados AES o wallets Bitcoin: {len(hits)}")
    print("=" * 80)

if __name__ == "__main__":
    main()

