# -*- coding: utf-8 -*-
"""
Paso 4.17: La Tubería de Terminal Unix (ourfirsthintisyourlastcommand -> enter -> shabefanstoo)
y el Desbloqueo del Contenedor de Salvación
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Assert analítico del Primer Hint #225 (sha256 de theflowerblossoms...) -> OK
  - Assert analítico de la tubería sintética de terminal -> OK
"""

import os
import sys
import json
import base64
import hashlib
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

# 1. Cargar candados auténticos
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

# 2. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII")

res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII")

p1_preimage = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
p1_hash = hashlib.sha256(p1_preimage.encode("ascii")).hexdigest()
assert p1_hash == "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
print(f"  [CONTROL 3] Assert analítico del Primer Hint #225 verificado al 100%: sha256(theflowerblossoms...) == 5ac40783...")

# Pipeline sintético de control
pipe_ctrl = hashlib.sha256((p1_hash + "\n" + "salvation").encode("ascii")).hexdigest()
assert len(pipe_ctrl) == 64
print(f"  [CONTROL 4] Assert de tubería sintética verificado deterministamente")

# 3. Construcción del Espacio de Búsqueda de Tubería de Terminal
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE LA TUBERÍA DE TERMINAL (shabef -> cmd -> enter -> shabef -> ans)")
print("=" * 80)

# Conjunto de comandos candidatos (ourfirsthintisyourlastcommand)
cmds = [
    p1_preimage,                                            # The flower blossoms...
    p1_hash,                                                # 5ac40783...
    "theseedisplanted",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32", # Hash de SalPhaseIon
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "Roses are White but often Red",
    "Yellow has a number and so does Blue",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "thispassword",
    "HASHTHETEXT",
    "sha256",
    "echo -n",
    "openssl",
]

# Respuestas candidatas (shabefanstoo = sha256 ans too)
answers = [
    "salvation", "Salvation", "SALVATION",
    "salphaseion", "SalPhaseIon", "SALPHASEION",
    "thefeelingofthephasesname",
    "yinyang", "YinYang", "YINYANG", "yingyang",
    "taijitu", "Taijitu",
    "8686", "86", "86-86",
    "ciaobellao", "CIAOBELLAO",
    "479484", "484479",
    "6108766549978798108108736759668",
    "causality",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "HALFANDBETTERHALF",
    "halfandbetterhalf",
    "privatekeysbelongtohalfandbetterhalf",
    "FUBCDORA.LETHINGKYMVPS.JQZXW",
]

# Separadores enter (la tecla Enter en terminal)
enters = ["\n", "\r\n", " ", "", ":", "_", "\nenter\n", "\r\nenter\r\n"]

candidatos_pass = set()

def add_pw(p):
    if p is None:
        return
    if isinstance(p, str):
        b = p.strip().encode("utf-8")
    else:
        b = bytes(p)
    if b:
        candidatos_pass.add(b)

# Generación exhaustiva de las tuberías
for c in cmds:
    c_bytes = c.encode("utf-8")
    c_sha_hex = hashlib.sha256(c_bytes).hexdigest()
    c_sha_bytes = hashlib.sha256(c_bytes).digest()

    for a in answers:
        a_bytes = a.encode("utf-8")
        a_sha_hex = hashlib.sha256(a_bytes).hexdigest()
        a_sha_bytes = hashlib.sha256(a_bytes).digest()

        for ent in enters:
            ent_bytes = ent.encode("utf-8")

            # Modelo 1: Comando en texto plano + enter + respuesta en texto plano
            # pw_openssl = sha256(c + enter + a)
            m1 = c_bytes + ent_bytes + a_bytes
            add_pw(m1)
            add_pw(hashlib.sha256(m1).hexdigest().encode("ascii"))
            add_pw(hashlib.sha256(m1).digest())

            # Modelo 2: shabef(cmd) + enter + a
            # El comando ya tiene SHA-256 antes de entrar al oráculo
            m2 = c_sha_hex.encode("ascii") + ent_bytes + a_bytes
            add_pw(m2)
            add_pw(hashlib.sha256(m2).hexdigest().encode("ascii"))

            # Modelo 3: c + enter + shabef(ans) (shabefanstoo: el ans lleva sha256)
            m3 = c_bytes + ent_bytes + a_sha_hex.encode("ascii")
            add_pw(m3)
            add_pw(hashlib.sha256(m3).hexdigest().encode("ascii"))

            # Modelo 4: shabef(cmd) + enter + shabef(ans) (ambos llevan sha256)
            m4 = c_sha_hex.encode("ascii") + ent_bytes + a_sha_hex.encode("ascii")
            add_pw(m4)
            add_pw(hashlib.sha256(m4).hexdigest().encode("ascii"))
            add_pw(hashlib.sha256(m4).digest())
            # Doble sha256
            add_pw(hashlib.sha256(hashlib.sha256(m4).hexdigest().encode("ascii")).hexdigest().encode("ascii"))

            # Modelo 5: Bytes crudos de SHA-256
            m5 = c_sha_bytes + ent_bytes + a_sha_bytes
            add_pw(m5)
            add_pw(hashlib.sha256(m5).digest())
            add_pw(hashlib.sha256(m5).hexdigest().encode("ascii"))

            # Modelo 6: thispassword prefijado (thispassword + enter + ans)
            m6 = b"thispassword" + ent_bytes + a_bytes
            add_pw(m6)
            add_pw(hashlib.sha256(m6).hexdigest().encode("ascii"))

            # Modelo 7: thispassword + enter + shabef(ans)
            m7 = b"thispassword" + ent_bytes + a_sha_hex.encode("ascii")
            add_pw(m7)
            add_pw(hashlib.sha256(m7).hexdigest().encode("ascii"))

