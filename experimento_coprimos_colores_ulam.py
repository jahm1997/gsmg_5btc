# -*- coding: utf-8 -*-
"""
Experimento 2: Numeros Coprimos (Euler Totient / GCD), Valores Hex de Colores
y Espiral de Ulam (7x7 = 49, 14x14 = 196, 11x11 = 121) sobre dbbi, faed y Genesis.
Prueba sistematica contra los 4 blobs AES autenticos.
"""
import hashlib
import math
import re
import urllib.request
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")

# 1. Buscar referencias hex de colores en la documentacion y descargar puzzle.png si no existe
puzzle_png = BASE_DIR / "puzzle.png"
if not puzzle_png.exists():
    for url in [
        "https://hosterjackagv.github.io/gsmg-5btc-puzzle/assets/walkthrough/puzzle.png",
        "https://raw.githubusercontent.com/HosterjackAGV/gsmg-5btc-puzzle/main/assets/walkthrough/puzzle.png",
        "https://raw.githubusercontent.com/HosterjackAGV/gsmg-5btc-puzzle/gh-pages/assets/walkthrough/puzzle.png",
    ]:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=8).read()
            if data[:8] == b"\x89PNG\r\n\x1a\n":
                puzzle_png.write_bytes(data)
                print(f"[+] puzzle.png descargado desde {url} ({len(data)} bytes)")
                break
        except Exception as e:
            pass

# Analizar colores exactos de puzzle.png si esta disponible
hex_colors_found = []
if puzzle_png.exists():
    try:
        from PIL import Image
        from collections import Counter
        im = Image.open(puzzle_png).convert("RGB")
        w, h = im.size
        cnt = Counter(im.getdata())
        print(f"\n=== PALETA EXACTA DE PUZZLE.PNG ({w}x{h}) ===")
        for rgb, c in cnt.most_common(15):
            hx = "{:02x}{:02x}{:02x}".format(*rgb)
            print(f"  #{hx.upper()} (RGB {rgb}): {c} pixeles")
            hex_colors_found.append(hx)
    except Exception as e:
        print(f"Error PIL: {e}")

# Buscar todos los codigos hex de color en WALKTHROUGH y ATTEMPTS
wt = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8")
at = (BASE_DIR / "hj_content_attempts.js").read_text(encoding="utf-8")
hex_matches = set(re.findall(r"#[0-9A-Fa-f]{6}\b", wt + "\n" + at))
print("\n=== CODIGOS HEX EN DOCUMENTACION ===")
print(sorted(hex_matches))

# 2. Cargar los 4 blobs AES autenticos
BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    import base64
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

