"""
Exp 544 (Idea 2 en profundidad):
Auditoria quirurgica de la arquitectura literal de SalPhaseIon:
  thispassword + shabef ourfirsthintisyourlastcommand + [BLOB 1/2] + enter + [BLOB 2/2] + shabef anstoo
Cubriendo el hueco real documentado en FIRST_HINT_LAST_COMMAND.md:
  - 'our first hint' literal (#225, 2019-04-22): 5ac40783... y sus preimagen/variantes
  - 'last command': URL de SalPhaseIon (89727c59...), respuesta Fase 3.2 (jacquefresco...),
    Fase 2 (causality), Fase 0 (theseedisplanted), Fase 3 (HSM/FEN), enter, thispassword, anstoo
  - 'shabef ... shabef anstoo': concatenaciones + hashes simples y dobles (hex y raw),
    evaluados con EVP(sha256, md5) y PBKDF2-10000 contra salph_inner, p32_trailing y cosmic.
"""

import base64
import hashlib
import time
from pathlib import Path
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def main():
    t0 = time.time()
    print("Hola jahm1997!")

    # Controles positivos oficiales
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256"
    )
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"),
        hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"),
        md="sha256",
    )
    assert res_p2 and res_p32
    print(f"[OK] Controles positivos oficiales: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")

    FIRST_HINTS = [
        "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "theseedisplanted",
        "canyoudigit",
        "ourfirsthint",
        "matrixsumlist",
        "6108766549978798108108736759668",
    ]
    LAST_CMDS = [
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "causality",
        "enter",
        "anstoo",
        "thispassword",
        "safenetlunahsm11110",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "https://gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "openssl enc -d -aes-256-cbc",
    ]
    SEPS = ["", " ", ":", "\n"]

    raw_cands = set()
    for fh in FIRST_HINTS:
        raw_cands.add(fh)
        for lc in LAST_CMDS:
            for sep in SEPS:
                raw_cands.add(f"{fh}{sep}{lc}")
                raw_cands.add(f"{lc}{sep}{fh}")
                raw_cands.add(f"{fh}{sep}{lc}{sep}anstoo")
                raw_cands.add(f"{fh}{sep}{lc}{sep}enter")

    pws = set()
    for c in raw_cands:
        b = c.encode("utf-8")
        h1 = hashlib.sha256(b).hexdigest().encode("ascii")
        h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
        pws.update([b, h1, h2])

    cts = [
        ("salph_inner", load_ct("ct_salphaseion.txt")),
        ("p32_trailing", load_ct("ct_p32_trailing.txt")),
        ("cosmic", load_ct("ct_cosmic.txt")),
    ]

    evals = 0
    hits = 0
    for pw in sorted(pws):
        for ct_name, ct_raw in cts:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res:
                    hits += 1
                    print(f"[HIT EVP!] {ct_name} ({md}) {pw[:50]} -> {res}")

    # Tambien PBKDF2-10000 sobre las formas SHA256 directas en salph_inner
    salph = cts[0][1]
    salt_s = salph[8:16]
    for c in sorted(raw_cands):
        b = c.encode("utf-8")
        for pw in (b, hashlib.sha256(b).hexdigest().encode("ascii")):
            evals += 1
            dk = hashlib.pbkdf2_hmac("sha256", pw, salt_s, 10000, 48)
            raw_pt = AES.new(dk[:32], AES.MODE_CBC, iv=dk[32:48]).decrypt(salph[16:])
            try:
                pt = unpad(raw_pt, 16)
                if pt and sum(1 for x in pt if 32 <= x <= 126 or x in (9, 10, 13)) / len(pt) >= 0.90:
                    hits += 1
                    print(f"[HIT PBKDF2!] salph_inner {pw[:50]} -> {pt!r}")
            except ValueError:
                pass

    print("\n=== RESULTADOS EXP 544 (IDEA 2: FIRST HINT VS LAST COMMAND PROFUNDO) ===")
    print(f"Cadenas base: {len(raw_cands)} | Passphrases unicas: {len(pws)} | Evaluaciones AES totales: {evals}")
    print(f"Hits reales: {hits}")
    print(f"Tiempo: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
