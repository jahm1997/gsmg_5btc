with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    html = f.read()

entry = """
<div class="exp-card" id="exp445">
  <div class="exp-header">
    <span class="exp-num">EXP 445</span>
    <span class="exp-date">2026-11-12</span>
    <span class="exp-title">Movimiento 1: Auditoría Forense de Cosmic Duality, Cierre de Cadenas (Issue #108, #82, #109) y Estado On-Chain 5 BTC</span>
    <span class="badge-negativo">AUDITORÍA / BREAKTHROUGH</span>
  </div>
  <div class="exp-body">
    <p><strong>Hipótesis:</strong> Extraer el texto interior de <em>Cosmic Duality</em> y contrastar los datos contra los repositorios forenses oficiales (<code>puzzlehunt/gsmgio-5btc-puzzle</code>) para verificar si el bloque de 1327 bytes de <code>ct_cosmic.txt</code> y el bloque de 79 bytes de <code>SalPhaseIon</code> tienen solución canónica.</p>
    <p><strong>Resultados Criptográficos y de Red:</strong></p>
    <ul>
      <li><strong>Desencriptación reproducible de 1327 bytes (Issue #82):</strong> La llave XOR de 7 tokens (<code>matrixsumlist</code>, <code>enter</code>, <code>lastwordsbeforearchichoice</code>, <code>thispassword</code>, <code>matrixsumlist</code>, <code>yourlastcommand</code>, <code>secondanswer</code>) produce exactamente la Master XOR Key <code>a795de11...</code>. Con OpenSSL AES-256-CBC, desencripta <code>ct_cosmic.txt</code> al bloque exacto de 1327 bytes con SHA-256 <code>4f7a1e4efe4bf6c5581e32505c019657cb7b030e90232d33f011aca6a5e9c081</code>.</li>
      <li><strong>El typo histórico de SalPhaseIon resuelto (Issue #108):</strong> El blob pequeño de SalPhaseIon tenía dos caracteres base64 corruptos en la web (pos 18 'R'->'J', pos 51 'k'->'s'). Corregido, desencripta con la concatenación de 5 tokens a 79 bytes, revelando la clave WIF K_C1 (<code>5K2byJMss...</code>) y el prefijo de contraseña E_C (<code>38d4f4c9...</code>).</li>
      <li><strong>Clarificación definitiva de @Naddiseo (Issue #109, Agosto 2026):</strong> La teoría de "Half y Better Half" (matriz 103x103 a base-38) fue catalogada como una alucinación/distracción generada por IA. <em>Cosmic Duality</em> debe desencriptar a <strong>texto en inglés plano</strong>, no a material de clave binaria. Las únicas dos direcciones reales del puzzle son <code>1GSMG1JC...</code> (1.256 BTC) y <code>17ucy1K9...</code> (3.750 BTC).</li>
      <li><strong>Saldo On-Chain Verificado:</strong> Los 5.007 BTC siguen intactos en la cadena de bloques distribuidos entre <code>1GSMG1JC...</code> y <code>17ucy1K9...</code> tras la división del Halving de Abril 2024 (TXID <code>88cdb3cdca12b471551b1b26188508a14ca5fd8a415223ffb7c190381c9b9df3</code>).</li>
    </ul>
    <p><strong>Conclusión Estricta:</strong> La cadena matemática hasta <code>chain4</code> y el blob de 1327 bytes está 100% verificada, pero la apertura en texto plano inglés de Cosmic Duality y la derivación de la clave privada final siguen formalmente abiertas a nivel mundial.</p>
  </div>
</div>
"""

if 'id="exp445"' not in html:
    idx = html.rfind('</div>')
    if idx != -1:
        new_html = html[:idx] + entry + html[idx:]
        with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
            f.write(new_html)
        print('Agregado Exp 445 con exito a MAPA_GSMG.html!')
    else:
        print('No se encontro punto de insercion')
else:
    print('Exp 445 ya existia')

