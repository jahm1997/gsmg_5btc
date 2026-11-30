# RETURN-PROCESS — Scripts Auditados para Retomar con Correcciones

Auditoría ejecutada sobre los **`1219` archivos `.py`** de `puzzles/gsmg_5btc/` y `puzzles/gsmg_5btc/formulas/` cruzando los dos errores principales detectados:
1. **Error #1 (Oráculo ciego a planos mixtos y claves binarias de 64B):** Scripts que filtran por ratio ASCII imprimible alto (`>= 0.6` / `>= 0.7` / `>= 0.8`) en lugar de usar [`gsmg_oracle.py`](../gsmg_oracle.py) (`racha_imprimible >= 24`, EBCDIC, baja entropía, `secp256k1` + Split-Key). Total en todo el repositorio sin `gsmg_oracle.py`: **`389` de `1219` scripts**.
2. **Error #2 (Premisa refutada `#toe104` / Invariante 104):** Scripts que asumieron `H=-42, X=137, B=26, 2S+4H=-104` en vez de la solución real de Fase 2 (`S=32, H=42, Q=82, B=25` $\to$ reversa `51°52'28.0"N 4°24'23.2"E`, oficinas de SafeNet).

*(Nota verificada: De los `62` scripts que contienen el hash de SalPhaseIon, los `62` usan el hash **correcto** `89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32`; `0` scripts del corpus usan hashes corruptos. De esos `62`, solo **`5`** usan `gsmg_oracle.py` / `racha_imprimible`, y **`47`** usan ratio ASCII alto ciego.)*

---

## 1. Los 47 Scripts de SalPhaseIon con Oráculo Ciego (a Re-ejecutar con `gsmg_oracle.py`)

Procesos que ya tenían el hash real (`...0152f6a32`), pero descartaron silenciosamente cualquier plano mixto (`ratio < 0.70/0.80`) o clave binaria de 64 bytes (`~37%` ASCII):

- **Con tarjeta en `MAPA_GSMG.html`:** `Exp 134`, `Exp 163`, `Exp 171`, `Exp 174`, `Exp 176`, `Exp 177`, `Exp 178`, `Exp 183`, `Exp 202`, `Exp 343`.

1. `ataque_exhaustivo_salph.py` — ✅ **RE-EJECUTADO con `gsmg_oracle.py`** (`750` candidatos + clave directa; `0` hits)
2. `diccionario_chain4.py` — ✅ **RE-EJECUTADO con `gsmg_oracle.py`** (`1442` candidatos; `0` hits)
3. `experimento_115_asalto_total_salph_inner.py` — ✅ **RE-EJECUTADO con `gsmg_oracle.py`** (`1761` candidatos × 2 KDFs × 2 oráculos; `0` hits)
4. `experimento_123_firsthint_y_anstoo_oraculos.py` — ✅ **RE-EJECUTADO con `gsmg_oracle.py`** (`227` candidatos; `0` aciertos)
5. `experimento_131_shabef_ensamblaje_salphaseion.py` — ✅ **REVALIDADO en Ruta #6 (`#salph`) con `gsmg_oracle.py`** (`0` hits)
6. `experimento_132_deconstruccion_shabef_anstoo.py` — ✅ **RE-EJECUTADO con `gsmg_oracle.py`** (`6,128` variantes / `24,512` ops AES; `0` hits)
7. `experimento_134_hash_sopa.py` *(Exp 134)* — ✅ **RE-EJECUTADO con `gsmg_oracle.py`** (`126 × 3` sopa + `4,608` cosmic recipe; `0` hits)
8. `experimento_135_line1_salph_inner.py` — ✅ **RE-EJECUTADO con `gsmg_oracle.py`** (`68` candidatos; `0` aciertos)
9. `experimento_139_bateria_dual_A_B.py`
10. `experimento_145_firsthint_lastcmd_xor_anstoo.py`
11. `experimento_153_sintaxis_salph_inner_firsthint_lastcmd.py`
12. `experimento_158_dos_mitades_salph_inner.py`
13. `experimento_161_interaccion_faed_dbbi_salph_inner_p32.py`
14. `experimento_163_salph_inner_shabef_anstoo_ybp.py` *(Exp 163)*
15. `experimento_170_poema2020_numeros_salph_inner.py`
16. `experimento_171_salph_inner_linea1_independiente.py` *(Exp 171)*
17. `experimento_174_subpaso_32_puente_decentraland.py` *(Exp 174)*
18. `experimento_176_subpaso_11_shabef_comando_ans.py` *(Exp 176)*
19. `experimento_177_subpaso_12_primera_pista_enter.py` *(Exp 177)*
20. `experimento_178_ejecucion_ordenada.py` *(Exp 178)*
21. `experimento_183_subpaso_42_residuo24_abba1_receta.py` *(Exp 183)*
22. `experimento_188_rabbit_python_firsthint_spies.py`
23. `experimento_192_enter_newline_pipes.py`
24. `experimento_194_shabef_anstoo_bitcoin_hash256.py`
25. `experimento_198_arquitecto_precision_shabef_anstoo.py`
26. `experimento_199_h8_involution_transform.py`
27. `experimento_202_nopad_pbkdf2_post_transforms.py` *(Exp 202)*
28. `experimento_208_ataque_humano_amigos_gsmg.py`
29. `experimento_209_opcion1_dialogo_terminal.py`
30. `experimento_214_cadenas_crudas_y_espaciadas.py`
31. `experimento_215_cfob_inverso_y_fase1.py`
32. `experimento_216_poema_rosas_yellowblue_ycul.py`
33. `experimento_229_descifrado_dbbi_faed_y_llaves_cruzadas.py`
34. `experimento_30_chain_salph_inner.py`
35. `experimento_343_p32_trailing_ley_acumulacion.py` *(Exp 343)*
36. `experimento_42_duality_amigo_conjeturas.py`
37. `experimento_43_firsthint_anstoo_thispassword.py`
38. `experimento_74_tres_incognitas_salph_inner.py`
39. `experimento_75_4_vectores_loshu_salphaseion.py`
40. `frente_a_y_b_oraculos.py`
41. `hashes_directos.py`
42. `paso2c_descifrar_witness.py`
43. `reintento_salph_inner.py`
44. `sha512_poema_hmac.py`
45. `test_part1_vs_combined.py`
46. `todos_cifrados.py`
47. `todos_cifrados_p32.py`

