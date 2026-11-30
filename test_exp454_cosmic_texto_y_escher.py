import base64
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent
CT_COSMIC = base64.b64decode(b"".join((BASE_DIR / "ct_cosmic.txt").read_bytes().split()))
CT_SALPH = base64.b64decode(b"".join((BASE_DIR / "ct_salphaseion.txt").read_bytes().split()))

COSMIC_AB = "theoneandonly"
COSMIC_D = "matrixsumlist"
COSMIC_E_CANDS = ["lastwords", "enterlastwords", ""]

TERMINOS = [
    # Table of Contents
    "theunityofopposites", "unityofopposites",
    "conflictsasoldastime", "qualifiesasoldastime",
    "thedarksideoffairytales", "darksideoffairytales",
    "thebattleofthesexes", "battleofthesexes",
    "drivingthedevilout",
    "inthegraspofagelessevil", "agelessevil",
    "pathsofrighteousness",
    "thetriumphofgood", "triumphofgood",
    "harkheavenswingedhost", "heavenswingedhost",
    # Escher Scapegoat image
    "escher", "mcescher", "scapegoat", "mirror", "mirrorimages",
    "enchantedwithmirrorimages", "convexreflection", "reflection",
    "whitegoat", "blackgoat", "satantochrist", "christtosatan",
    "satan", "christ", "woodcut", "archetypalfigures",
    # Ambivalent Symbols of Vice and Virtue
    "ambivalentsymbolsofviceandvirtue", "viceandvirtue", "vice", "virtue",
    "apophis", "ra", "naga", "unicorn", "serpent", "snake", "cat",
    "purityvirtueandinnocence", "innocence", "lust",
    # Chapter 1: Conflicts as Old as Time
    "theexorcist", "exorcist", "reganmcneil", "dominus", "hell", "jesus",
    "poltergeist", "georgetown", "stlouis", "saintmichael", "archangel",
    "carljung", "jung", "nirvana", "liberationfromopposites",
    "mirceaeliade", "eliade", "mysteriousunity", "allisone", "eden",
    "paradise", "perfectunity", "sevenheavens", "muhammad",
    "iceandfire", "fireandice", "ice", "fire",
    "everlastingstruggle", "forgedofparadox", "paradox",
    "loveandhate", "hateandlove", "joyandsorrow", "sorrowandjoy",
    "dayandnight", "nightandday", "maleandfemale", "femaleandmale",
    "goodandevil", "evilandgood", "lifeanddeath", "deathandlife",
    "lightanddarkness", "darknessandlight",
    # Cosmic Duality meta
    "cosmicduality", "duality", "opposites", "coexistence", "coexist",
]

# Also add spaced/lowercase variants for standalone testing
TERMINOS_EXTRA = [
    "The Unity of Opposites",
    "Conflicts as Old as Time",
    "The Dark Side of Fairy Tales",
    "The Battle of the Sexes",
    "Driving the Devil Out",
    "In the Grasp of Ageless Evil",
    "Paths of Righteousness",
    "The Triumph of Good",
    "Hark, Heaven's Winged Host",
    "Ambivalent Symbols of Vice and Virtue",
    "Scapegoat",
    "Satan to Christ",
    "liberation from opposites",
    "mysterious unity",
    "All is one",
    "ice and fire",
    "forged of paradox",
]


def generar_candidatos():
    cands = set()
    for t in TERMINOS + TERMINOS_EXTRA:
        t_clean = t.strip()
        cands.add(t_clean)
        cands.add(t_clean.lower())
        t_alnum = "".join(c for c in t_clean.lower() if c.isalnum())
        if t_alnum:
            cands.add(t_alnum)
            for e in COSMIC_E_CANDS:
                cands.add(f"{COSMIC_AB}{COSMIC_D}{e}{t_alnum}")
                cands.add(f"{COSMIC_AB}{t_alnum}{COSMIC_D}{e}")
                cands.add(f"{t_alnum}{COSMIC_AB}{COSMIC_D}{e}")
                cands.add(f"{COSMIC_D}{COSMIC_AB}{e}{t_alnum}")
    return sorted(cands)


def main():
    cands = generar_candidatos()
    print(f"Total candidatos únicos generados: {len(cands)}")
    evals = 0
    hits = []
    for pwd in cands:
        for ct_name, ct in [("ct_cosmic", CT_COSMIC), ("ct_salph", CT_SALPH)]:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct, pwd.encode("utf-8"), md=md)
                if res:
                    hits.append((ct_name, md, pwd, res))
                    print(f"[HIT] {ct_name} ({md}) -> pwd='{pwd}' | {res}")
    print(f"\n=== RESULTADOS EXP 454 (TEXTO.TXT + ESCHER) ===")
    print(f"Total evaluaciones AES: {evals}")
    print(f"Total HITS reales: {len(hits)}")


if __name__ == "__main__":
    main()
