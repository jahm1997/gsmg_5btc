"""
Experimento 34: Sustracción Aritmética Mod 9 y Mod 10 sobre faed y dbbi para restaurar el 'o' (0)
Basado en el descubrimiento matemático:
'adding or subtracting two streams and writing a zero result as nine (or zeroing out)'
Si dbbi y faed son el resultado de sumar/restar dos flujos donde el 0 se codifico como otra letra o se omitio:
Probemos:
1. dbbi mod 9 con su propia versión invertida o con los 91 caracteres de incase
2. faed (570) proyectado sobre las 95 celdas '0' (6 letras por celda) o las 101 celdas '1'
3. Evaluar contra salph_inner y cosmic con oráculo estricto
"""
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

def load_blob(filename: str):
    b64 = "".join((BASE_DIR / filename).read_text(encoding="utf-8").split())
    raw = base64.b64decode(b64)
    return raw[8:16], raw[16:]

SALPH_SALT, SALPH_CT = load_blob("ct_salphaseion.txt")
COS_SALT, COS_CT     = load_blob("ct_cosmic.txt")

def evp_sha256(pw: bytes, salt: bytes):
    d1 = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d1 + pw + salt).digest()
    return d1, d2[:16]

def check_pt(pt: bytes):
    pr = sum(1 for b in pt if 32 <= b <= 126 or b in (9, 10, 13)) / len(pt)
    if pr >= 0.70 or b"Salted__" in pt or any(w in pt.lower() for w in [b"salvat", b"ying", b"yang"]):
        return True
    return False

# Convertir letras a..i en digitos 1..9
d_num = [ord(c) - ord('a') + 1 for c in dbbi]
f_num = [ord(c) - ord('a') + 1 for c in faed]

# Generar candidatos con diferencias mod 9 donde 0 se convierte en 'o'
# Diferencias consecutivas:
diff_d = [(d_num[i+1] - d_num[i]) % 9 for i in range(len(d_num)-1)]
diff_f = [(f_num[i+1] - f_num[i]) % 9 for i in range(len(f_num)-1)]

map_0_8 = "oabcdefgh" # 0 es 'o'!
str_diff_d = "".join(map_0_8[x] for x in diff_d)
str_diff_f = "".join(map_0_8[x] for x in diff_f)

cands = [
    str_diff_d.encode(),
    str_diff_f.encode(),
    "".join(map(str, diff_d)).encode(),
    "".join(map(str, diff_f)).encode(),
]

# Field-decode en hex si ahora tienen ceros 'o':
trans_field = str.maketrans("abcdefghio", "1234567890")
for s in [str_diff_d, str_diff_f]:
    num_str = s.translate(trans_field)
    if num_str.isdigit():
        val = int(num_str)
        hx = hex(val)[2:]
        if len(hx) % 2: hx = "0" + hx
        try:
            ascii_txt = bytes.fromhex(hx)
            cands.append(ascii_txt)
            cands.append(hx.encode())
        except Exception:
            pass

print(f"Probando {len(cands)} secuencias de diferencias con restauracion de cero...")

hits = 0
for cand in cands:
    for name, salt, ct in [("salph_inner", SALPH_SALT, SALPH_CT), ("cosmic", COS_SALT, COS_CT)]:
        for p in (cand, hashlib.sha256(cand).hexdigest().encode()):
            k, iv = evp_sha256(p, salt)
            dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
            last = dec.update(ct[-32:]) + dec.finalize()
            pad = last[-1]
            if 1 <= pad <= 16 and last[-pad:] == bytes([pad]) * pad:
                full = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                pt = (full.update(ct) + full.finalize())[:-pad]
                if check_pt(pt):
                    hits += 1
                    print(f"[¡¡¡HIT EN {name}!!!]: {pt}")

print(f"Experimento 34 terminado. Hits: {hits}")

