"""
Exp 526: Pensamiento Humano Directo (Sin Fuerza Bruta Ciega):
1) Pista oficial de Jrk Bgrt (2021-04-01):
   "R=18, A=1, B=2. Could also be 21 or 1812 bit. Sometimes I'm glad I don't have to solve this puzzle myself."
   ¿Que hizo un humano aqui?
   - Tomo las primeras letras de RABBIT: R=18, A=1, B=2 (A1Z26: A=1..Z=26).
   - O las sumo (18+1+2 = 21) o las concateno (1812)!
   - ¿Y si dbbi (91 chars a..i -> digitos 1..9) y faed (570 chars a..i -> digitos 1..9) NO son un entero gigante en Base-10 pasado a Hex, sino una cadena A1Z26 concatenada (como 1812 = R,A,B) donde los '0' de J=10 y T=20 fueron 'zeroed out' (eliminados), o donde los pares/grupos suman letras A..Z (como 18+1+2=21=U)?
   - ¿Y si en lugar de A1Z26 hacia adelante, probamos decodificar dbbi y faed segmentando en (1..26) con programacion dinamica / Viterbi de palabras inglesas reales (incluyendo restaurar '0' despues de 1 o 2 para J=10 y T=20)?
2) Las 6 laminas de Cosmic Duality (cosmic-duality_compress.pdf) subidas por jahm1997:
   - Lamina 1: "A wooden twin doll from West Africa's Hausa tribe depicts twins as both two beings and one..."
   - Lamina 2: "LE MIROIR DE LA VIE ET DE LA MORT"
   - Lamina 3: "Harmony from a Divided Universe" (Shiva atop a tamed demon and a bull, yin and yang)
   - Lamina 4: Ra (gato con orejas de conejo) cortando la cabeza de la serpiente Apophis ("cutting off the demon's head", "Every night, the snake demon, Apophis, spirit of darkness, attacked the sun god, Ra, seen here as a cat... Ra solved that problem by cutting off the demon's head")
   - Lamina 5: Escher "Scapegoat" ("opposing a white to a black goat and archetypal figures of evil and good-Satan to Christ")
   - Lamina 6: "PORTAE LVCIS" ("Hec est porta Tetragramaton iusti intrabunt per eam", 10 esferas del Arbol de la Vida: 3 columnas - izquierda femenina, derecha masculina, linea media armonizadora).
     ¡OJO! En Portae Lucis hay 10 esferas:
     Columna derecha (masculina, 3 esferas: Chokhmah=2, Chesed=4, Netzach=7)
     Columna izquierda (femenina, 3 esferas: Binah=3, Gevurah=5, Hod=8)
     Columna central (armonizadora, 4 esferas: Keter=1, Tiferet=6, Yesod=9, Malkuth=10/0)!
     ¡MIRA ESOS NUMEROS!
     Derecha: {2, 4, 7} -> {b, d, g}
     Izquierda: {3, 5, 8} -> {c, e, h}
     Centro: {1, 6, 9, 0} -> {a, f, i, o}!
     ¿Que pasa si en dbbi y faed la "linea media armonizadora" (o Malkuth=0) se "zeroes out" -> se convierte en '0', o si "cutting off the demon's head" es literalmente cortar la cabeza de la serpiente (los primeros N caracteres de faed/dbbi, o la cabeza de la espiral)?
"""
import base64
import hashlib
import re
import time
from pathlib import Path
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent

def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))

t0 = time.time()
print("Hola jahm1997!")
ct_p2 = load_ct("ct_phase2.txt")
res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
ct_p32 = load_ct("ct_phase32.txt")
res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p2 and res_p32
print(f"[OK] Controles positivos verificados: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")

raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
p0, agda, cfob, _, _ = raw.split("z")
DBBI, abba1, FAED = p0[:91], p0[91:195], p0[195:]
print(f"Longitudes exactas: len(DBBI)={len(DBBI)}, len(FAED)={len(FAED)}")

DBBI_DIGS = "".join(str(ord(c) - ord('a') + 1) for c in DBBI)
FAED_DIGS = "".join(str(ord(c) - ord('a') + 1) for c in FAED)

