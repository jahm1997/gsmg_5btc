# -*- coding: utf-8 -*-
"""
Experimento 5: Analisis de DBBI (91 -> 88 = 11 bytes de 8 bits tras eliminar {1,4,21}),
FAED (570 -> 567 = 7 x 81 tras eliminar 3 chars), y DBBI+FAED (661 -> 658 = 14 x 47 = 7 x 94).
"""
import base64
import binascii
import hashlib
import re
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")
wt = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8")
at = (BASE_DIR / "hj_content_attempts.js").read_text(encoding="utf-8")

DBBI = re.search(r"\b(dbbi[a-i]{87})\b", wt + "\n" + at).group(1)
FAED = re.search(r"\b(faed[a-i]{566})\b", wt + "\n" + at).group(1)
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

def evp_bytes_to_key(password_bytes: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + password_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

tested = set()
hits = 0

def test_pw(s: str, label: str):
    global hits
    if not s or s in tested:
        return
    tested.add(s)
    b_utf8 = s.encode("utf-8", errors="ignore")
    for mode, pwb in [
        ("ascii", b_utf8),
        ("sha256_hex", hashlib.sha256(b_utf8).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(b_utf8).digest()),
    ]:
        for bname, (salt, ct) in BLOBS.items():
            key, iv = evp_bytes_to_key(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= b < 127 or b in (9, 10, 13) for b in body) / max(1, len(body))
                if pr >= 0.72:
                    print(f"[!!! HIT !!!] {bname} | {label} ({mode}): {s[:50]} -> {body[:80]}")
                    hits += 1

print("=== 1. DBBI (91) MENOS 3 POSICIONES -> 88 BITS = 11 BYTES EXACTOS ===")
# Posiciones a eliminar: {1,4,21} (1-based -> indices 0, 3, 20), {1,4,21} (0-based -> 1, 4, 21),
# primeros 3, ultimos 3, y todas las tripletas de indices donde DBBI tiene 'a' (solo hay 3 'a's en DBBI!)
a_indices = [i for i, ch in enumerate(DBBI) if ch == 'a']
print(f"Nota: ¡En DBBI la letra 'a' (1) aparece EXACTAMENTE 3 VECES, en indices 0-based {a_indices} (1-based {[x+1 for x in a_indices]})!")

Borrow_rail = [1 if (ord(DBBI[i]) - ord('a')) < (ord(M91[i]) - ord('A')) else 0 for i in range(91)]

triplets_to_drop = [
    ("drop_1_4_21_1based", {0, 3, 20}),
    ("drop_1_4_21_0based", {1, 4, 21}),
    ("drop_1_4_21_from_end", {90, 87, 70}),
    ("drop_three_a_s", set(a_indices)),
    ("drop_first_3", {0, 1, 2}),
    ("drop_last_3", {88, 89, 90}),
]

bit_maps = [
    ("fefefe_101010", lambda ch, i: "0" if ch in "bceg" else "1"),
    ("fefefe_010101", lambda ch, i: "1" if ch in "bceg" else "0"),
    ("parity_odd1", lambda ch, i: str((ord(ch) - ord('a') + 1) % 2)),
    ("parity_even1", lambda ch, i: str((ord(ch) - ord('a')) % 2)),
    ("borrow_1", lambda ch, i: str(Borrow_rail[i])),
    ("borrow_0", lambda ch, i: str(1 - Borrow_rail[i])),
    ("gt5", lambda ch, i: "1" if ch in "fghi" else "0"),
    ("lt5", lambda ch, i: "1" if ch in "abcd" else "0"),
]

T2 = "matrixsumlist"
T3 = "lastwordsbeforearchichoice"

for tname, drop_set in triplets_to_drop:
    rem_indices = [i for i in range(91) if i not in drop_set]
    rem_str = "".join(DBBI[i] for i in rem_indices)
    test_pw(rem_str, f"raw88_{tname}")
    for bname, bfunc in bit_maps:
        bits88 = "".join(bfunc(DBBI[i], i) for i in rem_indices)
        for rev_tag, b88 in [("fwd", bits88), ("rev", bits88[::-1])]:
            # MSB y LSB por byte
            bytes_msb = bytes(int(b88[k:k+8], 2) for k in range(0, 88, 8))
            bytes_lsb = bytes(int(b88[k:k+8][::-1], 2) for k in range(0, 88, 8))
            for endian, bb in [("msb", bytes_msb), ("lsb", bytes_lsb)]:
                pr = sum(32 <= x < 127 for x in bb) / 11.0
                s_lat = bb.decode("latin1")
                test_pw(s_lat, f"b88_{tname}_{bname}_{rev_tag}_{endian}")
                test_pw(bb.hex(), f"b88hex_{tname}_{bname}_{rev_tag}_{endian}")
                for t4 in ["yinyang", ""]:
                    test_pw(f"{s_lat}{T2}{T3}{t4}", "b88_4part")
                    test_pw(f"{bb.hex()}{T2}{T3}{t4}", "b88hex_4part")
                if pr >= 0.80:
                    print(f"  [88-BIT PRINTABLE >=80%] {tname} | {bname} | {rev_tag} | {endian}: {bb}")

print("\n=== 2. ESCANEO DE TODAS LAS TRIPLETAS {i,j,k} QUE AL ELIMINARSE DE DBBI DAN 11 BYTES 100% ASCII LETRAS/DIGITOS ===")
# Para que un byte de 8 bits sea alfanumerico ASCII ('0'..'9', 'A'..'Z', 'a'..'z'), el bit 0 (MSB) DEBE ser 0 y el bit 1 DEBE ser 1 (excepto digitos 0011xxxx).
# Como 88 bits son 11 bytes de 8 bits, podemos usar programacion dinamica sobre la cadena de 91 bits para hallar si existen 3 eliminaciones que produzcan 11 bytes 100% ASCII (a-z o 0-9)!
def find_3_deletions_for_ascii(bits91: str, label: str):
    # DP: dp[byte_idx][del_used] = lista de cadenas ASCII posibles
    # byte_idx va de 0 a 11 (cada paso consume 8 bits + opcionalmente elimina algunos bits)
    valid_bytes = set(range(ord('0'), ord('9')+1)) | set(range(ord('A'), ord('Z')+1)) | set(range(ord('a'), ord('z')+1))
    # memo(pos_in_91, del_left) -> list of bytes
    from functools import lru_cache
    @lru_cache(None)
    def solve(pos: int, del_left: int, lsb_first: bool):
        rem_bits = (91 - pos) - del_left
        if rem_bits == 0 and pos == 91:
            return [b""]
        if rem_bits <= 0 or rem_bits % 8 != 0 or del_left < 0:
            return []
        # Necesitamos formar el siguiente byte (8 bits) consumiendo 8 + d caracteres (donde 0 <= d <= del_left)
        res = []
        # Generar maneras de elegir 8 posiciones de las siguientes 8 + d posiciones (eliminando d)
        from itertools import combinations
        for d in range(del_left + 1):
            if pos + 8 + d > 91:
                break
            window = bits91[pos : pos + 8 + d]
            # Elegir cuales d indices dentro de 0..(7+d) eliminar
            seen_bytes = set()
            for drop_idxs in combinations(range(8 + d), d):
                drop_s = set(drop_idxs)
                b_str = "".join(window[m] for m in range(8 + d) if m not in drop_s)
                if lsb_first:
                    b_str = b_str[::-1]
                b_val = int(b_str, 2)
                if b_val in valid_bytes and b_val not in seen_bytes:
                    seen_bytes.add(b_val)
                    sub = solve(pos + 8 + d, del_left - d, lsb_first)
                    for tail in sub:
                        res.append(bytes([b_val]) + tail)
                        if len(res) > 500:
                            return res
        return res

    for lsb in (False, True):
        for rev in (False, True):
            s91 = bits91[::-1] if rev else bits91
            solve.cache_clear()
            ans = solve(0, 3, lsb)
            if ans:
                print(f"  [{label} | rev={rev} | lsb={lsb}] {len(ans)} soluciones alfanumericas! Ej: {ans[:5]}")
                for a in ans[:50]:
                    test_pw(a.decode("ascii"), f"dp88_{label}")

for bname, bfunc in bit_maps:
    b91 = "".join(bfunc(DBBI[i], i) for i in range(91))
    find_3_deletions_for_ascii(b91, bname)

print(f"\nTotal candidatos probados en Experimento 5: {len(tested)} | Hits AES: {hits}")
