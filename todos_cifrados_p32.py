"""Adaptacion de `todos_cifrados.py` de jahm1997 para apuntar a ct_p32_trailing.

Su script original (puzzles/gsmg_5btc/todos_cifrados.py, 2026-11-07) ya prueba toda
la matriz de cifrados OpenSSL x KDF, pero tiene el blob FIJADO a salph_inner, asi que
nunca se aplico a p32_trailing. Aqui se reutiliza su matriz exacta y se cambian tres
cosas:

  1. El blob: ahora p32_trailing (salt b45a5e3d827593ca).
  2. El oraculo: el suyo exige ratio imprimible > 0.8, y el plano de este candado
     podria ser 64 B de material de clave en crudo (el mensaje anterior dice
     "the private keys belong to half and better half"), que NO es imprimible.
     Se anaden los criterios de dos claves secp256k1, hex-64 y WIF con checksum.
  3. El vocabulario: se amplia con el material de la Fase 3.2, la cadena verificada
     de las 4 respuestas del puzzle, BIP39 y el vocabulario del walkthrough.

NO modifica ningun archivo del repositorio.
"""
import base64
import hashlib
import itertools
import os
import re
import sys
import time

from Crypto.Cipher import AES, ARC4, CAST, DES, DES3, Blowfish

BASE = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
ORDEN_SECP256K1 = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
HEX_CHARS = set(b"0123456789abcdefABCDEF")
PRINTABLE = set(range(32, 127)) | {9, 10, 13}
B58 = b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
B58_INDEX = {c: i for i, c in enumerate(B58)}


def cargar_blob(nombre):
    with open(os.path.join(BASE, nombre), encoding="utf-8") as fh:
        crudo = base64.b64decode(fh.read().strip().replace("\n", "").replace(" ", ""))
    assert crudo[:8] == b"Salted__", nombre
    return crudo[8:16], crudo[16:]


SALT, CT = cargar_blob("ct_p32_trailing.txt")


def evp(password, md, largo_clave, largo_iv):
    """EVP_BytesToKey de OpenSSL. Identico al de jahm1997."""
    bloque = b""
    acumulado = b""
    while len(acumulado) < largo_clave + largo_iv:
        bloque = hashlib.new(md, bloque + password + SALT).digest()
        acumulado += bloque
    return acumulado[:largo_clave], acumulado[largo_clave:largo_clave + largo_iv]


def es_wif(cuerpo):
    if len(cuerpo) not in (51, 52) or any(b not in B58_INDEX for b in cuerpo):
        return False
    numero = 0
    for b in cuerpo:
        numero = numero * 58 + B58_INDEX[b]
    ancho = 38 if len(cuerpo) == 52 else 37
    try:
        crudo = numero.to_bytes(ancho, "big")
    except OverflowError:
        return False
    if crudo[0] != 0x80:
        return False
    esperado = hashlib.sha256(hashlib.sha256(crudo[:-4]).digest()).digest()[:4]
    return esperado == crudo[-4:]


def evaluar(plano, tam_bloque, estado):
    """Oraculo ampliado. Devuelve el criterio que dispara, o None."""
    relleno = plano[-1]
    if 1 <= relleno <= tam_bloque and plano[-relleno:] == bytes([relleno]) * relleno:
        estado["pad_ok"] += 1
        cuerpo = plano[:-relleno]
    else:
        cuerpo = plano  # RC4 y los modos sin relleno
    if not cuerpo:
        return None
    if len(cuerpo) == 64:
        k1 = int.from_bytes(cuerpo[:32], "big")
        k2 = int.from_bytes(cuerpo[32:], "big")
        if 0 < k1 < ORDEN_SECP256K1 and 0 < k2 < ORDEN_SECP256K1:
            return "A_DOS_CLAVES"
        if all(b in HEX_CHARS for b in cuerpo):
            return "B_HEX64"
    if es_wif(cuerpo):
        return "C_WIF"
    if len(cuerpo) > 8 and all(b in PRINTABLE for b in cuerpo):
        return "D_LEGIBLE"
    return None


def descifrados(password, md):
    """La MISMA matriz de cifrados del script de jahm1997."""
    salidas = []
    for largo in (16, 24, 32):
        clave, iv = evp(password, md, largo, 16)
        try:
            salidas.append((f"AES-{largo * 8}-CBC", AES.new(clave, AES.MODE_CBC, iv).decrypt(CT), 16))
        except Exception:
            pass
        try:
            salidas.append((f"AES-{largo * 8}-ECB", AES.new(clave, AES.MODE_ECB).decrypt(CT), 16))
        except Exception:
            pass
    clave, iv = evp(password, md, 24, 8)
    for nombre, modo in (("3DES-CBC", DES3.MODE_CBC), ("3DES-ECB", DES3.MODE_ECB)):
        try:
            cifra = DES3.new(clave, modo, iv) if modo == DES3.MODE_CBC else DES3.new(clave, modo)
            salidas.append((nombre, cifra.decrypt(CT), 8))
        except Exception:
            pass
    clave, iv = evp(password, md, 8, 8)
    try:
        salidas.append(("DES-CBC", DES.new(clave, DES.MODE_CBC, iv).decrypt(CT), 8))
    except Exception:
        pass
    clave, iv = evp(password, md, 16, 8)
    for nombre, mod, modo in (("Blowfish-CBC", Blowfish, Blowfish.MODE_CBC),
                              ("Blowfish-ECB", Blowfish, Blowfish.MODE_ECB),
                              ("CAST5-CBC", CAST, CAST.MODE_CBC)):
        try:
            cifra = mod.new(clave, modo, iv) if "CBC" in nombre else mod.new(clave, modo)
            salidas.append((nombre, cifra.decrypt(CT), 8))
        except Exception:
            pass
    clave = evp(password, md, 16, 0)[0]
    try:
        salidas.append(("RC4", ARC4.new(clave).decrypt(CT), 1))
    except Exception:
        pass
    return salidas