# --- PARTE 1: AUDITORIA A1Z26 DIRECTA ("R=18, A=1, B=2 -> 1812 or 21") ---
# Cargamos vocabulario del libro + ingles comun para segmentar con DP (Viterbi) una cadena de digitos en letras A=1..Z=26
with open("formulas/texto.txt", "r", encoding="utf-8", errors="ignore") as f:
    book_text = f.read().lower()
book_words = set(re.findall(r"[a-z]{3,15}", book_text))
common_words = {
    "the", "and", "for", "are", "but", "not", "you", "all", "any", "can", "had", "her", "was", "one", "our", "out",
    "day", "get", "has", "him", "his", "how", "man", "new", "now", "old", "see", "two", "way", "who", "boy", "did",
    "its", "let", "put", "say", "she", "too", "use", "key", "password", "passphrase", "matrix", "sum", "list",
    "enter", "last", "words", "before", "archichoice", "this", "first", "hint", "your", "command", "salvation",
    "phase", "ion", "cosmic", "duality", "rabbit", "white", "follow", "prime", "numbers", "zero", "door", "another",
    "yinyang", "yin", "yang", "serpent", "snake", "cat", "head", "tree", "life", "mirror", "death", "shiva", "twins"
}
vocab = (book_words | common_words)

def a1z26_encode_no_zero(word):
    # A=1..Z=26, stripping '0' (so J=10->1, T=20->2)
    s = "".join(str(ord(c) - ord('a') + 1) for c in word)
    return s.replace("0", "")

def a1z26_encode_exact(word):
    return "".join(str(ord(c) - ord('a') + 1) for c in word)

# Map digit patterns to words
pat_exact = {}
pat_nozero = {}
for w in vocab:
    if len(w) >= 4:
        pe = a1z26_encode_exact(w)
        pn = a1z26_encode_nozero = a1z26_encode_no_zero(w)
        pat_exact.setdefault(pe, []).append(w)
        pat_nozero.setdefault(pn, []).append(w)

hits_dbbi_exact = []
hits_dbbi_nozero = []
for pe, ws in pat_exact.items():
    if len(pe) >= 6 and pe in DBBI_DIGS:
        hits_dbbi_exact.append((pe, ws[:3]))
for pn, ws in pat_nozero.items():
    if len(pn) >= 6 and pn in DBBI_DIGS:
        hits_dbbi_nozero.append((pn, ws[:3]))

hits_faed_exact = []
hits_faed_nozero = []
for pe, ws in pat_exact.items():
    if len(pe) >= 7 and pe in FAED_DIGS:
        hits_faed_exact.append((pe, ws[:3]))
for pn, ws in pat_nozero.items():
    if len(pn) >= 7 and pn in FAED_DIGS:
        hits_faed_nozero.append((pn, ws[:3]))

print(f"\n[A1Z26 Audit] Substrings de palabras (>=6 digitos en DBBI, >=7 en FAED):")
print(f"  DBBI exact matches (>=6 digs): {len(hits_dbbi_exact)} -> {hits_dbbi_exact[:8]}")
print(f"  DBBI no-zero matches (>=6 digs): {len(hits_dbbi_nozero)} -> {hits_dbbi_nozero[:8]}")
print(f"  FAED exact matches (>=7 digs): {len(hits_faed_exact)} -> {hits_faed_exact[:8]}")
print(f"  FAED no-zero matches (>=7 digs): {len(hits_faed_nozero)} -> {hits_faed_nozero[:8]}")

# Tambien probemos el otro sentido de "R=18, A=1, B=2. Could also be 21 or 1812":
# ¿Y si sumamos en bloques de N digitos (1..26 -> A..Z) en DBBI y FAED?
print("\n[A1Z26 Sumas por bloque] Sumar grupos de k digitos en DBBI (91 = 7x13) y FAED (570 = 2x3x5x19):")
for name, digs, ks in [("DBBI", DBBI_DIGS, [2, 3, 7, 13]), ("FAED", FAED_DIGS, [2, 3, 5, 6, 10, 15, 19])]:
    for k in ks:
        grupos = [digs[i:i+k] for i in range(0, len(digs) - k + 1, k)]
        letras_mod26 = "".join(chr((sum(int(d) for d in g) - 1) % 26 + ord('a')) for g in grupos)
        print(f"  {name} sum(k={k:2d}) -> len={len(letras_mod26):3d}: {letras_mod26[:55]}")

