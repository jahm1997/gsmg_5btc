import hashlib, base64, json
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

# El criterio anterior era `clean.startswith(b"5") and len(clean) >= 51`, que acepta
# cualquier plano cuyo primer byte sea '5', 'K' o 'L': 3/256 de falso positivo por
# descifrado con padding valido. El 2026-11-10 marco un plano de 79 B con ratio
# imprimible 0.49, 48 de sus 79 caracteres fuera de base58 y el checksum roto.
# Una WIF de verdad se valida por su checksum base58check, que da 1 en 2^32.
B58_CHARS = b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
B58_INDEX = {c: i for i, c in enumerate(B58_CHARS)}


def es_wif_valida(clean: bytes) -> bool:
    """True solo si `clean` es una clave privada WIF con checksum correcto.

    Comprueba, en este orden: longitud 51-52, alfabeto base58 completo,
    decodificacion a 37 o 38 bytes, byte de version 0x80, marca de comprimida
    0x01 cuando mide 38, y el checksum sha256d de 4 bytes.
    """
    if not isinstance(clean, (bytes, bytearray)):
        return False
    if len(clean) not in (51, 52):
        return False
    if any(c not in B58_INDEX for c in clean):
        return False
    n = 0
    for c in clean:
        n = n * 58 + B58_INDEX[c]
    ancho = 38 if len(clean) == 52 else 37
    try:
        raw = n.to_bytes(ancho, "big")
    except OverflowError:
        return False
    if raw[0] != 0x80:
        return False
    if ancho == 38 and raw[33] != 0x01:
        return False
    cuerpo, chk = raw[:-4], raw[-4:]
    return hashlib.sha256(hashlib.sha256(cuerpo).digest()).digest()[:4] == chk

