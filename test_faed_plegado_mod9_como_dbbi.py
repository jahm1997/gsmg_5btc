import json
import os

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi'] # 91
faed = bloques['faed'] # 570
M91  = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

arch = ""
if os.path.exists("architect_full_monologue.txt"):
    with open("architect_full_monologue.txt", "r", encoding="utf-8", errors="ignore") as f:
        arch = "".join(c.lower() for c in f.read() if c.isalpha())

print(f"Loaded faed ({len(faed)}), dbbi ({len(dbbi)}), architect monologue ({len(arch)} alpha chars)")

# Lista de llaves continuas o periodicas para probar contra faed bajo el mismo modelo de dbbi:
# En dbbi: s0[i] = (dbbi[i] - K[i]) % 26, y las opciones mod 9 son (dbbi[i] + 9*k - K[i]) % 26
keys_to_test = {
    "M91_cyclic": (M91.lower() * 7)[:570],
    "dbbi_cyclic": (dbbi * 7)[:570],
    "thematrixhasyou": ("thematrixhasyou" * 40)[:570],
    "salphaseion": ("salphaseion" * 55)[:570],
    "thispassword": ("thispassword" * 50)[:570],
    "matrixsumlist": ("matrixsumlist" * 45)[:570],
    "lastwordsbeforearchichoice": ("lastwordsbeforearchichoice" * 25)[:570],
    "ourfirsthintisyourlastcommand": ("ourfirsthintisyourlastcommand" * 20)[:570],
    "fourfirsthintisyourlastcommand": ("fourfirsthintisyourlastcommand" * 20)[:570],
    "theseedisplanted": ("theseedisplanted" * 36)[:570],
}

# Agregar todas las 26 constantes (shifts 0..25)
for sh in range(26):
    keys_to_test[f"const_shift_{sh}"] = chr(ord('a') + sh) * 570

# Agregar ventanas del monologo del Arquitecto (ej. inicio, final, y cada parrafo)
if len(arch) >= 570:
    keys_to_test["arch_start"] = arch[:570]
    keys_to_test["arch_end"]   = arch[-570:]

cribs_long = [
    "yinyang", "yingyang", "salvation", "salphaseion", "thispassword",
    "matrixsumlist", "yellowblueprimes", "privatekey", "betterhalf",
    "theseedisplanted", "archichoice", "ciaobella", "youwon", "thematrix"
]

print("\n=== 1. BUSCANDO VENTANAS NATIVAS (+0) EN FAED COMO 'youwon'/'desk' EN DBBI ===")
native_words = ["youwon", "desk", "yinyang", "yingyang", "private", "bitcoin", "salvation", "password", "matrix", "keys", "seed", "half", "choice", "enter", "first", "command"]

for kname, kstr in keys_to_test.items():
    # Vigenere: (faed - K) % 26
    s0_vig = "".join(chr(ord('a') + (ord(faed[i]) - ord(kstr[i])) % 26) for i in range(570))
    # Beaufort: (K - faed) % 26
    s0_bea = "".join(chr(ord('a') + (ord(kstr[i]) - ord(faed[i])) % 26) for i in range(570))
    for mode, s0 in [("vig", s0_vig), ("bea", s0_bea)]:
        found = [w for w in native_words if w in s0 and len(w) >= 5]
        if found:
            print(f"  [NATIVO +0] Key={kname:28s} ({mode}) -> {found}")
            for w in found:
                idx = s0.find(w)
                print(f"     pos {idx}: ...{s0[max(0,idx-10):min(570,idx+len(w)+10)]}...")

# Probar todos los offsets del monologo del Arquitecto (0..len(arch)-570) buscando palabras nativas >= 6 letras
if len(arch) >= 570:
    print(f"\nEscaneando los {len(arch)-570+1} offsets del Monólogo del Arquitecto contra faed en +0:")
    arch_hits = []
    for off in range(len(arch) - 570 + 1):
        kstr = arch[off:off+570]
        s0_vig = "".join(chr(ord('a') + (ord(faed[i]) - ord(kstr[i])) % 26) for i in range(570))
        for w in ["yinyang", "yingyang", "salvation", "private", "password", "youwon", "bitcoin", "yellow", "matrix"]:
            if w in s0_vig:
                arch_hits.append((off, "vig", w, s0_vig.find(w)))
    print(f"  Hits nativos >=6 letras en Arquitecto: {len(arch_hits)}")
    for h in arch_hits[:10]:
        print("   ", h)

print("\n=== 2. BUSCANDO ENCAJES DE CRIBS LARGOS (>=8 LETRAS) EN RETICULA (+0/+9/+18) DE FAED ===")
for kname, kstr in list(keys_to_test.items())[:12]:
    opciones = []
    for i in range(570):
        d = ord(faed[i]) - ord('a')
        m = ord(kstr[i]) - ord('a')
        opciones.append({chr(ord('a') + (d + 9*k - m) % 26) for k in (0, 1, 2)})
    hits_crib = []
    for crib in cribs_long:
        if len(crib) < 8: continue
        L = len(crib)
        for pos in range(570 - L + 1):
            if all(crib[j] in opciones[pos + j] for j in range(L)):
                hits_crib.append((crib, pos))
    if hits_crib:
        print(f"  Key={kname:30s} -> Cribs >=8 chars: {hits_crib}")