---

## 2. Los 11 Scripts Basados en `#toe104` / Invariante 104 (Premisa Refutada)

Procesos que usaron valores incorrectos (`H=-42, X=137, 2S+4H=-104`) en lugar de la solución real de Fase 2 (`51°52'28.0"N 4°24'23.2"E`):

- **Con tarjeta en `MAPA_GSMG.html`:** `Exp 124`, `Exp 349`, `#toe104`.

1. `formulas/formula_20_teoria_del_todo_ecuacion_toe_invariante_104.py`
2. `actualizar_mapa_349.py`
3. `actualizar_mapa_toe104.py`
4. `actualizar_todo_130.py`
5. `append_exp124.py`
6. `append_section22.py`
7. `experimento_124_nota_b_toe_salph.py` *(Exp 124)*
8. `experimento_130_analisis_lucy_friends_noteb.py`
9. `experimento_169_interaccion_invariante_104.py`
10. `experimento_349_toe_invariante104_candados_aes.py` *(Exp 349)*
11. `resolver_toe_equation.py`


---
## 3. Auditoría Total del Repositorio (`1219` scripts `.py`)

| Categoría | Cantidad | Estado |
| :--- | :---: | :--- |
| **Oráculo ciego (`ratio >= 0.6/0.7/0.8/0.9` sin `gsmg_oracle.py`)** | **389** | ❌ Re-validar con `gsmg_oracle.py` |
| **Cripto/AES sin `gsmg_oracle.py` (`utf-8` / `unpad` / custom)** | **175** | ⚠️ Re-validar con `gsmg_oracle.py` |
| **Premisa `#toe104` / Invariante 104 refutada** | **11** | ❌ Corregir a `51°52'28.0"N 4°24'23.2"E` |
| **Preimagen minúscula (`gsmgio5btcpuzzlechallenge`)** | **2** | ❌ Corregir a `GSMGIO5BTCPUZZLECHALLENGE...` |
| **Ya validados con `gsmg_oracle.py` / `racha_imprimible`** | **37** | ✅ Oráculo correcto |
| **Análisis / docs / utilidades (sin ataque AES directo)** | **618** | ℹ️ Auxiliares |

### 3.1 Los 2 scripts con preimagen en minúsculas (`gsmgio5btcpuzzlechallenge`)

1. `experimento_35_vision_humana_y_emocional.py` — ✅ **CORREGIDO Y RE-EJECUTADO** (agregada preimagen `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` + `gsmg_oracle.py`; `261` frases → `0` hits)
2. `test_exp437_shabef_double_triple_hashthetext.py` — ✅ **VERIFICADO** (ya incluía la preimagen en MAYÚSCULAS `GSMGIO...` y `gsmg_oracle.py`)

### 3.2 Todos los 389 scripts con Oráculo Ciego (`ratio >= 0.6/0.7/0.8/0.9` sin `gsmg_oracle.py`)

