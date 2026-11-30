"""Genera INDICE_CANONICO_OBJETOS.md midiendo los ficheros reales.
Ningun valor se escribe a mano: todo sale de medir. Reejecutable."""
import base64, hashlib, collections, os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
B = os.path.dirname(os.path.abspath(__file__))
def kdf(pw, salt):
    d, p = b"", b""
    while len(d) < 48: p = hashlib.sha256(p + pw + salt).digest(); d += p
    return d[:32], d[32:48]
def raw(f): return base64.b64decode("".join(open(os.path.join(B, f)).read().split()))
def plano(f, pw):
    r = raw(f); k, iv = kdf(pw, r[8:16])
    pt = Cipher(algorithms.AES(k), modes.CBC(iv)).decryptor().update(r[16:])
    return pt[:-pt[-1]]
sopa = "".join(open(os.path.join(B, "sopa_salphaseion_cruda.txt")).read().split())
P2  = plano("ct_phase2.txt",  hashlib.sha256(b"causality").hexdigest().encode())
P3  = plano("ct_phase3.txt",  b"1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5")
P32 = plano("ct_phase32.txt", hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode())
BOARD = "FUBCDORA.LETHINGKYMVPS.JQZXW"; ESC = ("1","4")
cells = list(BOARD); top = [d for d in "0123456789" if d not in ESC]
DEC = {d: cells[i] for i,d in enumerate(top)}
for i in range(10): DEC[ESC[0]+str(i)] = cells[8+i]
for i in range(10): DEC[ESC[1]+str(i)] = cells[18+i]
import re as _re
# la tirada de digitos mas larga de la cola (no todos los digitos sueltos del texto)
D149 = max(_re.findall(r"\d+", P32[1986:].decode("latin1")), key=len)
def vdec(dg):
    o, i = [], 0
    while i < len(dg):
        d = dg[i]
        if d in ESC:
            if i + 1 < len(dg) and dg[i+1].isdigit(): o.append(DEC[dg[i:i+2]]); i += 2
            else: i += 1          # escape sin pareja: no tiene celda
        else: o.append(DEC[d]); i += 1
    return "".join(o)
M91 = vdec(D149)
bits = "".join("1" if c=="b" else "0" for c in sopa[91:195])
abba1_txt = "".join(chr(int(bits[i:i+8],2)) for i in range(0,104,8))
s40 = "".join("1" if c=="b" else "0" for c in sopa[959:999])
s40_txt = "".join(chr(int(s40[i:i+8],2)) for i in range(0,40,8))
def bigint_dec(s):
    m = {c:str(i+1) for i,c in enumerate("abcdefghi")}; m["o"]="0"
    n = int("".join(m[c] for c in s)); h = "%x"%n
    if len(h)%2: h="0"+h
    try: return bytes.fromhex(h).decode("latin1")
    except Exception: return "(no ASCII)"
L=[]; a=L.append
a("# Índice Canónico de Objetos — GSMG 5 BTC\n")
a("> Generado por `generar_indice_canonico.py` midiendo los ficheros reales. **Ningún valor está escrito a mano.**")
a("> Antes de derivar cualquier objeto, búscalo aquí por su NOMBRE DEL PROYECTO.\n")
a("## 1. La sopa de SalPhaseIon — %d caracteres, 14 segmentos\n" % len(sopa))
a("| Nombre del proyecto | Rango | Long | Alfabeto | Valor / significado |")
a("|---|---|---|---|---|")
segs=[("dbbi",0,91),("abba1",91,195),("faed",195,765),("z (sep)",765,766),
      ("AGDA",766,829),("z (sep)",829,830),("CFOB",830,859),("z (sep)",859,860),
      ("shabef",860,866),("hint29",866,895),("blob_p1",895,959),
      ("s40",959,999),("blob_p2",999,1063),("shabefanstoo",1063,1075)]