# --- PARTE 2: PORTAE LVCIS (10 ESFERAS / 3 COLUMNAS) + RA CORTANDO LA CABEZA DE APOPHIS ---
# En Portae Lucis:
# - Malkuth (10ma esfera, la base del arbol) o Keter (1ra esfera, la corona) o las 3 columnas:
#   Columna Derecha (Masculina): 2, 4, 7 (b, d, g)
#   Columna Izquierda (Femenina): 3, 5, 8 (c, e, h)
#   Columna Media (Armonizadora): 1, 6, 9 (a, f, i) [y 10/0 = o]
# "Cutting off the demon's head": cortar los primeros N caracteres de DBBI / FAED antes de dec->hex->ascii!
def dec_to_ascii_audit(dec_str, label):
    dec_str = dec_str.lstrip("0")
    if not dec_str:
        return None
    val = int(dec_str, 10)
    hx = hex(val)[2:]
    if len(hx) % 2 == 1:
        hx = "0" + hx
    raw = bytes.fromhex(hx)
    alnum = sum(1 for b in raw if (48 <= b <= 57) or (65 <= b <= 90) or (97 <= b <= 122) or b == 32)
    ratio = alnum / max(1, len(raw))
    return ratio, raw

best_cuts = []
for name, digs in [("DBBI", DBBI_DIGS), ("FAED", FAED_DIGS)]:
    # Cortar cabeza (primeros k digitos) o cola (ultimos k digitos)
    for k in range(1, min(40, len(digs) - 10)):
        for sub_label, sub in [(f"{name}[{k}:] (cut head {k})", digs[k:]), (f"{name}[:-k] (cut tail {k})", digs[:-k])]:
            res = dec_to_ascii_audit(sub, sub_label)
            if res and res[0] >= 0.45:
                best_cuts.append((res[0], sub_label, res[1][:30]))
            # Y combinando con Portae Lucis (linea media 1,6,9 o pares/impares zeroed out)
            for zset, zname in [({"1","6","9"}, "midline_169->0"), ({"2","4","7"}, "right_247->0"), ({"3","5","8"}, "left_358->0")]:
                sub_z = "".join("0" if d in zset else d for d in sub)
                res_z = dec_to_ascii_audit(sub_z, f"{sub_label}+{zname}")
                if res_z and res_z[0] >= 0.50:
                    best_cuts.append((res_z[0], f"{sub_label}+{zname}", res_z[1][:30]))

best_cuts.sort(reverse=True, key=lambda x: x[0])
print(f"\n[Portae Lucis + Cut Demon's Head] Top ratios alnum en dec->hex->ascii: {len(best_cuts)} sobre umbral")
for r, lbl, preview in best_cuts[:8]:
    print(f"  ratio={r:.3f} | {lbl} | {preview}")

