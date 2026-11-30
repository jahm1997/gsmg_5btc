"""
Exp 508b — Profundización Crítica en Vía 1:
Hallazgo gramatical y criptográfico en `sopa_salphaseion_cruda.txt`:
1) `shabef` = `sha256` (porque b=2, e=5, f=6 en a1z26/a..i).
2) La frase `shabefourfirsthintisyourlastcommand` NO es "shabef | our first hint is your last command",
   sino una oración completa con sujeto, verbo y predicado:
     [shabef our first hint] IS [your last command]
     => sha256(our_first_hint) = your_last_command !
3) Y al final del bloque Base64 aparece:
     `shabefanstoo` = "sha256(ans) too" (aplica sha256 a la respuesta combinada `ans` también).
4) Además, corregimos el valor real de `agda` (63 chars en `sopa_salphaseion_cruda.txt`):
     `agda` -> `lastwordsbeforearchichoice` (con 'o' en índices [6, 31, 51]).
"""

import os
import sys
import hashlib
import base64
from itertools import permutations, product

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import evaluar_candidato_aes

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def load_ciphertexts():
    cts = {}
    for name, fname in [
        ("salph_inner", "ct_salphaseion.txt"),
        ("p32_trailing", "ct_p32_trailing.txt"),
        ("cosmic", "ct_cosmic.txt"),
    ]:
        p = os.path.join(BASE_DIR, fname)
        if os.path.exists(p):
            with open(p, "rb") as f:
                raw = f.read().strip()
                cts[name] = raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))
    return cts

