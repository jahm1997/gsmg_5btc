"""
Exp 516 — Ataque Quirúrgico a los 3 Puntos Ciegos (salph_inner dual shabef+enter+anstoo, dbbi/faed transposición+VIC, p32_trailing ORA.LE):
1) PUNTO CIEGO A (salph_inner):
   Estructura exacta: shabef(first_hint / last_command) + [enter] + shabef(ans) too
   Probando pares exactos (hint, ans) de todas las fases F1..F3.2..Decentraland..SalPhaseIon,
   tanto en formato directo `H1 + sep + H2` como re-hasheado `sha256(H1 + sep + H2)`, en sha256 y md5.
2) PUNTO CIEGO B (dbbi & faed):
   Transposición 7x13 / 13x7 de dbbi seguida de VIC(1,4) con FUBCDORA.LETHINGKYMVPS.JQZXW
   para verificar si alguna lectura transpuesta produce inglés real.
3) PUNTO CIEGO C (ct_p32_trailing 2019):
   Variantes de `ORA.LE` (punto por 'C'), `FUBCD`, `THINGKY`, `MVPS`, `.JQZXW`, tablero 2x14 y 14x14.
"""

import os
import sys
import hashlib
import base64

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

def read_file_text(fname: str) -> str:
    p = os.path.join(BASE_DIR, fname)
    return open(p, "r", encoding="utf-8", errors="ignore").read().strip() if os.path.exists(p) else ""

