import hashlib
import binascii
import base64
from gsmg_oracle import evaluar_candidato_aes

# Oraculos
with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_salphaseion.txt', 'rb') as f:
    salph_raw = base64.b64decode(f.read().strip())
salt_salph = salph_raw[8:16]
ct_salph = salph_raw[16:]

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_p32_trailing.txt', 'rb') as f:
    p32_raw = base64.b64decode(f.read().strip())
salt_p32 = p32_raw[8:16]
ct_p32 = p32_raw[16:]

def test_oracle(name, salt, ct, key_candidate, desc=""):
    ct_raw = b"Salted__" + salt + ct
    pw_b = key_candidate.encode('utf-8', errors='ignore')
    for kdf in ['md5', 'sha256']:
        res = evaluar_candidato_aes(ct_raw, pw_b, md=kdf)
        if res and res.get("valido"):
            print(f"[{name} MATCH (gsmg_oracle)!] KDF={kdf} | Key='{key_candidate}' | Desc={desc} -> {res}")
            return True
    return False

# Construyamos la lista de candidatos
phrases = [
    # Respuestas de fases
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theflowerblossoms",
    "causality",
    "jacquefresco",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "HALFANDBETTERHALF",
    "halfandbetterhalf",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
    
    # Comandos literales
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "firsthintisyourlastcommand",
    "yourlastcommand",
    "firsthint",
    "ourfirsthint",
    "fourfirsthint",
    "lastcommand",
    "anstoo",
    "ans",
    "answer",
    "answertoo",
    
    # Audio Decentraland
    "HASHTHETEXT",
    "hashthetext",
    "hash the text",
    
    # Poema 2020 lineas
    "Roses are White but often Red.",
    "rosesarewhitebutoftenred",
    "Yellow has a number and so does Blue.",
    "yellowhasanumberandsodoesblue",
    "Go back to the first puzzle piece without further ado.",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "gobacktothefirstpuzzlepiece",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "itmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmore",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "therabbitsnestmaycontainawholelotmore",
    "rabbitsnest",
    "rabbit nest",
    "Hush hush.",
    "hushhush",
    "hush hush",
    "hush",
    
    # Imagen genesis texto
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "GSMG.IO 5 BTC PUZZLE CHALLENGE",
    "GSMGIO5BTCPUZZLECHALLENGE",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    
    # Tokens SalPhaseIon
    "matrixsumlist",
    "enter",
    "lastwordsbeforearchichoice",
    "thispassword",
    "theone",
    "ciaobella",
    "SalPhaseIon",
    "salphaseion",
    "cosmicduality",
    "Cosmic Duality",
    "yinyang",
    "yin yang",
    "yingyang",
    "ying yang",
]

# Probar candidatos directos y sus sha256
candidates = []
for p in phrases:
    candidates.append((p, f"raw_{p[:20]}"))
    # sha256 hex
    h = hashlib.sha256(p.encode()).hexdigest()
    candidates.append((h, f"sha256_{p[:20]}"))
    # sha256 raw/bytes
    # md5
    m = hashlib.md5(p.encode()).hexdigest()
    candidates.append((m, f"md5_{p[:20]}"))

# Combinaciones "first hint" + "anstoo" o "shabef"
for p1 in ["theflowerblossomsthroughwhatseemstobeaconcretesurface", "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75", "theseedisplanted", "theseedisplantedwhenoppositesattract"]:
    for p2 in ["enter", "anstoo", "theone", "yinyang"]:
        combo = p1 + p2
        candidates.append((combo, f"combo_{p1[:10]}_{p2}"))
        candidates.append((hashlib.sha256(combo.encode()).hexdigest(), f"sha_combo_{p1[:10]}_{p2}"))

print(f"Probando {len(candidates)} candidatos contra salph_inner y p32_trailing...")
hits = 0
for cand, desc in candidates:
    if test_oracle("salph_inner", salt_salph, ct_salph, cand, desc):
        hits += 1
    if test_oracle("p32_trailing", salt_p32, ct_p32, cand, desc):
        hits += 1

print(f"Total aciertos: {hits}")

