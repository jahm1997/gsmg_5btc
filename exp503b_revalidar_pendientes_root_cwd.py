#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 503b — Re-ejecucion de los 25 scripts pendientes de SalPhaseIon
con cwd=REPO_ROOT (c:\PROYECTOS\jahm1997\\curva eliptica) y timeout=45s.
"""

import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FORMULAS_DIR = os.path.join(BASE_DIR, "formulas")
REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))
RUNNER = os.path.join(BASE_DIR, "run_with_gsmg_oracle.py")

PENDING_25 = [
    "experimento_145_firsthint_lastcmd_xor_anstoo.py",
    "experimento_153_sintaxis_salph_inner_firsthint_lastcmd.py",
    "experimento_158_dos_mitades_salph_inner.py",
    "experimento_161_interaccion_faed_dbbi_salph_inner_p32.py",
    "experimento_163_salph_inner_shabef_anstoo_ybp.py",
    "experimento_170_poema2020_numeros_salph_inner.py",
    "experimento_178_ejecucion_ordenada.py",
    "experimento_188_rabbit_python_firsthint_spies.py",
    "experimento_192_enter_newline_pipes.py",
    "experimento_194_shabef_anstoo_bitcoin_hash256.py",
    "experimento_198_arquitecto_precision_shabef_anstoo.py",
    "experimento_199_h8_involution_transform.py",
    "experimento_202_nopad_pbkdf2_post_transforms.py",
    "experimento_208_ataque_humano_amigos_gsmg.py",
    "experimento_209_opcion1_dialogo_terminal.py",
    "experimento_214_cadenas_crudas_y_espaciadas.py",
    "experimento_215_cfob_inverso_y_fase1.py",
    "experimento_216_poema_rosas_yellowblue_ycul.py",
    "experimento_229_descifrado_dbbi_faed_y_llaves_cruzadas.py",
    "experimento_42_duality_amigo_conjeturas.py",
    "experimento_74_tres_incognitas_salph_inner.py",
    "experimento_75_4_vectores_loshu_salphaseion.py",
    "frente_a_y_b_oraculos.py",
    "test_part1_vs_combined.py",
    "todos_cifrados_p32.py",
]

def locate_script(name: str):
    for d in (BASE_DIR, FORMULAS_DIR):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None

def main():
    print("=== EXP 503b — REVALIDACION DE 25 SCRIPTS PENDIENTES CON CWD=REPO_ROOT ===")
    ok_count = 0
    err_count = 0
    real_hits = 0

    for idx, name in enumerate(PENDING_25, start=1):
        path = locate_script(name)
        if not path:
            print(f"[{idx:02d}] {name}: NO ENCONTRADO")
            err_count += 1
            continue
        try:
            proc = subprocess.run(
                [sys.executable, RUNNER, path],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                timeout=45,
                encoding="utf-8",
                errors="replace",
            )
            out = proc.stdout + "\n" + proc.stderr
            hits = [
                line for line in out.splitlines()
                if "GSMG_ORACLE_HIT" in line
                and "CALIBRATION" not in line
                and "KKKKKKKK" not in line
            ]
            summary = [line for line in out.splitlines() if "GSMG_ORACLE_SUMMARY" in line]
            if hits:
                real_hits += len(hits)
                print(f"[{idx:02d}] {name}: REAL HIT={len(hits)} -> {hits[0]}")
            elif proc.returncode == 0:
                ok_count += 1
                sum_txt = summary[-1] if summary else "ok"
                print(f"[{idx:02d}] {name}: OK -> {sum_txt}")
            else:
                err_count += 1
                last_err = [l for l in out.splitlines() if l.strip()][-1:] or ["error"]
                print(f"[{idx:02d}] {name}: RC={proc.returncode} -> {last_err[0][:100]}")
        except subprocess.TimeoutExpired:
            err_count += 1
            print(f"[{idx:02d}] {name}: TIMEOUT (>45s)")

    print(f"\nResumen Exp 503b: {ok_count} OK, {err_count} error/timeout, {real_hits} HITS reales.")

if __name__ == "__main__":
    main()
