# -*- coding: utf-8 -*-
"""
Experimento 123: Movida 2 - La Modulación Exacta de 'POINT TO YIN'
Fundamento Matemático y Criptográfico:
1. 'faed' (100% VIC) manda: 'POINT TO YIN'.
2. La partición canónica de los 18 supervivientes de 'dbbi' (tras DEL 127):
   - YIN (12 Azules supervivientes):
     * Letras: 'bbaebhhffcci'
     * Valores SalPhaseIon: [1, 1, 0, 5, 1, 13, 13, 7, 7, 2, 2, 17] -> Suma = 69
     * Primos: [2, 5, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83] -> Suma = 461
     * Puntero Azul: 82 (apunta a g=11 / celda #FEFEFE)
   - YANG (6 Amarillos supervivientes):
     * Letras: 'bgfcea'
     * Valores SalPhaseIon: [1, 11, 7, 2, 5, 0] -> Suma = 26
     * Primos: [11, 29, 47, 61, 67, 89] -> Suma = 304
     * Puntero Amarillo: 45
   - Total supervivientes: 69 + 26 = 95. Con los discordantes (32), 95 + 32 = 127 (DEL).
   - Primos totales: 461 + 304 = 765 = 45 * 17.

Probamos sistemáticamente:
A. Directo contra salph_inner (80 bytes) y p32_trailing (80 bytes).
B. Conectando con thispassword y enter (\n).
C. Como candidato exacto a yinyang en la Receta Cósmica contra ct_cosmic.txt.
"""

import base64
import hashlib
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc")

def load_oracle(fname):
    txt = (BASE_DIR / fname).read_text().strip()
    raw = base64.b64decode(txt)
    return raw[8:16], raw[16:]

salt_salph, ct_salph = load_oracle("ct_salphaseion.txt")
salt_p32, ct_p32 = load_oracle("ct_p32_trailing.txt")
salt_cosmic, ct_cosmic = load_oracle("ct_cosmic.txt")

def evp_md5(pwd_bytes: bytes, salt: bytes):
    d = b""; prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pwd_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pwd_bytes: bytes, salt: bytes):
    d1 = hashlib.sha256(pwd_bytes + salt).digest()
    d2 = hashlib.sha256(d1 + pwd_bytes + salt).digest()
    return d1, d2[:16]

# Vocabulario canónico de YIN y YANG
yin_strings = [
    "bbaebhhffcci",
    "69",
    "461",
    "82",
    "yin", "Yin", "YIN",
    "point to yin", "POINT TO YIN", "pointtoyin", "POINTTOYIN",
    "poitoyin", "POITOYIN",
    "bbaebhhffcci69",
    "82bbaebhhffcci",
]

yang_strings = [
    "bgfcea",
    "26",
    "304",
    "45",
    "yang", "Yang", "YANG",
    "bgfcea26",
    "45bgfcea",
]

yinyang_combos = [
    # Cadenas combinadas
    "bbaebhhffccibgfcea",
    "bgfceabbaebhhffcci",
    "6926", "2669",
    "461304", "304461",
    "8245", "4582",
    "69 26", "26 69",
    "461 304", "304 461",
    "82 45", "45 82",
    "yinyang", "yin yang", "YinYang", "YIN YANG", "YINYANG",
    "yingyang", "ying yang", "YingYang", "YING YANG", "YINGYANG",
    "salvation", "Salvation", "SALVATION",
    # Modulados con punteros
    "82 45 69 26",
    "82:45", "45:82",
    # Modulados con thispassword y enter
    "thispassword bbaebhhffcci",
    "thispassword:bbaebhhffcci",
    "bbaebhhffcci\n",
    "thispassword\nbbaebhhffcci",
]

print(f"Total variantes YIN/YANG generadas: {len(yin_strings) + len(yang_strings) + len(yinyang_combos)}")

# Test 1: Batería sobre salph_inner y p32_trailing
hits_salph = []
all_cands = set(yin_strings + yang_strings + yinyang_combos)

