#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 147: Desbloqueo específico de p32_trailing (80 bytes, sal b45a5e3d827593ca)
Probando:
1. Frases y variaciones del acertijo de ajedrez ("Raising the stakes...", "fubcd-king...", "sad board...")
2. Todas las frases clave del texto descifrado del Arquitecto
3. La sentencia completa del VIC y sus fragmentos (HALF AND BETTER HALF, etc.)
4. Coordenadas y notaciones de ajedrez
5. Hash SHA-256 (estándar OpenSSL) de cada candidato
"""
import base64, hashlib, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

p_trailing = os.path.join(BASE_DIR, "ct_p32_trailing.txt")
raw = open(p_trailing, "rb").read().strip()
try: blob = base64.b64decode(raw)
except Exception: blob = raw
assert blob.startswith(b"Salted__")
SALT = blob[8:16]
CT = blob[16:]
print(f"p32_trailing cargado: salt={SALT.hex()}, ct={len(CT)} bytes")

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""
    kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_pw(candidate):
    passwords = {candidate}
    # OpenSSL hex sha256
    h = hashlib.sha256(candidate.encode("utf-8", errors="ignore")).hexdigest()
    passwords.add(h)
    passwords.add(hashlib.sha256(h.encode("utf-8")).hexdigest())

    for pw in passwords:
        for md in ("sha256", "md5"):
            k, iv = evp(pw, SALT, md)
            d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
            try:
                p = d.update(CT) + d.finalize()
                pad = p[-1]
                if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                    pt = p[:-pad]
                    printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                    ratio = printable / max(1, len(pt))
                    if ratio >= 0.65:
                        print(f"\n==========================================")
                        print(f"*** ¡¡¡DESCIFRADO EXITOSO DE P32_TRAILING!!! ***")
                        print(f"Clave: '{pw}' (desde '{candidate}')")
                        print(f"KDF: {md}")
                        print(f"Plaintext: {pt.decode('utf-8', errors='replace')}")
                        print(f"==========================================")
                        return True
                    elif any(pt.startswith(pfx) for pfx in [b"5", b"K", b"L"]) and ratio > 0.4:
                        print(f"\n*** ¡Posible WIF en p32_trailing! pt: {pt} ***")
            except Exception:
                pass
    return False

candidatos = [
    # 1. El acertijo de ajedrez completo y fragmentos
    "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "raising the stakes without extra chances of winning a fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "raisingthestakeswithoutextrachancesofwinningafubcdkingoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
    "raisingthestakeswithoutextrachancesofwinning",
    "raising the stakes without extra chances of winning",
    "without extra chances of winning",
    "withoutextrachancesofwinning",
    "afubcdkingandoraclequeenthingkymvps",
    "afubcdkingandoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
    "a fubcd-king & oracle-queen, thingky mvps",
    "fubcd-king & oracle-queen, thingky mvps",
    "fubcdkingoraclequeenthingkymvps",
    "fubcd king oracle queen thingky mvps",
    "fubcdking",
    "oraclequeen",
    "thingkymvps",
    "fubcd",
    "oracle",
    "thingky",
    "mvps",
    "on a sad board but as wide as the first one seen",
    "onasadboardbutaswideasthefirstoneseen",
    "a sad board but as wide as the first one seen",
    "asadboardbutaswideasthefirstoneseen",
    "as wide as the first one seen",
    "aswideasthefirstoneseen",
    "sad board",
    "sadboard",
    "sad",

    # 2. El alfabeto VIC y variantes
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "FUBCDORA.LETHINGKYMVPS/JQZXW",
    "fubcdora/lethingkymvpszjqwx.",
    "FUBCDORALETHINGKYMVPSJQZXW",
    "fubcdoralethingkymvpsjqzxw",

    # 3. La sentencia del VIC descifrada
    "IN CASE YOU MANAGE TO CRACK THIS, THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF, AND THEY ALSO NEED FUNDS TO LIVE.",
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "in case you manage to crack this the private keys belong to half and better half and they also need funds to live",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "the private keys belong to half and better half and they also need funds to live",
    "theprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF",
    "the private keys belong to half and better half",
    "theprivatekeysbelongtohalfandbetterhalf",
    "THE PRIVATE KEYS",
    "the private keys",
    "theprivatekeys",
    "HALF AND BETTER HALF",
    "half and better half",
    "halfandbetterhalf",
    "HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "half and better half and they also need funds to live",
    "halfandbetterhalfandtheyalsoneedfundstolive",
    "THEY ALSO NEED FUNDS TO LIVE",
    "they also need funds to live",
    "theyalsoneedfundstolive",
    "funds to live",
    "fundstolive",

    # 4. Frases del Monólogo del Arquitecto
    "I've designed you a beautiful strategic position. One for one, four for one.",
    "I've designed you a beautiful strategic position",
    "ivedesignedyouabeautifulstrategicposition",
    "a beautiful strategic position",
    "abeautifulstrategicposition",
    "strategic position",
    "strategicposition",
    "One for one, four for one",
    "one for one, four for one",
    "oneforonefourforone",
    "oneforone",
    "fourforone",
    "1 for 1, 4 for 1",
    "1for14for1",
    "RETURN TO THE SOURCE CODES",
    "return to the source codes",
    "returntothesourcecodes",
    "RETURN TO THE SOURCE CODES, ALLOWING A TEMPORARY DISSEMINATION OF THE CODE YOU HOPEFULLY CARRY, REINSERTING THE PRIME BASICS",
    "returntothesourcecodesallowingatemporarydisseminationofthecodeyouhopefullycarryreinsertingtheprimebasics",
    "REINSERTING THE PRIME BASICS",
    "reinserting the prime basics",
    "reinsertingtheprimebasics",
    "PRIME BASICS",
    "prime basics",
    "primebasics",
    "TWENTY-THREE CIPHERS, SIXTEEN ENCRYPTIONS AND/OR SEVEN INTERTWINED PASSWORDS",
    "twenty-three ciphers, sixteen encryptions and/or seven intertwined passwords",
    "twentythreecipherssixteenencryptionsandorsevenintertwinedpasswords",
    "twentythreecipherssixteenencryptionssevenintertwinedpasswords",
    "BRUTE FORCING MIGHT BE REQUIRED",
    "brute forcing might be required",
    "bruteforcingmightberequired",
    "WORTH HUNDRED FOURTY OF THE INVESTMENT",
    "worth hundred fourty of the investment",
    "worthhundredfourtyoftheinvestment",
    "hundred fourty",
    "hundredfourty",
    "140",
    "I REALLY HOPE YOU'RE THE ONE. CIAO BELLA. O",
    "i really hope you're the one. ciao bella. o",
    "ireallyhopeyouretheoneciaobellao",
    "I REALLY HOPE YOU'RE THE ONE. CIAO BELLA",
    "ireallyhopeyouretheoneciaobella",
    "I REALLY HOPE YOU'RE THE ONE",
    "ireallyhopeyouretheone",
    "THE ONE",
    "the one",
    "theone",
    "CIAO BELLA. O",
    "ciao bella. o",
    "ciaobellao",
    "CIAO BELLA",
    "ciao bella",
    "ciaobella",

    # 5. La clave de Beaufort de la fase
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "The Matrix has you",
    "the matrix has you",
    "Wake up, you... The Matrix has you.",
    "wake up you the matrix has you",
    "wakeupyouthematrixhasyou",
    "WHY AM I HERE",
    "why am i here",
    "whyamihere",

    # 6. Representaciones de tablero 14x14
    # Una casilla 14 de ancho: columnas a..n, filas 1..14
    "14x14",
    "14*14",
    "196",
    "sad board",
    "14",
]

print(f"Probando {len(candidatos)} candidatos clave contra p32_trailing...")
hits = 0
for c in candidatos:
    if test_pw(c):
        hits += 1
        break

if hits == 0:
    print(f"Ningún candidato de texto/frases abrió directamente p32_trailing.")

