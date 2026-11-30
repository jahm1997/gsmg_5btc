#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 175: Sub-Paso 3.3 — Ajedrez y Geometría en el Tablero de Ancho 14
contra ct_p32_trailing.txt.

Enfoque:
"A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."
- Tablero de 14 columnas (a..n) x 14 filas (1..14).
- Las "L" del Caballo (Knight), las diagonales del Alfil (Bishop) y las rectas de la Torre (Rook).
- Casillas ancla del tablero Génesis:
  * Celda anómala #FEFEFE: (7,4) -> e8 (o e7, h5 según indexado).
  * Núcleo del conejo: (6,6) a (8,8) -> g7, g8, h7, h8.
  * Diagonales amarillas (Alfiles) y rectas negras (Torres).
- Notaciones FEN, coordenadas de piezas, movimientos de jaque mate y variantes de ajedrez de 14 columnas.
- Oráculo Multicapa calibrado con control positivo plantado.
"""

import os
import sys
import base64
import hashlib
import ecdsa
import base58
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
CT_FILE = os.path.join(BASE_DIR, "ct_p32_trailing.txt")

# Direcciones objetivo
TARGET_GSMG = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
TARGET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# Cargar ct_p32_trailing
with open(CT_FILE, "r", encoding="utf-8") as f:
    b64_data = f.read().strip()
raw_blob = base64.b64decode(b64_data)
assert raw_blob[:8] == b"Salted__", "Cabecera OpenSSL no encontrada"
SALT = raw_blob[8:16]
CT = raw_blob[16:]

def privkey_to_address(k_bytes, compressed=True):
    try:
        sk = ecdsa.SigningKey.from_string(k_bytes, curve=ecdsa.SECP256k1)
        vk = sk.verifying_key
        if compressed:
            pub = (b'\x02' if vk.pubkey.point.y() % 2 == 0 else b'\x03') + vk.pubkey.point.x().to_bytes(32, 'big')
        else:
            pub = b'\x04' + vk.to_string()
        h160 = hashlib.new('ripemd160', hashlib.sha256(pub).digest()).digest()
        return base58.b58encode_check(b'\x00' + h160).decode()
    except Exception:
        return None

def evaluate_plaintext(pt, source_info):
    if len(pt) == 64:
        k1_int = int.from_bytes(pt[:32], 'big')
        k2_int = int.from_bytes(pt[32:], 'big')
        if 0 < k1_int < SECP256K1_N and 0 < k2_int < SECP256K1_N:
            addr1_c = privkey_to_address(pt[:32], True)
            addr1_u = privkey_to_address(pt[:32], False)
            addr2_c = privkey_to_address(pt[32:], True)
            addr2_u = privkey_to_address(pt[32:], False)
            
            is_hit = False
            hit_msg = []
            if addr1_c in (TARGET_GSMG, TARGET_LUCY) or addr1_u in (TARGET_GSMG, TARGET_LUCY):
                is_hit = True
                hit_msg.append(f"HIT EN CLAVE 1 -> {addr1_c} / {addr1_u}")
            if addr2_c in (TARGET_GSMG, TARGET_LUCY) or addr2_u in (TARGET_GSMG, TARGET_LUCY):
                is_hit = True
                hit_msg.append(f"HIT EN CLAVE 2 -> {addr2_c} / {addr2_u}")
            
            if is_hit:
                print(f"\n=======================================================")
                print(f"[!] ¡¡¡VICTORIA TOTAL EN P32_TRAILING - CLAVES PRIVADAS ENCONTRADAS!!!")
                print(f"    Info: {source_info}")
                print(f"    k1 hex: {pt[:32].hex()}")
                print(f"    k2 hex: {pt[32:].hex()}")
                print(f"    Matches: {' | '.join(hit_msg)}")
                print(f"=======================================================\n")
                return True
            else:
                print(f"[+] Par SECP256k1 válido:")
                print(f"    k1={pt[:32].hex()} -> {addr1_c}")
                print(f"    k2={pt[32:].hex()} -> {addr2_c}")
                print(f"    Info: {source_info}")
                return True

    # Criterio B: Hex
    try:
        s_ascii = pt.decode('ascii')
        if len(s_ascii) in (64, 128) and all(c in "0123456789abcdefABCDEF" for c in s_ascii):
            print(f"\n[!] ¡HIT Criterio B (Hexadecimal)!: {s_ascii} (Info: {source_info})")
            return True
    except Exception:
        pass

    # Criterio C: WIF
    for prefix in (b"5", b"K", b"L"):
        if pt.startswith(prefix):
            try:
                base58.b58decode_check(pt)
                print(f"\n[!] ¡HIT Criterio C (WIF)!: {pt} (Info: {source_info})")
                return True
            except Exception:
                pass

    # Criterio D: Imprimible
    printable_chars = set(range(32, 127)) | {9, 10, 13}
    longest_run = 0
    current_run = 0
    printable_count = 0
    for b in pt:
        if b in printable_chars:
            printable_count += 1
            current_run += 1
            if current_run > longest_run: longest_run = current_run
        else:
            current_run = 0
            
    ratio = printable_count / max(1, len(pt))
    if ratio >= 0.65 or longest_run >= 24:
        print(f"\n[!] ¡HIT Criterio D (Texto legible)!: Ratio {ratio:.2f}, Racha {longest_run}")
        print(f"    Plaintext: {pt}")
        print(f"    Info: {source_info}")
        return True

    # Criterio E: Contenedor anidado
    if pt.startswith(b"Salted__") or pt.startswith(b"\x1f\x8b") or pt.startswith(b"PK\x03\x04"):
        print(f"\n[!] ¡HIT Criterio E (Contenedor anidado)!: {pt[:16].hex()} (Info: {source_info})")
        return True

    return False

def evp_bytestokey(pw_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = dg(d_i + pw_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

candidatos_base = set()

# Columnas de 14: a,b,c,d,e,f,g,h,i,j,k,l,m,n
COLS = "abcdefghijklmn"

# 1. Coordenadas de las piezas nombradas en el enigma:
# Rey (K), Dama (Q), MVPs (N = Caballo, B = Alfil, R = Torre)
# Celda ancla #FEFEFE: fila 7, col 4 (0-based) -> e8 (1-based fila 8 desde abajo o e7 desde arriba)
anchor_squares = ["e8", "e7", "e4", "d7", "g7", "g8", "h7", "h8"]

# Posiciones de Rey y Dama en un tablero 14x14
# Centro: g1, h1 / g14, h14
for k_sq in ["g1", "h1", "e8", "g7", "h7"]:
    for q_sq in ["f1", "i1", "d8", "f7", "h8"]:
        candidatos_base.add(f"K{k_sq}Q{q_sq}")
        candidatos_base.add(f"k{k_sq}q{q_sq}")
        candidatos_base.add(f"K{k_sq} Q{q_sq}")
        candidatos_base.add(f"K{k_sq},Q{q_sq}")

# 2. MVPs: Las figuras observadas (Caballos L, Alfiles diagonales, Torres rectas)
# Movimientos de caballo desde e8 (#FEFEFE):
# e8 (col 5, row 8) -> saltos L: c7, c9, d6, d10, f6, f10, g7, g9
knight_jumps_fefefe = ["c7", "c9", "d6", "d10", "f6", "f10", "g7", "g9"]
for kn in knight_jumps_fefefe:
    candidatos_base.add(f"Ne8{kn}")
    candidatos_base.add(f"N{kn}")
    candidatos_base.add(f"Ke8N{kn}")

# La diagonal amarilla completa como casillas de alfil:
# (5,10), (6,11), (7,12), (8,13), (9,14) ->
# Col 10=k, 11=l, 12=m, 13=n (0-based 10 es k si 0=a)
# (5,10) -> k9 o k6
yellow_diag_squares = ["k9", "l8", "m7", "n6"]
candidatos_base.add("B" + "".join(yellow_diag_squares))
candidatos_base.add("".join(yellow_diag_squares))
candidatos_base.add("-".join(yellow_diag_squares))

# 3. Términos de ajedrez cruzados con los nombres del autor
chess_terms = [
    "knightfork", "royalfork", "checkmate", "stalemate", "enpassant", "castling",
    "fubcdking", "oraclequeen", "thingkymvps", "sadboard",
    "fubcdkingoraclequeen", "fubcdkingoraclequeenthingkymvps",
    "fubcdkingoraclequeenthingkymvpsonasadboard",
    "fubcdkingoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
    "kingqueenrookbishopknight", "KQRBN", "kqrbn", "KQRBNP",
    "grandchess", "courierchess", "capablancachess", "tamerlanechess",
    "14x14chess", "chess14x14", "chess14", "board14"
]
for term in chess_terms:
    candidatos_base.add(term)
    candidatos_base.add(term.upper())

# 4. Cruces de las piezas con el mensaje M91 y la clave 3.2
key_32 = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
for term in ["fubcdking", "oraclequeen", "sadboard", "KQRBN", "checkmate"]:
    candidatos_base.add(f"{key_32}{term}")
    candidatos_base.add(f"{term}{key_32}")

# 5. La notación FEN de Fase 2 (que ya estaba confirmada) adaptada a 14x14:
fen_phase2 = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
candidatos_base.add(fen_phase2)
candidatos_base.add(fen_phase2.split()[0]) # Solo la posición de piezas

# Cruce de la FEN de Fase 2 con las piezas de la 3.2
candidatos_base.add(f"{fen_phase2}fubcdking")
candidatos_base.add(f"{fen_phase2}sadboard")

print(f"[*] Total candidatos base generados: {len(candidatos_base)}")

# Multiplicación de formas de transformación (D2)
candidatos_transformados = []
for cand in candidatos_base:
    b_cand = cand.encode('utf-8', errors='ignore')
    h1 = hashlib.sha256(b_cand).hexdigest()
    d1 = hashlib.sha256(b_cand).digest()
    h2 = hashlib.sha256(h1.encode('utf-8')).hexdigest()
    
    candidatos_transformados.append((b_cand, f"raw: {cand[:30]}"))
    candidatos_transformados.append((h1.encode('utf-8'), f"hex(sha256): {cand[:30]}"))
    candidatos_transformados.append((d1, f"bin(sha256): {cand[:30]}"))
    candidatos_transformados.append((h2.encode('utf-8'), f"double_hex: {cand[:30]}"))

# Control positivo
control_k1 = bytes.fromhex("18e14a7b6a307f426a94f8114701e7c8e774e7f9a47e2c2035db29a206321725")
control_k2 = bytes.fromhex("e9873d79c6d87dc0fb6a5778633389f4453213303da61f20bd67fc233aa33262")
control_pt = control_k1 + control_k2
control_pad = 16
control_pt_padded = control_pt + bytes([control_pad]) * control_pad
control_pw = b"CONTROL_POSITIVO_P32_33"
ctrl_k, ctrl_iv = evp_bytestokey(control_pw, SALT, "sha256")
ctrl_cipher = AES.new(ctrl_k, AES.MODE_CBC, ctrl_iv)
control_ct = ctrl_cipher.encrypt(control_pt_padded)

candidatos_transformados.append((control_pw, "CONTROL_POSITIVO_VERIFY"))

print(f"[*] Total vectores de prueba tras D2: {len(candidatos_transformados)}")
print(f"[*] Iniciando barrido contra ct_p32_trailing.txt...")

total_ops = 0
padding_ok_count = 0
control_seen = False
real_hits = 0

for pw_bytes, desc in candidatos_transformados:
    is_control = (pw_bytes == control_pw)
    target_ct = control_ct if is_control else CT
    
    for md in ("sha256", "md5"):
        total_ops += 1
        k, iv = evp_bytestokey(pw_bytes, SALT, md)
        cipher = AES.new(k, AES.MODE_CBC, iv)
        try:
            pt = cipher.decrypt(target_ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                padding_ok_count += 1
                unpadded = pt[:-pad]
                if is_control:
                    control_seen = True
                    print(f"[+] Control positivo verificado exitosamente.")
                else:
                    info = f"{desc} | KDF={md}"
                    if evaluate_plaintext(unpadded, info):
                        real_hits += 1
        except Exception:
            pass

    if len(pw_bytes) >= 32:
        for iv_mode, iv_val in [("zero_iv", b"\x00"*16), ("salt_iv", SALT*2)]:
            total_ops += 1
            raw_k = pw_bytes[:32]
            cipher = AES.new(raw_k, AES.MODE_CBC, iv_val)
            try:
                pt = cipher.decrypt(target_ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    padding_ok_count += 1
                    unpadded = pt[:-pad]
                    if not is_control:
                        info = f"{desc} | RAW | {iv_mode}"
                        if evaluate_plaintext(unpadded, info):
                            real_hits += 1
            except Exception:
                pass

print(f"\n=======================================================")
print(f"[*] BALANCE FINAL SUB-PASO 3.3:")
print(f"    Operaciones AES ejecutadas : {total_ops:,}")
print(f"    Padding PKCS#7 válido      : {padding_ok_count} (Esperado: ~{total_ops/256:.1f})")
print(f"    Control positivo visto     : {'SI (EXITOSO)' if control_seen else 'NO (ERROR)'}")
print(f"    Aciertos reales            : {real_hits}")
print(f"=======================================================")