for cand in list(all_cands):
    all_cands.add(cand.lower())
    all_cands.add(cand.upper())
    all_cands.add(f"thispassword{cand}")
    all_cands.add(f"{cand}thispassword")

print(f"Total pruebas expandidas sobre salph_inner: {len(all_cands)}")

for pwd_str in all_cands:
    pwd_bytes = pwd_str.encode("utf-8", errors="ignore")
    h_sha256_hex = hashlib.sha256(pwd_bytes).hexdigest().encode("ascii")
    h_sha256_raw = hashlib.sha256(pwd_bytes).digest()

    for m_name, k_bytes in [("raw", pwd_bytes), ("hex", h_sha256_hex), ("bin", h_sha256_raw)]:
        for kdf_name, kdf_fn in [("sha256", evp_sha256), ("md5", evp_md5)]:
            # Probar salph_inner
            k, iv = kdf_fn(k_bytes, salt_salph)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_salph)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                pr = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13)) / len(clean)
                if pr >= 0.60:
                    hits_salph.append(("salph_inner", pwd_str, m_name, kdf_name, pr, clean))
                    print(f"\n[!!! HIT SALPH_INNER !!!] pr={pr:.2f} | kdf={kdf_name} | mode={m_name}")
                    print(f"  Clave: '{pwd_str}' -> Plaintext: {clean}")

            # Probar p32_trailing
            k, iv = kdf_fn(k_bytes, salt_p32)
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_p32)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                clean = pt[:-pad]
                pr = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13)) / len(clean)
                if pr >= 0.60:
                    hits_salph.append(("p32_trailing", pwd_str, m_name, kdf_name, pr, clean))
                    print(f"\n[!!! HIT P32_TRAILING !!!] pr={pr:.2f} | kdf={kdf_name} | mode={m_name}")
                    print(f"  Clave: '{pwd_str}' -> Plaintext: {clean}")

print(f"Hits en salph_inner / p32_trailing: {len(hits_salph)}")

# Test 2: Batería Cósmica Directa contra ct_cosmic.txt
# yellowblueprimes . matrixsumlist . lastwordsbeforearchichoice . yinyang
t1_list = ["51923711131723", "2476", "100", "yellowblueprimes"]
t2_list = ["6108766549978798108108736759668", "101", "matrixsumlist"]
t3_list = ["ciao bella o", "ciaobellao", "theone", "lastwordsbeforearchichoice"]
t4_list = ["bbaebhhffcci", "bgfceabbaebhhffcci", "bbaebhhffccibgfcea", "69", "26", "82", "45", "yinyang", "point to yin", "salvation"]

cosmic_hits = []
total_cosmic = 0

for t1 in t1_list:
    for t2 in t2_list:
        for t3 in t3_list:
            for t4 in t4_list:
                for sep in ["", " ", ".", "\n"]:
                    pw = f"{t1}{sep}{t2}{sep}{t3}{sep}{t4}"
                    pwd_b = pw.encode("utf-8")
                    h_hex = hashlib.sha256(pwd_b).hexdigest().encode("ascii")
                    
                    for m_name, k_bytes in [("hex", h_hex), ("raw", pwd_b)]:
                        for kdf_name, kdf_fn in [("sha256", evp_sha256), ("md5", evp_md5)]:
                            total_cosmic += 1
                            k, iv = kdf_fn(k_bytes, salt_cosmic)
                            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_cosmic)
                            pad = pt[-1]
                            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                                clean = pt[:-pad]
                                pr = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13)) / len(clean)
                                if pr >= 0.60 or clean.startswith(b"5") or clean.startswith(b"K") or clean.startswith(b"L"):
                                    cosmic_hits.append((pw, m_name, kdf_name, pr, clean))
                                    print(f"\n[!!! HIT COSMIC !!!] pr={pr:.2f} | kdf={kdf_name} | mode={m_name}")
                                    print(f"  Clave: '{pw}'")
                                    print(f"  Plaintext ({len(clean)}B): {clean[:80]}")

print(f"\nTotal pruebas cósmicas evaluadas: {total_cosmic}")
print(f"Hits en ct_cosmic: {len(cosmic_hits)}")

