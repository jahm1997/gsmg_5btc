"""
Exp 508 — Ejecución Profunda de Vía 1 (Copa de Madera):
Disección algebraica, estructural y criptográfica de:
1) La bisección exacta 29 ↔ 29:
   cfob = "cfobfdhgdobdgooiigdocdaoofidh" (29 chars -> "thispassword")
   hint = "ourfirsthintisyourlastcommand" (29 chars, 7 palabras <-> 7 letras 'o')
2) La pareja 63 ↔ 63 (agda = 63 chars, 3 letras 'o' en [5, 31, 51] -> "andustoenter")
3) La instrucción de ejecución de abba1 (104) y abba2 (73):
   "shabef" + "enter" + "shabef anstoo" ("sha before ... enter ... sha before ans too")
4) Sintaxis de Fase 3 ("/(aBa, connected enf)", "/(aBa, connected not enf)", "/(aa, connected enf)")
   aplicada a los tokens de la sopa y al puente SalPhaseIon -> Cosmic.
"""

import os
import sys
import hashlib
import base64
from itertools import product

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import evaluar_candidato_aes

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

def sha256_bytes(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()

def load_ciphertexts():
    cts = {}
    # 1. salph_inner (de ct_salphaseion.txt o sopa_salphaseion_cruda.txt)
    salph_path = os.path.join(BASE_DIR, "ct_salphaseion.txt")
    if os.path.exists(salph_path):
        with open(salph_path, "rb") as f:
            raw = f.read().strip()
            cts["salph_inner"] = raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))
    else:
        sopa_path = os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt")
        with open(sopa_path, "r", encoding="utf-8") as f:
            txt = f.read()
        idx_u = txt.index("U2FsdGVkX1")
        b64_part = txt[idx_u:].split("\ndbbi")[0]
        cts["salph_inner"] = base64.b64decode("".join(b64_part.split()))

    # 2. p32_trailing
    p32_t_path = os.path.join(BASE_DIR, "ct_p32_trailing.txt")
    if os.path.exists(p32_t_path):
        with open(p32_t_path, "rb") as f:
            raw = f.read().strip()
            if raw.startswith(b"Salted__"):
                cts["p32_trailing"] = raw
            else:
                cts["p32_trailing"] = base64.b64decode(b"".join(raw.split()))

    # 3. cosmic
    cosmic_path = os.path.join(BASE_DIR, "ct_cosmic.txt")
    if os.path.exists(cosmic_path):
        with open(cosmic_path, "rb") as f:
            raw = f.read().strip()
            if raw.startswith(b"Salted__"):
                cts["cosmic"] = raw
            else:
                cts["cosmic"] = base64.b64decode(b"".join(raw.split()))

    return cts

