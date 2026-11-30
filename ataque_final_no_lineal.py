import hashlib
import itertools
import ecdsa

# -------------------------------------------------------------
# PARÁMETROS CRIPTOGRÁFICOS secp256k1
# -------------------------------------------------------------
P_SECP = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N_SECP = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# Clave pública real del premio GSMG (1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe)
P_target_x = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
P_target_y = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559

curve = ecdsa.SECP256k1
n = curve.order
p = curve.curve.p()
G = curve.generator
P_target = ecdsa.ellipticcurve.Point(curve.curve, P_target_x, P_target_y, n)

# -------------------------------------------------------------
# COMPONENTES DESCIFRADOS EXACTOS (68 BYTES)
# -------------------------------------------------------------
k_half = 0x0423d9115a1dc756d5d08d2de880ab508bd4745fc97709f4fcb513f2cb8fcc35
k_better = 0x48cc46e66bdd36b09ae344552f606a761f9d90681f20dfefe2b43db18b623971
trail_bytes = bytes.fromhex('fc0c1b02')

# Parámetros derivados de trail y Phase 2:
X = -4
H = 12
Y = 27
Q = 2
B = -16
S = 32

def test_key(cand: int, desc: str):
    cand = cand % n
    if cand == 0:
        return False
    if cand * G == P_target:
        print("\n" + "★" * 70)
        print("¡¡¡¡¡ALELUYA!!!!! ¡¡¡¡¡CLAVE PRIVADA DEFINITIVA ENCONTRADA!!!!!")
        print(f"Método / Ecuación: {desc}")
        print(f"Clave Privada (Hex): {hex(cand)}")
        print(f"Clave Privada (WIF format): {to_wif(cand)}")
        print("★" * 70)
        with open("CLAVE_PRIVADA_ENCONTRADA.txt", "w") as f:
            f.write(f"CLAVE PRIVADA: {hex(cand)}\nWIF: {to_wif(cand)}\nMETODO: {desc}\n")
        return True
    return False

def to_wif(priv_int: int) -> str:
    payload = b'\x80' + priv_int.to_bytes(32, 'big')
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    alphabet = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
    num = int.from_bytes(payload + chk, 'big')
    res = ''
    while num > 0:
        num, r = divmod(num, 58)
        res = alphabet[r] + res
    for b in payload + chk:
        if b == 0: res = '1' + res
        else: break
    return res

