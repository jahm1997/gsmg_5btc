#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 503 — Paso 8:
Re-ejecucion supervisada con run_with_gsmg_oracle.py de los 39 scripts restantes
de SalPhaseIon (#9 a #47 de formulas/return-process.md) que tenian oraculo ciego.
"""

import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FORMULAS_DIR = os.path.join(BASE_DIR, "formulas")
RUNNER = os.path.join(BASE_DIR, "run_with_gsmg_oracle.py")

SCRIPTS_9_TO_47 = [
    "experimento_139_bateria_dual_A_B.py",
    "experimento_145_firsthint_lastcmd_xor_anstoo.py",
    "experimento_153_sintaxis_salph_inner_firsthint_lastcmd.py",
    "experimento_158_dos_mitades_salph_inner.py",
    "experimento_161_interaccion_faed_dbbi_salph_inner_p32.py",
    "experimento_163_salph_inner_shabef_anstoo_ybp.py",
    "experimento_170_poema2020_numeros_salph_inner.py",
    "experimento_171_salph_inner_linea1_independiente.py",
    "experimento_174_subpaso_32_puente_decentraland.py",
    "experimento_176_subpaso_11_shabef_comando_ans.py",
    "experimento_177_subpaso_12_primera_pista_enter.py",
    "experimento_178_ejecucion_ordenada.py",
    "experimento_183_subpaso_42_residuo24_abba1_receta.py",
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
    "experimento_30_chain_salph_inner.py",
    "experimento_343_p32_trailing_ley_acumulacion.py",
    "experimento_42_duality_amigo_conjeturas.py",
    "experimento_43_firsthint_anstoo_thispassword.py",
    "experimento_74_tres_incognitas_salph_inner.py",
    "experimento_75_4_vectores_loshu_salphaseion.py",
    "frente_a_y_b_oraculos.py",
    "hashes_directos.py",
    "paso2c_descifrar_witness.py",
    "reintento_salph_inner.py",
    "sha512_poema_hmac.py",
    "test_part1_vs_combined.py",
    "todos_cifrados.py",
    "todos_cifrados_p32.py",
]

def locate_script(name: str):
    for d in (BASE_DIR, FORMULAS_DIR):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None

def main():
    print("=== EXP 503: PASO 8 — REVALIDACION DE 39 SCRIPTS SALPHASEION (#9..#47) ===")
    total_hits = 0
    ok_count = 0
    err_count = 0
    miss_count = 0

    for idx, name in enumerate(SCRIPTS_9_TO_47, start=9):
        path = locate_script(name)
        if not path:
            print(f"[{idx:02d}] {name}: NO ENCONTRADO")
            miss_count += 1
            continue
        try:
            proc = subprocess.run(
                [sys.executable, RUNNER, path],
                cwd=os.path.dirname(path),
                capture_output=True,
                text=True,
                timeout=20,
                encoding="utf-8",
                errors="replace",
            )
            out = proc.stdout + "\n" + proc.stderr
            hits = [line for line in out.splitlines() if "GSMG_ORACLE_HIT" in line]
            summary = [line for line in out.splitlines() if "GSMG_ORACLE" in line and "HIT" not in line]
            if hits:
                total_hits += len(hits)
                print(f"[{idx:02d}] {name}: HITS={len(hits)} -> {hits[0]}")
            else:
                if proc.returncode == 0:
                    ok_count += 1
                    sum_txt = summary[-1] if summary else "ok (0 ops interceptadas / propio oraculo)"
                    print(f"[{idx:02d}] {name}: OK -> {sum_txt}")
                else:
                    err_count += 1
                    last_err = [l for l in out.splitlines() if l.strip()][-1:] or ["error"]
                    print(f"[{idx:02d}] {name}: RC={proc.returncode} -> {last_err[0][:100]}")
        except subprocess.TimeoutExpired:
            err_count += 1
            print(f"[{idx:02d}] {name}: TIMEOUT (>20s)")

    print(f"\nResumen: {ok_count} OK, {err_count} error/timeout, {miss_count} no encontrados, {total_hits} HITS reales.")

if __name__ == "__main__":
    main()
