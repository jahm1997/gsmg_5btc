#!/usr/bin/env python3
"""
Experimento 360 — Movimiento 3: La Gramática del Sándwich Estructural de SalPhaseIon.

Fundamento Analítico:
En la sopa cruda, salph_inner está encapsulado exactamente por:
1. Prefijo: 'cfob' ('thispassword') + 'z' + 'shabef' + 'ourfirsthintisyourlastcommand'
2. Mitad 1 del Blob AES (64 chars base64, terminando en 'z')
3. Núcleo central: 'abba2' (40 bits = 'enter' = '\n')
4. Mitad 2 del Blob AES (64 chars base64)
5. Sufijo: 'shabef' + 'anstoo'

La Gramática del Autor Demostrada en Fases 1 a 3.2:
- Fase 2: pw = hex(sha256("causality"))
- Fase 3: pw = hex(sha256("causalitySafenetLunaHSM111100x736B...B5KR/..."))
- Fase 3.2: pw = hex(sha256("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"))

Para salph_inner:
- 'our first hint': 'theseedisplanted', 'followthewhiterabbit', 'causality', '479484', 'matrixsumlist'
- 'is your last command':
  * 'HASHTHETEXT' (el comando que llevó a SalPhaseIon)
  * 'openssl enc -aes-256-cbc -d -a -in phase3.2.txt -pass pass:250f3772caf3cf72...'
  * '250f3772caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5'
  * 'enter' / '\n'
- 'anstoo' = 'answer too' (la respuesta acumulada anterior: Jacque Fresco... o el hash de la URL 89727c59...)

Se evalúa sistemáticamente esta matriz de sintaxis estricta contra salph_inner y p32_trailing.
"""

import os
import sys
import hashlib
import binascii
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

CANDADOS = {
    'salph_inner': {
        'salt': bytes.fromhex('3ab585348552415d'),
        'ct': bytes.fromhex('8705f013d80921008779953bf68bcfcb2f08575027582b6bca501bca264decd210e3beac94f066b1d44c8cb5f98884d623258ffb4e8c1482ef3b4be289e6eb2d1f435fb0800c73295fc3bbca0c93a0cb')
    },
    'p32_trailing': {
        'salt': bytes.fromhex('b45a5e3d827593ca'),
        'ct': bytes.fromhex('9efd1e4c7d0d0f5ee66b537c35e69e4695079a0b12bc88eb62d8816f5686be6cfb16e4313fa48c26f0eb5e8d8ee29bc1e5f8f822184a45050f22f77c3a078027a00f22ea891041c2c2f688e146eb493f')
    }
}

def evp_bytes_to_key(password: bytes, salt: bytes, key_len=32, iv_len=16, md='sha256'):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i:
            h.update(d_i)
        h.update(password)
        h.update(salt)
        d_i = h.digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def test_password(pw_str):
    # Probar como string utf-8 y como hex(sha256(pw_str))
    pw_b = pw_str.encode('utf-8')
    pws = [
        pw_b,
        hashlib.sha256(pw_b).hexdigest().encode('utf-8'),
        hashlib.sha256(pw_b).digest()
    ]
    
    for cname, cdata in CANDADOS.items():
        for pw in pws:
            for md in ['sha256', 'md5']:
                k, iv = evp_bytes_to_key(pw, cdata['salt'], key_len=32, iv_len=16, md=md)
                try:
                    c = AES.new(k, AES.MODE_CBC, iv)
                    pt = c.decrypt(cdata['ct'])
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        clean = pt[:-pad]
                        streak = 0
                        max_s = 0
                        for b in clean:
                            if 32 <= b <= 126 or b in (9, 10, 13):
                                streak += 1
                                if streak > max_s: max_s = streak
                            else: streak = 0
                        return cname, md, max_s, clean
                except Exception:
                    pass
    return None, None, 0, b''

def main():
    print("=" * 80)
    print("EXPERIMENTO 360: LA GRAMÁTICA SÁNDWICH DE SALPHASEION (shabef + enter + anstoo)")
    print("=" * 80)

    first_hints = [
        "theseedisplanted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "followthewhiterabbit",
        "causality",
        "matrixsumlist",
        "thispassword",
        "479484"
    ]

    last_commands = [
        "HASHTHETEXT",
        "hashthetext",
        "openssl",
        "openssl enc -aes-256-cbc",
        "250f3772caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
        "250f3772",
        "enter"
    ]

    answers = [
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "89727c595738ab7feab21d3f2ef1ad98246a32d184a44d03eef57eb23769c0d1",
        "89727c59",
        "causality",
        "ciaobellao",
        "ciao bella o"
    ]

    separators = ["", "\n", " ", "_", ":"]

    candidatos = set()

    # 1. Sandwich clásico: hint + cmd + ans
    for h in first_hints:
        for cmd in last_commands:
            for ans in answers:
                for sep in separators:
                    candidatos.add(f"{h}{sep}{cmd}{sep}{ans}")
                    candidatos.add(f"{cmd}{sep}{h}{sep}{ans}")
                    candidatos.add(f"{h}{sep}{ans}{sep}{cmd}")

    # 2. Con envolturas canónicas 'thispassword' y 'enter'
    for c in list(candidatos)[:100]:
        candidatos.add(f"thispassword\n{c}")
        candidatos.add(f"{c}\nenter")
        candidatos.add(f"thispassword{c}enter")

    # 3. Formato estricto shabef: hex(sha256(hint)) + cmd + hex(sha256(ans))
    for h in first_hints:
        h_hash = hashlib.sha256(h.encode()).hexdigest()
        for cmd in ["HASHTHETEXT", "enter", "openssl", ""]:
            for ans in answers:
                a_hash = hashlib.sha256(ans.encode()).hexdigest()
                for sep in ["", "\n", " "]:
                    candidatos.add(f"{h_hash}{sep}{cmd}{sep}{a_hash}")
                    candidatos.add(f"{h_hash}{cmd}{a_hash}")

    print(f"Total candidatos sintácticos del Sándwich generados: {len(candidatos)}")

    total_tests = 0
    paddings = 0
    real_hits = 0

    for cand in candidatos:
        total_tests += 1
        cname, md, streak, pt = test_password(cand)
        if cname:
            paddings += 1
            if streak >= 24 or b'gsmg' in pt.lower() or b'bitcoin' in pt.lower():
                real_hits += 1
                print(f"\n[🚨 APERTURA DETECTADA EN {cname}! 🚨]")
                print(f"Contraseña: {cand} (KDF {md}, streak {streak})")
                print(f"Plaintext: {pt}")

    print("\n" + "=" * 80)
    print(f"RESULTADOS EXPERIMENTO 360:")
    print(f"Total combinaciones evaluadas: {total_tests}")
    print(f"Eventos de padding estocástico: {paddings}")
    print(f"Aciertos reales: {real_hits}")
    print("=" * 80)

if __name__ == '__main__':
    main()

