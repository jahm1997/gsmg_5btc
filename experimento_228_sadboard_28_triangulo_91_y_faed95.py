"""
Experimento 228: Sad Board (28), Geometría Triangular T13=91 de dbbi y Espiral de 95 Ceros de faed
GSMG.IO 5 BTC Puzzle (Versión con faed 100% certificado del Walkthrough)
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

# Datos maestros
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

# Cargar faed certificado directamente del walkthrough oficial
with open("puzzles/gsmg_5btc/hj_docs_WALKTHROUGH.md", "r", encoding="utf-8", errors="ignore") as f:
    wt_text = f.read()
m_faed = re.search(r"f\s+a\s+e\s+d.+?z\s+a\s+g\s+d", wt_text)
faed = m_faed.group(0)[:-7].replace(" ", "").replace("\n", "")
assert len(faed) == 570, f"faed len {len(faed)} != 570"
assert set(faed).issubset(set("abcdefghi")), "faed contains invalid characters"

# Matriz Génesis 14x14
GENESIS_GRID = [
    [0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0],
    [1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1],
    [1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1],
    [0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1],
    [0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0],
    [1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1],
    [1, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0],
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1],
    [1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1],
    [1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0],
    [0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1]
]

def main():
    print("=" * 75)
    print("=== VECTOR 1: SAD BOARD (28) Y MÁSCARAS DE 28 BITS DE DBBI ===")
    print("=" * 75)
    
    chars_eg = "egeeeggegeegeeegeeggeeggeeee" # 28 chars
    bits_e0 = chars_eg.replace("e", "0").replace("g", "1")
    bits_e1 = chars_eg.replace("e", "1").replace("g", "0")
    
    vic_alphabets = [
        ("VIC_std", "FUBCDORA.LETHINGKYMVPS.JQZXW"),
        ("VIC_var", "FUBCDORA/LETHINGKYMVPSZJQWX."),
        ("VIC_clean", "FUBCDORALETHINGKYMVPSJQZXW.."),
    ]
    
    cands_v1 = []
    
    for aname, alph in vic_alphabets:
        sel_g = "".join(alph[i] for i, b in enumerate(bits_e0) if b == "1")
        sel_e = "".join(alph[i] for i, b in enumerate(bits_e0) if b == "0")
        
        print(f"[{aname}] Letras con g (bits=1, len {len(sel_g)}): {sel_g}")
        print(f"[{aname}] Letras con e (bits=0, len {len(sel_e)}): {sel_e}")
        
        for s, lbl in [(sel_g, "sel_g"), (sel_e, "sel_e")]:
            cands_v1.append((s.encode(), f"{aname}_{lbl}"))
            cands_v1.append((s.lower().encode(), f"{aname}_{lbl}_low"))
            cands_v1.append((hashlib.sha256(s.encode()).hexdigest().encode(), f"sha({aname}_{lbl})"))
            cands_v1.append((hashlib.sha256(s.lower().encode()).hexdigest().encode(), f"sha_low({aname}_{lbl})"))
            cands_v1.append((hashlib.sha256(s.encode()).digest(), f"sha_raw({aname}_{lbl})"))
            
        row0 = alph[:14]
        row1 = alph[14:]
        sel_2x14_A = "".join(row0[i] for i in range(14) if bits_e0[i] == '1') + "".join(row1[i] for i in range(14) if bits_e0[i+14] == '1')
        sel_2x14_B = "".join(row0[i] for i in range(14) if bits_e0[i] == '0') + "".join(row1[i] for i in range(14) if bits_e0[i+14] == '0')
        for s, lbl in [(sel_2x14_A, "2x14_A"), (sel_2x14_B, "2x14_B")]:
            cands_v1.append((s.encode(), f"{aname}_{lbl}"))
            cands_v1.append((hashlib.sha256(s.encode()).hexdigest().encode(), f"sha({aname}_{lbl})"))
            cands_v1.append((hashlib.sha256(s.lower().encode()).hexdigest().encode(), f"sha_low({aname}_{lbl})"))

    hex_28_0 = hex(int(bits_e0, 2))[2:]
    hex_28_1 = hex(int(bits_e1, 2))[2:]
    cands_v1.append((hex_28_0.encode(), "hex_bits_e0"))
    cands_v1.append((hex_28_1.encode(), "hex_bits_e1"))
    cands_v1.append((hashlib.sha256(hex_28_0.encode()).hexdigest().encode(), "sha(hex_bits_e0)"))
    cands_v1.append((hashlib.sha256(hex_28_1.encode()).hexdigest().encode(), "sha(hex_bits_e1)"))
    
    print(f"Total candidatos Vector 1: {len(cands_v1)}")

    print("\n" + "=" * 75)
    print("=== VECTOR 2: REORDENAMIENTO TRIANGULAR T13=91 DE DBBI (14x14) ===")
    print("=" * 75)
    
    grid_tri = [[None]*14 for _ in range(14)]
    idx = 0
    for r in range(13):
        for c in range(r + 1, 14):
            grid_tri[r][c] = dbbi[idx]
            idx += 1
            
    col_by_col = []
    for c in range(1, 14):
        for r in range(c):
            col_by_col.append(grid_tri[r][c])
    s_col_read = "".join(col_by_col)
    print(f"dbbi leída por columnas (len {len(s_col_read)}): {s_col_read[:40]}...")
    
    diag_read = []
    for d in range(1, 27):
        for r in range(14):
            c = d - r
            if 0 <= r < 14 and 0 <= c < 14 and r < c and grid_tri[r][c] is not None:
                diag_read.append(grid_tri[r][c])
    s_diag_read = "".join(diag_read)
    print(f"dbbi leída por anti-diagonales (len {len(s_diag_read)}): {s_diag_read[:40]}...")
    
    tri_row_sums = []
    for r in range(13):
        s_val = sum((ord(grid_tri[r][c]) - ord('a') + 1) for c in range(r + 1, 14))
        tri_row_sums.append(s_val)
    tri_col_sums = []
    for c in range(1, 14):
        s_val = sum((ord(grid_tri[r][c]) - ord('a') + 1) for r in range(c))
        tri_col_sums.append(s_val)
        
    s_tri_sumlist = "".join(str(x) for x in tri_row_sums) + "".join(str(x) for x in tri_col_sums)
    print(f"Triangular Sumlist (len {len(s_tri_sumlist)}): {s_tri_sumlist}")
    
    yang_tri_chars = []
    yin_tri_chars = []
    for r in range(13):
        for c in range(r + 1, 14):
            ch = grid_tri[r][c]
            if GENESIS_GRID[r][c] == 1:
                yang_tri_chars.append(ch)
            else:
                yin_tri_chars.append(ch)
                
    s_yang_tri = "".join(yang_tri_chars)
    s_yin_tri = "".join(yin_tri_chars)
    print(f"Triángulo Yang (1s, len {len(s_yang_tri)}): {s_yang_tri[:35]}...")
    print(f"Triángulo Yin  (0s, len {len(s_yin_tri)}): {s_yin_tri[:35]}...")
    
    cands_v2 = []
    for s_txt, lbl in [
        (s_col_read, "tri_col_read"),
        (s_diag_read, "tri_diag_read"),
        (s_tri_sumlist, "tri_sumlist"),
        (s_yang_tri, "tri_yang_chars"),
        (s_yin_tri, "tri_yin_chars"),
    ]:
        cands_v2.append((s_txt.encode(), lbl))
        cands_v2.append((hashlib.sha256(s_txt.encode()).hexdigest().encode(), f"sha({lbl})"))
        cands_v2.append((hashlib.sha256(s_txt.encode()).digest(), f"sha_raw({lbl})"))
        
        try:
            map_d = {chr(ord('a')+i): str(i+1) for i in range(9)}
            digits = "".join(map_d[c] for c in s_txt if c in map_d)
            if digits:
                n = int(digits)
                h = hex(n)[2:]
                if len(h) % 2 != 0: h = "0" + h
                cands_v2.append((h.encode(), f"hex({lbl})"))
                b = bytes.fromhex(h)
                cands_v2.append((b, f"bytes({lbl})"))
                cands_v2.append((hashlib.sha256(b).hexdigest().encode(), f"sha_bytes({lbl})"))
        except Exception: pass
        
    print(f"Total candidatos Vector 2: {len(cands_v2)}")

    print("\n" + "=" * 75)
    print("=== VECTOR 3: ESPIRAL DE 95 CEROS DE FAED CERTIFICADO (EL VERDADERO YIN) ===")
    print("=" * 75)
    
    blocks_faed = [faed[i*6:(i+1)*6] for i in range(95)]
    print(f"Total bloques faed: {len(blocks_faed)} (bloque 0: {blocks_faed[0]}, bloque 94: {blocks_faed[-1]})")
    
    zeros_raster = []
    for r in range(14):
        for c in range(14):
            if GENESIS_GRID[r][c] == 0:
                zeros_raster.append((r, c))
    print(f"Ceros encontrados en raster: {len(zeros_raster)}")
    
    def spiral_coords_ccw(n=14):
        coords = []
        top, bottom, left, right = 0, n - 1, 0, n - 1
        while top <= bottom and left <= right:
            for r in range(top, bottom + 1): coords.append((r, left))
            left += 1
            for c in range(left, right + 1): coords.append((bottom, c))
            bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1): coords.append((r, right))
                right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1): coords.append((top, c))
                top += 1
        return coords

    spiral_all = spiral_coords_ccw(14)
    zeros_spiral = [pt for pt in spiral_all if GENESIS_GRID[pt[0]][pt[1]] == 0]
    print(f"Ceros encontrados en espiral: {len(zeros_spiral)}")
    
    faed_in_spiral = "".join(blocks_faed)
    
    raster_to_spiral_idx = {pt: i for i, pt in enumerate(zeros_raster)}
    reordered_blocks = [blocks_faed[raster_to_spiral_idx[pt]] for pt in zeros_spiral]
    faed_reordered = "".join(reordered_blocks)
    
    print(f"faed original (raster) primeros 30: {faed_in_spiral[:30]}")
    print(f"faed reordenado (espiral) primeros 30: {faed_reordered[:30]}")
    
    cands_v3 = []
    
    for label, txt, blist in [("faed_orig", faed_in_spiral, blocks_faed), ("faed_spiral", faed_reordered, reordered_blocks)]:
        cands_v3.append((txt.encode(), label))
        cands_v3.append((hashlib.sha256(txt.encode()).hexdigest().encode(), f"sha({label})"))
        cands_v3.append((hashlib.sha256(txt.encode()).digest(), f"sha_raw({label})"))
        
        # Como entero encode_cfob -> Hex -> Bytes
        try:
            map_d = {chr(ord('a')+i): str(i+1) for i in range(9)}
            digs = "".join(map_d[c] for c in txt if c in map_d)
            n = int(digs)
            h = hex(n)[2:]
            if len(h) % 2 != 0: h = "0" + h
            b = bytes.fromhex(h)
            cands_v3.append((h.encode(), f"hex({label})"))
            cands_v3.append((b, f"bytes({label})"))
            cands_v3.append((hashlib.sha256(b).hexdigest().encode(), f"sha_bytes({label})"))
        except Exception: pass
        
        # Columnas de 95 caracteres
        for col_idx in range(6):
            col_chars = "".join(b[col_idx] for b in blist)
            cands_v3.append((col_chars.encode(), f"{label}_col{col_idx}"))
            cands_v3.append((hashlib.sha256(col_chars.encode()).hexdigest().encode(), f"sha({label}_col{col_idx})"))
            
            try:
                digs = "".join(map_d[c] for c in col_chars if c in map_d)
                n = int(digs)
                h = hex(n)[2:]
                if len(h) % 2 != 0: h = "0" + h
                cands_v3.append((h.encode(), f"hex({label}_col{col_idx})"))
                b = bytes.fromhex(h)
                cands_v3.append((b, f"bytes({label}_col{col_idx})"))
                cands_v3.append((hashlib.sha256(b).hexdigest().encode(), f"sha_bytes({label}_col{col_idx})"))
            except Exception: pass
            
    print(f"Total candidatos Vector 3: {len(cands_v3)}")

    # ==========================================
    # EJECUCIÓN CONJUNTA
    # ==========================================
    todos = cands_v1 + cands_v2 + cands_v3
    print("\n" + "=" * 75)
    print(f"TOTAL CANDIDATOS COMBINADOS EN EXPERIMENTO 228: {len(todos)}")
    print("--- INICIANDO AUDITORÍA EN TODOS LOS ORÁCULOS ---")
    
    hits = 0
    for idx, (pw, desc) in enumerate(todos):
        if test_pw(pw, desc):
            hits += 1
            
    print(f"\nExp 228 finalizado. Total probados: {len(todos)}, Hits confirmados: {hits}")
    if hits == 0:
        print("Ningún candidato cumplió los criterios estrictos (WIF válido, Hex-64 estricto, o Texto legible >70% con baja entropía).")

if __name__ == "__main__":
    main()
