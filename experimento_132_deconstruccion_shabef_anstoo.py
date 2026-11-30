import base64, hashlib
from gsmg_oracle import evaluar_candidato_aes

def cargar_oraculo(path: str) -> bytes:
    with open(path, 'rb') as f:
        data = f.read().strip()
    return base64.b64decode(data) if not data.startswith(b'Salted__') else data

SALPH_RAW = cargar_oraculo('puzzles/gsmg_5btc/ct_salphaseion.txt')
P32_RAW = cargar_oraculo('puzzles/gsmg_5btc/ct_p32_trailing.txt')

ORACULOS = {
    'salph_inner (80B)': SALPH_RAW,
    'p32_trailing (80B)': P32_RAW
}

def intentar_descifrado(ct_raw: bytes, pwd_bytes: bytes, hash_func):
    md = 'sha256' if hash_func == hashlib.sha256 else 'md5'
    res = evaluar_candidato_aes(ct_raw, pwd_bytes, md=md)
    if res and res.get('valido'):
        return repr(res).encode('utf-8'), 1.0
    return b'', 0.0

# 1. Definir los elementos del puente 'shabef'
# 'shabef our first hint is your last command' [blob1] 'enter' [blob2] 'shabef anstoo'
elements_first_hint = [
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "causality",
    "HASHTHETEXT",
    "hashthetext"
]

elements_last_cmd = [
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "HASHTHETEXT",
    "hashthetext",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
]

elements_ans = [
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "HALF AND BETTER HALF",
    "half and better half",
    "ciaobellao",
    "ciao bella o",
    "theone",
    "thispassword",
    "matrixsumlist",
    "6108766549978798108108736759668"
]

frases_literales = [
    "our first hint is your last command",
    "our first hint is your last command anstoo",
    "our first hint is your last command enter anstoo",
    "our first hint is your last command\nanstoo",
    "our first hint is your last command\nenter\nanstoo",
    "four first hint is your last command",
    "four first hint is your last command anstoo",
    "anstoo",
    "ans too",
    "ans",
    "answer",
    "answer too"
]

candidatos_base = set()

# A. Frases literales
for f in frases_literales:
    candidatos_base.add(f)
    candidatos_base.add(f.replace(" ", ""))
    candidatos_base.add(f.upper())
    candidatos_base.add(f"thispassword {f}")
    candidatos_base.add(f"thispassword\n{f}")
    candidatos_base.add(f"thispassword:{f}")

# B. Cruces First Hint x Last Command x Ans
for h in elements_first_hint:
    for c in elements_last_cmd:
        # Combinar h y c
        candidatos_base.add(f"{h}{c}")
        candidatos_base.add(f"{h} {c}")
        candidatos_base.add(f"{h}\n{c}")
        candidatos_base.add(f"{h}\nenter\n{c}")
        
        # Con ans
        for a in elements_ans:
            candidatos_base.add(f"{h}{c}{a}")
            candidatos_base.add(f"{h} {c} {a}")
            candidatos_base.add(f"{h}\n{c}\n{a}")
            candidatos_base.add(f"{h}\nenter\n{a}")
            candidatos_base.add(f"{c}\nenter\n{a}")
            candidatos_base.add(f"{h}{a}")
            candidatos_base.add(f"{c}{a}")

print(f"Total candidatos generados: {len(candidatos_base)}")

# Generar variantes de clave: hex(sha256), raw sha256, literal, literal+\n
candidatos_pw = set()
for cand in candidatos_base:
    b = cand.encode('utf-8')
    h_hex = hashlib.sha256(b).hexdigest().encode('utf-8')
    h_raw = hashlib.sha256(b).digest()
    candidatos_pw.add(h_hex)
    candidatos_pw.add(h_raw)
    candidatos_pw.add(b)
    candidatos_pw.add(b + b'\n')

print(f"Total variantes de clave a probar: {len(candidatos_pw)}")

hits = []
ops = 0

for oname, ct_raw in ORACULOS.items():
    for pw in candidatos_pw:
        for hfunc in [hashlib.sha256, hashlib.md5]:
            ops += 1
            pt, ratio = intentar_descifrado(ct_raw, pw, hfunc)
            if pt:
                hits.append((oname, pw[:40], hfunc.__name__, pt, ratio))
                print(f"🎯 [HIT EN {oname}] KDF: {hfunc.__name__} | Ratio: {ratio:.2f}")
                print(f"   Clave: {repr(pw[:40])}")
                print(f"   Texto: {pt}")

print("==================================================================")
print(f"Operaciones ejecutadas: {ops:,}")
print(f"Hits legítimos encontrados: {len(hits)}")
print("==================================================================")