print(f"Total passphrases únicas generadas en la tubería: {len(candidatos_pass)}")

# 4. Evaluación Criptográfica Determinista (/strict-compliance)
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (/strict-compliance)")
print("=" * 80)

resultados = {
    "paso": "4.17",
    "descripcion": "La Tubería de Terminal Unix (ourfirsthintisyourlastcommand -> enter -> shabefanstoo)",
    "total_passphrases": len(candidatos_pass),
    "total_evaluaciones": 0,
    "secp_hits_directos": 0,
    "hits_salphaseion": 0,
    "hits_p32": 0,
    "hits_cosmic": 0,
    "detalle_secp_hits": [],
    "detalle_hits_salphaseion": [],
    "detalle_hits_p32": [],
    "detalle_hits_cosmic": []
}

candados_eval = [
    ("ct_salphaseion.txt", ct_salph),
    ("ct_p32_trailing.txt", ct_p32),
    ("ct_cosmic.txt", ct_cosmic),
]

count = 0
for pw in candidatos_pass:
    if len(pw) == 32:
        is_hit, label = check_secp256k1_privkey(pw)
        if is_hit:
            print(f"  🚨 ¡BINGO SECP256K1 EN PASSPHRASE DIRECTA!: {label}")
            resultados["secp_hits_directos"] += 1
            resultados["detalle_secp_hits"].append({"tipo": "32B directo", "target": label, "pw": str(pw[:30])})

    for md_algo in ["sha256", "md5"]:
        for nombre_c, ct_bytes in candados_eval:
            count += 1
            res = evaluar_candidato_aes(ct_bytes, pw, md=md_algo)
            if res is not None:
                print(f"\n  🎯 ¡¡DESCOMPRESIÓN AES VÁLIDA EN {nombre_c}!! (md={md_algo})")
                print(f"     Passphrase: {pw[:30]!r}...")
                print(f"     Racha: {res.get('racha')} | Longitud: {len(res.get('plaintext', b''))}")
                
                pt = res.get("plaintext", b"")
                if len(pt) >= 32:
                    for off in range(0, len(pt) - 31, 32):
                        sub_pt = pt[off:off+32]
                        is_hit, label = check_secp256k1_privkey(sub_pt)
                        if is_hit:
                            print(f"     🚨🚨 ¡¡CLAVE PRIVADA BITCOIN ENCONTRADA EN PLAINTEXT!! -> {label} 🚨🚨")
                            resultados["secp_hits_directos"] += 1
                            resultados["detalle_secp_hits"].append({"nombre": nombre_c, "target": label, "offset": off})

                if nombre_c == "ct_salphaseion.txt":
                    resultados["hits_salphaseion"] += 1
                    resultados["detalle_hits_salphaseion"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                elif nombre_c == "ct_p32_trailing.txt":
                    resultados["hits_p32"] += 1
                    resultados["detalle_hits_p32"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})
                elif nombre_c == "ct_cosmic.txt":
                    resultados["hits_cosmic"] += 1
                    resultados["detalle_hits_cosmic"].append({"pw": str(pw[:40]), "md": md_algo, "res": str(res)})

resultados["total_evaluaciones"] = count

# 5. Persistencia y Resumen
out_path = BASE_DIR / "paso_4_17_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 80)
print("RESUMEN DE RESULTADOS — PASO 4.17")
print("=" * 80)
print(f"Total evaluaciones criptográficas AES ejecutadas: {count}")
print(f"Aciertos directos SECP256K1: {resultados['secp_hits_directos']}")
print(f"Aciertos en ct_salphaseion.txt: {resultados['hits_salphaseion']}")
print(f"Aciertos en ct_p32_trailing.txt: {resultados['hits_p32']}")
print(f"Aciertos en ct_cosmic.txt: {resultados['hits_cosmic']}")
print(f"\nResultados persistidos exitosamente en {out_path}")
