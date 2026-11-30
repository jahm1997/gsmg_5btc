import hashlib
import binascii
import base64
from gsmg_oracle import evaluar_candidato_aes

line1 = 'U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z'
raw1 = base64.b64decode(line1)
salt1 = raw1[8:16]
ct1 = raw1[16:] # exactly 32 bytes!

def test_key_line1(key_candidate, desc=""):
    b_cand = key_candidate if isinstance(key_candidate, bytes) else key_candidate.encode('utf-8', errors='ignore')
    for kdf in ['md5', 'sha256']:
        res = evaluar_candidato_aes(raw1, b_cand, md=kdf)
        if res and res.get("valido"):
            print(f"[Line1 MATCH (gsmg_oracle)!] KDF={kdf} | Key='{key_candidate[:40]}' | Desc={desc} -> {res}")
            return True
    return False

# Banco de candidatos:
cands = [
    # Instrucciones de la sopa
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "four first hint is your last command",
    "fourfirsthintisyourlastcommand",
    "first hint is your last command",
    "your last command",
    "yourlastcommand",
    "HASHTHETEXT",
    "hashthetext",
    "anstoo",
    "ans too",
    "thispassword",
    "this password",
    "enter",
    "theone",
    "ciaobella",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theflowerblossoms",
    "theseedisplanted",
    "causality",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "HALFANDBETTERHALF",
    "halfandbetterhalf",
    "rosesarewhitebutoftenred",
    "Roses are White but often Red.",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiece",
    "hushhush",
    "Hush hush.",
    "6108766549978798108108736759668",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
]

# Probar candidatos directos y sus sha256
all_cands = []
for c in cands:
    all_cands.append((c, "raw"))
    all_cands.append((hashlib.sha256(c.encode()).hexdigest(), "sha256"))

print(f"Probando {len(all_cands)} candidatos contra Line 1 de salph_inner (32B)...")
hits = 0
for cand, desc in all_cands:
    if test_key_line1(cand, desc):
        hits += 1

print(f"Total aciertos en Line 1: {hits}")