def evp_bytes_to_key(password_bytes: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + password_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

def test_candidate(cand_str: str, label: str, tested_set: set):
    if not cand_str or cand_str in tested_set:
        return 0
    tested_set.add(cand_str)
    hits = 0
    for mode_label, pw_bytes in [
        ("ascii", cand_str.encode("utf-8")),
        ("sha256_hex_lower", hashlib.sha256(cand_str.encode("utf-8")).hexdigest().encode("ascii")),
        ("sha256_hex_upper", hashlib.sha256(cand_str.encode("utf-8")).hexdigest().upper().encode("ascii")),
        ("sha256_raw", hashlib.sha256(cand_str.encode("utf-8")).digest()),
    ]:
        for bname, (salt, ct) in BLOBS.items():
            key, iv = evp_bytes_to_key(pw_bytes, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                printable = sum(32 <= b < 127 or b in (9, 10, 13) for b in body) / max(1, len(body))
                if printable > 0.70 or bname == "cosmic":
                    print(f"[!!! HIT !!!] {bname} | {label} ({mode_label}): {cand_str[:60]} -> {body[:80]}")
                    hits += 1
    return hits

# 3. Datos de dbbi (91), faed (570) y Genesis (14x14 = 196)
DBBI = "dbbibihigjhadVCahdheidJCbhdhifjgdgbgejphjgejphjgidgbgejphjgejphjgidgbgejphjgejphjgidgbgejphj" # Wait! Let's extract exact dbbi and faed from hj_docs_WALKTHROUGH.md
m_dbbi = re.search(r"\b(dbbi[a-i]{87})\b", wt + "\n" + at)
m_faed = re.search(r"\b(faed[a-i]{566})\b", wt + "\n" + at)
DBBI = m_dbbi.group(1)
FAED = m_faed.group(1)
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

print(f"\nLongitud DBBI: {len(DBBI)}, FAED: {len(FAED)}")
print(f"gcd(91, 570) = {math.gcd(91, 570)} (¡SON COPRIMOS!)")
print(f"phi(91) = {sum(1 for k in range(1, 92) if math.gcd(k, 91) == 1)} (72 = 8x9)")
print(f"phi(570) = {sum(1 for k in range(1, 571) if math.gcd(k, 570) == 1)} (144 = 12x12)")
print(f"phi(196) = {sum(1 for k in range(1, 197) if math.gcd(k, 196) == 1)} (84 = 7x12)")
print(f"phi(49) = {sum(1 for k in range(1, 50) if math.gcd(k, 49) == 1)} (42)")

# 4. Construir la Espiral de Ulam exacta de la imagen del usuario (7x7 = 49 y 14x14 = 196)
# En la imagen del usuario:
# Centro (3,3) = 1
# Derecha (3,4) = 2
# Arriba (2,4) = 3, Izquierda (2,3)=4, (2,2)=5
# Abajo (3,2)=6, (4,2)=7
# Derecha (4,3)=8, (4,4)=9, (4,5)=10
# Arriba (3,5)=11, (2,5)=12, (1,5)=13...
def build_ulam_spiral(n):
    """Devuelve lista de coordenadas (r, c) para k = 1..n*n siguiendo la espiral antihoraria desde el centro (Derecha, Arriba, Izquierda, Abajo)."""
    grid = [[0]*n for _ in range(n)]
    r = (n - 1) // 2
    c = (n - 1) // 2
    # Verificar paridad: para n=7, centro es (3,3)
    grid[r][c] = 1
    coords = [(r, c)]
    dirs = [(0, 1), (-1, 0), (0, -1), (1, 0)] # Derecha, Arriba, Izquierda, Abajo
    step_len = 1
    d_idx = 0
    val = 1
    while val < n * n:
        for _ in range(2):
            dr, dc = dirs[d_idx % 4]
            for _ in range(step_len):
                if val >= n * n:
                    break
                r += dr
                c += dc
                val += 1
                if 0 <= r < n and 0 <= c < n:
                    grid[r][c] = val
                    coords.append((r, c))
            d_idx += 1
        step_len += 1
    return grid, coords

ulam7_grid, ulam7_coords = build_ulam_spiral(7)
print("\n=== VERIFICACION ESPIRAL ULAM 7x7 (igual a la imagen subida) ===")
for row in ulam7_grid:
    print(" ".join(f"{x:2d}" for x in row))

# Extraer los 49 caracteres centrales de DBBI (indices 21..69, ya que 91 = 21 + 49 + 21)
dbbi_mid49 = DBBI[21:70]
diff91 = "".join(chr(((ord(DBBI[i]) - ord('a')) - (ord(M91[i]) - ord('A'))) % 26 + ord('A')) for i in range(91))
diff_mid49 = diff91[21:70] # Empieza con YOUWON...
diff_tail64 = diff91[27:]  # 64 chars = 8x8 Despues de YOUWON

print(f"\nDBBI[21:70] (49 chars): {dbbi_mid49}")
print(f"DIFF91[21:70] (49 chars): {diff_mid49}")
print(f"DIFF91[27:91] (64 chars = 8x8): {diff_tail64}")

# Leer DBBI[21:70] y DIFF91[21:70] en orden de Espiral de Ulam 7x7
def read_by_ulam(s49, coords):
    # Si s49 esta escrito fila por fila en 7x7, leerlo siguiendo la espiral Ulam 1..49
    out_spiral = "".join(s49[r * 7 + c] for r, c in coords)
    # Inversa: si s49 fue escrito siguiendo Ulam 1..49, leerlo fila por fila
    grid_inv = [[""]*7 for _ in range(7)]
    for idx, (r, c) in enumerate(coords):
        grid_inv[r][c] = s49[idx]
    out_row = "".join("".join(row) for row in grid_inv)
    return out_spiral, out_row

u_dbbi_sp, u_dbbi_row = read_by_ulam(dbbi_mid49, ulam7_coords)
u_diff_sp, u_diff_row = read_by_ulam(diff_mid49, ulam7_coords)
print(f"Ulam7 sobre DIFF91[21:70] (espiral): {u_diff_sp}")
print(f"Ulam7 sobre DIFF91[21:70] (inversa): {u_diff_row}")

# Filtrar por primos y por coprimos con 49 o 91 o 30 o 210
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

# Posiciones coprimas en DBBI (1..91 coprimos con 91: no divisibles por 7 ni 13 -> 72 posiciones)
dbbi_coprime91 = "".join(DBBI[i-1] for i in range(1, 92) if math.gcd(i, 91) == 1)
dbbi_noncoprime91 = "".join(DBBI[i-1] for i in range(1, 92) if math.gcd(i, 91) > 1)
diff_coprime91 = "".join(diff91[i-1] for i in range(1, 92) if math.gcd(i, 91) == 1)
diff_noncoprime91 = "".join(diff91[i-1] for i in range(1, 92) if math.gcd(i, 91) > 1)

print(f"\nDBBI en posiciones coprimas con 91 (72 chars, phi(91)=72): {dbbi_coprime91}")
print(f"DBBI en multiplos de 7 o 13 (19 chars): {dbbi_noncoprime91}")
print(f"DIFF91 en posiciones coprimas con 91 (72 chars): {diff_coprime91}")
print(f"DIFF91 en multiplos de 7 o 13 (19 chars): {diff_noncoprime91}")

# Posiciones coprimas en FAED (1..570 coprimos con 570: no divisibles por 2,3,5,19 -> 144 posiciones)
faed_coprime570 = "".join(FAED[i-1] for i in range(1, 571) if math.gcd(i, 570) == 1)
print(f"FAED en posiciones coprimas con 570 (144 chars, phi(570)=144): {faed_coprime570[:80]}...")

# Probar miles de combinaciones de:
# - Codigos hex de colores de puzzle.png
# - Lecturas Ulam 7x7, 8x8, 11x11, 14x14
# - Filtrados por coprimos (phi(91)=72, phi(570)=144, criba 2*3*5*7=210)
# - Combinaciones en la receta de 4 tokens de Cosmic
tested = set()
hits = 0

candidates = [
    dbbi_coprime91, dbbi_noncoprime91, diff_coprime91, diff_noncoprime91,
    faed_coprime570, u_dbbi_sp, u_dbbi_row, u_diff_sp, u_diff_row,
]

# Agregar variantes numericas (a->1..i->9) y hex color combinations
for c in list(candidates):
    digits = "".join(str(ord(ch) - ord('a') + 1) for ch in c if 'a' <= ch <= 'i')
    if digits:
        candidates.append(digits)
        # Pares de digitos mod 26
        if len(digits) % 2 == 0:
            pairs_az = "".join(chr((int(digits[j:j+2]) % 26) + ord('a')) for j in range(0, len(digits), 2))
            candidates.append(pairs_az)

# Agregar codigos hex de los colores de Genesis (azul, amarillo, fefefe, blanco, negro)
for hx in hex_colors_found + ["fefefe", "ffffff", "000000", "0000ff", "ffff00"]:
    candidates.append(hx)
    candidates.append(hx.upper())

# Probar candidatos directos y en estructura de 4 partes con matrixsumlist + lastwordsbeforearchichoice
T2 = "matrixsumlist"
T3 = "lastwordsbeforearchichoice"
for cand in candidates:
    hits += test_candidate(cand, "direct", tested)
    hits += test_candidate(f"{cand}{T2}{T3}yinyang", "4part_t1", tested)
    hits += test_candidate(f"yellowblueprimes{T2}{T3}{cand}", "4part_t4", tested)

# Probar t1 de dbbi_coprime y t4 de faed_coprime
for t1 in [dbbi_coprime91, dbbi_noncoprime91, diff_coprime91, diff_noncoprime91, u_diff_sp, u_diff_row]:
    for t4 in [faed_coprime570, "yinyang", ""]:
        hits += test_candidate(f"{t1}{T2}{T3}{t4}", "4part_coprime", tested)

print(f"\nTotal candidatos unicos probados en Experimento 2: {len(tested)} | Hits AES: {hits}")
