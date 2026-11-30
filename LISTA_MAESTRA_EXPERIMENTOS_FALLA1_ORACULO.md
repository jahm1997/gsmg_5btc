# 📋 LISTA MAESTRA DE EXPERIMENTOS AFECTADOS POR LA FALLA 1 (ORÁCULO CIEGO)
**Proyecto:** GSMG 5 BTC Challenge (`gsmg_5btc`)
**Protocolo:** `/strict-compliance` (Modo Cognitivo de 3.er Orden — Auditoría Exhaustiva Sin Excepción)
**Fecha:** 21 de Noviembre de 2026

## 1. Declaración de Alcance y Criterio Técnico
Esta lista audita el 100% de los scripts del repositorio que atacaron los candados AES (`ct_p32_trailing`, `ct_salphaseion`, `ct_cosmic`) bajo un oráculo defectuoso:
1. **Filtro de Ratio Roto (`ratio >= 0.60..0.85`):** Scripts que descartaron planos con contenido binario o mixto. El plano real de Fase 3.2 tiene ratio `0,598`, y dos claves privadas SECP256K1 tienen ratio `~0,375`. Cualquier acierto real fue silenciado como ruido.
2. **Ausencia de Oráculo de Curva Elíptica:** Scripts que no verificaron la derivación de claves públicas contra `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` (HALF) y `17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa` (LUCY).
3. **Falla 2 (`yinyang`):** Queda formalmente en **STANDBY**, para no lanzar piedras al vacío.

**Total de Scripts Auditados en el Repositorio:** 1.518 scripts `.py`
**Total de Scripts Identificados con Falla 1:** **655 scripts** (445 con ID formal de Experimento, 210 utilitarios/ad-hoc).

---

## 2. Inventario Exhaustivo de Experimentos Formales (445 Scripts con Exp ID)