def test_pw(pw_bytes, desc=""):
    for oname, (salt, ct) in ORACLES.items():
        if len(ct) % 16 != 0: continue
        for md in ("md5", "sha256"):
            k, iv = evp(pw_bytes, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
            except: continue
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                
                # Criterios estrictos de éxito:
                is_hex_64 = (len(clean) == 64 and all(c in HEX_CHARS for c in clean))
                is_pad16_64 = (pad == 16 and len(clean) == 64)
                is_wif = es_wif_valida(clean)
                
                printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
                ratio = printable / max(1, len(clean))
                is_english = (ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" in clean.lower())
                
                if is_hex_64 or is_pad16_64 or is_wif or is_english:
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {oname} ({md})!!! 🎉🎉🎉")
                    print(f"Desc: {desc}")
                    print(f"Key ({len(pw_bytes)}B): {pw_bytes[:60]}")
                    print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                    print(f"Plaintext Hex: {clean.hex()[:60]}...")
                    return True
    return False

candidates = set()

# Datos de SalPhaseIon
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
abba1 = "abbabbababbaaaababbbabaaabbbaabaabbabaababbbbaaaabbbaabbabbbabababbabbababbabbaaabbabaababbbaabbabbbabaa"

print("=================================================================")
print("=== 1. ENMASCARAR DBBI (91) CON ABBA1 (104) — ZEROED OUT ===")
print("=================================================================")
print(f"Len dbbi: {len(dbbi)}, Len abba1: {len(abba1)} (diferencia: {len(abba1)-len(dbbi)})")

# Probar desplazamientos k = 0..13 (104 - 91 = 13)
best_printable = 0.0
best_info = ""

for k in range(len(abba1) - len(dbbi) + 1):
    mask = abba1[k:k+len(dbbi)]
    
    # Modo A: Donde mask=='a' (0), reemplazar por '0'; donde mask=='b' (1), mantener dígito
    digits_A = "".join('0' if mask[i] == 'a' else str(ord(c) - ord('a') + 1) for i, c in enumerate(dbbi))
    nA = int(digits_A)
    hA = hex(nA)[2:]
    if len(hA) % 2 != 0: hA = '0' + hA
    rawA = bytes.fromhex(hA)
    pA = sum(1 for b in rawA if 32 <= b < 127) / len(rawA)
    candidates.add((rawA, f"dbbi_maskA_k{k}_raw"))
    candidates.add((digits_A.encode(), f"dbbi_maskA_k{k}_dig"))
    candidates.add((hashlib.sha256(rawA).hexdigest().encode(), f"sha(dbbi_maskA_k{k})"))
    
    # Modo B: Invertido (donde mask=='b', poner '0'; donde mask=='a', mantener)
    digits_B = "".join('0' if mask[i] == 'b' else str(ord(c) - ord('a') + 1) for i, c in enumerate(dbbi))
    nB = int(digits_B)
    hB = hex(nB)[2:]
    if len(hB) % 2 != 0: hB = '0' + hB
    rawB = bytes.fromhex(hB)
    pB = sum(1 for b in rawB if 32 <= b < 127) / len(rawB)
    candidates.add((rawB, f"dbbi_maskB_k{k}_raw"))
    candidates.add((digits_B.encode(), f"dbbi_maskB_k{k}_dig"))
    candidates.add((hashlib.sha256(rawB).hexdigest().encode(), f"sha(dbbi_maskB_k{k})"))
    
    # Modo C: Eliminación (conservar solo letras donde mask=='b')
    sub_keep_b = "".join(c for i, c in enumerate(dbbi) if mask[i] == 'b')
    sub_dig_b = "".join(str(ord(c) - ord('a') + 1) for c in sub_keep_b)
    try:
        nC = int(sub_dig_b)
        hC = hex(nC)[2:]
        if len(hC) % 2 != 0: hC = '0' + hC
        rawC = bytes.fromhex(hC)
        candidates.add((rawC, f"dbbi_keepB_k{k}_raw"))
        candidates.add((sub_keep_b.encode(), f"dbbi_keepB_k{k}_str"))
    except: pass

    if pA > best_printable:
        best_printable = pA
        best_info = f"k={k} Modo A: ratio={pA:.2f} | ASCII: {bytes(rawA).decode('latin1', 'ignore')[:30]}"
    if pB > best_printable:
        best_printable = pB
        best_info = f"k={k} Modo B: ratio={pB:.2f} | ASCII: {bytes(rawB).decode('latin1', 'ignore')[:30]}"

print(f"Mejor resultado de enmascaramiento con abba1: {best_info}")

print("\n=================================================================")
print("=== 2. PIPES REALES DE TERMINAL LINUX Y VARIANTES SHA256 ===")
print("=================================================================")
core_seeds = [
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    "The flower blossoms through what seems to be a concrete surface",
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "thispassword",
    "this password",
    "enter",
    "anstoo",
    "ans too",
    "theseedisplanted",
    "the seed is planted",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "yourselfselfgoodlucknever",
    "selfgoodlucknever",
    "matrixsumlist",
    "yinyang",
    "846788910557675646467118795886",
    "6108766549978798108108736759668",
    "101010",
    "fefefe",
    "few stable qubits",
]

for s in core_seeds:
    # 1. echo -n "..." | sha256sum (sin newline)
    h_lower = hashlib.sha256(s.encode()).hexdigest()
    h_upper = h_lower.upper()
    
    # 2. echo "..." | sha256sum (con newline \n al final)
    h_nl_lower = hashlib.sha256((s + "\n").encode()).hexdigest()
    h_nl_upper = h_nl_lower.upper()
    
    # Variantes de salida de terminal
    candidates.add((h_lower.encode(), f"sha_lower: {s[:15]}"))
    candidates.add((h_upper.encode(), f"sha_upper: {s[:15]}"))
    candidates.add((h_nl_lower.encode(), f"sha_nl_lower: {s[:15]}"))
    candidates.add((h_nl_upper.encode(), f"sha_nl_upper: {s[:15]}"))
    
    # Salida estándar de sha256sum en Linux: "<hash>  -\n"
    candidates.add((f"{h_lower}  -\n".encode(), f"sha256sum_stdin: {s[:15]}"))
    candidates.add((f"{h_lower}  -".encode(), f"sha256sum_no_nl: {s[:15]}"))
    candidates.add((f"{h_nl_lower}  -\n".encode(), f"sha256sum_nl_stdin: {s[:15]}"))
    
    # Salida de openssl dgst -sha256: "(stdin)= <hash>\n" o "SHA256(stdin)= <hash>\n"
    candidates.add((f"(stdin)= {h_lower}\n".encode(), f"openssl_dgst: {s[:15]}"))
    candidates.add((f"(stdin)= {h_lower}".encode(), f"openssl_dgst_no_nl: {s[:15]}"))
    candidates.add((f"SHA256(stdin)= {h_lower}\n".encode(), f"openssl_dgst2: {s[:15]}"))
    candidates.add((f"SHA256(stdin)= {h_lower}".encode(), f"openssl_dgst2_no_nl: {s[:15]}"))
    
    # Con prefijo 0x:
    candidates.add((f"0x{h_lower}".encode(), f"0x_sha: {s[:15]}"))
    candidates.add((f"0x{h_upper}".encode(), f"0x_sha_up: {s[:15]}"))

print(f"Candidatos generados por terminal Linux: {len(candidates)}")

print("\n=================================================================")
print("=== 3. BLOQUES DE 6 LETRAS DE FAED EN CELDAS COLOREADAS ===")
print("=================================================================")
faed = json.load(open("puzzles/gsmg_5btc/bloques_salphaseion.json"))["faed"]
blocks_6 = [faed[i:i+6] for i in range(0, len(faed), 6)]

# Cargar matriz Génesis en spiral order
# puzzle.png 14x14
# Celdas amarillas (Yellow): índices de espiral 5 y 19 (1-based: 5 y 19)
# Celdas en 1, 4, 21:
special_indices = [1, 4, 5, 19, 21]

for idx in special_indices:
    if idx - 1 < len(blocks_6):
        b = blocks_6[idx - 1]
        print(f"Bloque {idx:02d} (Índice {idx}): {b}")
        candidates.add((b.encode(), f"faed_block_{idx}"))
        candidates.add((hashlib.sha256(b.encode()).hexdigest().encode(), f"sha(faed_block_{idx})"))

# Concatenaciones de bloques especiales:
b_5 = blocks_6[4]  # índice 5 (Amarillo)
b_19 = blocks_6[18] # índice 19 (Amarillo)
b_yellow = b_5 + b_19
print(f"Bloques Amarillos juntos (5 + 19): {b_yellow}")
candidates.add((b_yellow.encode(), "faed_yellow_blocks"))
candidates.add((hashlib.sha256(b_yellow.encode()).hexdigest().encode(), "sha(faed_yellow_blocks)"))

b_1 = blocks_6[0]
b_4 = blocks_6[3]
b_21 = blocks_6[20]
b_door = b_1 + b_4 + b_21
print(f"Bloques Door juntos (1 + 4 + 21): {b_door}")
candidates.add((b_door.encode(), "faed_door_blocks"))
candidates.add((hashlib.sha256(b_door.encode()).hexdigest().encode(), "sha(faed_door_blocks)"))

print(f"\nTotal candidatos en Exp 225: {len(candidates)}")

print("\n--- EJECUTANDO DESCRIPCIÓN Y AUDITORÍA EN TODOS LOS ORÁCULOS ---")
hits = 0
for cand, desc in candidates:
    if test_pw(cand, desc):
        hits += 1
        break

print(f"\nExp 225 finalizado. Total probados: {len(candidates)}, Hits: {hits}")