def generate_via1_candidates():
    cfob = "cfobfdhgdobdgooiigdocdaoofidh"
    cfob_dig = "36026487402470099740341006948"
    hint = "ourfirsthintisyourlastcommand"
    agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicieehedcdgdhddhfocabaaiggfid"
    agda_dig = "".join("0" if c == "o" else str(ord(c) - ord("a") + 1) for c in agda)

    o_pos = [i for i, c in enumerate(cfob) if c == "o"]        # [2, 9, 13, 14, 19, 23, 24]
    non_o_pos = [i for i, c in enumerate(cfob) if c != "o"]
    hint_o_pos = [i for i, c in enumerate(hint) if c == "o"]   # [0, 15, 23]
    union_o = sorted(set(o_pos) | set(hint_o_pos))             # [0, 2, 9, 13, 14, 15, 19, 23, 24]
    inter_o = sorted(set(o_pos) & set(hint_o_pos))             # [23]

    cands = set()

    # --- GRUPO A: Extracciones, máscaras 'o' y sintaxis aBa sobre cfob (29) <-> hint (29) ---
    ext_o = "".join(hint[i] for i in o_pos)                    # "risyaom"
    ext_non_o = "".join(hint[i] for i in non_o_pos)            # "oufirsthntiourlstcmand"
    ext_union_o = "".join(hint[i] for i in union_o)            # "orisyaom"
    ext_non_union_o = "".join(hint[i] for i in range(29) if i not in union_o)

    # Sub-fragmentos separados por los 'o' de cfob ("Not one string, just space between")
    sub_frags = []
    cur = []
    for i, ch in enumerate(hint):
        if i in o_pos:
            sub_frags.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    sub_frags.append("".join(cur))
    # sub_frags = ['ou', 'firsth', 'nti', '', 'ourl', 'stc', '', 'mand']
    sub_frags_nonempty = [s for s in sub_frags if s]

    for sep in ["", " ", "_", "-", "\n", "0", "o", "O"]:
        cands.add(sep.join(sub_frags))
        cands.add(sep.join(sub_frags_nonempty))

    # Máscaras aBa (mayúsculas en posiciones 'o' o no-'o')
    aba_o_upper = "".join(hint[i].upper() if i in o_pos else hint[i] for i in range(29))
    aba_non_o_upper = "".join(hint[i] if i in o_pos else hint[i].upper() for i in range(29))
    aba_union_upper = "".join(hint[i].upper() if i in union_o else hint[i] for i in range(29))
    aba_inter_upper = "".join(hint[i].upper() if i in inter_o else hint[i] for i in range(29))
    aba_words_camel = "ourFirstHintIsYourLastCommand"
    aba_words_pascal = "OurFirstHintIsYourLastCommand"
    aba_words_space_camel = "our First Hint Is Your Last Command"
    aba_words_space_pascal = "Our First Hint Is Your Last Command"
    aba_words_space_lower = "our first hint is your last command"

    for s in [
        ext_o, ext_o[::-1], "ismayor", "mayoris", "soyirma",
        ext_non_o, ext_non_o[::-1],
        ext_union_o, ext_non_union_o,
        aba_o_upper, aba_non_o_upper, aba_union_upper, aba_inter_upper,
        aba_words_camel, aba_words_pascal, aba_words_space_camel,
        aba_words_space_pascal, aba_words_space_lower,
        "ourfirsthintisyourlastc0mmand",
        "ourfirsthintisyourlastc", "mmand", "command",
        "0urfirsthintisy0urlastc0mmand",
        "our0hintisyourlastcommand", "ourzerohintisyourlastcommand",
        "0firsthintisyourlastcommand", "zerofirsthintisyourlastcommand",
    ]:
        cands.add(s)

    # --- GRUPO B: Slicing por las 7 palabras de hint [3, 5, 4, 2, 4, 4, 7] ---
    # our(3)=cfo(360), first(5)=bfdhg(26487), hint(4)=dobd(4024), is(2)=go(70),
    # your(4)=oiig(0997), last(4)=docd(4034), command(7)=aoofidh(1006948)
    word_lens = [3, 5, 4, 2, 4, 4, 7]
    words_hint = ["our", "first", "hint", "is", "your", "last", "command"]
    cfob_slices = []
    dig_slices = []
    idx = 0
    for wl in word_lens:
        cfob_slices.append(cfob[idx:idx+wl])
        dig_slices.append(cfob_dig[idx:idx+wl])
        idx += wl

    for s in cfob_slices + dig_slices:
        cands.add(s)
    cands.add(" ".join(cfob_slices))
    cands.add(" ".join(dig_slices))
    # BFDHG = 26487 = única palabra sin 'o' ("First or zero" -> "first" no tiene '0')
    # ¿Qué pasa si quitamos "first" / "bfdhg" (24 chars -> "thispassword")?
    cfob_no_first = cfob[:3] + cfob[8:]
    dig_no_first = cfob_dig[:3] + cfob_dig[8:]
    hint_no_first = "ourhintisyourlastcommand"
    cands.update([cfob_no_first, dig_no_first, hint_no_first, "bfdhg", "26487", chr(26)+chr(4)+chr(87) if False else "zdhg"])

    # Intercalar palabra de hint con su slice de cfob / dig
    cands.add("".join(w + c for w, c in zip(words_hint, cfob_slices)))
    cands.add("".join(w + d for w, d in zip(words_hint, dig_slices)))
    cands.add(" ".join(w + d for w, d in zip(words_hint, dig_slices)))

    # --- GRUPO C: Operaciones algebraicas elemento a elemento entre cfob (29) y hint (29) ---
    H = [ord(c) - ord('a') for c in hint]
    C = [ord(c) - ord('a') for c in cfob]
    D = [int(c) for c in cfob_dig]

    alg_outputs = {}
    # 1. Vigenere / Beaufort / Variant Beaufort (a=0 y a=1)
    alg_outputs["vig_H_plus_C_a0"] = "".join(chr((h + c) % 26 + 97) for h, c in zip(H, C))
    alg_outputs["vig_H_minus_C_a0"] = "".join(chr((h - c) % 26 + 97) for h, c in zip(H, C))
    alg_outputs["beau_C_minus_H_a0"] = "".join(chr((c - h) % 26 + 97) for h, c in zip(H, C))
    alg_outputs["vig_H_plus_C_a1"] = "".join(chr((h + c + 1) % 26 + 97) for h, c in zip(H, C))
    alg_outputs["vig_H_minus_C_a1"] = "".join(chr((h - c - 1) % 26 + 97) for h, c in zip(H, C))
    alg_outputs["beau_C_minus_H_a1"] = "".join(chr((c - h - 1) % 26 + 97) for h, c in zip(H, C))

    # 2. Gronsfeld (shift de hint por los 29 dígitos D de cfob)
    alg_outputs["grons_H_plus_D"] = "".join(chr((h + d) % 26 + 97) for h, d in zip(H, D))
    alg_outputs["grons_H_minus_D"] = "".join(chr((h - d) % 26 + 97) for h, d in zip(H, D))
    alg_outputs["grons_D_minus_H"] = "".join(chr((d - h) % 26 + 97) for h, d in zip(H, D))

    # 3. Transposiciones e indexaciones por D y C
    alg_outputs["idx_hint_D"] = "".join(hint[d] for d in D)
    alg_outputs["idx_hint_i_plus_D"] = "".join(hint[(i + d) % 29] for i, d in enumerate(D))
    alg_outputs["idx_hint_i_minus_D"] = "".join(hint[(i - d) % 29] for i, d in enumerate(D))
    alg_outputs["idx_hint_C"] = "".join(hint[c % 29] for c in C)
    alg_outputs["sort_hint_by_D"] = "".join(ch for _, ch in sorted(zip(D, hint)))
    alg_outputs["sort_hint_by_D_stable"] = "".join(hint[i] for i in sorted(range(29), key=lambda k: (D[k], k)))
    alg_outputs["sort_hint_by_C_stable"] = "".join(hint[i] for i in sorted(range(29), key=lambda k: (C[k], k)))
    alg_outputs["sort_cfob_by_H_stable"] = "".join(cfob[i] for i in sorted(range(29), key=lambda k: (H[k], k)))
    alg_outputs["sort_dig_by_H_stable"] = "".join(cfob_dig[i] for i in sorted(range(29), key=lambda k: (H[k], k)))

    # 4. XOR ASCII
    xor_hc_hex = bytes(ord(h) ^ ord(c) for h, c in zip(hint, cfob)).hex()
    xor_hd_hex = bytes(ord(h) ^ ord(d) for h, d in zip(hint, cfob_dig)).hex()
    alg_outputs["xor_hc_hex"] = xor_hc_hex
    alg_outputs["xor_hd_hex"] = xor_hd_hex

    for k, v in alg_outputs.items():
        cands.add(v)
        cands.add(v[::-1])

    # --- GRUPO D: ¿Qué pasa si decodificamos `hint` con el mismo decodificador decimal que `cfob`? ---
    # En cfob, 'o' separa números decimales ASCII (36, 264874, 247, 9974, 341, 6948 -> pares 20,8,9,19,16,1,19,19,23,15,18,4 = thispassword).
    # En hint, las letras a1z26 son [15,21,18,6,9,18,19,20,8,9,14,20,9,19,25,15,21,18,12,1,19,20,3,15,13,13,1,14,4].
    hint_a1z26_str = "".join(str(ord(c) - 96) for c in hint)
    hint_a0z25_str = "".join(str(ord(c) - 97) for c in hint)
    # Si 'o' en hint ([0, 15, 23]) actúa como separador '0':
    hint_o_zero_a1z26 = "".join("0" if c == "o" else str(ord(c) - 96) for c in hint)
    cands.update([hint_a1z26_str, hint_a0z25_str, hint_o_zero_a1z26])

    # --- GRUPO E: Interpretaciones de "our first hint" y "shabef ... enter ... shabef anstoo" ---
    first_hints = [
        "ourfirsthintisyourlastcommand",
        "our first hint is your last command",
        "OurFirstHintIsYourLastCommand",
        "ourFirstHintIsYourLastCommand",
        "thispassword",
        "thispasswordandustoenter",
        "this password and us to enter",
        "thispassword andustoenter",
        "andustoenter",
        "therabbithole",
        "the rabbit hole",
        "TheRabbitHole",
        "therabbitholegoesdeeperthanyoucanimagine",
        "thechoiceisyours",
        "the choice is yours",
        "TheChoiceIsYours",
        "followthewhiterabbit",
        "follow the white rabbit",
        "knockknockneo",
        "thematrixhasyou",
        "THEMATRIXHASYOU",
        "TheMatrixHasYou",
        "causality",
        "1984",
        "winston",
        "winstonsmith",
        "jacquefresco",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "oneforonefourforone",
        "One for one, four for one",
        "ebcdic",
        "cp1141",
        "firstorzero",
        "First or zero",
        "notonestringjustspacebetween",
        "Not one string, just space between",
        "reinsertingtheprimebasics",
        "returntothesourcecodes",
        ext_o,
        ext_non_o,
        aba_o_upper,
        aba_non_o_upper,
    ]

    # Instrucción abba1 + abba2: "shabef" + "enter" + "shabef anstoo"
    # ("sha before [X] enter sha before [Y] too")
    core_A = [
        "thispassword",
        "this password",
        "thispasswordandustoenter",
        "ourfirsthintisyourlastcommand",
        "13112202153382732",
        "138",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "thechoiceisyours",
        "causality",
        "winston",
        "1984",
    ]
    core_B = [
        "andustoenter",
        "and us to enter",
        "ourfirsthintisyourlastcommand",
        "lastwordsbeforearchichoice",
        "secondanswer",
        "thispassword",
        "therabbithole",
        "thechoiceisyours",
        "THEMATRIXHASYOU",
        "causality",
        "1984",
        "winston",
    ]

    for a in core_A:
        ha = sha256_hex(a)
        for b in core_B:
            hb = sha256_hex(b)
            for enter_tok in ["", "\n", " ", "enter", "ENTER", "\r\n"]:
                cands.add(f"{ha}{enter_tok}{hb}")
                cands.add(f"{a}{enter_tok}{b}")
                cands.add(f"{ha}{enter_tok}{b}")
                cands.add(f"{a}{enter_tok}{hb}")

    # --- GRUPO F: Receta de 8 piezas donde el slot [3] ("yourlastcommand") es reemplazado por "our first hint" ---
    # Slots conocidos:
    # [1] matrixsumlist ("13112202153382732" o "138" o "1,3,11,2,2,0,2,15,3,3,8,2,7,3,2")
    # [2] enter ("\n" o " " o "" o "enter")
    # [3] yourlastcommand -> reemplazado por cada candidato de first_hints
    # [4] secondanswer ("causality" o "1984" o "winston" o "jacquefresco..." o "THEMATRIXHASYOU")
    # [5] enter ("\n" o " " o "" o "enter")
    # [6] thispassword ("thispassword" o cfob)
    # [7] andustoenter ("andustoenter" o agda)
    # [8] lastwordsbeforearchichoice ("theproblemischoice" o "choice" o "hope" o "itwasinevitable" o "inevitable")
    s1_list = ["13112202153382732", "138"]
    s3_list = [
        "ourfirsthintisyourlastcommand", "therabbithole", "thechoiceisyours",
        "THEMATRIXHASYOU", "thematrixhasyou", "causality", "1984", "winston",
        "oneforonefourforone", "thispassword", ext_o, ext_non_o, aba_o_upper
    ]
    s4_list = ["causality", "1984", "winston", "THEMATRIXHASYOU", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"]
    s8_list = ["theproblemischoice", "choice", "itwasinevitable", "hope", "archichoice", "lastwordsbeforearchichoice"]

    for s1, s3, s4, s8 in product(s1_list, s3_list, s4_list, s8_list):
        # connected (sin espacios), space-separated, newline-separated en 'enter'
        cands.add(f"{s1}{s3}{s4}thispasswordandustoenter{s8}")
        cands.add(f"{s1}\n{s3}{s4}\nthispasswordandustoenter{s8}")
        cands.add(f"{s1} {s3} {s4} thispassword andustoenter {s8}")
        cands.add(f"{s1} enter {s3} {s4} enter thispassword andustoenter {s8}")

    return cands, alg_outputs

def main():
    print("=" * 72)
    print("EXP 508: EJECUCIÓN PROFUNDA DE VÍA 1 (cfob 29 <-> hint 29 + shabef)")
    print("=" * 72)

    # Control positivo obligatorio
    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    ctrl = evaluar_candidato_aes(ct_p2, sha256_hex("causality").encode())
    assert ctrl and ctrl["tipo"] == "ASCII_TEXT", "Fallo en control positivo!"
    print("[OK] Control positivo Fase 2 ('causality') verificado con éxito.")

    cts = load_ciphertexts()
    for name, raw in cts.items():
        print(f"[CT] {name}: {len(raw)} bytes (Salted__={raw.startswith(b'Salted__')})")

    cands, alg_outputs = generate_via1_candidates()
    print(f"\n--- Salidas Algebraicas Directas cfob (29) <-> hint (29) ---")
    for k, v in alg_outputs.items():
        print(f"  {k:24s}: {v}")

    print(f"\nTotal candidatos base generados en Vía 1: {len(cands)}")

    hits = []
    tested_calls = 0
    for cand in sorted(cands):
        # Probamos cada candidato en:
        # 1) hex(sha256(cand)) en ASCII (estándar GSMG)
        # 2) cand crudo en UTF-8
        # 3) sha256(cand).digest() binario (32 bytes)
        pw_variants = [
            ("sha256_hex", sha256_hex(cand).encode('ascii')),
            ("raw_utf8", cand.encode('utf-8')),
        ]
        for vname, pw_bytes in pw_variants:
            for ct_name, ct_raw in cts.items():
                tested_calls += 1
                res = evaluar_candidato_aes(ct_raw, pw_bytes, md="sha256")
                if res:
                    hits.append((ct_name, vname, cand, res))
                    print(f"[HIT!] CT={ct_name} | Modo={vname} | Cand={cand!r} -> {res}")

    print(f"\nTotal evaluaciones criptográficas AES-256-CBC realizadas: {tested_calls}")
    print(f"Hits reales en Oráculo: {len(hits)}")

if __name__ == "__main__":
    main()