1. `angulos_estructurales.py`
2. `atacar_dbbi_faed.py`
3. `atacar_salph_inner_point_to_yin.py`
4. `ataque_exhaustivo_salph.py`
5. `audit_digitos_directos_zeroed_out.py`
6. `auditar_los_6_segmentos_dbbi.py`
7. `auditar_resonancia_479_484.py`
8. `auditoria_exhaustiva_idea_1_ulam_primes.py`
9. `auditoria_exhaustiva_idea_2_triangulo_91.py`
10. `auditoria_exhaustiva_ideas_3_4_5.py`
11. `claves_numericas_salph.py`
12. `decodificar_dbbi_faed.py`
13. `descifrar_chain4.py`
14. `descifrar_salphaseion.py`
15. `diccionario_chain4.py`
16. `ejecutar_3_pasos_salida_bucle.py`
17. `ejecutar_frente1_y_frente2.py`
18. `ejecutar_pasos_3_y_4.py`
19. `experimento_100_bit_por_digito.py`
20. `experimento_100_centenario_fefefe_714_salph.py`
21. `experimento_101_cuanto_vale_un_bit.py`
22. `experimento_101_xor_bits_abba1.py`
23. `experimento_102_144bits_coprimos_faed.py`
24. `experimento_102_yingyang_86_86.py`
25. `experimento_103_equilibrio_balanza_tibbar.py`
26. `experimento_103_simulated_annealing.py`
27. `experimento_104_bunny_8x8_sprite_keys.py`
28. `experimento_104_ojo_conejo_faed.py`
29. `experimento_105_fefefe_4reads_yinyang.py`
30. `experimento_106_segmento_pata_madriguera.py`
31. `experimento_10_veinticuatro_primos_colores.py`
32. `experimento_110_segmento_pata.py`
33. `experimento_112_opciones_conejo.py`
34. `experimento_113_conejo_130bits.py`
35. `experimento_114_carroll_orwell_espejos_not.py`
36. `experimento_114_split_b.py`
37. `experimento_115_asalto_total_salph_inner.py`
38. `experimento_115_tres_vias.py`
39. `experimento_116_geometria_91.py`
40. `experimento_116_sad_board_14_columnas.py`
41. `experimento_117_sad_board_cifrador_tail64.py`
42. `experimento_117_validar_dbbi_triangulos.py`
43. `experimento_118_chess_moves_y_faed_base9.py`
44. `experimento_118_diagonal_mascara.py`
45. `experimento_119_pivote_64.py`
46. `experimento_119_transformaciones_visuales_conejo.py`
47. `experimento_120_camino_fila7_pata_madriguera.py`
48. `experimento_120_faed_95x6.py`
49. `experimento_121_rab_bit_dualidad_completa.py`
50. `experimento_122_las_tres_puertas_y_oraculo.py`
51. `experimento_123_firsthint_y_anstoo_oraculos.py`
52. `experimento_124_espacios_y_frases_soup.py`
53. `experimento_125_patron_sha256.py`
54. `experimento_125_triangulos_91_y_dbbi.py`
55. `experimento_126_mojibake_32.py`
56. `experimento_126_tabla_dbbi_sobre_faed.py`
57. `experimento_127_diagonal_iching_y_cosmic.py`
58. `experimento_128_asalto_h8_point_to_yin_salph.py`
59. `experimento_128_bloque_1539.py`
60. `experimento_128_detalle1_postura_conejo.py`
61. `experimento_129_detalle2_mirada_madriguera_primos.py`
62. `experimento_129_ensamblaje_directo_cosmic.py`
63. `experimento_130_analisis_lucy_friends_noteb.py`
64. `experimento_130_detalle3_direcciones_bitcoin.py`
65. `experimento_131_arquitecto_clave15_oraculos.py`
66. `experimento_131_shabef_ensamblaje_salphaseion.py`
67. `experimento_132_deconstruccion_shabef_anstoo.py`
68. `experimento_132_hashthetext_firsthint_anstoo.py`
69. `experimento_133_operacion_puente_genesis_163.py`
70. `experimento_133_patron_sha256_soup_tokens.py`
71. `experimento_134_hash_sopa.py`
72. `experimento_134_permutaciones_valores_reales.py`
73. `experimento_134_shabef_firsthint_lastcmd_dbbi_salph.py`
74. `experimento_135_cruz_127_dbbi.py`
75. `experimento_135_line1_salph_inner.py`
76. `experimento_135_ultimo_comando.py`
77. `experimento_136_comandos_decentraland.py`
78. `experimento_136_withoutfurtherado_dbbi_salph.py`
79. `experimento_137_dbbi_matrixsumlist_vigenere.py`
80. `experimento_137_return_to_source_prime_basics.py`
81. `experimento_138_base16.py`
82. `experimento_138_coprimos_euler_phi91_dbbi.py`
83. `experimento_138_personal_dutch_wortel_lucy.py`
84. `experimento_139_bateria_dual_A_B.py`
85. `experimento_139_conejo_diagonal_dbbi.py`
86. `experimento_140_matriz_7x13_dbbi_sumas.py`
87. `experimento_140_sustitucion_monolexica_dbbi.py`
88. `experimento_141_raw_key_iv_48bytes_dbbi.py`
89. `experimento_142_sumas_palabras_dbbi_392_genesis.py`
90. `experimento_143_conejo_compuestas_dbbi.py`
91. `experimento_144_permutaciones_sopa_completa.py`
92. `experimento_144_polybius_faed_dbbi.py`
93. `experimento_145_firsthint_lastcmd_xor_anstoo.py`
94. `experimento_145_hint_plus_answers.py`
95. `experimento_145_wordlist.py`
96. `experimento_146_dbbi_ceros_y_decodificacion.py`
97. `experimento_146_salvation_zion_matrix_salph.py`
98. `experimento_147_dbbi_hex_zeroed_base16.py`
99. `experimento_147_p32_trailing_ajedrez_y_frases.py`
100. `experimento_148_lucy_song_poem.py`
101. `experimento_148_triangulo_14x14_dbbi_chess.py`
102. `experimento_149_coprimos_oraculos.py`
103. `experimento_149_extraccion_12_celdas_triangulo.py`
104. `experimento_149_yinyang_negro_blanco.py`
105. `experimento_150_coprimos_faed_contra_salph_inner.py`
106. `experimento_150_reloj_arquitecto_1_4_salph.py`
107. `experimento_151_duality.py`
108. `experimento_151_seven_intertwined_passwords.py`
109. `experimento_151_yellowblueprimes_calculo_y_cosmic.py`
110. `experimento_152_fefefe_bloque6_faed.py`
111. `experimento_152_salph_focalizado.py`
112. `experimento_152_sumas_primos_colores.py`
113. `experimento_153_sintaxis_salph_inner_firsthint_lastcmd.py`
114. `experimento_153_tabla_dbbi_sustitucion.py`
115. `experimento_153_tres_ingredientes.py`
116. `experimento_154_asalto_frontal_cosmic_faed_yinyang.py`
117. `experimento_155_esteganografia_visual_salphaseion.py`
118. `experimento_155_youwon_head_tail_oraculos.py`
119. `experimento_156_definitivo.py`
120. `experimento_156_insercion_ceros_y_hex_ascii.py`
121. `experimento_156_triangulo_dual_genesis_91.py`
122. `experimento_157_close_friends_amicable_twin_primes.py`
123. `experimento_157_jastrow_rabbit_duck_lucy.py`
124. `experimento_158_dos_mitades_salph_inner.py`
125. `experimento_158_ojo_fefefe.py`
126. `experimento_159_head21_tail64_dualidad.py`
127. `experimento_159_insertar_ceros.py`
128. `experimento_159_wiseman_sourcecodes_140.py`
129. `experimento_15_cosmic_exacto.py`
130. `experimento_160_html_glyphs.py`
131. `experimento_160_regreso_codigo_fuente_conejo_linea_roja.py`
132. `experimento_160_timelife_cosmic_duality_book.py`
133. `experimento_161_interaccion_faed_dbbi_salph_inner_p32.py`
134. `experimento_161_personal.py`
135. `experimento_162_dualidad_jastrow_lecturas_grid.py`
136. `experimento_162_receta_cosmica_yellowblueprimes_yinyang86.py`
137. `experimento_163_plegado_y_gravedad.py`
138. `experimento_163_salph_inner_shabef_anstoo_ybp.py`
139. `experimento_164_cola64_half_betterhalf_yinyang_cosmic.py`
140. `experimento_164_vector_4_4_rotaciones_yinyang.py`
141. `experimento_165_plaan_vector_44.py`
142. `experimento_165_salph_inner_ybp_cfob_faed6_shabef.py`
143. `experimento_166_gravedad_4_rotaciones.py`
144. `experimento_166_puente_gemelo_p32_trailing_fase32.py`
145. `experimento_167_diagonales_morse_duck_wuji.py`
146. `experimento_167_ruta_b_genesis_faed_95bloques.py`
147. `experimento_168_pipeline_completo_invertido.py`
148. `experimento_168_tail64_vic_privkeys_yinyang.py`
149. `experimento_169_imagen_invertida_analisis_completo.py`
150. `experimento_169_interaccion_invariante_104.py`
151. `experimento_16_cierre_yinyang_cosmic.py`
152. `experimento_170_pareja_jrk_inverso_half.py`
153. `experimento_170_poema2020_numeros_salph_inner.py`
154. `experimento_171_144bits_coprimos_faed_profundo.py`
155. `experimento_171_salph_inner_linea1_independiente.py`
156. `experimento_172_faed_salvation_feeling_oraculos.py`
157. `experimento_172_shabef_anstoo_preciso.py`
158. `experimento_173_subpaso_31_p32_trailing.py`
159. `experimento_173_vic_sweep.py`
160. `experimento_174_harness.py`
161. `experimento_174_subpaso_32_puente_decentraland.py`
162. `experimento_175_subpaso_33_ajedrez_tablero14.py`
163. `experimento_176_subpaso_11_shabef_comando_ans.py`
164. `experimento_177_subpaso_12_primera_pista_enter.py`
165. `experimento_178_ejecucion_ordenada.py`
166. `experimento_178_subpaso_13_comando_fase32_ans.py`
167. `experimento_179_rabbits_nest_salph.py`
168. `experimento_179_subpaso_21_aritmetica_yellow_blue.py`
169. `experimento_17_fase0_pura_y_xor.py`
170. `experimento_180_beaufort_vigenere_salph.py`
171. `experimento_180_subpaso_22_curva_eliptica_yellow_blue.py`
172. `experimento_181_camino1_bitcoin_gsmg_carrier.py`
173. `experimento_181_subpaso_23_modulacion_matriz_genesis.py`
174. `experimento_182_camino2_primos_zeroed_out_y_camino3.py`
175. `experimento_182_subpaso_41_faed_dbbi_acoplamiento.py`
176. `experimento_183_carrier_anomaly_system_failure_deep.py`
177. `experimento_183_subpaso_42_residuo24_abba1_receta.py`
178. `experimento_184_finalgrid_inverso_salph.py`
179. `experimento_184_subpaso_43_faed_transposicion_poligrafica.py`
180. `experimento_185_fefefe_42_toe_salph.py`
181. `experimento_185_subpaso_51_cosmic_duality_metadatos_reales.py`
182. `experimento_186_developers_gsmg_ports_anchor.py`
183. `experimento_186_puertos_red_fefefe_13x13.py`
184. `experimento_186_subpaso_52_astronomia_estelar_dualidad.py`
185. `experimento_187_bitcoin_devs_duality.py`
186. `experimento_187_shards_parametros_salph.py`
187. `experimento_187_subpaso_53_dualidad_galactica_receta_final.py`
188. `experimento_188_rabbit_python_firsthint_spies.py`
189. `experimento_189_espias_24celdas_python_conejo.py`
190. `experimento_18_salph_inner.py`
191. `experimento_190_isomorfismo_15_9_zeroout.py`
192. `experimento_191_faed_abba1_104_primes.py`
193. `experimento_192_enter_newline_pipes.py`
194. `experimento_193_neo_passport_date.py`
195. `experimento_194_shabef_anstoo_bitcoin_hash256.py`
196. `experimento_195_discurso_real_arquitecto.py`
197. `experimento_196_dualidad_espiral_rayo_conejo.py`
198. `experimento_197_rabbit_1812bit_adu.py`
199. `experimento_198_arquitecto_precision_shabef_anstoo.py`
200. `experimento_199_h8_involution_transform.py`
201. `experimento_19_puente_64_fefefe_salph.py`
202. `experimento_200_cruce_29_caracteres_cfob_hint.py`
203. `experimento_201_cuatro_ingredientes_valores_reales.py`
204. `experimento_202_nopad_pbkdf2_post_transforms.py`
205. `experimento_203_yinyang_matricial_91_triangulos.py`
206. `experimento_205_yinyang_12_12_oracles.py`
207. `experimento_206_yellowblueprimes_exactos_oraculo.py`
208. `experimento_207_siete_shards_oraculos.py`
209. `experimento_208_ataque_humano_amigos_gsmg.py`
210. `experimento_209_opcion1_dialogo_terminal.py`
211. `experimento_20_ancla64_dbbi_faed_salph.py`
212. `experimento_210_opcion2_mascara_diagonal.py`
213. `experimento_212b_interleave_y_magics.py`
214. `experimento_213_ycul_lucy_inversa_y_2442.py`
215. `experimento_214_cadenas_crudas_y_espaciadas.py`
216. `experimento_215_cfob_inverso_y_fase1.py`
217. `experimento_216_poema_rosas_yellowblue_ycul.py`
218. `experimento_217_fase1_real_y_trifid.py`
219. `experimento_218_chess_sadboard_y_dbbi_zeros.py`
220. `experimento_21_listas_dbbi_faed.py`
221. `experimento_220_vias_A_y_B_dbbi.py`
222. `experimento_222_puerta_1_4_21_y_zeroed_out.py`
223. `experimento_223_salph_mitades_hex.py`
224. `experimento_224_yinyang_zeros_sumlist.py`
225. `experimento_225_abba_mask_y_linux_pipes.py`
226. `experimento_226_aritmetica_91digitos_y_first_hints.py`
227. `experimento_227_shabef_beaufort_y_factores_primos.py`
228. `experimento_228_sadboard_28_triangulo_91_y_faed95.py`
229. `experimento_229_descifrado_dbbi_faed_y_llaves_cruzadas.py`
230. `experimento_22_faed_95x6_y_dbbi_13x7.py`
231. `experimento_23_dbbi_127_del_matrixsumlist.py`
232. `experimento_241_matriz_8x69_y_solver_25.py`
233. `experimento_241_prefix_free_dbbi_solver.py`
234. `experimento_242_faed_9factorial_base9_y_base10.py`
235. `experimento_24_bateria_cierre_total.py`
236. `experimento_25_keyed_checkerboard_salph.py`
237. `experimento_26_layoutA_y_layoutC.py`
238. `experimento_27_13del_bits.py`
239. `experimento_28_youwon_64.py`
240. `experimento_29_salph_inner_nuclear.py`
241. `experimento_300_receta_de_tres.py`
242. `experimento_30_chain_salph_inner.py`
243. `experimento_31_two_stage_salph.py`
244. `experimento_32_matrix_sumlist_operator.py`
245. `experimento_338_plegado_dbbi_m91_cola64.py`
246. `experimento_339_sandwich_shabef_enter_anstoo.py`
247. `experimento_33_oraculos_pequenos.py`
248. `experimento_340_poema1710_colores_primera_pieza.py`
249. `experimento_341_desplegado_dbbi_m91_63tokens.py`
250. `experimento_342_superposicion_genesis_salphaseion.py`
251. `experimento_343_p32_trailing_ley_acumulacion.py`
252. `experimento_344_fusion_agda_cfob_tres_variables_reales.py`
253. `experimento_345_pbkdf2_candados_reales.py`
254. `experimento_346_anatomia_salphaseion_enter_shabef_anstoo.py`
255. `experimento_347_simetria_91_dbbi_m91.py`
256. `experimento_348_faed_point_to_yin_receta_cuarto_ingrediente.py`
257. `experimento_349_toe_invariante104_candados_aes.py`
258. `experimento_34_diff_mod9_zeros.py`
259. `experimento_350_h8_c_del_o_dbbi_83primo.py`
260. `experimento_351_base9_a0_first_or_zero.py`
261. `experimento_352_analisis_comparativo_baules_80bytes.py`
262. `experimento_353_mecanica_del_c_o_ley_frontera.py`
263. `experimento_354_receta_cosmica_oraculo_calibrado.py`
264. `experimento_35_vision_humana_y_emocional.py`
265. `experimento_366_oraculo_billeteras_raw_64bytes.py`
266. `experimento_36_rabbit_hole_holandes.py`
267. `experimento_37_linea_roja.py`
268. `experimento_38_hex_colores_poema.py`
269. `experimento_397_asalto_p32_trailing_fase32_puro.py`
270. `experimento_39_conejo_subgrid_15px.py`
271. `experimento_407_punto1_ajedrez_p32_trailing.py`
272. `experimento_408_punto2_receta_cosmica_integrada.py`
273. `experimento_40_clave_conejo_dbbi_faed.py`
274. `experimento_415_recorrido_celda_f_yinyang_cosmic.py`
275. `experimento_417_yinyang_zero_cosmic.py`
276. `experimento_418_log8446_literal_cosmic.py`
277. `experimento_419_punto3c_before_archi_choice_profundo.py`
278. `experimento_41_permutacion_frecuencias_dbbi_faed.py`
279. `experimento_42_duality_amigo_conjeturas.py`
280. `experimento_43_firsthint_anstoo_thispassword.py`
281. `experimento_44_matrix_alice_mrrobot_salvation.py`
282. `experimento_45_masterhint_taunts_giveaway.py`
283. `experimento_46_union_personas_wederhelft_modulo.py`
284. `experimento_47_matriz_11x11_primos.py`
285. `experimento_48_conejo_invertido_black_rabbit.py`
286. `experimento_49_combinaciones_dbbi_faed_cosmic.py`
287. `experimento_50_address_mitades_14_17.py`
288. `experimento_51_jrk_bgrt_nombres_holandeses.py`
289. `experimento_52_addr1_addr2_halving.py`
290. `experimento_53_xor_addresses_9595.py`
291. `experimento_5_die_88bits.py`
292. `experimento_6a_ataque_a.py`
293. `experimento_6b_ataque_b_y_morse.py`
294. `experimento_74_tres_incognitas_salph_inner.py`
295. `experimento_75_4_vectores_loshu_salphaseion.py`
296. `experimento_76_zeroed_out_todas_opciones.py`
297. `experimento_77_vic_youwon_door.py`
298. `experimento_78_tablero_14_sad_board.py`
299. `experimento_7_yinyang_86.py`
300. `experimento_8_espiral_morse_yinyang.py`
301. `experimento_90_paso1_retorno_de_la_pieza.py`
302. `experimento_91_paso2_yellowblueprimes_numeros.py`
303. `experimento_92_paso3_p32_matrix_doors.py`
304. `experimento_93_paso4_first_hint_command.py`
305. `experimento_94_paso5_rab_tail_digits_abba1.py`
306. `experimento_95_paso6_rab_cosmic_recipe.py`
307. `experimento_96_rab_resto_vigenere.py`
308. `experimento_96_rutaA_salph_inner_hashes.py`
309. `experimento_97_barrido_alineacion.py`
310. `experimento_97_matriz121_bits_bacon_baudot.py`
311. `experimento_98_beamfort_rab.py`
312. `experimento_98_rab_bit_rabbit_stream.py`
313. `experimento_99_rabbit_yinyang_cosmic.py`
314. `experimento_99_straddle_posicion.py`
315. `experimento_9_primos24_morse.py`
316. `experimento_coprimos_colores_ulam.py`
317. `experimento_coprimos_colores_ulam_2b.py`
318. `experimento_integral_3.py`
319. `explorar_puertas_genesis.py`
320. `faed_6bit.py`
321. `frente_a_y_b_oraculos.py`
322. `hashes_directos.py`
323. `llaves_derivadas_salph.py`
324. `nuevas_hipotesis_salph.py`
325. `paso2c_descifrar_witness.py`
326. `permutaciones_salph.py`
327. `probar_candados_base64_real.py`
328. `probar_receta_valores.py`
329. `rab_1812.py`
330. `receta_8k7.py`
331. `receta_byyy.py`
332. `receta_conejo_lucy.py`
333. `receta_cosmic.py`
334. `receta_gsmg.py`
335. `receta_lucy.py`
336. `receta_purple.py`
337. `receta_verificada.py`
338. `reintento_salph_inner.py`
339. `resolver_puente_dbbi.py`
340. `salvation_salph.py`
341. `sha256_blob_self.py`
342. `sha512_poema_hmac.py`
343. `solver_architect_speech_80b.py`
344. `solver_bit_here_reverse_fefefe.py`
345. `solver_cosmic_assembly_grid.py`
346. `solver_cosmic_nuclear_grid.py`
347. `solver_first_hint_last_command.py`
348. `solver_salph_inner_exacto_82_fefefe.py`
349. `solver_salph_inner_ultimate_assault.py`
350. `test_24_primos_dbbi.py`
351. `test_ajedrez_p32_multicriterio.py`
352. `test_ajedrez_p32_oraculo_completo.py`
353. `test_arsenal_candados.py`
354. `test_candidatos_50_90.py`
355. `test_candidatos_5x5_salph.py`
356. `test_candidatos_reales.py`
357. `test_candidatos_yellowblueprimes_exactos.py`
358. `test_chess_vic_oracles.py`
359. `test_claves_canónicas_salphaseion.py`
360. `test_combinaciones_salph.py`
361. `test_cosmic_combinatoria_maestra.py`
362. `test_cosmic_yellowblue_numbers.py`
363. `test_exp431_shabef_beaufort.py`
364. `test_exp432_sandwiches_bimodales.py`
365. `test_exp433_faed_bacon_multioffset.py`
366. `test_exp434_tokens_dbbi_faed.py`
367. `test_exp435_dbbi_target_alignment.py`
368. `test_faed_descifrado_oracles.py`
369. `test_faed_strings_oracles.py`
370. `test_first_hint_last_command.py`
371. `test_jb_clean.py`
372. `test_matrixsumlist_interactions.py`
373. `test_morse_y_salvation.py`
374. `test_oracles_mask_56_35_18_6.py`
375. `test_oracles_user_hypothesis_127.py`
376. `test_part1_vs_combined.py`
377. `test_paso4_fragmentos_oraculos.py`
378. `test_poema_numeros_oraculos.py`
379. `test_polybius_dbbi.py`
380. `test_polybius_keywords.py`
381. `test_primos_2357_dbbi.py`
382. `test_puente_42_y_transposicion.py`
383. `test_salph_ulam.py`
384. `test_secuencias_lexicas.py`
385. `test_thispassword_salph.py`
386. `todos_cifrados.py`
387. `todos_cifrados_p32.py`
388. `zero_out_base64.py`
389. `zero_out_test.py`