| Exp # | Archivo Script | Candados Atacados | Línea / Condición del Defecto (Filtro Ciego) |
|---|---|---|---|
| **Exp 5** | `experimento_5_die_88bits.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L114: <code>print(f"  [88-BIT PRINTABLE >=80%] {tname} \| {bname} \| {rev_tag</code> |
| **Exp 6** | `experimento_6a_ataque_a.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 6** | `experimento_6b_ataque_b_y_morse.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L287: <code>if valid_ratio >= 0.70:</code> |
| **Exp 7** | `experimento_7_yinyang_86.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 8** | `experimento_8_espiral_morse_yinyang.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L229: <code>if valid_ratio >= 0.80 and len(dec) >= 4:</code> |
| **Exp 9** | `experimento_9_primos24_morse.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 10** | `experimento_10_veinticuatro_primos_colores.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 11** | `experimento_11_kdf_sha256_y_p32.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 12** | `experimento_12_toe_y_salph_inner.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 13** | `experimento_13_salph_p32_directo.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 14** | `experimento_14_dbbi_lista_13.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 15** | `experimento_15_cosmic_exacto.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 16** | `experimento_16_cierre_yinyang_cosmic.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 17** | `experimento_17_fase0_pura_y_xor.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 18** | `experimento_18_salph_inner.py` | salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 19** | `experimento_19_puente_64_fefefe_salph.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 20** | `experimento_20_ancla64_dbbi_faed_salph.py` | ct_cosmic, cosmic, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 21** | `experimento_21_listas_dbbi_faed.py` | ct_cosmic, cosmic | L23: <code>- 570 = 285 pares (2 digitos base-9 -> 0..80 -> ASCII!), o 190 tr</code> |
| **Exp 22** | `experimento_22_faed_95x6_y_dbbi_13x7.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 23** | `experimento_23_dbbi_127_del_matrixsumlist.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 24** | `experimento_24_bateria_cierre_total.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 25** | `experimento_25_keyed_checkerboard_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 26** | `experimento_26_layoutA_y_layoutC.py` | ct_cosmic, ct_salphaseion, cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 27** | `experimento_27_13del_bits.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 28** | `experimento_28_youwon_64.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 29** | `experimento_29_salph_inner_nuclear.py` | ct_salphaseion, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 30** | `experimento_30_chain_salph_inner.py` | ct_salphaseion, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 31** | `experimento_31_two_stage_salph.py` | ct_salphaseion, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 32** | `experimento_32_matrix_sumlist_operator.py` | ct_cosmic, ct_salphaseion, cosmic, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 33** | `experimento_33_oraculos_pequenos.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 34** | `experimento_34_diff_mod9_zeros.py` | ct_cosmic, ct_salphaseion, cosmic, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 36** | `experimento_36_rabbit_hole_holandes.py` | ct_cosmic, ct_salphaseion, cosmic, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 37** | `experimento_37_linea_roja.py` | ct_cosmic, ct_salphaseion, cosmic, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 38** | `experimento_38_hex_colores_poema.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 39** | `experimento_39_conejo_subgrid_15px.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 40** | `experimento_40_clave_conejo_dbbi_faed.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 41** | `experimento_41_permutacion_frecuencias_dbbi_faed.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L102: <code># Pairs (2 digits in base 9 -> 0..80 -> ASCII + 32)</code> |
| **Exp 42** | `experimento_42_duality_amigo_conjeturas.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 43** | `experimento_43_firsthint_anstoo_thispassword.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 44** | `experimento_44_matrix_alice_mrrobot_salvation.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 45** | `experimento_45_masterhint_taunts_giveaway.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 46** | `experimento_46_union_personas_wederhelft_modulo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 47** | `experimento_47_matriz_11x11_primos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 48** | `experimento_48_conejo_invertido_black_rabbit.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 49** | `experimento_49_combinaciones_dbbi_faed_cosmic.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 50** | `experimento_50_address_mitades_14_17.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 51** | `experimento_51_jrk_bgrt_nombres_holandeses.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 52** | `experimento_52_addr1_addr2_halving.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 53** | `experimento_53_xor_addresses_9595.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 54** | `experimento_54_combinacion_dos_addresses.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 55** | `experimento_55_cosmic_recipe_addresses.py` | cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 56** | `experimento_56_neo_passport_betterhalf.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 57** | `experimento_57_lucy_pareja_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 58** | `experimento_58_anstoo_doble_shabef.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 59** | `experimento_59_retest_con_b64decode.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 60** | `experimento_60_analisis_profundo_anstoo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 61** | `experimento_61_combinaciones_firsthint_lastcmd.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 62** | `experimento_62_trinity_thispassword_numeros.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 63** | `experimento_63_purple_pill_lucy_psychedelic.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 64** | `experimento_64_psicodelia_y_receta_cosmic.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 65** | `experimento_65_cosmic_duality_book_isbn.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 66** | `experimento_66_canciones_orwell_filenames.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 67** | `experimento_67_compuertas_binarias_11x11.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 68** | `experimento_68_bella_mascotas_amigos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 69** | `experimento_69_espirales_11x11_matriz.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 70** | `experimento_70_yellowblueprimes_exacto.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 71** | `experimento_71_lucy_apellidos_faed_hex.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 72** | `experimento_72_duck_rabbit_ilusion.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 73** | `experimento_73_rotacion_matriz_pato.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 74** | `experimento_74_tres_incognitas_salph_inner.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 75** | `experimento_75_4_vectores_loshu_salphaseion.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 76** | `experimento_76_zeroed_out_todas_opciones.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 77** | `experimento_77_vic_youwon_door.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 78** | `experimento_78_tablero_14_sad_board.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 81** | `experimento_81_frente1_salph_inner_profundo.py` | ct_salphaseion, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 82** | `experimento_82_frente2_p32_trailing_profundo.py` | ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 83** | `experimento_83_frente3_cosmic_humano.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 84** | `experimento_84_amigos_gsmg_helpusbuild.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 85** | `experimento_85_4_angulos_tecnicos_profundos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 86** | `experimento_86_mecanismo1_typos_discurso.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 87** | `experimento_87_mecanismo2_zion_gsmg_familia.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 88** | `experimento_88_mecanismo3_xor_hmac_inversiones.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 89** | `experimento_89_mecanismo4_matriz_primos_bacon_baudot.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 90** | `experimento_90_paso1_retorno_de_la_pieza.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L67: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 91** | `experimento_91_paso2_yellowblueprimes_numeros.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L55: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 92** | `experimento_92_paso3_p32_matrix_doors.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L54: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 93** | `experimento_93_paso4_first_hint_command.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L55: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 94** | `experimento_94_paso5_rab_tail_digits_abba1.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L56: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 95** | `experimento_95_paso6_rab_cosmic_recipe.py` | ct_cosmic, cosmic | L53: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 96** | `experimento_96_rab_resto_vigenere.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L61: <code>if len(pt) > 8 and ratio(pt) > 0.85:</code> |
| **Exp 96** | `experimento_96_rutaA_salph_inner_hashes.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L54: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 97** | `experimento_97_barrido_alineacion.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L129: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 97** | `experimento_97_matriz121_bits_bacon_baudot.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L56: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 98** | `experimento_98_beamfort_rab.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L131: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 98** | `experimento_98_rab_bit_rabbit_stream.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L55: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 99** | `experimento_99_rabbit_yinyang_cosmic.py` | ct_cosmic, cosmic | L53: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 99** | `experimento_99_straddle_posicion.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L133: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 100** | `experimento_100_bit_por_digito.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L161: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 100** | `experimento_100_centenario_fefefe_714_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L55: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 101** | `experimento_101_cuanto_vale_un_bit.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L55: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 101** | `experimento_101_xor_bits_abba1.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L108: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 102** | `experimento_102_144bits_coprimos_faed.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L57: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 102** | `experimento_102_yingyang_86_86.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L121: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 103** | `experimento_103_equilibrio_balanza_tibbar.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L55: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 103** | `experimento_103_simulated_annealing.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L144: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 104** | `experimento_104_bunny_8x8_sprite_keys.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L56: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 104** | `experimento_104_ojo_conejo_faed.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L53: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 105** | `experimento_105_fefefe_4reads_yinyang.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L55: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 106** | `experimento_106_segmento_pata_madriguera.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L55: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 110** | `experimento_110_segmento_pata.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L120: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 112** | `experimento_112_opciones_conejo.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L91: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 113** | `experimento_113_conejo_130bits.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 114** | `experimento_114_carroll_orwell_espejos_not.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L43: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 114** | `experimento_114_split_b.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 115** | `experimento_115_tres_vias.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 116** | `experimento_116_geometria_91.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 116** | `experimento_116_sad_board_14_columnas.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 117** | `experimento_117_sad_board_cifrador_tail64.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 117** | `experimento_117_validar_dbbi_triangulos.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 118** | `experimento_118_chess_moves_y_faed_base9.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L55: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 118** | `experimento_118_diagonal_mascara.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 119** | `experimento_119_pivote_64.py` | cosmic, salph_inner | L47: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 119** | `experimento_119_transformaciones_visuales_conejo.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L56: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 120** | `experimento_120_camino_fila7_pata_madriguera.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L54: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 120** | `experimento_120_faed_95x6.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 121** | `append_exp121.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 121** | `experimento_121_rab_bit_dualidad_completa.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L55: <code>if printable / len(valid_pt) > 0.70:</code> |
| **Exp 122** | `append_exp122.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 122** | `experimento_122_las_tres_puertas_y_oraculo.py` | ct_salphaseion, salph_inner | L46: <code>if ratio > 0.70:</code> |
| **Exp 122** | `experimento_122_movida1_asalto_humano_salph.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 123** | `append_exp123.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 123** | `experimento_123_movida2_point_to_yin_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 124** | `append_exp124.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 124** | `experimento_124_espacios_y_frases_soup.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L36: <code>if ratio > 0.65:</code> |
| **Exp 124** | `experimento_124_nota_b_toe_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 125** | `append_exp125.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 125** | `experimento_125_involucion_h8_frases_terminales.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 125** | `experimento_125_patron_sha256.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L50: <code>if len(pt)>8 and ratio(pt)>0.85: return pt, md</code> |
| **Exp 125** | `experimento_125_triangulos_91_y_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L43: <code>if ratio > 0.60:</code> |
| **Exp 126** | `append_exp126.py` | salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 126** | `experimento_126_conejo_fefefe_anatomia_salph.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 126** | `experimento_126_tabla_dbbi_sobre_faed.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L42: <code>if ratio > 0.65:</code> |
| **Exp 127** | `append_exp127.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 127** | `experimento_127_diagonal_iching_y_cosmic.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L41: <code>if ratio > 0.60:</code> |
| **Exp 127** | `experimento_127_shabef_anstoo_cadena_canonica.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 128** | `experimento_128_asalto_h8_point_to_yin_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L62: <code>if ratio >= 0.65:</code> |
| **Exp 128** | `experimento_128_detalle1_postura_conejo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L41: <code>if ratio > 0.65:</code> |
| **Exp 129** | `experimento_129_detalle2_mirada_madriguera_primos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L41: <code>if ratio > 0.65:</code> |
| **Exp 129** | `experimento_129_ensamblaje_directo_cosmic.py` | ct_cosmic, cosmic | L137: <code>if ratio >= 0.60:</code> |
| **Exp 130** | `experimento_130_analisis_lucy_friends_noteb.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L52: <code>if ratio >= 0.65:</code> |
| **Exp 130** | `experimento_130_detalle3_direcciones_bitcoin.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L41: <code>if ratio > 0.65:</code> |
| **Exp 131** | `experimento_131_arquitecto_clave15_oraculos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L41: <code>if ratio > 0.65:</code> |
| **Exp 131** | `experimento_131_shabef_ensamblaje_salphaseion.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L51: <code>if ratio >= 0.65:</code> |
| **Exp 132** | `experimento_132_hashthetext_firsthint_anstoo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L41: <code>if ratio > 0.65:</code> |
| **Exp 133** | `experimento_133_operacion_puente_genesis_163.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L50: <code>if ratio >= 0.60:</code> |
| **Exp 133** | `experimento_133_patron_sha256_soup_tokens.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L42: <code>if ratio > 0.65:</code> |
| **Exp 134** | `experimento_134_permutaciones_valores_reales.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L42: <code>if ratio > 0.65:</code> |
| **Exp 134** | `experimento_134_shabef_firsthint_lastcmd_dbbi_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L141: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 135** | `experimento_135_cruz_127_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L100: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 135** | `experimento_135_ultimo_comando.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L64: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 136** | `experimento_136_comandos_decentraland.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L38: <code>if ratio > 0.65:</code> |
| **Exp 136** | `experimento_136_withoutfurtherado_dbbi_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L103: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 137** | `experimento_137_dbbi_matrixsumlist_vigenere.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L82: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 137** | `experimento_137_return_to_source_prime_basics.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L41: <code>if ratio > 0.65:</code> |
| **Exp 138** | `experimento_138_coprimos_euler_phi91_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L88: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 138** | `experimento_138_personal_dutch_wortel_lucy.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L41: <code>if ratio > 0.65:</code> |
| **Exp 139** | `experimento_139_bateria_dual_A_B.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L38: <code>if ratio > 0.65:</code> |
| **Exp 139** | `experimento_139_conejo_diagonal_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L59: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 140** | `experimento_140_matriz_7x13_dbbi_sumas.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L41: <code>if ratio > 0.65:</code> |
| **Exp 140** | `experimento_140_sustitucion_monolexica_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L100: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 141** | `experimento_141_raw_key_iv_48bytes_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L85: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 142** | `experimento_142_sumas_palabras_dbbi_392_genesis.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L105: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 143** | `experimento_143_conejo_compuestas_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L110: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 144** | `experimento_144_permutaciones_sopa_completa.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L69: <code>if ratio > 0.6 or b"5" in pt[:2] or b"K" in pt[:2] or b"L" in pt[</code> |
| **Exp 144** | `experimento_144_polybius_faed_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L146: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 145** | `experimento_145_firsthint_lastcmd_xor_anstoo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L144: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 145** | `experimento_145_hint_plus_answers.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L62: <code>if ratio >= 0.70:</code> |
| **Exp 145** | `experimento_145_wordlist.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L112: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 146** | `experimento_146_dbbi_ceros_y_decodificacion.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L60: <code>if ratio >= 0.70:</code> |
| **Exp 146** | `experimento_146_salvation_zion_matrix_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L123: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 147** | `experimento_147_dbbi_hex_zeroed_base16.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L134: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 147** | `experimento_147_p32_trailing_ajedrez_y_frases.py` | ct_p32_trailing, p32_trailing | L56: <code>if ratio >= 0.65:</code> |
| **Exp 148** | `experimento_148_lucy_song_poem.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L52: <code>if ratio >= 0.65:</code> |
| **Exp 148** | `experimento_148_triangulo_14x14_dbbi_chess.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L139: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 149** | `experimento_149_coprimos_oraculos.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L55: <code>if ratio >= 0.65:</code> |
| **Exp 149** | `experimento_149_extraccion_12_celdas_triangulo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L115: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 149** | `experimento_149_yinyang_negro_blanco.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L47: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 150** | `experimento_150_coprimos_faed_contra_salph_inner.py` | ct_salphaseion, cosmic, salph_inner | L58: <code>if ratio >= 0.65:</code> |
| **Exp 150** | `experimento_150_reloj_arquitecto_1_4_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L142: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 151** | `experimento_151_duality.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L46: <code>if len(pt)>8 and ratio(pt)>0.85:</code> |
| **Exp 151** | `experimento_151_seven_intertwined_passwords.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L122: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 151** | `experimento_151_yellowblueprimes_calculo_y_cosmic.py` | ct_cosmic, ct_salphaseion, cosmic | L56: <code>if ratio >= 0.65 or any(pt.startswith(pfx) for pfx in [b"5", b"K"</code> |
| **Exp 152** | `experimento_152_fefefe_bloque6_faed.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L101: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 152** | `experimento_152_salph_focalizado.py` | salph_inner | L39: <code>if len(pt)==64 and ratio(pt)>0.8:</code> |
| **Exp 152** | `experimento_152_sumas_primos_colores.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L56: <code>if ratio >= 0.65:</code> |
| **Exp 153** | `experimento_153_sintaxis_salph_inner_firsthint_lastcmd.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L161: <code>if ratio >= 0.70:</code> |
| **Exp 153** | `experimento_153_tabla_dbbi_sustitucion.py` | ct_salphaseion, salph_inner | L64: <code>if ratio >= 0.65:</code> |
| **Exp 153** | `experimento_153_tres_ingredientes.py` | salph_inner | L36: <code>if len(pt)==64 and ratio(pt)>0.85:</code> |
| **Exp 154** | `experimento_154_asalto_frontal_cosmic_faed_yinyang.py` | ct_cosmic, cosmic | L143: <code>if ratio >= 0.70:</code> |
| **Exp 154** | `experimento_154_dos_piezas_salph_inner.py` | salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 155** | `experimento_155_esteganografia_visual_salphaseion.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L48: <code>if ratio >= 0.70:</code> |
| **Exp 155** | `experimento_155_vic_claveado.py` | cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 155** | `experimento_155_youwon_head_tail_oraculos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L57: <code>if ratio >= 0.65 or any(pt.startswith(pfx) for pfx in [b"5", b"K"</code> |
| **Exp 156** | `experimento_156_definitivo.py` | salph_inner | L34: <code>if len(pt)==64 and ratio(pt)>0.85: return md,pt</code> |
| **Exp 156** | `experimento_156_insercion_ceros_y_hex_ascii.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L83: <code>if ratio >= 0.65 or any(pt.startswith(pfx) for pfx in [b"5", b"K"</code> |
| **Exp 156** | `experimento_156_triangulo_dual_genesis_91.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L203: <code>if ratio >= 0.70:</code> |
| **Exp 157** | `experimento_157_close_friends_amicable_twin_primes.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L47: <code>if ratio >= 0.70:</code> |
| **Exp 157** | `experimento_157_jastrow_rabbit_duck_lucy.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L60: <code>if ratio >= 0.65 or any(pt.startswith(pfx) for pfx in [b"5", b"K"</code> |
| **Exp 158** | `experimento_158_dos_mitades_salph_inner.py` | salph_inner | L51: <code>if ratio >= 0.70:</code> |
| **Exp 158** | `experimento_158_ojo_fefefe.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 159** | `experimento_159_head21_tail64_dualidad.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L62: <code>if ratio >= 0.65:</code> |
| **Exp 159** | `experimento_159_wiseman_sourcecodes_140.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L45: <code>if ratio >= 0.70:</code> |
| **Exp 160** | `experimento_160_regreso_codigo_fuente_conejo_linea_roja.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic | L271: <code>if ratio >= 0.70:</code> |
| **Exp 160** | `experimento_160_timelife_cosmic_duality_book.py` | ct_cosmic, ct_salphaseion, cosmic | L6: <code>- Ratio imprimible >= 0.70</code> |
| **Exp 161** | `experimento_161_interaccion_faed_dbbi_salph_inner_p32.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 162** | `experimento_162_dualidad_jastrow_lecturas_grid.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L70: <code>is_wif = False</code> |
| **Exp 162** | `experimento_162_receta_cosmica_yellowblueprimes_yinyang86.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 163** | `experimento_163_plegado_y_gravedad.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L69: <code>is_wif = False</code> |
| **Exp 163** | `experimento_163_salph_inner_shabef_anstoo_ybp.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 164** | `experimento_164_cola64_half_betterhalf_yinyang_cosmic.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 164** | `experimento_164_vector_4_4_rotaciones_yinyang.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L76: <code>is_wif = False</code> |
| **Exp 165** | `experimento_165_plaan_vector_44.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L67: <code>is_wif = False</code> |
| **Exp 165** | `experimento_165_salph_inner_ybp_cfob_faed6_shabef.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L154: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 166** | `experimento_166_gravedad_4_rotaciones.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L69: <code>is_wif = False</code> |
| **Exp 166** | `experimento_166_puente_gemelo_p32_trailing_fase32.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L257: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 167** | `experimento_167_diagonales_morse_duck_wuji.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L70: <code>is_wif = False</code> |
| **Exp 167** | `experimento_167_ruta_b_genesis_faed_95bloques.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L217: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 168** | `experimento_168_pipeline_completo_invertido.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L75: <code>is_wif = False</code> |
| **Exp 168** | `experimento_168_tail64_vic_privkeys_yinyang.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L238: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 169** | `experimento_169_imagen_invertida_analisis_completo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L73: <code>is_wif = False</code> |
| **Exp 169** | `experimento_169_interaccion_invariante_104.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L171: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 170** | `experimento_170_pareja_jrk_inverso_half.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L74: <code>is_wif = False</code> |
| **Exp 170** | `experimento_170_poema2020_numeros_salph_inner.py` | p32_trailing, salph_inner, ct_salphaseion, cosmic, ct_p32_trailing | L176: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 171** | `experimento_171_144bits_coprimos_faed_profundo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L75: <code>is_wif = False</code> |
| **Exp 171** | `experimento_171_salph_inner_linea1_independiente.py` | cosmic, salph_inner | L206: <code>if ratio >= 0.70 or len(clean) in (16, 32):</code> |
| **Exp 172** | `experimento_172_faed_salvation_feeling_oraculos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L202: <code>if ratio >= 0.70 or len(clean) in (32, 64):</code> |
| **Exp 172** | `experimento_172_shabef_anstoo_preciso.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L69: <code>is_wif = False</code> |
| **Exp 173** | `experimento_173_subpaso_31_p32_trailing.py` | ct_p32_trailing, p32_trailing | L116: <code># Criterio D: Imprimible (ratio >= 0.65 o racha >= 24)</code> |
| **Exp 173** | `experimento_173_vic_sweep.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L56: <code>if ratio > 0.65 or b"5" in clean or b"K" in clean or b"L" in clea</code> |
| **Exp 174** | `experimento_174_cuatro_hipotesis.py` | cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 174** | `experimento_174_harness.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L93: <code>if ratio > 0.65 or b"5" in clean or b"K" in clean or b"L" in clea</code> |
| **Exp 174** | `experimento_174_subpaso_32_puente_decentraland.py` | ct_p32_trailing, p32_trailing | L123: <code>if ratio >= 0.65 or longest_run >= 24:</code> |
| **Exp 175** | `experimento_175_subpaso_33_ajedrez_tablero14.py` | ct_p32_trailing, p32_trailing | L124: <code>if ratio >= 0.65 or longest_run >= 24:</code> |
| **Exp 176** | `experimento_176_subpaso_11_shabef_comando_ans.py` | ct_salphaseion, salph_inner | L108: <code># Criterio D: Imprimible (ratio >= 0.65 o racha >= 24)</code> |
| **Exp 177** | `experimento_177_subpaso_12_primera_pista_enter.py` | ct_salphaseion, salph_inner | L124: <code>if ratio >= 0.65 or longest_run >= 24:</code> |
| **Exp 178** | `experimento_178_ejecucion_ordenada.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L50: <code>if ratio > 0.65 or b"5" in clean or b"K" in clean or b"L" in clea</code> |
| **Exp 178** | `experimento_178_subpaso_13_comando_fase32_ans.py` | ct_salphaseion, salph_inner | L126: <code>if ratio >= 0.65 or longest_run >= 24:</code> |
| **Exp 179** | `actualizar_libros_exp179_180.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 179** | `experimento_179_rabbits_nest_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L60: <code>if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5</code> |
| **Exp 179** | `experimento_179_subpaso_21_aritmetica_yellow_blue.py` | ct_cosmic, ct_salphaseion, cosmic, salph_inner | L104: <code># Texto legible (ratio >= 0.65 o racha >= 24)</code> |
| **Exp 180** | `experimento_180_beaufort_vigenere_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L101: <code>if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5</code> |
| **Exp 180** | `experimento_180_subpaso_22_curva_eliptica_yellow_blue.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L125: <code># Texto legible (ratio >= 0.65 o racha >= 24)</code> |
| **Exp 181** | `actualizar_libros_exp181.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 181** | `experimento_181_camino1_bitcoin_gsmg_carrier.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L68: <code>if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5</code> |
| **Exp 181** | `experimento_181_subpaso_23_modulacion_matriz_genesis.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L130: <code>if ratio >= 0.65 or longest_run >= 24:</code> |
| **Exp 182** | `actualizar_libros_exp182.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 182** | `experimento_182_camino2_primos_zeroed_out_y_camino3.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L63: <code>if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5</code> |
| **Exp 182** | `experimento_182_subpaso_41_faed_dbbi_acoplamiento.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L142: <code>if ratio >= 0.65 or longest_run >= 24:</code> |
| **Exp 183** | `actualizar_libros_exp183.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 183** | `experimento_183_carrier_anomaly_system_failure_deep.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L61: <code>if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5</code> |
| **Exp 183** | `experimento_183_subpaso_42_residuo24_abba1_receta.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L139: <code>if ratio >= 0.65 or longest_run >= 24:</code> |
| **Exp 184** | `actualizar_libros_exp184.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 184** | `experimento_184_finalgrid_inverso_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L60: <code>if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5</code> |
| **Exp 184** | `experimento_184_subpaso_43_faed_transposicion_poligrafica.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L135: <code>if ratio >= 0.65 or longest_run >= 24:</code> |
| **Exp 185** | `actualizar_libros_exp185.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 185** | `experimento_185_fefefe_42_toe_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L58: <code>if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5</code> |
| **Exp 185** | `experimento_185_subpaso_51_cosmic_duality_metadatos_reales.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L124: <code>if ratio >= 0.65 or longest_run >= 24:</code> |
| **Exp 186** | `actualizar_libros_exp186.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 186** | `experimento_186_developers_gsmg_ports_anchor.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L64: <code>if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5</code> |
| **Exp 186** | `experimento_186_puertos_red_fefefe_13x13.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L61: <code>if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5</code> |
| **Exp 186** | `experimento_186_subpaso_52_astronomia_estelar_dualidad.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L125: <code>if ratio >= 0.65 or longest_run >= 24:</code> |
| **Exp 187** | `actualizar_libros_exp187.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 187** | `experimento_187_bitcoin_devs_duality.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L45: <code>if printable > 0.70 or b"1GSMG" in unpad or b"5" in unpad or b"K"</code> |
| **Exp 187** | `experimento_187_shards_parametros_salph.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L58: <code>if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5</code> |
| **Exp 187** | `experimento_187_subpaso_53_dualidad_galactica_receta_final.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L123: <code>if ratio >= 0.65 or longest_run >= 24:</code> |
| **Exp 188** | `experimento_188_rabbit_python_firsthint_spies.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L149: <code>if printable_ratio >= 0.70:</code> |
| **Exp 189** | `experimento_189_espias_24celdas_python_conejo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L118: <code>if printable_ratio >= 0.70:</code> |
| **Exp 190** | `experimento_190_isomorfismo_15_9_zeroout.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L142: <code>if printable_ratio >= 0.70:</code> |
| **Exp 191** | `experimento_191_faed_abba1_104_primes.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L134: <code>if printable_ratio >= 0.70:</code> |
| **Exp 192** | `experimento_192_enter_newline_pipes.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L154: <code>if printable_ratio >= 0.70:</code> |
| **Exp 193** | `experimento_193_neo_passport_date.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L85: <code>if printable_ratio >= 0.70:</code> |
| **Exp 194** | `experimento_194_shabef_anstoo_bitcoin_hash256.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L115: <code>if printable_ratio >= 0.70:</code> |
| **Exp 195** | `experimento_195_discurso_real_arquitecto.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L98: <code>if printable_ratio >= 0.70:</code> |
| **Exp 196** | `experimento_196_dualidad_espiral_rayo_conejo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L86: <code>if printable_ratio >= 0.70:</code> |
| **Exp 197** | `experimento_197_rabbit_1812bit_adu.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L79: <code>if printable_ratio >= 0.70:</code> |
| **Exp 198** | `experimento_198_arquitecto_precision_shabef_anstoo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L57: <code>if printable >= 0.70:</code> |
| **Exp 199** | `experimento_199_h8_involution_transform.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L100: <code>if printable >= 0.70:</code> |
| **Exp 200** | `experimento_200_cruce_29_caracteres_cfob_hint.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L78: <code>if printable_ratio >= 0.70:</code> |
| **Exp 201** | `experimento_201_cuatro_ingredientes_valores_reales.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L114: <code>if printable_ratio >= 0.70:</code> |
| **Exp 202** | `experimento_202_nopad_pbkdf2_post_transforms.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L109: <code>if printable >= 0.65:</code> |
| **Exp 203** | `experimento_203_yinyang_matricial_91_triangulos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L152: <code>if printable_ratio >= 0.70:</code> |
| **Exp 205** | `experimento_205_yinyang_12_12_oracles.py` | ct_cosmic, ct_salphaseion, cosmic | L32: <code>if ratio >= 0.70 or (clean.startswith(b"5") and len(clean) >= 51)</code> |
| **Exp 206** | `experimento_206_yellowblueprimes_exactos_oraculo.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L33: <code>if ratio >= 0.70 or (clean.startswith(b"5") and len(clean) >= 51)</code> |
| **Exp 207** | `experimento_207_siete_shards_oraculos.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L33: <code>if ratio >= 0.70 or (clean.startswith(b"5") and len(clean) >= 51)</code> |
| **Exp 208** | `experimento_208_ataque_humano_amigos_gsmg.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L50: <code>if ratio >= 0.70 or (clean.startswith(b"5") and len(clean) >= 51)</code> |
| **Exp 209** | `experimento_209_opcion1_dialogo_terminal.py` | ct_cosmic, ct_salphaseion, cosmic, salph_inner | L39: <code>if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" i</code> |
| **Exp 210** | `experimento_210_opcion2_mascara_diagonal.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L33: <code>if ratio >= 0.70 or (clean.startswith(b"5") and len(clean) >= 51)</code> |
| **Exp 211** | `experimento_211_opcion3_ecc_directo.py` | cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 212** | `experimento_212b_interleave_y_magics.py` | ct_cosmic, ct_salphaseion, cosmic | L32: <code>if ratio >= 0.70 or (clean.startswith(b"5") and len(clean) >= 51)</code> |
| **Exp 213** | `experimento_213_ycul_lucy_inversa_y_2442.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L59: <code>if ratio >= 0.70 or (clean.startswith(b"5") and len(clean) >= 51)</code> |
| **Exp 214** | `experimento_214_cadenas_crudas_y_espaciadas.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L38: <code>if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" i</code> |
| **Exp 215** | `experimento_215_cfob_inverso_y_fase1.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L38: <code>if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" i</code> |
| **Exp 216** | `experimento_216_poema_rosas_yellowblue_ycul.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L38: <code>if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" i</code> |
| **Exp 217** | `experimento_217_fase1_real_y_trifid.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L46: <code>if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" i</code> |
| **Exp 218** | `experimento_218_chess_sadboard_y_dbbi_zeros.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L41: <code>if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" i</code> |
| **Exp 220** | `experimento_220_vias_A_y_B_dbbi.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L40: <code>if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" i</code> |
| **Exp 222** | `experimento_222_puerta_1_4_21_y_zeroed_out.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L40: <code>if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" i</code> |
| **Exp 223** | `experimento_223_salph_mitades_hex.py` | AES genérico | L58: <code>is_english = (ratio >= 0.70 or b"salvation" in clean.lower() or b</code> |
| **Exp 224** | `experimento_224_yinyang_zeros_sumlist.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L75: <code>is_wif = es_wif_valida(clean)</code> |
| **Exp 225** | `experimento_225_abba_mask_y_linux_pipes.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L81: <code>is_wif = es_wif_valida(clean)</code> |
| **Exp 226** | `experimento_226_aritmetica_91digitos_y_first_hints.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L88: <code>is_wif = check_base58_wif(clean)</code> |
| **Exp 227** | `experimento_227_shabef_beaufort_y_factores_primos.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L89: <code>is_wif = check_base58_wif(clean)</code> |
| **Exp 228** | `experimento_228_sadboard_28_triangulo_91_y_faed95.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L90: <code>is_wif = check_base58_wif(clean)</code> |
| **Exp 229** | `experimento_229_descifrado_dbbi_faed_y_llaves_cruzadas.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L90: <code>is_wif = check_base58_wif(clean)</code> |
| **Exp 231** | `experimento_231_salchicha_vicyouwon.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 232** | `experimento_232_grid8x8_tail64_lecturas.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 234** | `experimento_234_faed_espiral_y_dbbi_sumlist.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 236** | `experimento_236_oracles_tail_abba1.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 237** | `test_oracles_exp237.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 238** | `experimento_238_bigint_base9_exhaustivo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 239** | `experimento_239_vic_checkerboard_y_diff_fwd.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 241** | `experimento_241_matriz_8x69_y_solver_25.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L75: <code>if printable > 0.65:</code> |
| **Exp 241** | `experimento_241_prefix_free_dbbi_solver.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L70: <code>if printable > 0.65:</code> |
| **Exp 242** | `experimento_242_faed_9factorial_base9_y_base10.py` | cosmic | L24: <code>O2: ratio de [a-z ] >= 0.80             (texto ingles en minuscul</code> |
| **Exp 300** | `experimento_300_receta_de_tres.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 304** | `experimento_304_cosmic_oraculo_racha.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 305** | `experimento_305_dbbi24_vs_faed24.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 306** | `experimento_306_yinyang_desde_el_tablero.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 308** | `experimento_308_yinyang_como_palabra.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 319** | `experimento_319b_zeroed_out_contra_candados.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 320** | `experimento_320_matrixsumlist_formas.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 321** | `experimento_321_yinyang_es_fase_oraculo_no_texto.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 322** | `experimento_322_relanzamiento_oraculo_no_texto.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 323** | `experimento_323_barrido_de_operaciones.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 323** | `experimento_323b_operaciones_x_valores.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 324** | `experimento_324_taunt_como_indices.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 325** | `experimento_325_yellow_has_a_number.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 329** | `experimento_329_nido_como_dato.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 330** | `experimento_330_nido_primos_y_ceros.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 330** | `experimento_330_pbkdf2_espacio_completo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 331** | `experimento_331_libro_metadatos_correctos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 332** | `experimento_332_idea2_colores_estelares.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 333** | `experimento_333_idea3_resistencias_tablero.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 334** | `experimento_334_idea4_zeroed_receta.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 335** | `experimento_335_idea5_siete_por_veintitres.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 336** | `experimento_336_idea1_bip39.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 338** | `experimento_338_plegado_dbbi_m91_cola64.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L104: <code>if ratio > 0.65 or b"5" in clean or b"K" in clean or b"L" in clea</code> |
| **Exp 339** | `actualizar_html_exp339.py` | salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 339** | `experimento_339_sandwich_shabef_enter_anstoo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L104: <code>if ratio > 0.65 or b"5" in clean or b"K" in clean or b"L" in clea</code> |
| **Exp 340** | `experimento_340_poema1710_colores_primera_pieza.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L110: <code>if ratio > 0.65 or b"5" in clean or b"K" in clean or b"L" in clea</code> |
| **Exp 341** | `experimento_341_desplegado_dbbi_m91_63tokens.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L106: <code>if ratio > 0.60 or b"5" in clean or b"K" in clean or b"L" in clea</code> |
| **Exp 342** | `experimento_342_superposicion_genesis_salphaseion.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L107: <code>if ratio > 0.60 or b"5" in clean or b"K" in clean or b"L" in clea</code> |
| **Exp 343** | `experimento_343_p32_trailing_ley_acumulacion.py` | ct_p32_trailing, p32_trailing | L94: <code>if ratio > 0.60 or b"5" in clean or b"K" in clean or b"L" in clea</code> |
| **Exp 344** | `experimento_344_fusion_agda_cfob_tres_variables_reales.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L172: <code>if wallet_match or ratio > 0.65 or (len(clean) == 64 and ratio > </code> |
| **Exp 345** | `experimento_345_pbkdf2_candados_reales.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L217: <code>if wallet_match or ratio > 0.65 or (len(clean) == 64 and ratio > </code> |
| **Exp 346** | `experimento_346_anatomia_salphaseion_enter_shabef_anstoo.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L169: <code>if wallet_match or ratio > 0.65 or (len(clean) in (32, 64) and ra</code> |
| **Exp 347** | `experimento_347_simetria_91_dbbi_m91.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L186: <code>if wallet_match or ratio > 0.65 or (len(clean) == 64 and ratio > </code> |
| **Exp 348** | `experimento_348_faed_point_to_yin_receta_cuarto_ingrediente.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L176: <code>if wallet_match or ratio > 0.65 or (len(clean) == 64 and ratio > </code> |
| **Exp 349** | `experimento_349_toe_invariante104_candados_aes.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L170: <code>if wallet_match or ratio > 0.65 or (len(clean) == 64 and ratio > </code> |
| **Exp 350** | `experimento_350_h8_c_del_o_dbbi_83primo.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L176: <code>if wallet_match or ratio > 0.65 or (len(clean) == 64 and ratio > </code> |
| **Exp 351** | `experimento_351_base9_a0_first_or_zero.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L169: <code>if wallet_match or ratio > 0.65 or (len(clean) == 64 and ratio > </code> |
| **Exp 352** | `experimento_352_analisis_comparativo_baules_80bytes.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L179: <code>if wallet_match or ratio > 0.65 or (len(clean) == 64 and ratio > </code> |
| **Exp 353** | `experimento_353_mecanica_del_c_o_ley_frontera.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 354** | `experimento_354_receta_cosmica_oraculo_calibrado.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L266: <code>if streak >= 24 or ratio >= 0.70:</code> |
| **Exp 355** | `experimento_355_reparacion_dbbi_transcripcion_y_oraculo.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 356** | `experimento_356_tail64_reversa_y_prime_basics.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 357** | `experimento_357_faed_yinyang_reversa_y_receta.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 358** | `experimento_358_dfs_ceros_tail64.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 359** | `experimento_359_faed_topologia_yinyang.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 360** | `experimento_360_sandwich_salphaseion.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 362** | `experimento_362_receta_cosmica_maestra.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 363** | `experimento_363_recuperacion_mensaje_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 364** | `experimento_364_faed_zeroed_out_forense.py` | ct_cosmic, ct_salphaseion, cosmic, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 365** | `experimento_365_asalto_kdf_salph_inner_exacto.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 366** | `experimento_366_oraculo_billeteras_raw_64bytes.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L13: <code>- TODOS los experimentos anteriores que filtraban por "racha impr</code> |
| **Exp 369** | `experimento_369_fase32_forense.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 373** | `experimento_373_analisis_29_cfob_hint.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 374** | `experimento_374_puente_youwon_desk.py` | ct_salphaseion, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 375** | `experimento_375_terminal_desk_session_log.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 377** | `experimento_377_receta_cosmica_before_choice.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 378** | `experimento_378_faed_vic_436_tokens.py` | ct_cosmic, cosmic, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 381** | `experimento_381_tableros_mnemonicos_faed.py` | ct_cosmic, cosmic, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 382** | `experimento_382_ruta1_2019_p32_trailing.py` | ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 383** | `experimento_383_receta_cosmica_sha256_hex_ley_de_apertura.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 397** | `experimento_397_asalto_p32_trailing_fase32_puro.py` | ct_p32_trailing, p32_trailing | L119: <code>if ratio > 0.60:</code> |
| **Exp 402** | `experimento_402_dbbi_exacto.py` | ct_salphaseion | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 407** | `experimento_407_punto1_ajedrez_p32_trailing.py` | ct_p32_trailing, p32_trailing | L153: <code>if ratio > 0.60:</code> |
| **Exp 408** | `experimento_408_punto2_receta_cosmica_integrada.py` | ct_cosmic, cosmic | L120: <code>if ratio > 0.60:</code> |
| **Exp 415** | `experimento_415_recorrido_celda_f_yinyang_cosmic.py` | ct_cosmic, cosmic | L160: <code>if ratio > 0.60:</code> |
| **Exp 417** | `experimento_417_yinyang_zero_cosmic.py` | ct_cosmic, cosmic | L125: <code>if ratio > 0.60:</code> |
| **Exp 418** | `experimento_418_log8446_literal_cosmic.py` | ct_cosmic, cosmic | L80: <code>if ratio > 0.60:</code> |
| **Exp 419** | `experimento_419_punto3c_before_archi_choice_profundo.py` | ct_cosmic, cosmic | L104: <code>if ratio > 0.60:</code> |
| **Exp 429** | `actualizar_html_exp429.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 431** | `test_exp431_shabef_beaufort.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L95: <code>if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.75:</code> |
| **Exp 432** | `test_exp432_sandwiches_bimodales.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L50: <code>if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.75:</code> |
| **Exp 433** | `test_exp433_faed_bacon_multioffset.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L60: <code>if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.75:</code> |
| **Exp 434** | `test_exp434_tokens_dbbi_faed.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L100: <code>if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.75:</code> |
| **Exp 435** | `test_exp435_dbbi_target_alignment.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L96: <code>if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.75:</code> |
| **Exp 436** | `actualizar_html_exp436_438.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | L21: <code>• <b>Corrección de Oráculo (gsmg_oracle.py):</b> Se erradicó el r</code> |
| **Exp 436** | `test_exp436_dbbi_zeroout_sin_poda_ascii.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 437** | `test_exp437_shabef_double_triple_hashthetext.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 438** | `test_exp438_salph_inner_exact_variations.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 439** | `actualizar_html_exp439_440.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 441** | `actualizar_html_exp441_442.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 443** | `actualizar_html_exp443_444.py` | ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 445** | `actualizar_html_exp445.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 445** | `audit_exp445_cierre.py` | cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 480** | `exp480_multicifrado_openssl_salph_p32.py` | p32_trailing, salph_inner, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 491** | `exp491_auditoria_puntos_ciegos_oraculo.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 503** | `exp503_revalidar_39_salphaseion_con_oraculo.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 503** | `exp503b_revalidar_pendientes_root_cwd.py` | salph_inner | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 517** | `exp517_auditoria_forense_imagenes.py` | cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 523** | `test_exp523_via3_board_masks.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L8: <code>estilo Turning Grille) sobre faed (570) y dbbi (91), midiendo IC </code> |
| **Exp 534** | `test_exp534_primes_base4_zero_delimiter_and_option2_cosmic_board.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L134: <code># Modo 1: todos caen en ASCII imprimible (32..126) o al menos >= </code> |
| **Exp 541** | `test_exp541_zero_out_dec_hex_rot_atbash_cols_and_matrix_sums.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L2: <code>Exp 541: Auditoria multi-idea sobre dbbi (91) y faed (570) bajo d</code> |
| **Exp 548** | `extraer_exp548_631_y_test_isomorfos.py` | cosmic | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 556** | `test_exp556_dbbi_clean70_two_5char_halves_35pairs_and_14x5.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L265: <code># Ctrl 4: Base-10 BigInt 70-digit -> 29B ASCII roundtrip</code> |
| **Exp 559** | `test_exp559_dbbi_mod3_qr_affine_z9_and_polyalphabetic_pairs42.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L447: <code>print(f"  37/38B ASCII (>=85%): {ascii37_38} \| 16-bit 2-adic zer</code> |
| **Exp 562** | `test_exp562_dbbi_zero_insertion_primes_spiral_and_field_decode.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L404: <code>print(f"  High-signal decodes (>=75% printable or racha>=10): {le</code> |
| **Exp 567** | `test_exp567_source_codes_casing_html_counts_and_openssl.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L111: <code># 2. ASCII racha >= 24 or printable ratio >= 0.85</code> |
| **Exp 583** | `test_exp583_deterministic_dbbi_matrixsumlist_agda_genesis.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L108: <code>if keep_bytes or ratio >= 0.70 or n == 32:</code> |
| **Exp 586** | `test_exp586_three_pillars_msl_truncation_and_zero_lll_hensel.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L358: <code>assert len(p3_dec_70) == 70 and decode_bigint_ascii(p3_dec_70) ==</code> |
| **Exp 587** | `test_exp587_p3_p4_exact_decoder_and_dbbi_faed_coupling.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L154: <code>if (ratio >= 0.85 and len(bs) >= 8) or run >= 10 or bs.startswith</code> |
| **Exp 588** | `test_exp588a_s661_continuous_dbbi_faed_without_abba1.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L195: <code>if (ratio >= 0.85 and len(bs) >= 8) or run >= 10 or bs.startswith</code> |
| **Exp 588** | `test_exp588b_shabef_shabefanstoo_command_chain.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L771: <code>if (ratio >= 0.85 and lo >= 8) or run >= 14:</code> |
| **Exp 591** | `test_exp591_2adic_hensel_zero_insertion_omitted_zeros.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L322: <code>if keep_bytes or ratio >= 0.72 or run >= 7 or len(bs) == 32:</code> |
| **Exp 592** | `test_exp592a_reverse_phase_chain_open_salphaseion_first.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L353: <code>print("    1. Exps 1-353: Oraculo por ratio >=0.60-0.80 ciego a p</code> |
| **Exp 592** | `test_exp592b_reverse_stream_dbbi_faed_s661_and_vic_mirror.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L78: <code>if (ratio >= 0.80 and len(bs) >= 6) or run >= 9 or bs.startswith(</code> |
| **Exp 593** | `test_exp593_dbbi_rev_16hex_nibbles_and_ct_salph_p32t_identity.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L104: <code>if (ratio >= 0.80 and len(buf) >= 8) or run >= 8:</code> |
| **Exp 595** | `test_exp595a_coordinate_indexing_arrays_genesis_and_phase_payloads.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L622: <code>if ratio >= 0.72 or run >= 6:</code> |
| **Exp 595** | `test_exp595b_linux_bash_openssl_pbkdf2_kfile_pipeline_salphaseion.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L266: <code>if has_run24 or (len(pt_unpad) >= 8 and pr_ratio >= 0.85):</code> |
| **Exp 596** | `test_exp596_436tokens_faed_vs_436bytes_p32trail_and_1539_monologue.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L669: <code>if dec.startswith(b"Salted__") or ascii_metrics(dec)[0] >= 0.80:</code> |
| **Exp 598** | `test_exp598_faed_zero_every_91_and_non_english_targets_b64_wif_hex.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L300: <code>if check_utf8_print and (ratio >= 0.70 or n <= 96):</code> |
| **Exp 675** | `test_exp675_via_a_via_b_dbbi_matrixsumlist.py` | ct_salphaseion, ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 701** | `test_exp701_vic_forward_encode_orphan_riddles.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 713** | `actualizar_html_exp713_715.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 716** | `actualizar_html_exp716.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 717** | `actualizar_html_exp717.py` | ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 718** | `actualizar_html_exp718.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 719** | `actualizar_html_exp719.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 723** | `actualizar_html_exp723.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 724** | `actualizar_html_exp724_725.py` | ct_salphaseion, ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 726** | `actualizar_html_exp726.py` | ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 727** | `actualizar_html_exp727.py` | ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |
| **Exp 728** | `actualizar_html_exp728.py` | ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha (solo texto rígido) |

---

## 3. Scripts Ad-hoc / Utilitarios Afectados (210 Scripts)

| Archivo Script | Candados Atacados | Línea / Condición del Defecto (Filtro Ciego) |
|---|---|---|
| `actualizar_docs_138.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_141.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_145.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_146.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_147.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_152.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_153.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_154.py` | ct_cosmic, cosmic, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_155.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_156.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_157.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_158.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_159.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_160.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_161.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_162.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_163.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_docs_hito_calidad.py` | cosmic, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_html_358_360.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_html_362.py` | ct_cosmic, cosmic, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_html_limpieza_y_ventajas.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_128_129.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_134.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_135_137.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_138.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_139.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_140.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_142.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_143.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_144.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_145.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_146.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_147.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_148.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_149.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_150.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_151.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_libro_152.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_343.py` | ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_344.py` | cosmic, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_345.py` | cosmic, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_346.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_347.py` | cosmic, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_348.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_349.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_350.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_351.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_352.py` | ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_353.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | L30: <code><p><b>Resultados de Auditoría:</b> 111 candidatos evaluados contr</code> |
| `actualizar_mapa_354.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_html.py` | ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_punto1.py` | ct_salphaseion, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_punto2.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | L15: <code><tr><td><b>Sub-Paso 2.2 (Exp 180)</b></td><td>Álgebra de grupos s</code> |
| `actualizar_mapa_punto2_cierre.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | L22: <code><tr><td><b>Sub-Paso 2.2 (Exp 180)</b></td><td>Álgebra de grupos s</code> |
| `actualizar_mapa_punto4.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_punto4_cierre.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | L20: <code><tr><td><b>Sub-Paso 4.2 (Exp 183)</b></td><td>Cruce del residuo d</code> |
| `actualizar_mapa_punto4_subpaso42.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | L20: <code><tr><td><b>Sub-Paso 4.2 (Exp 183)</b></td><td>Cruce del residuo d</code> |
| `actualizar_mapa_punto5.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | L11: <code><tr><td><b>Sub-Paso 5.1 (Exp 185)</b></td><td>Metadatos bibliográ</code> |
| `actualizar_mapa_punto5_cierre.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | L34: <code><tr><td><b>Sub-Paso 5.1 (Exp 185)</b></td><td>Metadatos bibliográ</code> |
| `actualizar_mapa_punto5_subpaso52.py` | p32_trailing, salph_inner, ct_cosmic, cosmic, ct_p32_trailing | L19: <code><tr><td><b>Sub-Paso 5.1 (Exp 185)</b></td><td>Metadatos bibliográ</code> |
| `actualizar_mapa_relaciones.py` | ct_cosmic, cosmic, ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha |
| `actualizar_mapa_toe104.py` | ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_panorama_128_129.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_panorama_134.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_panorama_160.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_race_134.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_solution_race_128_129.py` | ct_cosmic, cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_todo_130.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_todo_131.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `actualizar_todo_133.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `analisis_geometrico_triangulos_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `analizar_chain4_bin.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `aplicar_redesign.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `append_book.py` | cosmic, salph_inner | Sin oráculo SECP256K1 ni racha |
| `append_section21.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `append_section22.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `append_section23.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `append_section24.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `append_section25.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `append_section26.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `append_section27.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `append_section29.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `append_section30.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `append_section31.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `append_section32.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `append_section33.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `atacar_salph_inner_point_to_yin.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L179: <code>if ratio >= 0.75:</code> |
| `audit_digitos_directos_zeroed_out.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L84: <code>if ratio >= 0.80:</code> |
| `auditar_frentes_abiertos_abc.py` | ct_salphaseion | Sin oráculo SECP256K1 ni racha |
| `auditar_los_6_segmentos_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L59: <code>if len(pt_clean) >= 8 and printable / len(pt_clean) >= 0.75:</code> |
| `auditar_resonancia_479_484.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L79: <code>if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:</code> |
| `auditoria_exhaustiva_idea_1_ulam_primes.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L64: <code>if printable > 0.65:</code> |
| `auditoria_exhaustiva_idea_2_triangulo_91.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L58: <code>if printable > 0.65:</code> |
| `auditoria_exhaustiva_ideas_3_4_5.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L65: <code>if printable > 0.65:</code> |
| `buscar_bookreader.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `buscar_fallos_salph.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `buscar_pistas_finales.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `buscar_pistas_yinyang.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `claves_numericas_salph.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `desarme_piramide.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `descifrar_chain4.py` | AES genérico | L72: <code>if printable_ratio(pt) > 0.85:</code> |
| `ejecutar_3_pasos_salida_bucle.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L65: <code>if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.75:</code> |
| `ejecutar_frente1_y_frente2.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L92: <code>if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:</code> |
| `ejecutar_pasos_3_y_4.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L41: <code>if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:</code> |
| `enriquecer_cards_con_experimentos_y_ventajas.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha |
| `exp_receta3_ampliada_lw36_ybp22.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `exp_ybp_receta3_limpia.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `experimento_coprimos_colores_ulam.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L96: <code>if printable > 0.70 or bname == "cosmic":</code> |
| `experimento_coprimos_colores_ulam_2b.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L58: <code>if printable > 0.75:</code> |
| `experimento_integral_3.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L83: <code>if printable >= 0.72:</code> |
| `extraer_contexto_p32_y_ajedrez.py` | ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha |
| `extraer_creator_quotes.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `extraer_resto_hj_attempts_y_archivos.py` | p32_trailing | Sin oráculo SECP256K1 ni racha |
| `faed_6bit.py` | salph_inner | L3: <code>"""faed (570=95x6) con primos=1 -> 95 valores de 6 bits -> base64</code> |
| `frente_a_y_b_oraculos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L45: <code>return (printable / len(body)) >= 0.85</code> |
| `generar_dossier_intel_y_f32.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `generar_indice_canonico.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `generar_timeline_gsmg.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `guardar_cosmic_1327.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha |
| `hashes_directos.py` | salph_inner | L19: <code>if len(pt)>8 and ratio(pt)>0.8:</code> |
| `inspeccionar_cosmic.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha |
| `inspeccionar_dos_graficos_salph.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `inspect_hit.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha |
| `keywords_masivos.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `leer_p32_trailing_sub.py` | p32_trailing | Sin oráculo SECP256K1 ni racha |
| `leer_p32_trailing_walkthrough.py` | p32_trailing | Sin oráculo SECP256K1 ni racha |
| `llaves_derivadas_salph.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `nuevas_hipotesis_salph.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `permutaciones_salph.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `probar_candados_base64_real.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L51: <code>if len(pt_clean) > 0 and (printable / len(pt_clean)) >= 0.85:</code> |
| `probar_receta_valores.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `rab_1812.py` | cosmic, salph_inner | L25: <code>if len(pt)>8 and ratio(pt)>0.8:</code> |
| `rebotar_oficina_gsmg.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `receta_8k7.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `receta_byyy.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `receta_conejo_lucy.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `receta_cosmic.py` | cosmic | L37: <code>if ratio(pt) > 0.80 and len(pt) > 10:</code> |
| `receta_gsmg.py` | cosmic, salph_inner | Sin oráculo SECP256K1 ni racha |
| `receta_lucy.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `receta_purple.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `receta_verificada.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `rectificar_html_y_documentos_real_421.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L35: <code>1. <b>Refutación ASCII/Octal Zeroed-Out (Exp 364, 421):</b> El dí</code> |
| `reintento_salph_inner.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `render_graficos_ascii.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `resolver_puente_dbbi.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L39: <code>if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:</code> |
| `revalidar_63_grupo_c.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `salvation_salph.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `sanitizar_todos_los_scripts_dbbi.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `scan_flawed_oracle_scripts.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L5: <code>candados AES pero utilizaron un oráculo ciego (filtros de ratio i</code> |
| `scan_ventanas_32.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `sha256_blob_self.py` | AES genérico | L26: <code>if len(pt)>8 and ratio(pt)>0.8:</code> |
| `sha512_poema_hmac.py` | salph_inner | L25: <code>if len(pt)>8 and ratio(pt)>0.8:</code> |
| `solver_architect_speech_80b.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L41: <code>if ratio >= 0.65 or len(clean) == 64 or len(clean) == 32:</code> |
| `solver_bit_here_reverse_fefefe.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L38: <code>if ratio >= 0.70:</code> |
| `solver_cosmic_assembly_grid.py` | ct_cosmic, cosmic | L34: <code>if ratio >= 0.70 or b'5' in clean[:3] or b'K' in clean[:3] or b'L</code> |
| `solver_cosmic_nuclear_grid.py` | ct_cosmic, cosmic | L32: <code>if ratio >= 0.70:</code> |
| `solver_first_hint_last_command.py` | ct_salphaseion | L33: <code>if ratio >= 0.70:</code> |
| `solver_salph_inner_exacto_82_fefefe.py` | ct_cosmic, ct_salphaseion, cosmic, salph_inner | L57: <code>if ratio >= 0.70:</code> |
| `solver_salph_inner_ultimate_assault.py` | ct_salphaseion | L50: <code>if ratio >= 0.70 or len(clean) == 64:</code> |
| `sync_358_360.py` | p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `sync_libros.py` | cosmic, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `test_24_primos_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L85: <code>if ratio > 0.6:</code> |
| `test_ajedrez_p32_multicriterio.py` | ct_p32_trailing, p32_trailing | L56: <code># CRITERIO B: TEXTO PLANO ASCII LEGIBLE (>= 80%)</code> |
| `test_ajedrez_p32_oraculo_completo.py` | ct_p32_trailing, p32_trailing | L34: <code># CRITERIO 1: TEXTO PLANO LEGIBLE (ASCII >= 85%)</code> |
| `test_arsenal_candados.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L30: <code>if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:</code> |
| `test_auditoria_candados_rapida.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | Sin oráculo SECP256K1 ni racha |
| `test_base38_cosmic.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `test_candidatos_50_90.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L29: <code>if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:</code> |
| `test_candidatos_5x5_salph.py` | ct_salphaseion, ct_p32_trailing, p32_trailing, salph_inner | L39: <code>if ratio >= 0.65:</code> |
| `test_candidatos_reales.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L31: <code>if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:</code> |
| `test_candidatos_yellowblueprimes_exactos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L62: <code>if ratio >= 0.7:</code> |
| `test_chain4_decrypt.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `test_chess_vic_oracles.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L40: <code>if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" i</code> |
| `test_claves_canónicas_salphaseion.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L60: <code>if ratio >= 0.7:</code> |
| `test_cosmic_combinatoria_maestra.py` | ct_cosmic, cosmic | L128: <code>if ratio >= 0.70:</code> |
| `test_cosmic_yellowblue_numbers.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L123: <code>if ratio >= 0.70:</code> |
| `test_evp_cosmic.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha |
| `test_exact_issue69_key.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `test_faed_descifrado_oracles.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L60: <code>if printable / len(clean) >= 0.7:</code> |
| `test_faed_strings_oracles.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L60: <code>if printable / len(clean) >= 0.7:</code> |
| `test_first_hint_last_command.py` | ct_salphaseion, salph_inner | L52: <code>if ratio >= 0.7:</code> |
| `test_ia_search.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `test_issue82_tokens.py` | ct_cosmic, cosmic | Sin oráculo SECP256K1 ni racha |
| `test_jb_clean.py` | ct_salphaseion, ct_p32_trailing, p32_trailing | L42: <code>if printable / len(valid_pt) > 0.70:</code> |
| `test_master_xor_decrypt.py` | p32_trailing, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | Sin oráculo SECP256K1 ni racha |
| `test_matrixsumlist_interactions.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L56: <code>if printable > 0.65:</code> |
| `test_morse_y_salvation.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L54: <code>if printable_count / len(clean_pt) >= 0.8:</code> |
| `test_ol_filtered.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `test_ol_hits.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `test_ol_hits2.py` | cosmic | Sin oráculo SECP256K1 ni racha |
| `test_oracles_mask_56_35_18_6.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L59: <code>if printable > 0.65:</code> |
| `test_oracles_user_hypothesis_127.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L57: <code>if printable > 0.65:</code> |
| `test_p32_direct.py` | ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha |
| `test_paso4_fragmentos_oraculos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L116: <code>if ratio >= 0.70:</code> |
| `test_poema_numeros_oraculos.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L132: <code>if ratio >= 0.70:</code> |
| `test_polybius_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L55: <code>if printable_count / len(clean_pt) >= 0.8:</code> |
| `test_polybius_keywords.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L54: <code>if printable_count / len(clean_pt) >= 0.8:</code> |
| `test_primos_2357_dbbi.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L40: <code>if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" i</code> |
| `test_puente_42_y_transposicion.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L56: <code># Criterio B: Texto legible ASCII (>= 75%)</code> |
| `test_salph_ulam.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `test_secuencias_lexicas.py` | p32_trailing, salph_inner, ct_cosmic, ct_salphaseion, cosmic, ct_p32_trailing | L29: <code>if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:</code> |
| `test_thispassword_salph.py` | ct_salphaseion | L41: <code>if printable / len(clean) >= 0.7:</code> |
| `todos_cifrados.py` | salph_inner | L83: <code>if len(pt2)>8 and ratio(pt2)>0.8:</code> |
| `todos_cifrados_p32.py` | ct_p32_trailing, p32_trailing, salph_inner | L9: <code>2. El oraculo: el suyo exige ratio imprimible > 0.8, y el plano d</code> |
| `update_html_686_687.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `update_html_690.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `verificar_teoria_visual.py` | salph_inner | Sin oráculo SECP256K1 ni racha |
| `volcar_fases_resueltas.py` | ct_p32_trailing, p32_trailing | Sin oráculo SECP256K1 ni racha |
| `zero_out_base64.py` | salph_inner | L26: <code>if len(pt)>8 and ratio(pt)>0.8:</code> |
| `zero_out_test.py` | salph_inner | Sin oráculo SECP256K1 ni racha |