def control_positivo():
    """Cifra 64 B de clave con una passphrase conocida y comprueba que se detecta."""
    clave, iv = evp(b"control", "sha256", 32, 16)
    material = os.urandom(64)
    blob = AES.new(clave, AES.MODE_CBC, iv).encrypt(material + bytes([16]) * 16)
    clave2, iv2 = evp(b"control", "sha256", 32, 16)
    estado = {"pad_ok": 0}
    got = evaluar(AES.new(clave2, AES.MODE_CBC, iv2).decrypt(blob), 16, estado)
    return got == "A_DOS_CLAVES"


def vocabulario():
    """El de jahm1997, mas el material de la Fase 3.2 y las 4 respuestas verificadas."""
    suyas = [
        "thispassword", "enter", "enterthispassword", "thispasswordenter",
        "matrixsumlist", "lastwordsbeforearchichoice",
        "matrixsumlistenterlastwordsbeforearchichoicethispassword",
        "sha256", "anstoo", "santo", "salvation", "savior", "theone", "causality",
        "neo", "matrix", "oracle", "architect", "yellowblueprimes", "yinyang",
        "lucy", "gsmg", "helpusbuildit", "whiterabbit", "alice",
        "ourfirsthintisyourlastcommand", "yourlastcommand", "firsthint", "lastcommand",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "6108766549978798108108736759668", "64", "8", "128", "104", "101010",
        "42", "127", "86", "8686",
    ]
    hexg = ("0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
            "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D69542065"
            "6854")
    fen = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
    r1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
    r3 = "causalitySafenetLunaHSM11110" + hexg + fen
    r32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    fase32 = [
        r1, "causality", r3, r32,
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "thematrixhasyou", "THEMATRIXHASYOU", "ciaobellao", "ciaobella",
        "halfandbetterhalf", "sadboard", "FUBCDORA.LETHINGKYMVPS.JQZXW",
        "returntothesourcecodes", "reinsertingtheprimebasics", "hundredfourty", "140",
        "jacquefresco", "giveitjustonesecond", "heisenbergsuncertaintyprinciple",
        "oneforonefourforone", "ebcdic1141", "1141", r1 + "causality" + r3 + r32,
    ]
    palabras = set(suyas) | set(fase32)
    try:
        with open(os.path.join(BASE, "bip39_english.txt"), encoding="utf-8") as fh:
            palabras |= {w.strip() for w in fh if w.strip()}
    except OSError:
        pass
    try:
        with open(os.path.join(BASE, "hj_docs_WALKTHROUGH.md"), encoding="utf-8",
                  errors="replace") as fh:
            palabras |= {w.lower() for w in re.findall(r"[A-Za-z]{4,18}", fh.read())}
    except OSError:
        pass
    return sorted(p for p in palabras if p)


def main():
    print(f"blob: p32_trailing | salt {SALT.hex()} | {len(CT)} B de cifrado")
    print(f"CONTROL POSITIVO: {'PASA' if control_positivo() else 'FALLA'}")
    if not control_positivo():
        return 1
    palabras = vocabulario()
    kdfs = ("md5", "sha1", "sha256", "sha512")
    print(f"vocabulario: {len(palabras):,} | KDF: {len(kdfs)} | cifrados: 12")
    estado = {"pad_ok": 0}
    inicio = time.time()
    total = 0
    aciertos = 0
    for palabra in palabras:
        crudo = palabra.encode()
        for password in (crudo, hashlib.sha256(crudo).hexdigest().encode()):
            for md in kdfs:
                for nombre, plano, bloque in descifrados(password, md):
                    total += 1
                    criterio = evaluar(plano, bloque, estado)
                    if criterio:
                        aciertos += 1
                        print(f"*** {criterio} [{nombre} kdf={md}] pw={palabra[:60]!r}",
                              flush=True)
                        print(f"    plano: {plano[:90]!r}", flush=True)
    segundos = time.time() - inicio
    print(f"\n{total:,} descifrados en {segundos:.0f}s | padding-ok {estado['pad_ok']} "
          f"| aciertos {aciertos}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
