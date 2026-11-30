"""
Experimento 35: Ataque de Visión Humana y Conexión Emocional/Personal sobre salph_inner y cosmic
Probando:
1. 'followthewhiterabbit' / 'follow_the_white_rabbit' / 'follow the white rabbit'
2. 'meganigma' / 'gsmgmeganigma' / 'meganigma5btc'
3. 'betterhalf' / 'thebetterhalf' / 'halfandbetterhalf'
4. 'littleones' / 'obstacleparc' / 'caribbean' / 'france'
5. 'rabbit' / 'whiterabbit' / 'rabbitsnest' / 'coniglio' / 'bunny'
6. Frases de amor/pareja/salvación y las palabras clave de The Matrix:
   'trinity', 'neo', 'love', 'salvation', 'faith', 'belief', 'believing'
7. El logo de GSMG: 'gsmg', 'gsmgio', 'globallysupportingmygeneration'
8. La linea roja divisoria: 'redline', 'redlinerabbit', 'crossingtheredline'
9. El conejo mirando a la derecha / mirando al agujero: 'rabbithole', 'downtherabbithole'
"""
import base64
import hashlib
from pathlib import Path
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = Path(__file__).resolve().parent

SALPH_RAW = base64.b64decode("".join((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").split()))
COS_RAW = base64.b64decode("".join((BASE_DIR / "ct_cosmic.txt").read_text(encoding="utf-8").split()))

WORDS = [
    # Visuales del conejo y la imagen original
    "followthewhiterabbit",
    "follow_the_white_rabbit",
    "follow_the_white_rabbit.png",
    "followthewhiterabbit.png",
    "follow the white rabbit",
    "whiterabbit",
    "thewhiterabbit",
    "rabbit",
    "rabbithole",
    "downtherabbithole",
    "rabbitsnest",
    "therabbitsnest",
    "therabbitsnestmaycontainawholelotmore",
    "rabbitsfoot",
    "bunny",
    "whitebunny",
    "rabbitinwonderland",
    
    # Nombre del archivo original y títulos de la página
    "meganigma",
    "gsmgmeganigma",
    "gsmg meganigma",
    "gsmg_meganigma",
    "meganigma5btc",
    "5btc",
    "fivebtc",
    "gsmg.io 5 btc puzzle challenge",
    "gsmgio5btcpuzzlechallenge",
    "GSMGIO5BTCPUZZLECHALLENGE",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    
    # La pareja ("better half"), amor y familia
    "betterhalf",
    "thebetterhalf",
    "mybetterhalf",
    "halfandbetterhalf",
    "theprivatekeysbelongtohalfandbetterhalf",
    "littleones",
    "mylittleones",
    "obstacleparc",
    "obstacle park",
    "france",
    "caribbean",
    "ciaobella",
    "ciao bella",
    "ciaobellao",
    "love",
    "truelove",
    "forever",
    "sometimesjustonesecond",
    
    # Salvación y Matrix
    "salvation",
    "salphaseion",
    "salphation",
    "faith",
    "belief",
    "trinity",
    "trinityandneo",
    "neoandtrinity",
    "theone",
    "youaretheone",
    "youretheone",
    "choice",
    "thechoiceisours",
    "freewill",
    "causality",
    
    # Lo que está "frente a sus ojos"
    "infrontofyoureyes",
    "itsinfrontofyoureyes",
    "itsinfrontofyoureyesbutyourenotseeingit",
    "frontofyoureyes",
    "eyes",
    "lookcloser",
    "lookattheimage",
    
    # Elementos de la imagen misma
    "redline",
    "theredline",
    "red line",
    "qr",
    "qrcode",
    "diamond",
    "blue diamond",
    "gsmglogo",
    "theseedisplanted",
    "theflowerblossoms",
    
    # Combinaciones con "enter" y "thispassword"
    "enterwhiterabbit",
    "enterfollowthewhiterabbit",
    "whiterabbitenter",
    "thispasswordiswhiterabbit",
    "thispasswordissalvation",
]

cands = set()
for w in WORDS:
    cands.add(w)
    cands.add(w.lower())
    cands.add(w.upper())
    cands.add(w.capitalize())
    cands.add(w.title())

print(f"Probando {len(cands)} frases visuales y emocionales humanas...")

hits = 0
for cand in cands:
    pw = cand.encode()
    for name, ct_raw in [("salph_inner", SALPH_RAW), ("cosmic", COS_RAW)]:
        for p in (pw, hashlib.sha256(pw).hexdigest().encode()):
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(ct_raw, p, md=md)
                if res and res.get("valido"):
                    hits += 1
                    print(f"[¡¡¡HIT EN {name} ({md})!!!] ('{cand}'): {res}")

print(f"Experimento 35 terminado. Hits: {hits}")

