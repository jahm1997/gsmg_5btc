"""
Experimento 226: Aritmética Exacta de 91 Dígitos y Evaluación Exhaustiva de First Hints
GSMG.IO 5 BTC Puzzle
"""
import hashlib
import base64
import math
from Crypto.Cipher import AES

# Oráculos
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
    # Validate Base58Check
    B58_ALPH = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num = 0
    for char in data.decode("ascii", errors="ignore"):
        num = num * 58 + B58_ALPH.index(char)
    # Una WIF comprimida (52 chars base58) ocupa 38 bytes, no 37: 0x80 + 32 de clave
    # + 0x01 de marca + 4 de checksum. Con el 37 fijo, to_bytes lanzaba OverflowError
    # y toda WIF comprimida se rechazaba (falso negativo). Corregido 2026-11-10.
    ancho = 38 if len(data) == 52 else 37
    combined = num.to_bytes(ancho, byteorder="big")
    payload, checksum = combined[:-4], combined[-4:]
    h = hashlib.sha256(hashlib.sha256(payload).digest()).digest()
    return h[:4] == checksum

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

def main():
    print("=" * 70)
    print("=== BLOQUE 1: LA ARITMÉTICA EXACTA DE 91 DÍGITOS ===")
    print("=" * 70)
    
    # 1. Definición de los enteros de SalPhaseIon
    agda_digits = "174161018595377387932283725836301293648834223172419022725145445"
    cfob_digits = "36026487402470099740341006948"
    dbbi_str = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
    
    # Mapeo estándar a=1..i=9
    map_1_9 = {chr(ord('a') + i): str(i + 1) for i in range(9)}
    dbbi_digits_1_9 = "".join(map_1_9[c] for c in dbbi_str)
    
    # Mapeo alternativo a=0..i=8
    map_0_8 = {chr(ord('a') + i): str(i) for i in range(9)}
    dbbi_digits_0_8 = "".join(map_0_8[c] for c in dbbi_str)
    
    n_agda = int(agda_digits)
    n_cfob = int(cfob_digits)
    n_dbbi = int(dbbi_digits_1_9)
    n_dbbi0 = int(dbbi_digits_0_8)
    
    prod = n_agda * n_cfob
    
    print(f"N_agda (lastwordsbeforearchichoice): {len(agda_digits)} dígitos")
    print(f"  {n_agda}")
    print(f"N_cfob (thispassword): {len(cfob_digits)} dígitos")
    print(f"  {n_cfob}")
    print(f"N_prod = N_agda * N_cfob: {len(str(prod))} dígitos")
    print(f"  {prod}")
    print(f"N_dbbi (a=1..i=9): {len(str(n_dbbi))} dígitos")
    print(f"  {n_dbbi}")
    print(f"N_dbbi0 (a=0..i=8): {len(str(n_dbbi0))} dígitos")
    print(f"  {n_dbbi0}")
    
    # Operaciones exactas
    diff_abs = abs(n_dbbi - prod)
    diff_signed = n_dbbi - prod
    xor_val = n_dbbi ^ prod
    sum_val = n_dbbi + prod
    q_agda, r_agda = divmod(n_dbbi, n_agda)
    q_cfob, r_cfob = divmod(n_dbbi, n_cfob)
    
    print("\n--- RESULTADOS DE OPERACIONES DE 91 DÍGITOS ---")
    print(f"1. |N_dbbi - N_prod| ({len(str(diff_abs))}d): {diff_abs}")
    print(f"2. N_dbbi - N_prod: {diff_signed}")
    print(f"3. N_dbbi ^ N_prod ({len(str(xor_val))}d): {xor_val}")
    print(f"4. N_dbbi + N_prod ({len(str(sum_val))}d): {sum_val}")
    print(f"5. divmod(N_dbbi, N_agda):")
    print(f"   Cociente  ({len(str(q_agda))}d): {q_agda}")
    print(f"   Residuo   ({len(str(r_agda))}d): {r_agda}")
    print(f"6. divmod(N_dbbi, N_cfob):")
    print(f"   Cociente  ({len(str(q_cfob))}d): {q_cfob}")
    print(f"   Residuo   ({len(str(r_cfob))}d): {r_cfob}")
    
    # También con n_dbbi0
    diff_abs0 = abs(n_dbbi0 - prod)
    xor_val0 = n_dbbi0 ^ prod
    q_agda0, r_agda0 = divmod(n_dbbi0, n_agda)
    q_cfob0, r_cfob0 = divmod(n_dbbi0, n_cfob)
    
    # También con el entero de yourselfselfgoodlucknever
    n_yourself = int("yourselfselfgoodlucknever".encode().hex(), 16)
    prod_yourself = n_yourself * n_cfob
    diff_yourself = abs(n_dbbi - prod_yourself)
    xor_yourself = n_dbbi ^ prod_yourself
    
    # Pruebas con Octal en dbbi (separado por 'i')
    print("\n--- ANÁLISIS OCTAL DE DBBI (SEPARADO POR 'i') ---")
    parts_i = dbbi_str.split("i")
    print(f"dbbi dividido por 'i': {len(parts_i)} fragmentos:")
    for idx, p in enumerate(parts_i):
        print(f"  Frag {idx+1} (len {len(p)}): {p}")
        
    # Recolectar candidatos del Bloque 1
    candidatos_b1 = []
    
    def agregar_entero(val, name):
        s_dec = str(val)
        candidatos_b1.append((s_dec.encode(), f"{name}_dec"))
        candidatos_b1.append((hashlib.sha256(s_dec.encode()).hexdigest().encode(), f"sha256({name}_dec)"))
        candidatos_b1.append((hashlib.sha256(s_dec.encode()).digest(), f"sha256_raw({name}_dec)"))
        
        # Hexadecimal
        h = hex(val)[2:]
        if len(h) % 2 != 0: h = "0" + h
        candidatos_b1.append((h.encode(), f"{name}_hex_str"))
        candidatos_b1.append((hashlib.sha256(h.encode()).hexdigest().encode(), f"sha256({name}_hex_str)"))
        try:
            b = bytes.fromhex(h)
            candidatos_b1.append((b, f"{name}_raw_bytes"))
            candidatos_b1.append((hashlib.sha256(b).hexdigest().encode(), f"sha256({name}_raw_bytes)"))
            candidatos_b1.append((hashlib.sha256(b).digest(), f"sha256_raw({name}_raw_bytes)"))
        except Exception:
            pass
            
    agregar_entero(diff_abs, "abs_diff_dbbi_prod")
    agregar_entero(xor_val, "xor_dbbi_prod")
    agregar_entero(sum_val, "sum_dbbi_prod")
    agregar_entero(q_agda, "q_dbbi_div_agda")
    agregar_entero(r_agda, "r_dbbi_mod_agda")
    agregar_entero(q_cfob, "q_dbbi_div_cfob")
    agregar_entero(r_cfob, "r_dbbi_mod_cfob")
    
    agregar_entero(diff_abs0, "abs_diff_dbbi0_prod")
    agregar_entero(xor_val0, "xor_dbbi0_prod")
    agregar_entero(q_agda0, "q_dbbi0_div_agda")
    agregar_entero(r_agda0, "r_dbbi0_mod_agda")
    agregar_entero(q_cfob0, "q_dbbi0_div_cfob")
    agregar_entero(r_cfob0, "r_dbbi0_mod_cfob")
    
    agregar_entero(diff_yourself, "abs_diff_dbbi_prod_yourself")
    agregar_entero(xor_yourself, "xor_dbbi_prod_yourself")
    
    # Octal candidates
    dbbi_no_i = dbbi_str.replace("i", "")
    # Asumir a=0..h=7
    oct_digits = "".join(str(ord(c) - ord('a')) for c in dbbi_no_i)
    try:
        n_oct = int(oct_digits, 8)
        agregar_entero(n_oct, "dbbi_octal_a0h7")
    except Exception:
        pass
        
    # Asumir a=1..h=8 e i=0
    map_i0 = {chr(ord('a') + i): str(i + 1) for i in range(8)}
    map_i0['i'] = '0'
    oct_digits_i0 = "".join(map_i0[c] for c in dbbi_str)
    try:
        n_oct_i0 = int(oct_digits_i0, 8)
        agregar_entero(n_oct_i0, "dbbi_octal_a1h8_i0")
    except Exception:
        pass
        
    # Bytes chunking 3 octal digits
    for base_shift, label in [(0, "a0"), (-1, "a1")]:
        oct_chunks_bytes = []
        for i in range(0, len(oct_digits) - 2, 3):
            val = int(oct_digits[i:i+3], 8)
            oct_chunks_bytes.append(val % 256)
        b_oct = bytes(oct_chunks_bytes)
        candidatos_b1.append((b_oct, f"dbbi_octal_3chunks_{label}"))
        candidatos_b1.append((hashlib.sha256(b_oct).hexdigest().encode(), f"sha256(dbbi_octal_3chunks_{label})"))

    print(f"\nTotal candidatos generados en Bloque 1: {len(candidatos_b1)}")
    
    print("\n" + "=" * 70)
    print("=== BLOQUE 2: EXTRACCIÓN Y EVALUACIÓN DE FIRST HINTS ===")
    print("=" * 70)
    
    first_hints = [
        # Fase 1: The Warning / Logic
        "the flower blossoms through what seems to be a concrete surface",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "The flower blossoms through what seems to be a concrete surface",
        "The flower blossoms through what seems to be a concrete surface.",
        "the flower blossoms through what seems to be a concrete surface.",
        "the seed is planted",
        "theseedisplanted",
        "The seed is planted",
        "gsmg.io/theseedisplanted",
        "http://gsmg.io/theseedisplanted",
        "https://gsmg.io/theseedisplanted",
        "the warning",
        "thewarning",
        "The Warning",
        "The warning",
        "Can you dig it?",
        "canyoudigit",
        "Can you dig it",
        "roses are white but often red",
        "rosesarered",
        "Roses are White but often Red",
        "Roses are White but often Red.",
        "Yellow has a number and so does Blue",
        "Yellow has a number and so does Blue.",
        "yellow has a number and so does blue",
        "Go back to the first puzzle piece without further ado",
        "Go back to the first puzzle piece without further ado.",
        "Hush hush",
        "Hush hush.",
        "hush hush",
        "hushhush",
        
        # Pistas de SalPhaseIon
        "matrixsumlist",
        "6108766549978798108108736759668",
        "dbbi",
        "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe",
        "faed",
        "lastwordsbeforearchichoice",
        "yourselfselfgoodlucknever",
        "yourself self good luck never",
        "thispassword",
        "our first hint is your last command",
        "ourfirsthintisyourlastcommand",
        "four first hint is your last command",
        "fourfirsthintisyourlastcommand",
        "our first hint",
        "ourfirsthint",
        "your last command",
        "yourlastcommand",
        
        # Fase 2 / 3
        "choice is an illusion",
        "choiceisanillusion",
        "causality",
        "Causality",
        "jacquefresco",
        "giveitjustonesecond",
        "heisenbergsuncertaintyprinciple",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        
        # Fase 0
        "gsmg.io/puzzle",
        "gsmg.io",
        "puzzle",
    ]
    
    candidatos_b2 = []
    
    for h in first_hints:
        hb = h.encode("utf-8")
        h_sha = hashlib.sha256(hb).hexdigest()
        h_sha_raw = hashlib.sha256(hb).digest()
        h_sha_double = hashlib.sha256(hashlib.sha256(hb).digest()).hexdigest()
        
        # 1. Directo sin sha
        candidatos_b2.append((hb, f"direct: {h[:30]}"))
        
        # 2. sha256 hex en minúsculas (el estándar de todas las fases)
        candidatos_b2.append((h_sha.encode(), f"sha_lower: {h[:30]}"))
        
        # 3. sha256 hex en mayúsculas
        candidatos_b2.append((h_sha.upper().encode(), f"sha_upper: {h[:30]}"))
        
        # 4. sha256 raw bytes (32 bytes)
        candidatos_b2.append((h_sha_raw, f"sha_raw: {h[:30]}"))
        
        # 5. sha256 doble hex
        candidatos_b2.append((h_sha_double.encode(), f"sha_double: {h[:30]}"))
        
        # 6. Con salto de línea \n (estilo echo "hint" | sha256sum)
        hb_nl = h.encode("utf-8") + b"\n"
        h_sha_nl = hashlib.sha256(hb_nl).hexdigest()
        candidatos_b2.append((h_sha_nl.encode(), f"sha_nl: {h[:30]}"))
        
        # 7. Con prefijo "thispassword" o concatenado
        candidatos_b2.append((f"thispassword{h_sha}".encode(), f"thispassword+sha: {h[:20]}"))
        candidatos_b2.append((hashlib.sha256(f"thispassword{h}".encode()).hexdigest().encode(), f"sha(thispassword+hint): {h[:20]}"))
        
        # 8. Hash codificado con encode_cfob
        h_int = int(h_sha, 16)
        s_int = str(h_int)
        map_cfob = {"0": "o"}
        for i in range(1, 10): map_cfob[str(i)] = chr(ord('a') + i - 1)
        cfob_encoded = "".join(map_cfob[c] for c in s_int)
        candidatos_b2.append((cfob_encoded.encode(), f"cfob(sha({h[:15]}))"))

    print(f"Total frases base en Bloque 2: {len(first_hints)}")
    print(f"Total variantes generadas en Bloque 2: {len(candidatos_b2)}")
    
    # Unificar y probar
    todos_candidatos = candidatos_b1 + candidatos_b2
    print(f"\nTOTAL CANDIDATOS COMBINADOS EN EXPERIMENTO 226: {len(todos_candidatos)}")
    print("--- INICIANDO AUDITORÍA EN TODOS LOS ORÁCULOS ---")
    
    hits_count = 0
    for idx, (pw_bytes, desc) in enumerate(todos_candidatos):
        if test_pw(pw_bytes, desc):
            hits_count += 1
            
    print(f"\nExp 226 finalizado. Total probados: {len(todos_candidatos)}, Hits confirmados: {hits_count}")
    if hits_count == 0:
        print("Ningún candidato cumplió los criterios estrictos (WIF válido, Hex-64 estricto, o Texto legible >70% con baja entropía).")

if __name__ == "__main__":
    main()

