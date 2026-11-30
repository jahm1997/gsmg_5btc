import base64
import hashlib
from Crypto.Cipher import AES

# Cargar ct_p32_trailing oficial (96 bytes decodificados = salt 8B + ct 80B)
with open('ct_p32_trailing.txt', 'rb') as f:
    raw = f.read().strip()
blob = base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw

salt = blob[8:16]
ct = blob[16:]
print(f"ct_p32_trailing cargado: salt={salt.hex()}, ct_len={len(ct)} bytes")

# Orden SECP256K1
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

def test_p32_candidate(pwd):
    pwd_bytes = pwd.encode('utf-8') if isinstance(pwd, str) else pwd
    for hname in ['sha256', 'md5', 'sha512', 'sha1']:
        d = b''
        d_i = b''
        while len(d) < 48:
            h = hashlib.new(hname)
            h.update(d_i + pwd_bytes + salt)
            d_i = h.digest()
            d += d_i
        cipher = AES.new(d[:32], AES.MODE_CBC, d[32:48])
        try:
            pt = cipher.decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pt_clean = pt[:-pad]
                
                # CRITERIO 1: TEXTO PLANO LEGIBLE (ASCII >= 85%)
                printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13))
                if len(pt_clean) > 0 and (printable / len(pt_clean)) >= 0.85:
                    return ("TEXTO_LEGIBLE", hname, pt_clean.decode('utf-8', errors='ignore'))
                
                # CRITERIO 2: DOS CLAVES PRIVADAS SECP256K1 CRUDAS (64 BYTES EXACTOS)
                # "the private keys belong to half and better half"
                if len(pt_clean) == 64:
                    k1 = int.from_bytes(pt_clean[:32], 'big')
                    k2 = int.from_bytes(pt_clean[32:], 'big')
                    if 0 < k1 < SECP256K1_N and 0 < k2 < SECP256K1_N:
                        return ("DOS_CLAVES_CRUDAS_SECP256K1", hname, f"k1={pt_clean[:32].hex()}, k2={pt_clean[32:].hex()}")
                
                # CRITERIO 3: HEXADECIMAL DE 64 CARACTERES (32 BYTES HEX)
                if len(pt_clean) == 64 and all(c in b"0123456789abcdefABCDEF" for c in pt_clean):
                    return ("HEX_64_CHARS", hname, pt_clean.decode('ascii'))
                    
                # CRITERIO 4: WIF BASE58
                if 51 <= len(pt_clean) <= 52 and pt_clean[0] in (ord('5'), ord('K'), ord('L')):
                    return ("WIF_KEY", hname, pt_clean.decode('ascii', errors='ignore'))
        except:
            pass
    return None

# Ensamblaje riguroso de claves candidatas de AJEDREZ + FASE 3.2
chess_fen_p2_initial = "B5KR/1r5B/6R1/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 w - - 0 1"
chess_fen_p2_moved   = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"

candidatos_ajedrez = [
    # Movimiento budista
    "Rg6c6",
    "Rc6",
    "R6c6",
    "Re6",
    "buddhist",
    "buddhist move",
    # FENs
    chess_fen_p2_initial,
    chess_fen_p2_moved,
    chess_fen_p2_moved.replace(" ", ""),
    # Combinaciones con FEN
    "B5KR",
    "B5KR/1r5B",
    # Versos del tablero triste
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the universe",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "sad board",
    "sadboard",
    "as wide as the first one seen",
    "as wide as the universe",
    "One for one, four for one",
    "One for one, four for one.",
    "one for one four for one",
    "1 for 1, 4 for 1",
    "1141",
    "cp1141",
    # Coordenadas de piezas en el tablero de 14x14
    "king",
    "queen",
    "fubcd-king",
    "oracle-queen",
    "fubcd king",
    "oracle queen",
    # Monologo final
    "ciaobellao",
    "ciao bella",
    "ciaobella",
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "half and better half",
    "halfandbetterhalf",
    "the private keys belong to half and better half",
    "theprivatekeysbelongtohalfandbetterhalf"
]

print(f"Probando {len(candidatos_ajedrez)} candidatos con ORACULO MULTI-CRITERIO (Legible + Claves Crudas + Hex64 + WIF)...")

hit = False
for pwd in candidatos_ajedrez:
    res = test_p32_candidate(pwd)
    if res:
        hit = True
        print(f"\n[!!!] CANDADO p32_trailing ABIERTO [!!!]")
        print(f"Tipo: {res[0]} | Hash: {res[1]} | Clave probada: '{pwd}'")
        print(f"Resultado:\n{res[2]}")
        break

if not hit:
    print("Ninguno de los candidatos directos de ajedrez/Fase 3.2 abrió p32_trailing.")

print("\n" + "="*80)
print("AUDITORIA FINALIZADA")
print("="*80)