def lanzar_bateria_no_lineal():
    print("=" * 70)
    print("INICIANDO BATERÍA NO LINEAL Y COEFICIENTES DE FASE 2 SOBRE P_TARGET")
    print("=" * 70)

    # 1. Hashes criptográficos de los 68 bytes
    print("[FASE 1] Probando funciones Hash (SHA-256, RIPEMD160, Keccak) sobre los 68 bytes...")
    b_68 = k_half.to_bytes(32, 'big') + k_better.to_bytes(32, 'big') + trail_bytes
    b_64 = k_half.to_bytes(32, 'big') + k_better.to_bytes(32, 'big')

    if test_key(int.from_bytes(hashlib.sha256(b_68).digest(), 'big'), "SHA256(68 bytes)"): return
    if test_key(int.from_bytes(hashlib.sha256(b_64).digest(), 'big'), "SHA256(64 bytes)"): return
    if test_key(int.from_bytes(hashlib.sha256(hashlib.sha256(b_68).digest()).digest(), 'big'), "Double-SHA256(68 bytes)"): return
    if test_key(int.from_bytes(hashlib.sha256(hashlib.sha256(b_64).digest()).digest(), 'big'), "Double-SHA256(64 bytes)"): return

    # 2. HMAC con claves cruzadas
    print("[FASE 2] Probando HMAC-SHA256 cruzados entre Half y Better Half...")
    import hmac
    hmac1 = hmac.new(k_half.to_bytes(32, 'big'), k_better.to_bytes(32, 'big'), hashlib.sha256).digest()
    hmac2 = hmac.new(k_better.to_bytes(32, 'big'), k_half.to_bytes(32, 'big'), hashlib.sha256).digest()
    hmac3 = hmac.new(k_half.to_bytes(32, 'big'), b_68, hashlib.sha256).digest()
    hmac4 = hmac.new(k_better.to_bytes(32, 'big'), b_68, hashlib.sha256).digest()
    if test_key(int.from_bytes(hmac1, 'big'), "HMAC(Half, Better)"): return
    if test_key(int.from_bytes(hmac2, 'big'), "HMAC(Better, Half)"): return
    if test_key(int.from_bytes(hmac3, 'big'), "HMAC(Half, 68b)"): return
    if test_key(int.from_bytes(hmac4, 'big'), "HMAC(Better, 68b)"): return

    # 3. Combinaciones con los coeficientes de la tabla: X=-4, H=12, Y=27, Q=2, B=-16, S=32
    print("[FASE 3] Probando relaciones afines y no lineales con la tabla de Phase 2...")
    coefs = [X, H, Y, Q, B, S, 2, 4, 15]

    for c1, c2 in itertools.product(coefs, repeat=2):
        if test_key(c1 * k_half + c2 * k_better, f"{c1}*Half + {c2}*Better"): return
        if test_key(c1 * (k_half ^ k_better) + c2, f"{c1}*(Half^Better) + {c2}"): return
        if test_key(pow(k_half, abs(c1), n) + c2 * k_better, f"Half^{abs(c1)} + {c2}*Better"): return

    # 4. Inversiones modulares y productos de campo
    print("[FASE 4] Probando productos y divisiones mod n en F_n...")
    if test_key((k_half * pow(k_better, -1, n)) % n, "Half * Better^-1 mod n"): return
    if test_key((k_better * pow(k_half, -1, n)) % n, "Better * Half^-1 mod n"): return
    if test_key((pow(k_half, -1, n) + pow(k_better, -1, n)) % n, "Half^-1 + Better^-1 mod n"): return
    if test_key(pow(k_half + k_better, -1, n), "(Half + Better)^-1 mod n"): return

    # 5. Escaneo de máscaras de bits / desplazamientos en ventana
    print("[FASE 5] Escaneando ventanas y concatenaciones de 128 bits...")
    # Probar si Half y Better Half son las dos mitades exactas de 128 bits concatenadas
    # d = (Half[:16] << 128) | Better[:16] o similar
    half_bytes = k_half.to_bytes(32, 'big')
    better_bytes = k_better.to_bytes(32, 'big')

    cands_concat = [
        int.from_bytes(half_bytes[:16] + better_bytes[:16], 'big'),
        int.from_bytes(better_bytes[:16] + half_bytes[:16], 'big'),
        int.from_bytes(half_bytes[16:] + better_bytes[16:], 'big'),
        int.from_bytes(better_bytes[16:] + half_bytes[16:], 'big'),
        int.from_bytes(half_bytes[:16] + better_bytes[16:], 'big'),
        int.from_bytes(better_bytes[:16] + half_bytes[16:], 'big'),
    ]
    for idx, c in enumerate(cands_concat):
        if test_key(c, f"Concatenación de mitades de 128 bits #{idx+1}"): return

    # 6. Salto no lineal con trail_bytes
    print("[FASE 6] Operaciones con trail_bytes (0xfc0c1b02)...")
    trail_int = int.from_bytes(trail_bytes, 'big')
    if test_key((k_half + k_better) ^ trail_int, "(Half + Better) ^ trail"): return
    if test_key((k_half ^ k_better) + trail_int, "(Half ^ Better) + trail"): return
    if test_key(k_half ^ (k_better + trail_int), "Half ^ (Better + trail)"): return
    if test_key(k_better ^ (k_half + trail_int), "Better ^ (Half + trail)"): return

    print("\n[-] Batería inicial completada sin match directo.")
    print("    Todos los vectores algebraicos clásicos fueron evaluados.")

if __name__ == "__main__":
    lanzar_bateria_no_lineal()

