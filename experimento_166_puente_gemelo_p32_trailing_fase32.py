#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 166: Ruta A — El Puente Gemelo de 80 Bytes (ct_p32_trailing.txt).
Auditoría Exhaustiva de la Criptografía Interna de Fase 3.2:
- El Cifrador Beaufort (THEMATRIXHASYOU, IBM cp1141) y las frases del Discurso del Arquitecto.
- El Cifrador VIC de Ajedrez (149 dígitos, poema del 'sad board as wide as the first one seen', straddles 1 y 4).
- El Mensaje Maestro M91 (INCASEYOUMANAGETOCRACKTHIS...) y sus derivaciones (HALF & BETTER HALF, FUNDS TO LIVE).
- Cruces con la llave de apertura de Fase 3.2 (250f3772..., jacquefresco...) y los comandos de SalPhaseIon.
- Evaluación simultánea sobre ct_p32_trailing.txt (80B), salph_inner (80B) y ct_cosmic.txt.

GSMG.IO 5 BTC Puzzle - Strict Compliance
"""

import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

def load_oracle(fn):
    p = os.path.join("puzzles/gsmg_5btc", fn)
    raw = open(p, "rb").read().strip()
    data = base64.b64decode(raw)
    assert data[:8] == b"Salted__"
    return data[8:16], data[16:]

p32_salt, p32_ct = load_oracle("ct_p32_trailing.txt")
salph_salt, salph_ct = load_oracle("ct_salphaseion.txt")
cosmic_salt, cosmic_ct = load_oracle("ct_cosmic.txt")

oracles = {
    "p32_trailing (80B)": (p32_salt, p32_ct),
    "salph_inner (80B)": (salph_salt, salph_ct),
}

def openssl_kdf(password_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    digest_mod = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = digest_mod(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Catálogo exhaustivo de componentes de Fase 3.2

# 1. Componentes de Matrix y Diálogo
matrix_tokens = [
    "Why am I here?",
    "Why am I here",
    "whyamihere",
    "Wake up, you",
    "Wake up you",
    "wakeupyou",
    "Wake up, Neo",
    "Wake up Neo",
    "wakeupneo",
    "Follow the white rabbit",
    "followthewhiterabbit",
    "white rabbit",
    "whiterabbit",
    "I've designed you a beautiful strategic position. One for one, four for one.",
    "I've designed you a beautiful strategic position",
    "beautiful strategic position",
    "beautifulstrategicposition",
    "strategic position",
    "strategicposition",
    "One for one, four for one",
    "One for one four for one",
    "oneforonefourforone",
    "one for one",
    "four for one",
    "oneforone",
    "fourforone",
    "1 for 1, 4 for 1",
    "1 for 1 4 for 1",
    "1141",
    "cp1141",
    "ibm1141",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "TheMatrixHasYou",
    "The Matrix has you",
    "the matrix has you",
]

# 2. Poema de Ajedrez y Tablero Sad Board
chess_tokens = [
    "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "Raising the stakes without extra chances of winning",
    "raisingthestakeswithoutextrachancesofwinning",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "afubcdkingandoraclequeenthingkymvpsonsadboardbutaswideasthefirstoneseen",
    "afubcdkingoraclequeenthingkymvpsonsadboardbutaswideasthefirstoneseen",
    "A fubcd-king & oracle-queen",
    "fubcd-king & oracle-queen",
    "fubcd-king",
    "oracle-queen",
    "fubcdking",
    "oraclequeen",
    "fubcd king",
    "oracle queen",
    "fubcd",
    "oracle",
    "thingky mvps",
    "thingkymvps",
    "thingky",
    "mvps",
    "on a sad board but as wide as the first one seen",
    "a sad board but as wide as the first one seen",
    "sad board but as wide as the first one seen",
    "sad board as wide as the first one seen",
    "sad board",
    "sadboard",
    "sad",
    "14",
    "14x14",
    "14x2",
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "fubcdora.lethingkymvps.jqzxw",
    "FUBCDORALETHINGKYMVPSJQZXW",
    "fubcdoralethingkymvpsjqzxw",
]

# 3. M91 y Tira VIC de 149 dígitos
m91_text = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
m91_tokens = [
    m91_text,
    m91_text.lower(),
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "in case you manage to crack this the private keys belong to half and better half and they also need funds to live",
    "HALF AND BETTER HALF",
    "half and better half",
    "HALFANDBETTERHALF",
    "halfandbetterhalf",
    "HALF",
    "BETTER HALF",
    "BETTERHALF",
    "half",
    "better half",
    "betterhalf",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF",
    "the private keys belong to half and better half",
    "theprivatekeysbelongtohalfandbetterhalf",
    "THE PRIVATE KEYS",
    "the private keys",
    "theprivatekeys",
    "THEY ALSO NEED FUNDS TO LIVE",
    "they also need funds to live",
    "theyalsoneedfundstolive",
    "FUNDS TO LIVE",
    "funds to live",
    "fundstolive",
    "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112",
]

# 4. Claves del Discurso del Arquitecto
archi_tokens = [
    "ciaobellao",
    "ciao bella o",
    "ciaobella",
    "CIAOBELLAO",
    "CIAO BELLA O",
    "theone",
    "the one",
    "THE ONE",
    "youretheone",
    "you are the one",
    "goodluckneverthelessireallyhopeyouretheoneciaobellao",
    "ireallyhopeyouretheoneciaobellao",
    "reinserting the prime basics",
    "reinsertingtheprimebasics",
    "return to the source codes",
    "returntothesourcecodes",
    "over twenty three ciphers sixteen encryptions and or seven intertwined passwords",
    "twentythreecipherssixteenencryptionsandorsevenintertwinedpasswords",
    "twenty three ciphers",
    "sixteen encryptions",
    "seven intertwined passwords",
    "worth hundred fourty of the investment",
    "hundred fourty",
    "hundredfourty",
    "140",
    "104",
    "cataclysmic system crash",
    "cataclysmicsystemcrash",
    "denial is the most predictable of all human responses",
    "denialisthemostpredictableofallhumanresponses",
    "exceedingly efficient at it",
    "exceedinglyefficientatit",
]

# 5. La clave de apertura de Fase 3.2
p32_keys = [
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "jacquefresco",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
    "causality",
    "lastwordsbeforearchichoice",
    "thispassword",
    "matrixsumlist",
    "enter",
    "479484",
]

# Recolección y Cruces
raw_candidates = set()
for group in [matrix_tokens, chess_tokens, m91_tokens, archi_tokens, p32_keys]:
    for item in group:
        raw_candidates.add(item)
        raw_candidates.add(item.lower())
        raw_candidates.add(item.upper())
        raw_candidates.add(item.replace(" ", ""))

# Cruces bimembres significativos
for k in ["THEMATRIXHASYOU", "thematrixhasyou", "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c", "oneforonefourforone"]:
    for m in ["halfandbetterhalf", "fundstolive", "ciaobellao", "fubcdking", "oraclequeen", "sadboard"]:
        raw_candidates.add(f"{k}{m}")
        raw_candidates.add(f"{m}{k}")
        raw_candidates.add(f"{k}_{m}")
        raw_candidates.add(f"{k}\n{m}")

# Generación de modos criptográficos: raw, sha256_hex, sha256_upper, md5_hex, sha256_raw
final_candidates = set()
for c in raw_candidates:
    final_candidates.add(c)
    b = c.encode("utf-8")
    h256 = hashlib.sha256(b).hexdigest()
    final_candidates.add(h256)
    final_candidates.add(h256.upper())
    h_md5 = hashlib.md5(b).hexdigest()
    final_candidates.add(h_md5)

print(f"Total de candidatos únicos para Exp 166: {len(final_candidates)}")

total_ops = 0
hits = []

for oname, (salt, ct) in oracles.items():
    print(f"\n--- Probando Oráculo: {oname} ---")
    for cand in final_candidates:
        pw_bytes = cand.encode("utf-8")
        for md in ("sha256", "md5"):
            total_ops += 1
            try:
                k, iv = openssl_kdf(pw_bytes, salt, md=md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ HIT CONFIRMADO EN {oname} (kdf={md}) ★★★]")
                        print(f"Password: {cand[:80]}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean}")
                        hits.append((oname, md, cand, clean))
            except Exception:
                pass

print(f"\n==========================================")
print(f"Total operaciones AES evaluadas en Exp 166: {total_ops}")
print(f"Total aciertos: {len(hits)}")
if not hits:
    print("Ninguna combinación de Fase 3.2 abrió los candados de 80B.")

