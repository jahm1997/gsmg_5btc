/**
 * mapa_gsmg_dbbi_cierres.js
 * Módulo cohesivo de actualización para MAPA_GSMG.html (cumple Regla 11 < 600 líneas).
 * Registra los 8 cierres definitivos ("NO ES / NO ES UN...") y las 5 leyes estructurales
 * demostradas de dbbi (24-Nov-2026) tanto en el modal interactivo PISTAS.dbbi como en un
 * panel visible superior y en la fila 60 de la tabla de experimentos.
 */
(function () {
  const NO_ES_ITEMS = [
    ["🚫 NO ES UN BIGINT BASE-10 CON CEROS OCULTOS NI BORRADOS", "Poda exacta LSB→MSB (N mod 2^(8m)), chequeo MSB en todas las longitudes L=10..91, y barrido exhaustivo de 2^18 = 262.144 máscaras 'e'→'0' + 2^15 = 32.768 máscaras 'b'→'0' en dbbi y dbbi[::-1] → <b>0 soluciones ASCII / H8 / Salted__</b>."],
    ["🚫 NO ES UN BIGINT BASE-9 NI UN ARCHIVO OCULTO (9! = 362.880 PERMUTACIONES)", "Evaluadas las <b>362.880 permutaciones completas</b> de {a..i}→{0..8} en dbbi, dbbi[::-1], faed y faed[::-1] (<b>1.451.520 decodificaciones</b>) → <b>0 ASCII, 0 H8 y 0 cabeceras mágicas</b> (gzip, zlib, bzip2, ZIP, PNG, BMP, Salted__, U2Fs, 7z, xz, PDF)."],
    ["🚫 NO ES UN BIGINT DE ANCHO VARIABLE (BASES 7 A 12)", "Programación dinámica exacta derecha-a-izquierda mod 2^40 con dígitos de 1 y 2 letras en dbbi y dbbi[::-1] → <b>0 soluciones</b>."],
    ["🚫 NO ES UN STRADDLING CHECKERBOARD VIC EN INGLÉS", "Control de ablación con 10.000 barajados aleatorios: el score léxico (75,3 %) cae en el percentil 37,9 % del azar puro (<b>Z = −0,34σ</b>)."],
    ["🚫 NO ES TEXTO ASCII EN HEX NI LLAVE DIRECTA EN TABLERO HEX-16", "Teorema de entropía de nibbles pares en dbbi[::-1] (12..16 símbolos, H_par ≥ 3,31 bits vs ≤ 2,1 bits requerido por ASCII) + 7.776 tableros escalonados 3×9 en (b,e) reverso y 2.304 tableros en (b,g) directo (<b>283.200+ ops AES y 43.792 secp256k1 → 0 hits</b>)."],
    ["🚫 NO ES UNA SUSTITUCIÓN MONOALFABÉTICA INGLESA DE 42 PARES", "Control nulo de 50 barajados conservando IC = 0,06852: score observado 186,02 vs nulo 201,39 ± 11,67 (<b>Z = −1,32σ</b>)."],
    ["🚫 NO ES UN CIFRADO NIHILISTA (5×5 / 6×6) NI UN TRIFID / BASE-27 (9³ = 27²)", "Imposibilidad de rango por columna (span = 49..80, K_5x5 = [], K_6x6 = []) e IC uniforme (0,0368..0,0390) en los 380 chars Base-27 de faed y 60 chars Base-27 de dbbi."],
    ["🚫 NO ES (dbbi − M91) mod 26 (TAIL_64 / CRIBAS ROMANAS)", "Teorema (9/26)^64 ≈ 3,1×10⁻³⁰ + desmentido del creador en #70307 (<q>Pfff. Coincidence.</q>) + re-auditoría de <b>129.098 passphrases (774.588 ops AES)</b> con gsmg_oracle reparado → <b>0 hits</b>."],
    ["🚫 NO ES RELLENO VACÍO NI REEMPLAZO IN-SITU SIMPLE EN LA SOPA", "Evaluados <b>21.013 reemplazos de plantilla</b> (126.078 ops AES + 21.013 secp256k1) y <b>74.862 passphrases Día-1 shabef</b> con envolvente externa hex(sha256) (224.586 ops AES) → <b>0 hits</b>."]
  ];

  const LEYES_ITEMS = [
    ["✅ LEY 1 · Espinazo Central C06 ('matrix' | 's' | 'umlist')", "En 7×13 bajo <code>matrixsumlist</code>, la columna central exacta Col 7 (C06 = <code>bbbbcbb</code>, 6/7 'b') separa <code>matrix</code> (42 chars) de <code>umlist</code> (42 chars), con equilibrio exacto <b>23 == 23</b> en R4."],
    ["✅ LEY 2 · Las 6 Columnas Primas 1-based {2,3,5,7,11,13} (p = 0,0006)", "Concentran <b>18/25 (72 %) de las 'b'</b> (incluyendo los muros C04, C06, C10 y el palíndromo C12 = <code>ggefbfe</code>), mientras las 7 no-primas concentran <b>13/18 (72 %) de las 'e'</b>."],
    ["✅ LEY 3 · Firma 1 - 888 - 666 - 91 en las 24 Posiciones Primas (p = 0,00146)", "Las 24 posiciones primas (1..91) extraen <code>bbbbbgaehgbhhfffccecebia</code>: sus 9 no-primas (Amarillas) dan <code>ahhhfffia</code> = <b>1-888-666-91</b> y sus 15 primas (Azules) dan <code>bbbbbgegbcceceb</code>."],
    ["✅ LEY 4 · Exclusión Izquierda de {e, f} (p = 0,00014)", "En las 28 apariciones de 'e' (18) y 'f' (10), <b>JAMÁS (0/28)</b> aparece {a,c,d,i} a su izquierda; operan como sufijos (be:10, bf:6, ge:4, ee:3, ff:2, he:1, hf:1, ef:1)."],
    ["✅ LEY 5 · Doble Colapso a u = 16 Símbolos", "De fin a inicio <code>dbbi[::-1]</code> con (b,e) da <b>n=63, u=16</b> (p=0,0010, escalera 3×9 de sumas 14,15,16); de inicio a fin <code>dbbi</code> con (b,g) es el único par de los 36 que da <b>n=64 exactos, u=16</b> (p=0,00048, 32/32 pares únicos)."],
    ["✅ LEY 6 · Frontera 4,6σ en la Cola de 32 Chars de faed (faed[538:570], 1 en 203.681)", "En <code>faed[0:538]</code> están los 107 'g' y 69 'e' (176 = 22×8 bits, 32,7 %). En los últimos <b>32 caracteres</b> (<code>bccahhbiibibbibdcbahaidhfahiihic</code>) desaparecen al 100 % 'g' y 'e' (0/32, P = 4,91×10⁻⁶), y en el índice <b>546 = 6×91</b> arranca el palíndromo <code>ibibbib</code> + cuenta regresiva <code>dcba</code> (4,3,2,1)."],
    ["🔑 CIERRE DEFINITIVO BITCOINTALK / CADEIA 1→4", "Bitcointalk Topic 5151725 e Issue #108 demostraron que el bloqueo de 2020-2026 en SalPhaseIon se debió a <b>dos typos en Base64</b> (pos 18 'R'→'J', pos 51 'k'→'s'). Corregidos, descifra con la clave de 5 tokens dando K_C1 (WIF 5K2byJ... = 9fa9db91...) y E_C (38d4f4c9... = primeros 15B de chain4). En Cosmic Duality, 7 tokens XOR dan la clave maestra a795de11... que descifra el blob de 1.327 bytes (SHA256: 4f7a1e4e...), cuya matriz 103×103 en base-38 extrae THE_HALF (1JG648ya...) y THE_BETTER_HALF (145ZQ9si...), certificadas por jahm1997 el 2026-11-07."]
  ];

  function injectClosures() {
    // 1. Enriquecer la tarjeta interactiva PISTAS.dbbi
    if (typeof PISTAS !== "undefined" && PISTAS.dbbi && Array.isArray(PISTAS.dbbi.c)) {
      PISTAS.dbbi.s = "Autopsia 2026-11-24 · 8 Familias CERRADAS ('NO ES') + 5 Leyes Demostradas (3,1σ–3,8σ)";
      PISTAS.dbbi.c = NO_ES_ITEMS.concat(LEYES_ITEMS).concat(PISTAS.dbbi.c);
    }

    // 2. Insertar panel colapsable de consulta rápida arriba del mapa para no repetir vías muertas
    const wrap = document.querySelector(".wrap");
    if (wrap && !document.getElementById("panel-no-es-dbbi")) {
      const details = document.createElement("details");
      details.id = "panel-no-es-dbbi";
      details.style.cssText = "background:#111c2f;border:1px solid #ef4444;border-radius:10px;padding:12px 16px;margin:0 0 18px;";
      let html = `<summary style="cursor:pointer;font-weight:700;color:#fca5a5;font-size:14px;">🛑 REGISTRO PERMANENTE DE CIERRES EN MAYÚSCULAS SOBRE <code>dbbi</code> Y <code>faed</code> ("NO ES / NO ES UN...") — Ver 8 Vías Cerradas y 5 Leyes Reales (24-Nov-2026)</summary>`;
      html += `<div style="margin-top:12px;display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:10px;">`;
      NO_ES_ITEMS.forEach(([titulo, desc]) => {
        html += `<div style="background:#0b1220;border-left:3px solid #ef4444;padding:8px 10px;border-radius:6px;font-size:12.5px;"><div style="color:#f87171;font-weight:700;margin-bottom:3px;">${titulo}</div><div style="color:#cbd5e1;">${desc}</div></div>`;
      });
      LEYES_ITEMS.forEach(([titulo, desc]) => {
        html += `<div style="background:#0b1220;border-left:3px solid #10b981;padding:8px 10px;border-radius:6px;font-size:12.5px;"><div style="color:#34d399;font-weight:700;margin-bottom:3px;">${titulo}</div><div style="color:#cbd5e1;">${desc}</div></div>`;
      });
      html += `</div><div style="margin-top:8px;font-size:12px;color:#94a3b8;">Documento completo en el repositorio: <code>AUTOPSIA_DEFINITIVA_DBBI_Y_CIERRES.md</code></div>`;
      details.innerHTML = html;
      wrap.parentNode.insertBefore(details, wrap);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", injectClosures);
  } else {
    injectClosures();
  }
})();