### 3.3 Todos los 175 scripts Cripto/AES sin `gsmg_oracle.py`

1. `actualizar_docs_154.py`
2. `actualizar_docs_156.py`
3. `actualizar_docs_157.py`
4. `actualizar_docs_159.py`
5. `actualizar_docs_160.py`
6. `actualizar_docs_162.py`
7. `actualizar_html_362.py`
8. `actualizar_html_exp429.py`
9. `actualizar_html_exp445.py`
10. `actualizar_html_limpieza_y_ventajas.py`
11. `actualizar_libro_128_129.py`
12. `actualizar_libros_exp179_180.py`
13. `actualizar_libros_exp181.py`
14. `actualizar_libros_exp182.py`
15. `actualizar_libros_exp183.py`
16. `actualizar_libros_exp184.py`
17. `actualizar_libros_exp185.py`
18. `actualizar_libros_exp186.py`
19. `actualizar_libros_exp187.py`
20. `actualizar_mapa_343.py`
21. `actualizar_mapa_344.py`
22. `actualizar_mapa_345.py`
23. `actualizar_mapa_347.py`
24. `actualizar_mapa_348.py`
25. `actualizar_mapa_349.py`
26. `actualizar_mapa_350.py`
27. `actualizar_mapa_351.py`
28. `actualizar_mapa_352.py`
29. `actualizar_mapa_353.py`
30. `actualizar_mapa_354.py`
31. `actualizar_mapa_html.py`
32. `actualizar_mapa_punto1.py`
33. `actualizar_mapa_punto2.py`
34. `actualizar_mapa_punto2_cierre.py`
35. `actualizar_mapa_punto4.py`
36. `actualizar_mapa_punto4_cierre.py`
37. `actualizar_mapa_punto4_subpaso42.py`
38. `actualizar_mapa_punto5.py`
39. `actualizar_mapa_punto5_cierre.py`
40. `actualizar_mapa_punto5_subpaso52.py`
41. `actualizar_mapa_relaciones.py`
42. `actualizar_mapa_toe104.py`
43. `actualizar_panorama_128_129.py`
44. `actualizar_panorama_160.py`
45. `actualizar_solution_race_128_129.py`
46. `analisis_geometrico_triangulos_dbbi.py`
47. `append_exp121.py`
48. `append_exp123.py`
49. `auditar_hit_salph.py`
50. `buscar_todos_los_ciphertexts.py`
51. `enriquecer_cards_con_experimentos_y_ventajas.py`
52. `experimento_11_kdf_sha256_y_p32.py`
53. `experimento_122_movida1_asalto_humano_salph.py`
54. `experimento_123_movida2_point_to_yin_salph.py`
55. `experimento_124_nota_b_toe_salph.py`
56. `experimento_125_involucion_h8_frases_terminales.py`
57. `experimento_126_conejo_fefefe_anatomia_salph.py`
58. `experimento_127_mojibake_sustitucion.py`
59. `experimento_127_shabef_anstoo_cadena_canonica.py`
60. `experimento_129_romper_clave15.py`
61. `experimento_12_toe_y_salph_inner.py`
62. `experimento_130_calibrar_columnas.py`
63. `experimento_131_15_incognitas.py`
64. `experimento_132_vigenere_15.py`
65. `experimento_133_diccionario.py`
66. `experimento_136_estimador.py`
67. `experimento_137_chicuadrado.py`
68. `experimento_139_cribdrag.py`
69. `experimento_13_salph_p32_directo.py`
70. `experimento_140_desde_mejor.py`
71. `experimento_141_basin_hopping.py`
72. `experimento_142_rapido_nl.py`
73. `experimento_143_modelo_autor.py`
74. `experimento_144_cribdrag_biyeccion.py`
75. `experimento_14_dbbi_lista_13.py`
76. `experimento_154_dos_piezas_salph_inner.py`
77. `experimento_231_salchicha_vicyouwon.py`
78. `experimento_232_grid8x8_tail64_lecturas.py`
79. `experimento_234_faed_espiral_y_dbbi_sumlist.py`
80. `experimento_236_oracles_tail_abba1.py`
81. `experimento_238_bigint_base9_exhaustivo.py`
82. `experimento_239_vic_checkerboard_y_diff_fwd.py`
83. `experimento_304_cosmic_oraculo_racha.py`
84. `experimento_305_dbbi24_vs_faed24.py`
85. `experimento_306_yinyang_desde_el_tablero.py`
86. `experimento_308_yinyang_como_palabra.py`
87. `experimento_319b_zeroed_out_contra_candados.py`
88. `experimento_320_matrixsumlist_formas.py`
89. `experimento_321_yinyang_es_fase_oraculo_no_texto.py`
90. `experimento_322_relanzamiento_oraculo_no_texto.py`
91. `experimento_323_barrido_de_operaciones.py`
92. `experimento_323b_operaciones_x_valores.py`
93. `experimento_324_taunt_como_indices.py`
94. `experimento_325_yellow_has_a_number.py`
95. `experimento_329_nido_como_dato.py`
96. `experimento_330_nido_primos_y_ceros.py`
97. `experimento_330_pbkdf2_espacio_completo.py`
98. `experimento_331_libro_metadatos_correctos.py`
99. `experimento_332_idea2_colores_estelares.py`
100. `experimento_333_idea3_resistencias_tablero.py`
101. `experimento_334_idea4_zeroed_receta.py`
102. `experimento_335_idea5_siete_por_veintitres.py`
103. `experimento_336_idea1_bip39.py`
104. `experimento_355_reparacion_dbbi_transcripcion_y_oraculo.py`
105. `experimento_356_tail64_reversa_y_prime_basics.py`
106. `experimento_357_faed_yinyang_reversa_y_receta.py`
107. `experimento_358_dfs_ceros_tail64.py`
108. `experimento_359_faed_topologia_yinyang.py`
109. `experimento_360_sandwich_salphaseion.py`
110. `experimento_362_receta_cosmica_maestra.py`
111. `experimento_363_recuperacion_mensaje_dbbi.py`
112. `experimento_364_faed_zeroed_out_forense.py`
113. `experimento_365_asalto_kdf_salph_inner_exacto.py`
114. `experimento_369_fase32_forense.py`
115. `experimento_373_analisis_29_cfob_hint.py`
116. `experimento_374_puente_youwon_desk.py`
117. `experimento_375_terminal_desk_session_log.py`
118. `experimento_376_bloque1539_transcripcion.py`
119. `experimento_377_receta_cosmica_before_choice.py`
120. `experimento_378_faed_vic_436_tokens.py`
121. `experimento_381_tableros_mnemonicos_faed.py`
122. `experimento_382_ruta1_2019_p32_trailing.py`
123. `experimento_383_receta_cosmica_sha256_hex_ley_de_apertura.py`
124. `experimento_402_dbbi_exacto.py`
125. `experimento_54_combinacion_dos_addresses.py`
126. `experimento_55_cosmic_recipe_addresses.py`
127. `experimento_56_neo_passport_betterhalf.py`
128. `experimento_57_lucy_pareja_salph.py`
129. `experimento_58_anstoo_doble_shabef.py`
130. `experimento_59_retest_con_b64decode.py`
131. `experimento_60_analisis_profundo_anstoo.py`
132. `experimento_61_combinaciones_firsthint_lastcmd.py`
133. `experimento_62_trinity_thispassword_numeros.py`
134. `experimento_63_purple_pill_lucy_psychedelic.py`
135. `experimento_64_psicodelia_y_receta_cosmic.py`
136. `experimento_65_cosmic_duality_book_isbn.py`
137. `experimento_66_canciones_orwell_filenames.py`
138. `experimento_67_compuertas_binarias_11x11.py`
139. `experimento_68_bella_mascotas_amigos.py`
140. `experimento_69_espirales_11x11_matriz.py`
141. `experimento_70_yellowblueprimes_exacto.py`
142. `experimento_71_lucy_apellidos_faed_hex.py`
143. `experimento_72_duck_rabbit_ilusion.py`
144. `experimento_73_rotacion_matriz_pato.py`
145. `experimento_81_frente1_salph_inner_profundo.py`
146. `experimento_82_frente2_p32_trailing_profundo.py`
147. `experimento_83_frente3_cosmic_humano.py`
148. `experimento_84_amigos_gsmg_helpusbuild.py`
149. `experimento_85_4_angulos_tecnicos_profundos.py`
150. `experimento_86_mecanismo1_typos_discurso.py`
151. `experimento_87_mecanismo2_zion_gsmg_familia.py`
152. `experimento_88_mecanismo3_xor_hmac_inversiones.py`
153. `experimento_89_mecanismo4_matriz_primos_bacon_baudot.py`
154. `guardar_cosmic_1327.py`
155. `inspeccionar_cosmic.py`
156. `inspeccionar_partes_salph.py`
157. `inspect_hit.py`
158. `leer_pt32.py`
159. `leer_pt_phase32_completo.py`
160. `opcion2b_halfhalf.py`
161. `paso1_xor_master_key.py`
162. `rectificar_html_y_documentos_real_421.py`
163. `repaso_integral_todas_las_fases.py`
164. `test_auditoria_candados_rapida.py`
165. `test_chain4_decrypt.py`
166. `test_decodificacion_b64.py`
167. `test_evp_cosmic.py`
168. `test_exact_issue69_key.py`
169. `test_inner_blob.py`
170. `test_issue108_salphaseion.py`
171. `test_issue82_tokens.py`
172. `test_master_xor_decrypt.py`
173. `test_oracles_exp237.py`
174. `test_p32_direct.py`
175. `verificar_teoria_visual.py`

