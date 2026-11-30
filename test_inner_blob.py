import hashlib
import itertools
from aes_engine import try_decrypt

BLOB_INNER = (
    "U2FsdGVkX1+0Wl49gnWTyiimluu7V3+vl7st0gUt9sWDzNLxDmlPMsDSiuW2a46z"
    "gKlIi8aaqY5gpJPPEzW1n9n3/26qs4zstWtPKF8Zs/BTNN4IiEh4qu18mdC0NAv4"
)

# Diccionario de candidatos derivados de las pistas
# Pista: "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."

candidatos_base = [
    # Citas directas y frases clave
    "raisingthestakeswithoutextrachancesofwinning",
    "raisingthestakes",
    "withoutextrachancesofwinning",
    "afubcdkingandoraclequeenthingkymvps",
    "afubcdkingoraclequeenthingkymvps",
    "fubcdkingoraclequeen",
    "fubcdking",
    "oraclequeen",
    "thingkymvps",
    "sadboard",
    "aswideasthefirstoneseen",
    "wideasthefirstoneseen",
    "thefirstoneseen",
    "board14",
    "fourteen",
    "14",
    "14x14",
    "thematrixhasyou",
    "neo",
    "matrix",
    "halfandbetterhalf",
    "half",
    "betterhalf",
    "betterhalves",
    "theprivatekeysbelongtohalfandbetterhalf",
    "theprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "incaseyoumanagetocrackthis",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    # Variaciones de tablero y ajedrez
    "kingqueen",
    "fubcdoracle",
    "fubcdoralethingkymvps",
    "fubcdoralethingkymvpsjqzxw",
    "fubcdoraclethingkymvps",
    "oracle",
    "fubcd",
    # Overflow / boundary test (referencia al buffer bug > 300 chars)
    "A" * 300,
    "A" * 301,
    "A" * 500,
    "0" * 300,
    "0" * 301,
]

def probar_candidatos(lista):
    count = 0
    for cand in lista:
        # 1. Probar en texto plano
        for kdf in ['md5', 'sha256']:
            ok, res = try_decrypt(BLOB_INNER, cand, kdf)
            count += 1
            if ok:
                return cand, kdf, "plain", res
            
        # 2. Probar como sha256(cand)
        cand_sha = hashlib.sha256(cand.encode('utf-8')).hexdigest()
        for kdf in ['md5', 'sha256']:
            ok, res = try_decrypt(BLOB_INNER, cand_sha, kdf)
            count += 1
            if ok:
                return cand, kdf, "sha256", res
                
        # 3. Probar sha256 en mayúsculas
        cand_sha_upper = cand_sha.upper()
        for kdf in ['md5', 'sha256']:
            ok, res = try_decrypt(BLOB_INNER, cand_sha_upper, kdf)
            count += 1
            if ok:
                return cand, kdf, "sha256_upper", res

    return None, None, count, None

if __name__ == "__main__":
    print(f"Probando {len(candidatos_base)} candidatos iniciales...")
    cand, kdf, modo, res = probar_candidatos(candidatos_base)
    if cand:
        print(f"¡¡¡ÉXITO!!! Contraseña encontrada: {cand} ({modo}, kdf={kdf})")
        print("Resultado:", res)
    else:
        print(f"No hubo match en los primeros {modo} intentos. Expandiendo hipótesis...")

