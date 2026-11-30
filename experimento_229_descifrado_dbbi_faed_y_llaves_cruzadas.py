"""
Experimento 229: Descifrado Cruzado de dbbi y faed con Claves Hermanas de SalPhaseIon
GSMG.IO 5 BTC Puzzle
"""
import hashlib
import base64
import math
import re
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
                    
        # Direct key/iv split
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

# Datos de SalPhaseIon
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

with open("puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md", "r", encoding="utf-8", errors="ignore") as f:
    wt_text = f.read()
m_faed = re.search(r"f\s+a\s+e\s+d.+?z\s+a\s+g\s+d", wt_text)
faed = m_faed.group(0)[:-7].replace(" ", "").replace("\n", "")

def cfob_decode_attempt(text_ai: str, label: str):
    """Convierte texto en a..i (1..9) -> int -> hex -> bytes."""
    map_d = {chr(ord('a') + i): str(i + 1) for i in range(9)}
    digs = "".join(map_d[c] for c in text_ai if c in map_d)
    if not digs: return None, None
    try:
        n = int(digs)
        h = hex(n)[2:]
        if len(h) % 2 != 0: h = "0" + h
        b = bytes.fromhex(h)
        printable = sum(1 for x in b if 32 <= x < 127)
        ratio = printable / len(b)
        ent = shannon_entropy(b)
        if ratio >= 0.60 and ent < 5.5:
            print(f"  [POSIBLE TEXTO ASCII en {label}] ratio={ratio:.2f}, ent={ent:.2f}: {b[:50]}")
        return h, b
    except Exception:
        return None, None