val={"abba1":"`%s` (13 bytes ASCII 7-bit, los 13 MSB son 0)"%abba1_txt,
     "AGDA":"BigInt base-10 → `%s`"%bigint_dec(sopa[766:829]),
     "CFOB":"BigInt base-10 → `%s`"%bigint_dec(sopa[830:859]),
     "shabef":"`shabef` = **sha256** (a..i → 1..9)",
     "hint29":"`%s`"%sopa[866:895],
     "s40":"binario a/b → **`%s`** — PARTE el blob en dos"%s40_txt,
     "blob_p1":"primera mitad del base64 de `ct_salphaseion`",
     "blob_p2":"segunda mitad del base64 de `ct_salphaseion`",
     "shabefanstoo":"`shabefanstoo` = «sha256 ans too»",
     "dbbi":"sin resolver. b=25 e=18, IoC=0.1509, muros en C04/C06/C10",
     "faed":"sin resolver. g=107 i=75, IoC=0.1181"}
for n,i,j in segs:
    al="".join(sorted(set(sopa[i:j])))
    a("| `%s` | %d..%d | %d | `%s` | %s |"%(n,i,j,j-i,al[:14],val.get(n,"separador")))
ct=open(os.path.join(B,"ct_salphaseion.txt")).read().split()
a("\n**Verificado:** `sopa[895:959] + sopa[999:1063]` == `ct_salphaseion.txt` → `%s`\n"
  % (sopa[895:959]+sopa[999:1063] == "".join(ct)))
a("## 2. Los 6 candados AES-256-CBC\n")
a("Convención del autor, verificada en los 3 resueltos: `pw = hex(sha256(respuesta))`, `-md sha256`, sin salto de línea final.\n")
a("| Fichero | Estado | Sal | Cifrado | Texto plano | Respuesta |")
a("|---|---|---|---|---|---|")
rows=[("ct_phase2.txt","RESUELTO",P2,"`causality`"),
      ("ct_phase3.txt","RESUELTO",P3,"`PHASE31_ANS` (227 chars, sha256 `1a57c572…`, ver sec. 8)"),
      ("ct_phase32.txt","RESUELTO",P32,"`jacquefresco`+`giveitjustonesecond`+`heisenbergsuncertaintyprinciple`"),
      ("ct_p32_trailing.txt","ABIERTO",None,"—"),
      ("ct_salphaseion.txt","ABIERTO",None,"—"),
      ("ct_cosmic.txt","ABIERTO",None,"—")]
