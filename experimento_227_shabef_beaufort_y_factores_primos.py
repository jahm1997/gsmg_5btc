"""
Experimento 227: shabef = SHA256 + Beaufort, Factorización Prima {2,3,5,7} y Decodificación Base 9
GSMG.IO 5 BTC Puzzle
"""
import hashlib
import base64
import math
from Crypto.Cipher import AES

def load_oracle(fn):
    raw = open(f"puzzles/gsmg_5btc/{fn}", "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
}

b64_line1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
raw_line1 = base64.b64decode(b64_line1)
ORACLES["salph_line1"] = (raw_line1[8:16], raw_line1[16:])

def evp(pw: bytes, salt: bytes, md="md5"):
    out = b""; d_i = b""
    while len(out) < 48:
        d_i = hashlib.new(md, d_i + pw + salt).digest()
        out += d_i
    return out[:32], out[32:48]

HEX_CHARS = set(b"0123456789abcdefABCDEF")
BASE58_CHARS = set(b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")

def shannon_entropy(data: bytes) -> float:
    if not data: return 0.0
    counts = [0] * 256
    for b in data: counts[b] += 1
    ent = 0.0
    for c in counts:
        if c > 0:
            p = c / len(data)
            ent -= p * math.log2(p)
    return ent

def check_base58_wif(data: bytes) -> bool:
    if len(data) not in (51, 52): return False
    if not all(c in BASE58_CHARS for c in data): return False
    B58_ALPH = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num = 0
    for char in data.decode("ascii", errors="ignore"):
        num = num * 58 + B58_ALPH.index(char)
    try:
        # Una WIF comprimida (52 chars base58) ocupa 38 bytes, no 37: 0x80 + 32 de clave
        # + 0x01 de marca + 4 de checksum. Con el 37 fijo, to_bytes lanzaba OverflowError
        # y toda WIF comprimida se rechazaba (falso negativo). Corregido 2026-11-10.
        ancho = 38 if len(data) == 52 else 37
        combined = num.to_bytes(ancho, byteorder="big")
        payload, checksum = combined[:-4], combined[-4:]
        h = hashlib.sha256(hashlib.sha256(payload).digest()).digest()
        return h[:4] == checksum
    except Exception:
        return False

HITS = []

def test_pw(pw_bytes: bytes, desc: str = ""):
    if not pw_bytes: return False
    hit_found = False
    for oname, (salt, ct) in ORACLES.items():
        if len(ct) % 16 != 0: continue
        for md in ("md5", "sha256"):
            k, iv = evp(pw_bytes, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
            except Exception:
                continue
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                if not clean: continue
                
                ent = shannon_entropy(clean)
                printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
                ratio = printable / len(clean)
                
                is_hex_64 = (len(clean) == 64 and all(c in HEX_CHARS for c in clean))
                is_wif = check_base58_wif(clean)
                is_keyword = any(kw in clean.lower() for kw in (b"salvation", b"yinyang", b"matrix", b"architect", b"cosmic", b"private key"))
                is_english = (ratio >= 0.70 and ent < 5.2) or is_keyword
                
                if is_hex_64 or is_wif or is_english:
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {oname} ({md})!!! 🎉🎉🎉")
                    print(f"Desc: {desc}")
                    print(f"Key ({len(pw_bytes)}B): {pw_bytes[:60]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}, ent={ent:.2f}): {clean[:120]}")
                    print(f"Plaintext Hex: {clean.hex()[:80]}...")
                    HITS.append((oname, md, desc, pw_bytes, clean))
                    hit_found = True
                    
        # Direct key/iv split if pw_bytes is 32 or 48 bytes
        if len(pw_bytes) >= 32:
            k = pw_bytes[:32]
            iv = pw_bytes[32:48] if len(pw_bytes) >= 48 else bytes(16)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    clean = pt[:-pad]
                    ent = shannon_entropy(clean)
                    printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
                    ratio = printable / len(clean)
                    is_hex_64 = (len(clean) == 64 and all(c in HEX_CHARS for c in clean))
                    is_wif = check_base58_wif(clean)
                    is_keyword = any(kw in clean.lower() for kw in (b"salvation", b"yinyang", b"matrix", b"architect", b"cosmic"))
                    is_english = (ratio >= 0.70 and ent < 5.2) or is_keyword
                    if is_hex_64 or is_wif or is_english:
                        print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO DIRECTO EN {oname} (K/iv)!!! 🎉🎉🎉")
                        print(f"Desc: {desc}")
                        print(f"Plaintext: {clean[:120]}")
                        HITS.append((oname, "direct_k_iv", desc, pw_bytes, clean))
                        hit_found = True
            except Exception:
                pass
                
    return hit_found

# ==========================================
# FUNCIONES CIFRADORES CLÁSICOS
# ==========================================
def beaufort_cipher(text: str, key: str, mode: str = "beaufort") -> str:
    """
    mode:
      - 'beaufort': C = (K - P) % 26
      - 'vigenere': C = (P + K) % 26
      - 'variant' : C = (P - K) % 26
    """
    res = []
    t_clean = [c.upper() for c in text if c.isalpha()]
    k_clean = [c.upper() for c in key if c.isalpha()]
    if not t_clean or not k_clean: return ""
    for i, c in enumerate(t_clean):
        p = ord(c) - ord('A')
        k = ord(k_clean[i % len(k_clean)]) - ord('A')
        if mode == "beaufort":
            c_val = (k - p) % 26
        elif mode == "vigenere":
            c_val = (p + k) % 26
        elif mode == "variant":
            c_val = (p - k) % 26
        res.append(chr(ord('A') + c_val))
    return "".join(res)

def beaufort_hex(hex_str: str, key: str) -> str:
    """Beaufort modulo 16 sobre caracteres hexadecimales."""
    h_clean = hex_str.lower()
    k_hex = hashlib.sha256(key.encode()).hexdigest()
    res = []
    for i, c in enumerate(h_clean):
        if c in "0123456789abcdef":
            v = int(c, 16)
            kv = int(k_hex[i % len(k_hex)], 16)
            c_val = (kv - v) % 16
            res.append(hex(c_val)[2:])
        else:
            res.append(c)
    return "".join(res)

def beaufort_bytes(data: bytes, key: bytes) -> bytes:
    """Beaufort modulo 256 sobre bytes crudos."""
    res = bytearray()
    for i, b in enumerate(data):
        k = key[i % len(key)]
        res.append((k - b) % 256)
    return bytes(res)

def main():
    print("=" * 75)
    print("=== VECTOR 1: shabef = SHA256 + BEAUFORT (COMPUESTOS EN AMBOS ÓRDENES) ===")
    print("=" * 75)
    
    textos_base = [
        "our first hint is your last command",
        "ourfirsthintisyourlastcommand",
        "four first hint is your last command",
        "fourfirsthintisyourlastcommand",
        "thispassword",
        "the flower blossoms through what seems to be a concrete surface",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "the seed is planted",
        "theseedisplanted",
        "gsmg.io/theseedisplanted",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "HASHTHETEXT",
        "hashthetext",
        "lastwordsbeforearchichoice",
        "yourselfselfgoodlucknever",
        "Roses are White but often Red",
        "Yellow has a number and so does Blue",
        "matrixsumlist",
        "6108766549978798108108736759668",
        "anstoo",
        "enter"
    ]
    
    claves_beaufort = [
        "THEMATRIXHASYOU",
        "SALPHASEION",
        "THISPASSWORD",
        "HASHTHETEXT",
        "YINYANG",
        "CAUSALITY",
        "ANSTOO",
        "ENTER",
        "MATRIXSUMLIST",
        "WARNING",
        "LOGIC",
        "6108766549978798108108736759668",
        "51923711131723"
    ]
    
    cands_v1 = []
    
    for t in textos_base:
        for k in claves_beaufort:
            # 1. Orden A: SHA256(Beaufort(T, K))
            for mode in ("beaufort", "vigenere", "variant"):
                ciph = beaufort_cipher(t, k, mode)
                if not ciph: continue
                
                # Probar texto cifrado directo
                cands_v1.append((ciph.encode(), f"{mode}({t[:12]},{k[:8]})"))
                cands_v1.append((ciph.lower().encode(), f"{mode}_low({t[:12]},{k[:8]})"))
                
                # SHA256 de Ciph
                h_ciph = hashlib.sha256(ciph.encode()).hexdigest()
                h_ciph_low = hashlib.sha256(ciph.lower().encode()).hexdigest()
                raw_ciph = hashlib.sha256(ciph.encode()).digest()
                raw_ciph_low = hashlib.sha256(ciph.lower().encode()).digest()
                
                cands_v1.append((h_ciph.encode(), f"sha({mode}({t[:10]},{k[:8]}))"))
                cands_v1.append((h_ciph_low.encode(), f"sha_low({mode}({t[:10]},{k[:8]}))"))
                cands_v1.append((raw_ciph, f"sha_raw({mode}({t[:10]},{k[:8]}))"))
                cands_v1.append((raw_ciph_low, f"sha_raw_low({mode}({t[:10]},{k[:8]}))"))
                
            # 2. Orden B: Beaufort(SHA256(T), K)
            h_orig = hashlib.sha256(t.encode()).hexdigest()
            b_hex = beaufort_hex(h_orig, k)
            cands_v1.append((b_hex.encode(), f"beaufort_hex(sha({t[:12]}),{k[:8]})"))
            cands_v1.append((b_hex.upper().encode(), f"beaufort_hex_upper(sha({t[:12]}),{k[:8]})"))
            
            # Beaufort sobre bytes crudos
            raw_orig = hashlib.sha256(t.encode()).digest()
            k_bytes = k.encode()
            b_bytes = beaufort_bytes(raw_orig, k_bytes)
            cands_v1.append((b_bytes, f"beaufort_bytes(sha_raw({t[:12]}),{k[:8]})"))
            cands_v1.append((b_bytes.hex().encode(), f"beaufort_bytes_hex(sha_raw({t[:12]}),{k[:8]})"))
            
    print(f"Total candidatos generados en Vector 1 (SHA+Beaufort): {len(cands_v1)}")

    print("\n" + "=" * 75)
    print("=== VECTOR 2: FACTORIZACIÓN PRIMA {2,3,5,7} DE DBBI Y FAED ===")
    print("=" * 75)
    
    dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
    faed = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaehdebhhegeghcegadfbdiafgefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggef cbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdffdchcbafgfbhaheagegecafehgcffffcagfhhghbaihidieh hfdeggdgcihggggghadahgigbgecgedfcddggaccdehlicigfbffhggaeidbbeibbeiifdgfdhieeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfa aiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic".replace(" ", "")
    
    def get_prime_details(s, name):
        e2 = e3 = e5 = e7 = 0
        prod = 1
        for c in s:
            d = ord(c) - ord('a') + 1
            prod *= d
            if d == 2: e2 += 1
            elif d == 3: e3 += 1
            elif d == 4: e2 += 2
            elif d == 5: e5 += 1
            elif d == 6: e2 += 1; e3 += 1
            elif d == 7: e7 += 1
            elif d == 8: e2 += 3
            elif d == 9: e3 += 2
        print(f"{name} (longitud {len(s)}):")
        print(f"  Exponentes de primos: 2^{e2} * 3^{e3} * 5^{e5} * 7^{e7}")
        print(f"  Suma de exponentes: {e2 + e3 + e5 + e7}")
        print(f"  Producto total (prod): {len(str(prod))} dígitos")
        print(f"  Prod primeros y últimos dígitos: {str(prod)[:25]}...{str(prod)[-20:]}")
        return e2, e3, e5, e7, prod

    e2_d, e3_d, e5_d, e7_d, prod_dbbi = get_prime_details(dbbi, "dbbi")
    e2_f, e3_f, e5_f, e7_f, prod_faed = get_prime_details(faed, "faed")
    
    cands_v2 = []
    
    # 1. Candidatos derivados del producto total de dbbi
    s_prod_d = str(prod_dbbi)
    cands_v2.append((s_prod_d.encode(), "prod_dbbi_dec"))
    cands_v2.append((hashlib.sha256(s_prod_d.encode()).hexdigest().encode(), "sha256(prod_dbbi_dec)"))
    cands_v2.append((hashlib.sha256(s_prod_d.encode()).digest(), "sha256_raw(prod_dbbi_dec)"))
    
    # Producto sin los 18 ceros finales (dividiendo por 10^18)
    p_no_zeros = prod_dbbi // (10**18)
    s_p_no_zeros = str(p_no_zeros)
    cands_v2.append((s_p_no_zeros.encode(), "prod_dbbi_no_zeros"))
    cands_v2.append((hashlib.sha256(s_p_no_zeros.encode()).hexdigest().encode(), "sha256(prod_dbbi_no_zeros)"))
    
    # Hexadecimales de prod_dbbi
    h_prod_d = hex(prod_dbbi)[2:]
    if len(h_prod_d) % 2 != 0: h_prod_d = "0" + h_prod_d
    cands_v2.append((h_prod_d.encode(), "hex(prod_dbbi)"))
    try:
        b_p_d = bytes.fromhex(h_prod_d)
        cands_v2.append((b_p_d, "bytes(prod_dbbi)"))
        cands_v2.append((hashlib.sha256(b_p_d).hexdigest().encode(), "sha256(bytes(prod_dbbi))"))
    except Exception: pass
    
    # 2. Tuplas de exponentes de dbbi
    exp_strings = [
        f"{e2_d}{e3_d}{e5_d}{e7_d}",
        f"{e2_d},{e3_d},{e5_d},{e7_d}",
        f"{e2_d} {e3_d} {e5_d} {e7_d}",
        f"2^{e2_d}*3^{e3_d}*5^{e5_d}*7^{e7_d}",
        f"2^{e2_d}3^{e3_d}5^{e5_d}7^{e7_d}",
    ]
    for es in exp_strings:
        cands_v2.append((es.encode(), f"exp_str({es[:15]})"))
        cands_v2.append((hashlib.sha256(es.encode()).hexdigest().encode(), f"sha256(exp_str({es[:10]}))"))

    # 3. Factorización de las 9 palabras de dbbi separadas por 'be'
    words = [w for w in dbbi.split('be') if w]
    print(f"\nProductos y caracteres de las 9 palabras de dbbi (separador 'be'):")
    word_prods = []
    for i, w in enumerate(words, 1):
        _, _, _, _, wp = get_prime_details(w, f"  Palabra {i} ({w})")
        word_prods.append(wp)
        
    s_concat_prods = "".join(str(p) for p in word_prods)
    cands_v2.append((s_concat_prods.encode(), "concat_word_prods"))
    cands_v2.append((hashlib.sha256(s_concat_prods.encode()).hexdigest().encode(), "sha256(concat_word_prods)"))
    
    # Prods modulo 256 como bytes
    b_mod256 = bytes([p % 256 for p in word_prods])
    cands_v2.append((b_mod256, "word_prods_mod256"))
    cands_v2.append((hashlib.sha256(b_mod256).hexdigest().encode(), "sha256(word_prods_mod256)"))
    
    # Prods modulo 26 como letras
    s_mod26 = "".join(chr(ord('a') + p % 26) for p in word_prods)
    cands_v2.append((s_mod26.encode(), f"word_prods_mod26({s_mod26})"))
    cands_v2.append((hashlib.sha256(s_mod26.encode()).hexdigest().encode(), f"sha256(word_prods_mod26)"))
    print(f"  Palabras mod 26: {s_mod26}")
    print(f"  Palabras mod 256 hex: {b_mod256.hex()}")

    # 4. Sustitución de compuestos por factores primos básicos en dbbi
    # a->'', b->2, c->3, d->22, e->5, f->23, g->7, h->222, i->33
    prime_map = {
        'a': '', 'b': '2', 'c': '3', 'd': '22',
        'e': '5', 'f': '23', 'g': '7', 'h': '222', 'i': '33'
    }
    dbbi_primes_str = "".join(prime_map[c] for c in dbbi)
    print(f"\ndbbi reescrita con primos básicos (len {len(dbbi_primes_str)}): {dbbi_primes_str[:40]}...")
    cands_v2.append((dbbi_primes_str.encode(), "dbbi_primes_only"))
    cands_v2.append((hashlib.sha256(dbbi_primes_str.encode()).hexdigest().encode(), "sha256(dbbi_primes_only)"))
    cands_v2.append((hashlib.sha256(dbbi_primes_str.encode()).digest(), "sha256_raw(dbbi_primes_only)"))

    # 5. Inclusión en Cosmic Recipe como yellowblueprimes
    # Formula: yellowblueprimes · matrixsumlist · lastwordsbeforearchichoice · yinyang
    # Probando candidatos de yellowblueprimes con componentes conocidos
    msl = "6108766549978798108108736759668"
    lw = "yourselfselfgoodlucknever"
    for ybp in [s_p_no_zeros, exp_strings[0], exp_strings[1], dbbi_primes_str, s_mod26]:
        # Con diferentes separadores o directo
        for sep in ("", " ", "\n"):
            c_cand = f"{ybp}{sep}{msl}{sep}{lw}".encode()
            cands_v2.append((c_cand, f"cosmic_partial({ybp[:10]})"))
            cands_v2.append((hashlib.sha256(c_cand).hexdigest().encode(), f"sha256(cosmic_partial({ybp[:10]}))"))

    print(f"Total candidatos generados en Vector 2 (Primos): {len(cands_v2)}")

    print("\n" + "=" * 75)
    print("=== VECTOR 3: CIFRADOS POLIALFABÉTICOS EN BASE 9 (a..i) ===")
    print("=" * 75)
    
    cands_v3 = []
    keys_mod9 = [
        "THEMATRIXHASYOU", "SALPHASEION", "THISPASSWORD", "MATRIXSUMLIST",
        "CAUSALITY", "YINYANG", "6108766549978798108108736759668", "51923711131723"
    ]
    
    for k in keys_mod9:
        k_nums = []
        for c in k:
            if c.isdigit(): k_nums.append(int(c) % 9)
            elif c.isalpha(): k_nums.append((ord(c.upper()) - ord('A')) % 9)
        if not k_nums: continue
        
        # 1. Beaufort modulo 9: P = (K - C) % 9
        dec_beaufort = []
        for i, c in enumerate(dbbi):
            c_val = ord(c) - ord('a')
            k_val = k_nums[i % len(k_nums)]
            p_val = (k_val - c_val) % 9
            dec_beaufort.append(chr(ord('a') + p_val))
        s_dec_b = "".join(dec_beaufort)
        
        # 2. Vigenere modulo 9: P = (C - K) % 9
        dec_vig = []
        for i, c in enumerate(dbbi):
            c_val = ord(c) - ord('a')
            k_val = k_nums[i % len(k_nums)]
            p_val = (c_val - k_val) % 9
            dec_vig.append(chr(ord('a') + p_val))
        s_dec_v = "".join(dec_vig)
        
        for s_res, lbl in [(s_dec_b, "b9_beaufort"), (s_dec_v, "b9_vig")]:
            cands_v3.append((s_res.encode(), f"{lbl}(dbbi,{k[:8]})"))
            cands_v3.append((hashlib.sha256(s_res.encode()).hexdigest().encode(), f"sha({lbl}(dbbi,{k[:8]}))"))
            
            # Pasar a Base 9 int -> Hex -> ASCII
            try:
                digits9 = "".join(str(ord(c) - ord('a')) for c in s_res)
                n9 = int(digits9, 9)
                h9 = hex(n9)[2:]
                if len(h9) % 2 != 0: h9 = "0" + h9
                b9 = bytes.fromhex(h9)
                cands_v3.append((b9, f"bytes({lbl}(dbbi,{k[:8]}))"))
                cands_v3.append((h9.encode(), f"hex({lbl}(dbbi,{k[:8]}))"))
            except Exception: pass

    print(f"Total candidatos generados en Vector 3 (Base 9): {len(cands_v3)}")

    # Unificación y Ejecución
    todos_candidatos = cands_v1 + cands_v2 + cands_v3
    print("\n" + "=" * 75)
    print(f"TOTAL CANDIDATOS COMBINADOS EN EXPERIMENTO 227: {len(todos_candidatos)}")
    print("--- INICIANDO AUDITORÍA EN TODOS LOS ORÁCULOS ---")
    
    hits_count = 0
    for idx, (pw_bytes, desc) in enumerate(todos_candidatos):
        if test_pw(pw_bytes, desc):
            hits_count += 1
            
    print(f"\nExp 227 finalizado. Total probados: {len(todos_candidatos)}, Hits confirmados: {hits_count}")
    if hits_count == 0:
        print("Ningún candidato cumplió los criterios estrictos (WIF válido, Hex-64 estricto, o Texto legible >70% con baja entropía).")

if __name__ == "__main__":
    main()

