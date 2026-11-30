#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejecuta 1 por 1 los 63 scripts pendientes del Grupo C a traves de run_with_gsmg_oracle.py
(con timeout de 45s por script) y guarda el reporte exacto en revalidacion_63_resultados.md.
"""

import os
import re
import subprocess
import sys
import time

REPO_ROOT = r"c:\PROYECTOS\jahm1997\curva eliptica"
BASE_DIR = os.path.join(REPO_ROOT, "puzzles", "gsmg_5btc")
WRAPPER = os.path.join(BASE_DIR, "run_with_gsmg_oracle.py")
REPORT = os.path.join(BASE_DIR, "revalidacion_63_resultados.md")

SCRIPTS = [
    "audit_blowfish_y_toe_v8.py",
    "experimento_11_kdf_sha256_y_p32.py",
    "experimento_12_toe_y_salph_inner.py",
    "experimento_122_movida1_asalto_humano_salph.py",
    "experimento_127_shabef_anstoo_cadena_canonica.py",
    "experimento_130_detalle3_direcciones_bitcoin.py",
    "experimento_135_ultimo_comando.py",
    "experimento_139_bateria_dual_A_B.py",
    "experimento_145_firsthint_lastcmd_xor_anstoo.py",
    "experimento_158_dos_mitades_salph_inner.py",
    "experimento_161_interaccion_faed_dbbi_salph_inner_p32.py",
    "experimento_170_poema2020_numeros_salph_inner.py",
    "experimento_171_salph_inner_linea1_independiente.py",
    "experimento_174_subpaso_32_puente_decentraland.py",
    "experimento_176_shabef_enter_anstoo.py",
    "experimento_176_subpaso_11_shabef_comando_ans.py",
    "experimento_177_subpaso_12_primera_pista_enter.py",
    "experimento_178_ejecucion_ordenada.py",
    "experimento_183_subpaso_42_residuo24_abba1_receta.py",
    "experimento_187_bitcoin_devs_duality.py",
    "experimento_188_rabbit_python_firsthint_spies.py",
    "experimento_192_enter_newline_pipes.py",
    "experimento_194_shabef_anstoo_bitcoin_hash256.py",
    "experimento_198_arquitecto_precision_shabef_anstoo.py",
    "experimento_199_h8_involution_transform.py",
    "experimento_202_nopad_pbkdf2_post_transforms.py",
    "experimento_209_opcion1_dialogo_terminal.py",
    "experimento_211_opcion3_ecc_directo.py",
    "experimento_214_cadenas_crudas_y_espaciadas.py",
    "experimento_215_cfob_inverso_y_fase1.py",
    "experimento_216_poema_rosas_yellowblue_ycul.py",
    "experimento_225_abba_mask_y_linux_pipes.py",
    "experimento_227_shabef_beaufort_y_factores_primos.py",
    "experimento_229_descifrado_dbbi_faed_y_llaves_cruzadas.py",
    "experimento_30_chain_salph_inner.py",
    "experimento_330_pbkdf2_espacio_completo.py",
    "experimento_43_firsthint_anstoo_thispassword.py",
    "experimento_52_addr1_addr2_halving.py",
    "experimento_59_retest_con_b64decode.py",
    "experimento_61_combinaciones_firsthint_lastcmd.py",
    "experimento_74_tres_incognitas_salph_inner.py",
    "experimento_75_4_vectores_loshu_salphaseion.py",
    "experimento_81_frente1_salph_inner_profundo.py",
    "experimento_90_paso1_retorno_de_la_pieza.py",
    "experimento_integral_3.py",
    "frente_a_y_b_oraculos.py",
    "hashes_directos.py",
    "nuevas_hipotesis_salph.py",
    "paso2c_descifrar_witness.py",
    "reintento_salph_inner.py",
    "sha512_poema_hmac.py",
    "test_exp438_salph_inner_exact_variations.py",
    "test_exp440_matriz_hashthetext_estricta.py",
    "test_exp459_mesa_de_cartas_pruebas_abc.py",
    "test_exp459_rapido.py",
    "test_exp461_6_ejes_minuciosos.py",
    "test_exp462_rejilla_sopa_14x14.py",
    "test_exp463_matriz_operador_y_nido_70x70.py",
    "test_exp464_inversion_bidireccional_y_opciones.py",
    "test_first_hint_last_command.py",
    "test_part1_vs_combined.py",
    "todos_cifrados.py",
    "todos_cifrados_p32.py",
]

rows = []
t_all = time.time()
total_hits = 0

for idx, name in enumerate(SCRIPTS, 1):
    fpath = os.path.join(BASE_DIR, name)
    t0 = time.time()
    status = "OK"
    ops = 0
    hits = 0
    note = ""
    try:
        proc = subprocess.run(
            [sys.executable, WRAPPER, fpath],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=45,
        )
        elapsed = time.time() - t0
        out = proc.stdout + "\n" + proc.stderr
        m = re.search(r"\[GSMG_ORACLE_SUMMARY\] intercepted_aes_ops=(\d+) oracle_hits=(\d+)", out)
        if m:
            ops = int(m.group(1))
            hits = int(m.group(2))
        hit_lines = [ln for ln in out.splitlines() if "[GSMG_ORACLE_HIT]" in ln]
        if proc.returncode != 0:
            status = f"ERR({proc.returncode})"
            last_err = [ln.strip() for ln in proc.stderr.splitlines() if ln.strip()]
            note = last_err[-1][:90] if last_err else "error"
        elif hits > 0:
            status = f"HIT({hits})"
            note = hit_lines[0][:90]
            total_hits += hits
    except subprocess.TimeoutExpired:
        elapsed = time.time() - t0
        status = "TIMEOUT(45s)"
        note = "excedio 45s"
    print(f"[{idx:02d}/{len(SCRIPTS)}] {name:56s} | {status:12s} | {elapsed:5.2f}s | ops={ops:6d} | hits={hits}")
    sys.stdout.flush()
    rows.append((idx, name, status, elapsed, ops, hits, note))

total_elapsed = time.time() - t_all
with open(REPORT, "w", encoding="utf-8") as f:
    f.write(f"# Revalidación 1x1 Grupo C ({len(SCRIPTS)} scripts) — {total_elapsed:.1f}s\n\n")
    f.write("| # | Script | Estado | Tiempo | AES ops interceptadas | Oracle Hits | Nota |\n")
    f.write("|---:|---|---|---:|---:|---:|---|\n")
    for idx, name, status, elapsed, ops, hits, note in rows:
        f.write(f"| {idx} | `{name}` | {status} | {elapsed:.2f}s | {ops} | {hits} | {note} |\n")

print(f"\nCOMPLETADO: {len(SCRIPTS)} scripts en {total_elapsed:.1f}s | Total Oracle Hits: {total_hits}")