def main():
    print("=" * 76)
    print("EXP 508b: [shabef our first hint] IS [your last command] + [shabef ans too]")
    print("=" * 76)

    cts = load_ciphertexts()
    cands = set()

    # 1. Revisión exacta de agda (63 chars) vs lastwordsbeforearchichoice (26 chars) y otros de 63 chars
    agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
    cfob = "cfobfdhgdobdgooiigdocdaoofidh"
    hint = "ourfirsthintisyourlastcommand"
    shabef_hint = "shabefourfirsthintisyourlastcommand"

    agda_o_pos = [i for i, c in enumerate(agda) if c == "o"]  # [6, 31, 51]
    cfob_o_pos = [i for i, c in enumerate(cfob) if c == "o"]  # [2, 9, 13, 14, 19, 23, 24]
    print(f"agda len={len(agda)}, o_pos={agda_o_pos}")
    print(f"cfob len={len(cfob)}, o_pos={cfob_o_pos}")

    # Extracciones de cadenas de 63 chars usando agda_o_pos [6, 31, 51]:
    b64_part1_63 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9"
    for s63 in [b64_part1_63, "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple "]:
        if len(s63) == 63:
            cands.add("".join(s63[i] for i in agda_o_pos))
            cands.add("".join(s63[i] for i in range(63) if i not in agda_o_pos))

    # 2. Candidatos exhaustivos para "our first hint"
    first_hint_pool = [
        # Literales de la propia frase
        "ourfirsthint",
        "our first hint",
        "OurFirstHint",
        "firsthint",
        "first hint",
        "ourfirsthintisyourlastcommand",
        "our first hint is your last command",
        "shabefourfirsthintisyourlastcommand",
        # Pista #1 del repositorio / Día 1 (gsmg.io/puzzle)
        "https://gsmg.io/puzzle",
        "gsmg.io/puzzle",
        "gsmg.io/theseedisplanted",
        "theseedisplanted",
        "the seed is planted",
        "TheSeedIsPlanted",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "GSMG.IO 5 BTC PUZZLE CHALLENGE",
        "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "thewarning",
        "logic",
        "causality",
        "choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "THEMATRIXHASYOU",
        "thematrixhasyou",
        "FUBCDORA.LETHINGKYMVPS.JQZXW",
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "HASHTHETEXT",
        "hashthetext",
        # Pista #1 de Fase 2 / Fase 3 / Fase 3.2
        "Safenet",
        "safenet",
        "jacquefresco",
        "Jacque Fresco",
        "oneforonefourforone",
        "One for one, four for one",
        "cp1141",
        "ebcdic",
        "beaufort",
        # Pista #1 del creador en Discord / Telegram
        "Not one string, just space between",
        "notonestringjustspacebetween",
        "First or zero",
        "firstorzero",
        "0",
        "1",
        "first",
        "zero",
        # Primer elemento de SalPhaseIon
        "dbbi",
        "matrixsumlist",
        "13112202153382732",
        "138",
        "thispassword",
        "lastwordsbeforearchichoice",
        "enter",
        "anstoo",
        "ans",
    ]

    # Para cada candidato `fh` en first_hint_pool, "your last command" puede ser:
    # - sha256_hex(fh) (porque "shabef our first hint is your last command" = sha256(our first hint) is your last command!)
    # - fh directo
    last_command_pool = []
    for fh in first_hint_pool:
        last_command_pool.append(sha256_hex(fh))
        last_command_pool.append( sha256_hex(fh).upper() )
        last_command_pool.append(fh)
        cands.add(fh)
        cands.add(sha256_hex(fh))
        # Doble sha256 directo ("shabef our first hint" + "shabef ans too")
        cands.add(sha256_hex(sha256_hex(fh)))

    # 3. Ensamblaje de las piezas decodificadas reales de `sopa_salphaseion_cruda.txt`:
    # Piezas literales en orden:
    #   P1 (abba1): "matrixsumlist" -> valores posibles:
    p1_vals = [
        "matrixsumlist",
        "13112202153382732",
        "1,3,11,2,2,0,2,15,3,3,8,2,7,3,2",
        "1 3 11 2 2 0 2 15 3 3 8 2 7 3 2",
        "138",
        "71",
        "67",
        "7167",
        "",
    ]
    #   P2 (agda): "lastwordsbeforearchichoice" -> valores posibles:
    p2_vals = [
        "lastwordsbeforearchichoice",
        "theproblemischoice",
        "the problem is choice",
        "choice",
        "hope",
        "itwasinevitable",
        "inevitable",
        "iprefertocalculateeverything",
        "concordantly",
        "ergo",
        "youaretheone",
        "ciaobellao",
        "ciaobella",
        "",
    ]
    #   P3 (cfob): "thispassword" -> valores posibles:
    p3_vals = [
        "thispassword",
        "cfobfdhgdobdgooiigdocdaoofidh",
        "36026487402470099740341006948",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "",
    ]
    #   P5 (abba2): "enter" -> valores posibles:
    p5_vals = ["", "\n", " ", "enter", "ENTER"]

    # Subconjunto clave de `last_command_pool` para combinaciones multi-pieza
    key_fh = [
        "ourfirsthint", "our first hint", "ourfirsthintisyourlastcommand",
        "theseedisplanted", "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "causality", "THEMATRIXHASYOU", "HASHTHETEXT", "thispassword",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", "https://gsmg.io/puzzle",
    ]
    p4_vals = []
    for kfh in key_fh:
        p4_vals.append(sha256_hex(kfh))
        p4_vals.append(kfh)

    # Combinaciones en el orden exacto de la sopa: P1 + P2 + P3 + P4 + P5
    # Y también en el orden de lectura de comando: P1 + P5 + P2 + P3 + P4
    for p1, p2, p3, p4, p5 in product(p1_vals[:5], p2_vals[:6], p3_vals[:4], p4_vals, ["", "\n", " ", "enter"]):
        cands.add(f"{p1}{p2}{p3}{p4}{p5}")
        cands.add(f"{p1}{p5}{p2}{p5}{p3}{p5}{p4}")
        cands.add(f"{p3}{p5}{p4}")
        cands.add(f"{p1}{p5}{p4}")
        cands.add(f"{p2}{p5}{p4}")

    # También probamos todas las permutaciones de las 5 frases literales decodificadas en la sopa:
    literal_tokens = [
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "thispassword",
        "ourfirsthintisyourlastcommand",
        "enter",
    ]
    for r in range(2, 6):
        for perm in permutations(literal_tokens, r):
            cands.add("".join(perm))
            cands.add(" ".join(perm))
            cands.add("\n".join(perm))

    # Y reemplazando "ourfirsthintisyourlastcommand" por sha256("ourfirsthintisyourlastcommand") en las permutaciones:
    literal_tokens_sha = [
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "thispassword",
        sha256_hex("ourfirsthintisyourlastcommand"),
        "enter",
    ]
    for r in range(2, 6):
        for perm in permutations(literal_tokens_sha, r):
            cands.add("".join(perm))
            cands.add(" ".join(perm))
            cands.add("\n".join(perm))

    print(f"Total candidatos generados en Exp 508b: {len(cands)}")

    hits = []
    tested = 0
    for cand in sorted(cands):
        # Como dice "shabefanstoo" ("sha256 ans too"), probamos sha256_hex(cand) y cand crudo
        for vname, pw_bytes in [
            ("sha256_hex", sha256_hex(cand).encode("ascii")),
            ("raw_utf8", cand.encode("utf-8")),
        ]:
            for ct_name, ct_raw in cts.items():
                tested += 1
                res = evaluar_candidato_aes(ct_raw, pw_bytes)
                if res:
                    hits.append((ct_name, vname, cand, res))
                    print(f"[HIT!] {ct_name} ({vname}): {cand!r} -> {res}")

    print(f"Total evaluaciones AES-256-CBC en Exp 508b: {tested} | Hits: {len(hits)}")

if __name__ == "__main__":
    main()
