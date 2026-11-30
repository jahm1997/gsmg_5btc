import base64
import hashlib
import os
import sys
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.insert(0, str(BASE))
import gsmg_oracle


def verificar_control_positivo():
    with open(BASE / "ct_phase2.txt", "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p2 and res_p2["valido"] and res_p2["accepted"] and res_p2["tipo"] == "ASCII_TEXT"

    with open(BASE / "ct_phase32.txt", "rb") as f:
        ct_p32 = base64.b64decode(b"".join(f.read().split()))
    pw32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        ct_p32, hashlib.sha256(pw32).hexdigest().encode("ascii"), md="sha256"
    )
    assert res_p32 and res_p32["valido"] and res_p32["accepted"] and res_p32["tipo"] == "ASCII_TEXT"
    print(f"Control positivo ACTIVO OK: Fase2(racha={res_p2['racha']}), Fase3.2(racha={res_p32['racha']})")


def norm(s: str) -> str:
    return "".join(c for c in s.lower() if c.isalnum())


def main():
    verificar_control_positivo()

    candados = gsmg_oracle.cargar_4_candados(str(BASE))
    targets = ["ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"]

    tokens = [
        "thispassword",
        "ourfirsthintisyourlastcommand",
        "enter",
        "anstoo",
        "matrixsumlist",
        "lastwordsbeforearchichoice",
    ]
    matrix_forms = ["6108766549978798108108736759668", "610876654997879", "8108108736759668"]

    # Hallazgos textuales concretos de (1) chat logs y (2) cosmic-duality_compress.pdf (portada, indice, p.1-25, pies)
    chat_terms = [
        "gnomad",
        "youwereright",
        "bingo",
        "barrystyle",
        "cosmicduality",
        "yingyang",
        "yinyang",
        "halfandbetterhalf",
        "betterhalf",
        "coincidence",
        "100433436204244105573859228564110291168344943733122168512511",
        "ffffdfffffff7ffefffffbfff7ffeeffdffffffffffffdfff",
    ]

    pdf_terms_raw = [
        "Mysteries of the Unknown",
        "Cosmic Duality",
        "Time-Life Books",
        "Rob Wood",
        "0809465167",
        "0809465175",
        "The Unity of Opposites",
        "Dualities As Old As Time",
        "The Dark Side of Fairy Tales",
        "The Battle of the Sexes",
        "Driving the Devil Out",
        "In the Grasp of Ageless Evil",
        "Paths of Righteousness",
        "The Triumph of Good",
        "Hark Heavens Winged Host",
        "In the beginning",
        "God divided the light from the darkness",
        "Let there be light",
        "tiny speck of yang",
        "embryonic germ of yin",
        "seed of its opposite",
        "Harmony from a Divided Universe",
        "The Eternal Dance of Male and Female",
        "Life and Death in an Endless Cycle",
        "Ambivalent Symbols of Vice and Virtue",
        "A Master Artist Who Tricks the Eye",
        "cosmic egg",
        "bindu",
        "yantra",
        "linga",
        "yoni",
        "shiva",
        "shakti",
        "ardhanarishvara",
        "escher",
        "mcescher",
        "mauritsescher",
        "scapegoat",
        "encounter",
        "convexandconcave",
        "skyandwater",
        "circlelimitiv",
        "orderfromchaos",
        "chaosandorder",
        "cosmos",
        "eurynome",
        "ophion",
        "primordialunity",
        "breakingofprimordialunity",
        "liberationfromopposites",
        "allinoneduality",
        "supremeself",
        "harmonizingmidline",
        "treeoflife",
        "polos",
        "pivot",
        "polarity",
        "sigmoid",
        "sigmoidline",
        "bookofchanges",
        "iching",
        "tao",
        "qi",
        "chi",
        "salvation",
        "halfblackandhalfwhite",
        "thelighthalfyang",
        "thedarkhalfyin",
    ]

    pdf_terms = []
    for t in pdf_terms_raw:
        c = norm(t)
        if c:
            pdf_terms.append(c)
        if " " in t:
            pdf_terms.append(t.lower())

    all_findings = []
    seen_f = set()
    for x in chat_terms + pdf_terms:
        if x not in seen_f:
            seen_f.add(x)
            all_findings.append(x)

    candidates = []
    seen_c = set()

    def add_cand(s: str):
        if s and s not in seen_c:
            seen_c.add(s)
            candidates.append(s)

    # 1. Hallazgos individuales y acoplados con los 6 tokens
    for f in all_findings:
        add_cand(f)
        for tok in tokens:
            add_cand(tok + f)
            add_cand(f + tok)
            add_cand(f"{tok}:{f}")
            add_cand(f"{f}:{tok}")

    # 2. Combinaciones estructurales entre los 6 tokens y formas clave del PDF/chat
    key_terms = [
        "tinyspeckofyang", "embryonicgermofyin", "seedofitsopposite",
        "unityofopposites", "cosmicduality", "divideduniverse",
        "bindu", "cosmicegg", "escher", "convexandconcave",
        "encounter", "scapegoat", "primordialunity", "liberationfromopposites",
        "cosmos", "yinyang", "yingyang", "gnomad", "bingo", "salvation",
        "halfblackandhalfwhite", "polos", "pivot", "polarity",
    ]
    for f in key_terms:
        add_cand("thispassword" + f)
        add_cand(f + "thispassword")
        add_cand("enter" + f)
        add_cand(f + "enter")
        add_cand("ourfirsthintisyourlastcommand" + f + "enter")
        add_cand("ourfirsthintisyourlastcommand" + "enter" + f)
        add_cand(f + "anstoo")
        add_cand("matrixsumlist" + f)
        add_cand("lastwordsbeforearchichoice" + f)
        add_cand("matrixsumlist" + "lastwordsbeforearchichoice" + f)
        for mf in matrix_forms:
            add_cand(mf + f)
            add_cand(f + mf)

    # 3. Combinacion completa de los 6 tokens + hallazgos top
    core6 = "thispasswordourfirsthintisyourlastcommandenteranstoomatrixsumlistlastwordsbeforearchichoice"
    add_cand(core6)
    for f in ["tinyspeckofyang", "embryonicgermofyin", "unityofopposites", "cosmicduality", "yinyang", "yingyang", "escher", "gnomad"]:
        add_cand(core6 + f)
        add_cand(f + core6)

    print(f"Total claves unicas generadas: {len(candidates)}")
    total_evals = 0
    hits = []

    for cand in candidates:
        pw_hex = hashlib.sha256(cand.encode("utf-8")).hexdigest().encode("ascii")
        for tname in targets:
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(candados[tname], pw_hex, md="sha256")
            if res and res.get("valido"):
                hits.append((tname, cand, res))
                print(f"[HIT] target={tname} cand={cand!r} res={res}")

    print(f"Evaluaciones totales (clave x 3 candados): {total_evals}")
    print(f"Hits detectados: {len(hits)}")


if __name__ == "__main__":
    main()