### 3.4 Referencia: Los 37 scripts que YA usan `gsmg_oracle.py` / `racha_imprimible`

1. `actualizar_html_exp436_438.py`
2. `actualizar_html_exp439_440.py`
3. `actualizar_html_exp441_442.py`
4. `actualizar_html_exp443_444.py`
5. `analisis_ajedrez_p32_tablero14.py`
6. `analisis_esteganografia_salphaseion.py`
7. `audit_blowfish_y_toe_v8.py`
8. `audit_hallazgos_readme_comunidad.py`
9. `audit_walkthrough_coords_and_yourself.py`
10. `gsmg_oracle.py`
11. `re_audit_v7_oracle_completo.py`
12. `test_exp436_dbbi_zeroout_sin_poda_ascii.py`
13. `test_exp437_shabef_double_triple_hashthetext.py`
14. `test_exp438_salph_inner_exact_variations.py`
15. `test_exp439_determinista_youwon_m91_candados.py`
16. `test_exp440_matriz_hashthetext_estricta.py`
17. `test_exp443_propuesta_a_p32_tablero14_fen_acumulacion.py`
18. `test_exp444_cosmic_duality_toc_essay_names.py`
19. `test_exp446_movimiento2_dbbi_faed.py`
20. `test_exp447_movimiento3_p32_trailing.py`
21. `test_exp448_triangulo_dbbi_colores.py`
22. `test_exp449_poda_bidireccional_del_zero.py`
23. `test_exp450_sadboard14_vic.py`
24. `test_exp451_ruta1_p32_ajedrez_compuesto.py`
25. `test_exp452_ruta2_dbbi_faed_transposicion.py`
26. `test_exp453_cosmic_unity_of_opposites.py`
27. `test_exp454_cosmic_texto_y_escher.py`
28. `test_exp455_full_corpus_cosmic.py`
29. `test_exp456_yinyang_polarity.py`
30. `test_exp457_ruta2_seeds_and_sigmoid.py`
31. `test_exp458_ruta1_deep_vic_fen.py`
32. `test_exp459_mesa_de_cartas_pruebas_abc.py`
33. `test_exp459_rapido.py`
34. `test_exp461_6_ejes_minuciosos.py`
35. `test_exp462_rejilla_sopa_14x14.py`
36. `test_exp463_matriz_operador_y_nido_70x70.py`
37. `test_exp464_inversion_bidireccional_y_opciones.py`