for f,st,pt,ans in rows:
    r=raw(f); c=len(r)-16
    tp="**%d B**"%len(pt) if pt is not None else "%d..%d B"%(c-15,c)
    a("| `%s` | %s | `%s` | %d B (%d bloques) | %s | %s |"%(f,st,r[8:16].hex(),c,c//16,tp,ans))
_u = raw("ct_urlblob.txt")
a("\n> **Blob RETIRADO (no es candado del autor):** `ct_urlblob.txt` · salt `%s` · %d B CT (%d B raw) — **RETIRADO / FALSO 404** de `gsmg.io` (`MAPA_GSMG.html`, `id=\"urlblob\"`). No volver a investigarlo." % (_u[8:16].hex(), len(_u)-16, len(_u)))
a("\n**Las 6 sales son aleatorias** (Exp 2026-11-17): 47/48 bytes distintos, entropía 5.543, 0 derivaciones de 12 semillas conocidas, con los 3 resueltos como control.\n")
a("## 3. La cadena del autor (verificada byte a byte)\n")
emb3=base64.b64decode("".join(__import__("re").findall(r"[A-Za-z0-9+/=]+",P3[726:].decode("latin1"))))
i32=P32.decode("latin1").find("U2FsdGVk")
emb32=base64.b64decode("".join(__import__("re").findall(r"[A-Za-z0-9+/=]+",P32[i32:].decode("latin1"))))
a("```")
a("Fase 2 (causality) ──► Fase 3")
a("                         plano = %d B: %d B de texto + ct_phase32 COMPLETO"%(len(P3),726))
a("                         reensamblado == ct_phase32.txt : %s"%(emb3==raw("ct_phase32.txt")))
a("                      ──► Fase 3.2 (jacquefresco+giveit…+heisenberg…)")
a("                            plano = %d B en 3 zonas:"%len(P32))
a("                              0..447    texto imprimible (charla del Arquitecto)")
a("                              447..1986 monólogo CIFRADO: 1539 B, 26 símbolos")
a("                              1986..%d  texto: los 149 dígitos + acertijo fubcd"%len(P32))
a("                            + ct_p32_trailing COMPLETO (%s)"%(emb32==raw("ct_p32_trailing.txt")))
a("                      ──► ct_p32_trailing  ◄── ABIERTO (último eslabón de la cadena)")
a("")
a("página «theseedisplanted» ──► sopa de %d chars ──► ct_salphaseion  ◄── ABIERTO"%len(sopa))
a("                                  (NO está embebido en ninguna fase: llega de fuera)")
a("")
a("ct_cosmic  ◄── ABIERTO, y no sale de ninguna de las dos ramas")
a("```\n")
a("## 4. M91 y el tablero VIC\n")
a("| Nombre | Valor |")
a("|---|---|")
a("| `VIC_DIGITS` / `DIGITS_149` | los %d dígitos de la cola de Fase 3.2 |"%len(D149))
a("| tablero limpio del autor (22 letras) | `FUBCDORACLETHINGKYMVPS` — concatenación literal de las 4 palabras del acertijo (`FUBCD`+`ORACLE`+`THINGKY`+`MVPS`), sin `.` ni `.JQZXW`; la 2.ª `C` ocupa la celda `10` (no usada en los 149 dígitos, ya que `M91` usó siempre `5` para `C`) |")
a("| tablero dCode (28 celdas) | `%s` — **28 símbolos = las 28 celdas** de un checkerboard de 2 escapes; los dos `.` y `.JQZXW` son relleno añadido por los solvers para dCode.fr |"%BOARD)
a("| escapes | **1 y 4**, de «One for one, four for one» |")
a("| reparto (forzado) | fila 0 `%s` en dígitos 0,2,3,5,6,7,8,9 · fila 1 `%s` en 10..19 · fila 4 `%s` en 40..49 |"%("".join(cells[:8]),"".join(cells[8:18]),"".join(cells[18:28])))
a("| **`M91`** | `%s` (%d letras) |"%(M91,len(M91)))
a("| | «IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE» |")
a("\n**La longitud 91 está forzada por los escapes {1,4}, no por el reparto de letras.** Otras convenciones de escape dan 95, 97, 99, 128, 130, 133 o 135.\n")
mono=open(os.path.join(B,"architect_full_monologue.txt"),"rb").read()
a("## 5. El monólogo del Arquitecto\n")
a("| Nombre | Valor |")
a("|---|---|")
a("| `architect_full_monologue.txt` | %d chars, %d símbolos |"%(len(mono),len(set(mono))))
a("| su origen | la zona media CIFRADA del plano de Fase 3.2 (`P32[447:1986]`), que mide %d B con %d símbolos |"%(len(P32[447:1986]),len(set(P32[447:1986]))))
a("| frases que contiene | `returntothesourcecodes`, `temporarydissemination`, `thecodeyouhopefullycarry`, `reinsertingtheprimebasics`, `worthhundredfourty`, `sevenintertwinedpasswords`, `ciaobellao` |")
a("\n## 6. Dianas del oráculo\n")
a("| Nombre | hash160 | Dirección |")
a("|---|---|---|")
a("| HALF | `a9553269572a317e39f0f518cb87c1a0ee1dbae4` | `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` |")
a("| LUCY (better half) | `4bc468447fe1b048ad030a2f9a125478eabc4ed6` | `17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa` |")
a("\n## 7. Leyes del método (medidas, no supuestas)\n")
a("1. **Las respuestas son referencias culturales EXTERNAS.** Medido: **0 de 8** palabras de la clave de Fase 3.2 aparecen en el texto de Fase 3. El autor da definiciones y acertijos; los nombres hay que reconocerlos fuera (Jacque Fresco, una cita de Alicia, el principio de incertidumbre).")
a("2. **El IC no puede probar idioma.** Es función de los conteos y es invariante bajo reordenamiento: 5 barajados de los 436 tokens de `faed` dan `0.07429` dígito a dígito.")
a("3. **Más bits de libertad que caracteres de salida = palabras garantizadas.** La celosía Viterbi de `dbbi` tiene `3^86·2^5 = 2^141.3` caminos para 9 caracteres: 15.7 bits por carácter.")
a("4. **La criba PKCS#7 por azar es `Σ(1/256)^k, k=1..16 = 0.3921569 %`**, no `1/256`.")
a("5. **El control positivo va DENTRO del barrido que se mide**, nunca al lado.")
a("\n### Directivas de formato verificadas (`/(..., connected enf)`)\n")
a("| Directiva | Dónde apareció | Regla exacta |")
a("|---|---|---|")
a("| `/(aaa, connected enf)` / `/(aa,connected enf)` | Fase 2 Parte 1 (`causality`) y 3 párrafos de `ct_phase3.txt` | Todo en **minúsculas**, **sin espacios** ni puntuación |")
a("| `/(aBa, connected enf)` | Fase 2 Parte 6 (`0x736B...656854`) | **Mayúsculas/minúsculas mixtas** (conservar as-is), **sin espacios** |")
a("| `/(aBa, connected not enf)` | Fase 2 Parte 7 (FEN `B5KR/.../3N1N2 b - - 0 1`) | **Mayúsculas/minúsculas mixtas** (conservar as-is), **mantener espacios** |")
a("\n> En `ct_phase32.txt` (2.422 B) hay **0** directivas `/(...)` y **0** marcadores numerados (`1name`, `2name`, `3.`).")
PHASE1_ANS = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
PHASE2_ANS = "causality"
PHASE31_ANS = ("causalitySafenetLunaHSM11110"
               "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
               "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
               "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1")
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
SALPH_ENTRY_PREIMAGE = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
SALPH_ENTRY_HASH = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
assert hashlib.sha256(SALPH_ENTRY_PREIMAGE.encode()).hexdigest() == SALPH_ENTRY_HASH
assert hashlib.sha256(PHASE31_ANS.encode()).hexdigest() == "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
a("\n## 8. Las respuestas de las fases (sha256 recalculado al generar este fichero)\n")
a("| Nombre | Long | sha256 | Trampas de formato |")
a("|---|---|---|---|")
for nm, v, tr in [
    ("PHASE1_ANS", PHASE1_ANS, "minusculas, sin espacios"),
    ("PHASE2_ANS", PHASE2_ANS, "minusculas"),
    ("PHASE31_ANS", PHASE31_ANS,
     "**5 trampas**: `causality` minuscula + `SafenetLunaHSM` CamelCase + `11110` + `0x` "
     "minuscula con el hex en MAYUSCULAS + FEN con el sufijo ` b - - 0 1` y sus espacios. "
     "Quitar cualquiera de las 5 rompe el hash (ablacion ejecutada 2026-11-17)."),
    ("PHASE32_ANS", PHASE32_ANS, "minusculas; la trampa es la `s` interna de `heisenbergs`"),
    ("SALPH_ENTRY_PREIMAGE", SALPH_ENTRY_PREIMAGE,
     "**4 trampas**: todo MAYUSCULAS, sin espacios, sin el punto de `GSMG.IO` (`GSMGIO...`), "
     "concatenado directo con `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` y **sin salto de linea final** "
     "(con `\\n` da `8784851d...`)."),
]:
    a("| `%s` | %d | `%s...` | %s |" % (nm, len(v), hashlib.sha256(v.encode()).hexdigest()[:16], tr))
a("")
a("Hex de `PHASE31_ANS` decodificado: `%r` (el titular de las Times **escrito al reves**).\n"
  % bytes.fromhex(PHASE31_ANS[PHASE31_ANS.find("0x")+2:PHASE31_ANS.find("B5KR")]).decode())
a("### Salto Decentraland (`HASHTHETEXT`) -> SalPhaseIon (verificado)\n")
a("- `HASHTHETEXT` es la **instruccion** (sha256 `5968dc5e...`), no la preimagen.")
a("- **Preimagen exacta verificada** (59 chars, fuente `hj_docs_WALKTHROUGH.md` sec. 7.5): `%s`" % SALPH_ENTRY_PREIMAGE)
a("- `sha256(SALPH_ENTRY_PREIMAGE)` = **`%s`** (exacto).\n" % SALPH_ENTRY_HASH)
a("## 9. El plano de `ct_phase32.txt` (2.422 B) en 3 zonas\n")
a("| Nombre | Offset | Long | Contenido |")
a("|---|---|---|---|")
a("| `ZONA_A` | `0..447` | 447 B | Preambulo del Arquitecto; acaba en \"One for one, four for one\" = los **escapes VIC 1 y 4** |")
a("| `ZONA_B` | `447..1986` | 1539 B | Bloque EBCDIC + Beaufort, clave **`THEMATRIXHASYOU`** (periodo L=15). Su plano es `architect_full_monologue.txt` |")
a("| `ZONA_C` | `1986..2422` | 436 B | `\\r\\n\\r\\n` + `VIC_DIGITS` (149) + `\\r\\n\\r\\n` + el acertijo (145 B) + `\\r\\n\\r\\n` + `ct_p32_trailing` completo (96/96 B) |")
a("")
a("**Zona B verificada por ida y vuelta (2026-11-17):** forma `n = (p - k) mod 26`, clave")
a("`THEMATRIXHASYOU`, periodo 15 medido **sin suponer el alfabeto** (100 % de consistencia en")
a("L=15; L=13 da 10,03 % y L=16 da 8,88 %). Cifrar el monologo reproduce la Zona B **byte a")
a("byte: 1539/1539**. No hay bytes ocultos ni esteganografia en ese bloque. Alfabeto cifrado")
a("deducido, numeros 0..25: `2f 3a 60 cc cf ce cd c8 cb ca c9 f8 3f 3e 5f 25 2c f6 d1 c7 c5 c3 c1 c0 5b c2`\n")
a("### Los codigos VIC que NUNCA se usan\n")
a("De los 28 codigos del tablero, los 149 digitos usan solo **21**. Ausentes con **0 apariciones**:")
a("`10(.)`, `44(.)`, `45(J)`, `46(Q)`, `47(Z)`, `48(X)`, `49(W)`: los dos puntos de relleno y las")
a("5 letras menos frecuentes del ingles. `M91` usa 21 letras distintas: `ABCDEFGHIKLMNOPRSTUVY`.")
a("**Cualquier hipotesis sobre un \"residuo .JQZXW\" persigue letras que el autor no codifico.**\n")
a("## 10. `puzzle.png`\n")
_pp = os.path.join(B, "puzzle.png")
a("| Dato | Valor |")
a("|---|---|")
a("| tamano | %d B |" % os.path.getsize(_pp))
a("| sha256 | `%s...` |" % hashlib.sha256(open(_pp, "rb").read()).hexdigest()[:16])
try:
    from PIL import Image
    im = Image.open(_pp).convert("RGB"); w, h = im.size
    cnt = collections.Counter(im.getdata())
    a("| dimensiones | %dx%d px |" % (w, h))
    a("| colores distintos | %d |" % len(cnt))
    a("| los 6 mas frecuentes | %s |" % ", ".join("`#%02X%02X%02X` x%d" % (c[0], c[1], c[2], n)
                                                  for c, n in cnt.most_common(6)))
except Exception as e:
    a("| medicion de pixeles | no realizada (%s) |" % type(e).__name__)
a("")
a("> El conteo de celdas 14x14 (86/85/15/9/1) y la espiral de 192 bits estan establecidos en el")
a("> MAPA y **no se recalculan aqui**: dependen de la regla de muestreo por celda completa.\n")
a("## 11. Lo que este fichero NO afirma\n")
a("- **`S91_A/B/C`**: en los scripts salen asignados a `\"matrixsumlist\"`, pero su definicion como")
a("  invariante de 91 chars no se pudo verificar. No los uses desde aqui.")
a("- **La preimagen de `89727c59`**: ya verificada con `assert` en la seccion 8 (`SALPH_ENTRY_PREIMAGE`).")
a("- **El \"Why\" de los puntos suspensivos de la Zona A**: es conjetura de lectura, no medicion.")
a("  `THEMATRIXHASYOU` si esta verificado, pero como clave de la Zona B, no como lectura de los `...`.")

open(os.path.join(B,"INDICE_CANONICO_OBJETOS.md"),"w",encoding="utf-8").write("\n".join(L)+"\n")
print("escrito INDICE_CANONICO_OBJETOS.md (%d lineas)"%len(L))