def main():
    print("=" * 75)
    print("=== VECTOR 1: DESCIFRADO DE DBBI (91 LETRAS) CON CLAVES HERMANAS ===")
    print("=" * 75)
    
    claves = [
        ("thispassword", "THISPASSWORD"),
        ("matrixsumlist", "MATRIXSUMLIST"),
        ("msl_nums", "6108766549978798108108736759668"),
        ("lastwords", "LASTWORDSBEFOREARCHICHOICE"),
        ("yourself", "YOURSELFSELFGOODLUCKNEVER"),
        ("thematrix", "THEMATRIXHASYOU"),
        ("salphaseion", "SALPHASEION"),
        ("yellowblueprimes", "YELLOWBLUEPRIMES"),
        ("ybp_nums", "51923711131723"),
        ("causality", "CAUSALITY"),
    ]
    
    cands_v1 = []
    
    for kname, kstr in claves:
        # 1. Modulo 9 (alfabeto a..i = 0..8)
        k_nums9 = []
        for c in kstr:
            if c.isdigit(): k_nums9.append(int(c) % 9)
            elif c.isalpha(): k_nums9.append((ord(c.upper()) - ord('A')) % 9)
            
        if k_nums9:
            # Beaufort: P = (K - C) % 9
            dec_b9 = "".join(chr(ord('a') + (k_nums9[i % len(k_nums9)] - (ord(c) - ord('a'))) % 9) for i, c in enumerate(dbbi))
            # Vigenere: P = (C - K) % 9
            dec_v9 = "".join(chr(ord('a') + ((ord(c) - ord('a')) - k_nums9[i % len(k_nums9)]) % 9) for i, c in enumerate(dbbi))
            # Variant: P = (C + K) % 9
            dec_p9 = "".join(chr(ord('a') + ((ord(c) - ord('a')) + k_nums9[i % len(k_nums9)]) % 9) for i, c in enumerate(dbbi))
            
            for s_dec, mode in [(dec_b9, "beaufort9"), (dec_v9, "vigenere9"), (dec_p9, "variant9")]:
                h_val, b_val = cfob_decode_attempt(s_dec, f"dbbi_{kname}_{mode}")
                cands_v1.append((s_dec.encode(), f"dbbi_{kname}_{mode}"))
                cands_v1.append((hashlib.sha256(s_dec.encode()).hexdigest().encode(), f"sha(dbbi_{kname}_{mode})"))
                if h_val:
                    cands_v1.append((h_val.encode(), f"hex(dbbi_{kname}_{mode})"))
                    cands_v1.append((b_val, f"bytes(dbbi_{kname}_{mode})"))
                    cands_v1.append((hashlib.sha256(b_val).hexdigest().encode(), f"sha_b(dbbi_{kname}_{mode})"))

        # 2. Modulo 26 (alfabeto completo A-Z)
        k_clean26 = [c.upper() for c in kstr if c.isalpha()]
        if k_clean26:
            dec_b26 = "".join(chr(ord('A') + (ord(k_clean26[i % len(k_clean26)]) - ord('A') - (ord(c) - ord('a'))) % 26) for i, c in enumerate(dbbi))
            dec_v26 = "".join(chr(ord('A') + ((ord(c) - ord('a')) - (ord(k_clean26[i % len(k_clean26)]) - ord('A'))) % 26) for i, c in enumerate(dbbi))
            for s_dec, mode in [(dec_b26, "beaufort26"), (dec_v26, "vigenere26")]:
                cands_v1.append((s_dec.encode(), f"dbbi_{kname}_{mode}"))
                cands_v1.append((s_dec.lower().encode(), f"dbbi_{kname}_{mode}_low"))
                cands_v1.append((hashlib.sha256(s_dec.encode()).hexdigest().encode(), f"sha(dbbi_{kname}_{mode})"))
                cands_v1.append((hashlib.sha256(s_dec.lower().encode()).hexdigest().encode(), f"sha_low(dbbi_{kname}_{mode})"))

    print(f"Total candidatos Vector 1 (dbbi descifrado): {len(cands_v1)}")

    print("\n" + "=" * 75)
    print("=== VECTOR 2: DESCIFRADO DE FAED (570 LETRAS CERTIFICADAS) ===")
    print("=" * 75)
    
    cands_v2 = []
    
    # faed está inmediatamente arriba de agda (lastwordsbeforearchichoice)
    claves_faed = [
        ("lastwords", "LASTWORDSBEFOREARCHICHOICE"),
        ("yourself", "YOURSELFSELFGOODLUCKNEVER"),
        ("thispassword", "THISPASSWORD"),
        ("matrixsumlist", "MATRIXSUMLIST"),
        ("yinyang", "YINYANG"),
        ("cosmicduality", "COSMICDUALITY"),
        ("flowerblossoms", "THEFLOWERBLOSSOMSTHROUGHWHEATSEEMSTOBEACONCRETESURFACE"),
    ]
    
    for kname, kstr in claves_faed:
        k_nums9 = []
        for c in kstr:
            if c.isdigit(): k_nums9.append(int(c) % 9)
            elif c.isalpha(): k_nums9.append((ord(c.upper()) - ord('A')) % 9)
            
        if k_nums9:
            dec_b9 = "".join(chr(ord('a') + (k_nums9[i % len(k_nums9)] - (ord(c) - ord('a'))) % 9) for i, c in enumerate(faed))
            dec_v9 = "".join(chr(ord('a') + ((ord(c) - ord('a')) - k_nums9[i % len(k_nums9)]) % 9) for i, c in enumerate(faed))
            
            for s_dec, mode in [(dec_b9, "beaufort9"), (dec_v9, "vigenere9")]:
                h_val, b_val = cfob_decode_attempt(s_dec, f"faed_{kname}_{mode}")
                cands_v2.append((s_dec.encode(), f"faed_{kname}_{mode}"))
                cands_v2.append((hashlib.sha256(s_dec.encode()).hexdigest().encode(), f"sha(faed_{kname}_{mode})"))
                if h_val:
                    cands_v2.append((h_val.encode(), f"hex(faed_{kname}_{mode})"))
                    cands_v2.append((b_val, f"bytes(faed_{kname}_{mode})"))
                    cands_v2.append((hashlib.sha256(b_val).hexdigest().encode(), f"sha_b(faed_{kname}_{mode})"))

    print(f"Total candidatos Vector 2 (faed descifrado): {len(cands_v2)}")

    print("\n" + "=" * 75)
    print("=== VECTOR 3: COMBINACIONES CRUZADAS DE SALPHASEION PARA SALPH_INNER ===")
    print("=" * 75)
    
    # En SalPhaseIon:
    # Bloque 1: matrixsumlist (6108766549978798108108736759668)
    # Bloque 2: lastwordsbeforearchichoice (yourselfselfgoodlucknever)
    # Bloque 3: thispassword
    # Bloque 4: shabef our first hint is your last command
    
    cands_v3 = []
    
    items = {
        "msl_name": "matrixsumlist",
        "msl_val": "6108766549978798108108736759668",
        "lw_name": "lastwordsbeforearchichoice",
        "lw_val": "yourselfselfgoodlucknever",
        "tp_name": "thispassword",
        "cmd_raw": "our first hint is your last command",
        "cmd_four": "four first hint is your last command",
        "cmd_clean": "ourfirsthintisyourlastcommand",
        "cmd_four_clean": "fourfirsthintisyourlastcommand",
        "first_hint_val": "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "theseed": "theseedisplanted",
        "hashthetext": "HASHTHETEXT",
        "genesis_hash": "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    }
    
    def agregar_cand(pw_str, desc):
        b = pw_str.encode()
        cands_v3.append((b, desc))
        h_sha = hashlib.sha256(b).hexdigest().encode()
        cands_v3.append((h_sha, f"sha({desc})"))
        cands_v3.append((hashlib.sha256(b).digest(), f"sha_raw({desc})"))
        cands_v3.append((h_sha.upper(), f"sha_upper({desc})"))
        
    # Pares directos
    for k1 in ["tp_name", "msl_name", "msl_val", "lw_name", "lw_val"]:
        for k2 in ["cmd_raw", "cmd_clean", "cmd_four", "cmd_four_clean", "first_hint_val", "theseed", "hashthetext", "genesis_hash"]:
            v1 = items[k1]
            v2 = items[k2]
            agregar_cand(f"{v1}{v2}", f"{k1}+{k2}")
            agregar_cand(f"{v1} {v2}", f"{k1}+sp+{k2}")
            agregar_cand(f"{v1}:{v2}", f"{k1}:{k2}")
            agregar_cand(f"{v2}{v1}", f"{k2}+{k1}")
            
    # Hash(v1) + Hash(v2)
    for k1 in ["tp_name", "msl_val", "first_hint_val"]:
        for k2 in ["genesis_hash", "hashthetext", "cmd_clean"]:
            h1 = hashlib.sha256(items[k1].encode()).hexdigest()
            h2 = hashlib.sha256(items[k2].encode()).hexdigest()
            agregar_cand(f"{h1}{h2}", f"sha({k1})+sha({k2})")
            agregar_cand(f"{h1}:{h2}", f"sha({k1}):sha({k2})")
            # XOR de 32 bytes hashes
            b1 = hashlib.sha256(items[k1].encode()).digest()
            b2 = hashlib.sha256(items[k2].encode()).digest()
            xor_b = bytes(x ^ y for x, y in zip(b1, b2))
            cands_v3.append((xor_b, f"xor(sha_raw({k1}),sha_raw({k2}))"))
            cands_v3.append((xor_b.hex().encode(), f"hex(xor_sha({k1},{k2}))"))

    print(f"Total candidatos Vector 3 (Combinaciones cruzadas SalPhaseIon): {len(cands_v3)}")

    # ==========================================
    # EJECUCIÓN CONJUNTA
    # ==========================================
    todos = cands_v1 + cands_v2 + cands_v3
    print("\n" + "=" * 75)
    print(f"TOTAL CANDIDATOS COMBINADOS EN EXPERIMENTO 229: {len(todos)}")
    print("--- INICIANDO AUDITORÍA EN TODOS LOS ORÁCULOS ---")
    
    hits = 0
    for idx, (pw, desc) in enumerate(todos):
        if test_pw(pw, desc):
            hits += 1
            
    print(f"\nExp 229 finalizado. Total probados: {len(todos)}, Hits confirmados: {hits}")
    if hits == 0:
        print("Ningún candidato cumplió los criterios estrictos (WIF válido, Hex-64 estricto, o Texto legible >70% con baja entropía).")

if __name__ == "__main__":
    main()