# --- PARTE 3: EVALUACION AES DE CANDIDATOS HUMANOS DE LAS 6 LAMINAS + PISTAS 2021-2026 ---
candidatos = set()
# Textos exactos de las 6 laminas de Cosmic Duality y las pistas de Jrk Bgrt
frases_laminas = [
    # Lamina 1 (Hausa twins)
    "hausa", "twindoll", "woodentwindoll", "twinsasbothtwobeingsandone", "twobeingsandone",
    # Lamina 2 (Mirror of life and death)
    "lemiroirdelavieetdelamort", "miroirdelavieetdelamort", "quandcommencentavivreoncommenceamourir",
    # Lamina 3 (Harmony from a Divided Universe / Shiva)
    "harmonyfromadivideduniverse", "divideduniverse", "shiva", "tameddemonandabull", "stateofcosmicbalance",
    "cosmicbalance", "thetwosidesofasinglecoin", "opposingprinciplesofthecosmos",
    # Lamina 4 (Ra cat & Apophis serpent)
    "apophis", "raandapophis", "spiritofdarkness", "bookofthedead", "cuttingoffthedemonshead",
    "rasolvedthatproblembycuttingoffthedemonshead", "catandserpent", "catandsnake", "rabbitandserpent", "rabbitandsnake",
    "serpentinehindunaga", "naga",
    # Lamina 5 (Escher Scapegoat)
    "scapegoat", "escherscapegoat", "satantochrist", "evilandgood", "mirrorimages", "convexreflection",
    # Lamina 6 (Portae Lucis)
    "portaelucis", "portaelvcis", "hecestportatetragramatoniustiintrabuntpeream", "tetragramaton", "tetragrammaton",
    "treeoflife", "jewishcabalist", "tenfacetsofgod", "harmonizingmidline", "maleontherightandfemaleontheleft",
    # Pistas Jrk Bgrt 2021-2026
    "r=18,a=1,b=2", "1812", "21", "18122920", "rabbit", "whiterabbit", "thereisanotherdoor", "anotherdoor",
    "zeroedout", "primenumber", "theoryofeverything", "42", "mrrobot", "yingyang", "yinyang",
    "makebestofeverything", "makethebestofeverything", "tinyhint", "<3", "myclosefriends", "closefriends",
    "5btcwasnevertheactualprize", "tinyfraction", "jrk", "jrkbgrt", "sowut"
]

base_prefixes = [
    "",
    "matrixsumlist",
    "matrixsumlistlastwordsbeforearchichoice",
    "matrixsumlistlastwordsbeforearchichoicethispassword",
    "lastwordsbeforearchichoice",
    "thispassword",
    "ourfirsthintisyourlastcommand",
    "salphaseion",
    "cosmicduality",
]
base_suffixes = [
    "",
    "enter",
    "anstoo",
    "enteranstoo",
    "lastwordsbeforearchichoice",
    "thispassword",
]

for f in frases_laminas:
    candidatos.add(f)
    candidatos.add(f.upper())
    for p in base_prefixes:
        for s in base_suffixes:
            candidatos.add(p + f + s)
            candidatos.add(f"{p}_{f}_{s}".strip("_"))
            candidatos.add(f"{p} {f} {s}".strip())

# Tambien agregamos las cadenas de sumas A1Z26 generadas arriba
for name, digs, ks in [("DBBI", DBBI_DIGS, [2, 3, 7, 13]), ("FAED", FAED_DIGS, [2, 3, 5, 6, 10, 15, 19])]:
    for k in ks:
        grupos = [digs[i:i+k] for i in range(0, len(digs) - k + 1, k)]
        s_mod26 = "".join(chr((sum(int(d) for d in g) - 1) % 26 + ord('a')) for g in grupos)
        candidatos.add(s_mod26)
        candidatos.add("matrixsumlist" + s_mod26 + "lastwordsbeforearchichoicethispassword")

cts = [
    ("salph_inner", load_ct("ct_salphaseion.txt")),
    ("p32_trailing", load_ct("ct_p32_trailing.txt")),
    ("cosmic", load_ct("ct_cosmic.txt")),
]
passphrases = set()
for cand in candidatos:
    b = cand.encode("utf-8")
    passphrases.add(b)
    passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))

total_evals = 0
hits = 0
for pw in sorted(passphrases):
    for ct_name, ct_raw in cts:
        for md in ("sha256", "md5"):
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
            if res:
                hits += 1
                print(f"[HIT!] {ct_name} ({md}) {pw[:60]} -> {res}")

print(f"\n=== RESULTADOS EXP 526 (A1Z26 R=18,A=1,B=2 + 6 LAMINAS COSMIC DUALITY + PORTAE LVCIS) ===")
print(f"Strings candidatos: {len(candidatos)} | Passphrases unicas: {len(passphrases)} | Evaluaciones AES totales: {total_evals}")
print(f"Hits reales: {hits}")
print(f"Tiempo: {time.time() - t0:.2f}s")
