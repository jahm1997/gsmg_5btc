# -*- coding: utf-8 -*-
import sys, os, hashlib, base64
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))

# Controles positivos
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
hp2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
c1 = evaluar_candidato_aes(ct_p2, hp2, md="sha256")
assert c1 and c1["racha"] >= 600, "Control P2 falló"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
hp32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
c2 = evaluar_candidato_aes(ct_p32, hp32, md="sha256")
assert c2 and c2["racha"] >= 400, "Control P3.2 falló"
print("[+] Controles positivos Fase 2 y Fase 3.2: 100% PASS.")

# Candidatos del Frente 1: Tubería Unix real de Terminal
# 'ourfirsthintisyourlastcommand' -> Tu último comando para entrar a SalPhaseIon
preimage_salph = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
hash_salph = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
hint1_pass = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
hint1_hash = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"

raw_commands = [
    # Comandos literales de shell que un solver/creador ejecutó para llegar a SalPhaseIon
    f"echo -n {preimage_salph} | sha256sum",
    f"echo -n \"{preimage_salph}\" | sha256sum",
    f"echo -n '{preimage_salph}' | sha256sum",
    f"echo -n {preimage_salph} | shasum -a 256",
    f"echo -n \"{preimage_salph}\" | shasum -a 256",
    f"echo -n {preimage_salph} | openssl dgst -sha256",
    f"echo -n \"{preimage_salph}\" | openssl dgst -sha256",
    f"sha256sum {preimage_salph}",
    f"openssl dgst -sha256 {preimage_salph}",
    f"sha256({preimage_salph})",
    f"SHA256({preimage_salph})",
    f"sha256 {preimage_salph}",
    f"hash {preimage_salph}",
    f"HASHTHETEXT",
    f"hashthetext",
    
    # Cruces: first hint + last command
    f"{hint1_hash}{hash_salph}",
    f"{hint1_pass}{preimage_salph}",
    f"{hint1_hash} {hash_salph}",
    f"{hint1_pass} {preimage_salph}",
    f"{hint1_hash}\n{hash_salph}",
    f"{hint1_pass}\n{preimage_salph}",
    f"{hint1_hash}\r\n{hash_salph}",
    f"{hint1_pass}\r\n{preimage_salph}",
    
    # Comandos con 'enter'
    f"{hint1_hash}enter{hash_salph}",
    f"{hint1_pass}enter{preimage_salph}",
    f"{hint1_hash} enter {hash_salph}",
    f"{hint1_pass} enter {preimage_salph}",
    f"{hint1_hash}\nenter\n{hash_salph}",
    
    # Operador shabef (sha256) sobre cada comando
    f"shabef {preimage_salph}",
    f"shabef({preimage_salph})",
    f"shabef{preimage_salph}",
    f"shabefanstoo",
    f"shabef anstoo",
    f"shabef ans too",
]

total_evals = 0
hits = []

for cmd in raw_commands:
    cands = [cmd.encode("utf-8")]
    # sha256 hex del comando (por la directiva shabef)
    h_hex = hashlib.sha256(cmd.encode("utf-8")).hexdigest().encode("ascii")
    cands.append(h_hex)
    
    for cand in cands:
        for cname, ct in candados.items():
            for md in ["sha256", "md5"]:
                total_evals += 1
                res = evaluar_candidato_aes(ct, cand, md=md)
                if res and (res.get("racha", 0) >= 20 or res.get("tipo") == "SECP256K1_HIT"):
                    hits.append((cname, cmd, md, res))

print(f"Total evaluaciones ejecutadas: {total_evals}")
print(f"Hits encontrados: {len(hits)}")
if hits:
    for h in hits:
        print("  HIT:", h)
else:
    print("[*] Resultado: 0 hits directos en esta batería de comandos shell.")