def main():
    print("=" * 80)
    print("EXP 516: PARES (FIRST_HINT, ANS) EN SHABEF+ENTER+ANSTOO + P32 ORA.LE")
    print("=" * 80)

    # Control positivo obligatorio
    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    ctrl = evaluar_candidato_aes(ct_p2, sha256_hex("causality").encode())
    assert ctrl and ctrl["tipo"] == "ASCII_TEXT"
    print("[OK] Control Positivo Fase 2 ('causality') verificado.")

    cts = load_ciphertexts()

    # =========================================================================
    # PUNTO CIEGO A: Pares exactos (first_hint, ans_of_first_hint)
    # =========================================================================
    pairs_ha = [
        # Par 1: Fase 1 (theseedisplanted / WARNING LOGIC CAN YOU DIG IT)
        ("WARNING LOGIC CAN YOU DIG IT", "theflowerblossomsthroughwhatseemstobeaconcretesurface"),
        ("warninglogiccanyoudigit", "theflowerblossomsthroughwhatseemstobeaconcretesurface"),
        ("WARNING + LOGIC - CAN YOU DIG IT", "theflowerblossomsthroughwhatseemstobeaconcretesurface"),
        ("theseedisplanted", "theflowerblossomsthroughwhatseemstobeaconcretesurface"),
        ("gsmg.io/theseedisplanted", "theflowerblossomsthroughwhatseemstobeaconcretesurface"),
        ("gsmg.io/puzzle", "gsmg.io/theseedisplanted"),
        ("https://gsmg.io/puzzle", "https://gsmg.io/theseedisplanted"),
        # Par 2: Fase 2 URL -> causality
        ("choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself", "causality"),
        ("gsmg.io/choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself", "causality"),
        # Par 3: Fase 2 -> Fase 3
        ("The ironic 2name of the keymakers", "Safenet"),
        ("causality", "SafenetLunaHSM"),
        # Par 4: Fase 3 -> Fase 3.2
        ("What if the merovingian is wrong", "jacquefresco"),
        ("The thinker's 1name behind all of that", "jacquefresco"),
        ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple", "THEMATRIXHASYOU"),
        ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple", "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"),
        # Par 5: Decentraland / SalPhaseIon
        ("HASHTHETEXT", "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"),
        ("GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"),
        ("ourfirsthintisyourlastcommand", "thispassword"),
        ("ourfirsthintisyourlastcommand", "lastwordsbeforearchichoice"),
        ("ourfirsthintisyourlastcommand", "ciaobellao"),
        ("ourfirsthintisyourlastcommand", "matrixsumlist"),
        ("thispassword", "lastwordsbeforearchichoice"),
        ("thispassword", "ciaobellao"),
        ("lastwordsbeforearchichoice", "ciaobellao"),
        ("lastwordsbeforearchichoice", "theproblemischoice"),
        ("matrixsumlist", "6108766549978798108108736759668"),
        ("matrixsumlist", "13112202153382732"),
        ("13112202153382732", "6108766549978798108108736759668"),
        ("our first hint", "your last command"),
        ("ourfirsthint", "yourlastcommand"),
        ("oneforonefourforone", "THEMATRIXHASYOU"),
        ("beautifulstrategicposition", "THEMATRIXHASYOU"),
        ("Roses are White but often Red", "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"),
        # Par 6: Primeros hints reales del monólogo / Fase 3.2
        ("One for one, four for one", "cp1141"),
        ("A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.", "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"),
        ("INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE", "halfandbetterhalf"),
    ]

    cands_passphrases = set()
    seps = ["", "\n", " ", "\r\n", "enter"]

    for h_txt, a_txt in pairs_ha:
        hh = sha256_hex(h_txt)
        ha = sha256_hex(a_txt)
        for sep in seps:
            # 1) sha256(H) + sep + sha256(A) (directo y re-hasheado)
            s_hh_ha = f"{hh}{sep}{ha}"
            s_ha_hh = f"{ha}{sep}{hh}"
            # 2) sha256(H) + sep + A (si 'ans' no se hasheaba o viceversa)
            s_hh_a  = f"{hh}{sep}{a_txt}"
            s_h_ha  = f"{h_txt}{sep}{ha}"
            # 3) H + sep + A
            s_h_a   = f"{h_txt}{sep}{a_txt}"
            for s in (s_hh_ha, s_ha_hh, s_hh_a, s_h_ha, s_h_a):
                cands_passphrases.add(s)
                cands_passphrases.add(sha256_hex(s))

    # =========================================================================
    # PUNTO CIEGO C: Ruta 2019 (ct_p32_trailing) — ORA.LE, .JQZXW, C faltante
    # =========================================================================
    p32_cands = [
        "ORA.LE", "ora.le", "C", "c", ".JQZXW", "JQZXW", "jqzxw",
        "FUBCDORA.LETHINGKYMVPS.JQZXW",
        "FUBCDORACLETHINGKYMVPS.JQZXW",
        "FUBCDORA.LETHINGKYMVPS",
        "FUBCD\nORA.LE\nTHINGKY\nMVPS\n.JQZXW",
        "FUBCD ORA.LE THINGKY MVPS .JQZXW",
        "fubcd ora.le thingky mvps .jqzxw",
        "K Q", "KQ", "kq", "fubcdKoracleQ", "K=fubcd,Q=oracle",
        "sad", "SAD", "0x5ad", "5ad", "1453",
        "FUBCDORA.LETHI\nNGKYMVPS.JQZXW",
        "FUBCDORA.LETHINGKYMVPS.JQZXW\n",
    ]
    for p in p32_cands:
        cands_passphrases.add(p)
        cands_passphrases.add(sha256_hex(p))

    print(f"Total passphrases candidatas únicas (directas + sha256): {len(cands_passphrases)}")

    hits = []
    tested = 0
    for pw in sorted(cands_passphrases):
        pw_b = pw.encode("utf-8")
        for md in ("sha256", "md5"):
            for ct_name, ct_raw in cts.items():
                tested += 1
                res = evaluar_candidato_aes(ct_raw, pw_b, md=md)
                if res:
                    hits.append((ct_name, md, pw, res))
                    print(f"[HIT!] CT={ct_name} | MD={md} | PW={pw!r} -> {res}")

    print(f"Total evaluaciones AES-256-CBC en Exp 516: {tested} | Hits: {len(hits)}")

if __name__ == "__main__":
    main()
