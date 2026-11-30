"""
Extrae SOLO mensajes reales del creador (@SoWut / "Jrk Bgrt") sobre la Fase 3.2.

Motivo: `hj_docs_WALKTHROUGH.md` lo redactaron solvers, no el autor, y ya se le
pillaron errores graves sobre las partes abiertas (el `A007522` falso, el
`fefefe = 104` atribuido al autor). De ahi solo valen los datos de las fases
resueltas; sus opiniones sobre lo abierto no son ley. Este script separa la voz
del creador del ruido de la comunidad.

Fuentes (reconocimiento hecho antes de escribir):
  - hj_content_sowut-data.js   PRIMARIA. `window.SOWUT={...}`, 510 mensajes con
                               id, date, text, reply_to, replies, cat, note, tags.
  - hj_docs_CREATOR-LOG.md     tabla markdown `| id | date | cat | message | what it is | tags |`;
                               aporta la glosa del proyecto. Se fusiona por id.
  - hj_docs_CREATOR-INTEL.md   curado por el proyecto (editorial, no es voz del autor):
                               solo se reporta el recuento, no se cita como creador.

Salida: INTEL_JRK_FASE32_VERIFICADO.md
Solo lectura sobre las fuentes. Cero barridos AES.
"""
from __future__ import annotations

import json
import os
import re
from typing import Any

BASE = os.path.dirname(os.path.abspath(__file__))

# --------------------------------------------------------------------------- #
# Los 4 grupos tematicos del encargo. Cada patron es una palabra o frase.
# --------------------------------------------------------------------------- #
GRUPOS: dict[str, list[str]] = {
    "1. Fase 3.2 / Fase 3": [
        "3.2", "phase 3", "fase 3", "phase3", "third phase",
    ],
    "2. El monologo del Arquitecto": [
        "architect", "beaufort", "ebcdic", "matrix", "ciao", "fourty", "140",
        "source code", "prime basic", "dissemination", "intertwined", "brute",
    ],
    "3. El acertijo de la Zona C": [
        "stakes", "winning", "fubcd", "oracle", "thingky", "mvps", "sad board",
        "wide", "first one seen", "chess", "king", "queen", "149", "incaseyou",
        "better half",
    ],
    "4. Decentraland 2022 / quien resolvio la 3.2": [
        "decentraland", "hashthetext", "bypass", "detour", "desvio",
        "nobody solved", "no one solved", "solved it", "gave a hint", "clue in",
    ],
}


def cargar_json() -> list[dict[str, Any]]:
    """Lee window.SOWUT del .js. Falla fuerte si cambia el formato (regla 25)."""
    ruta = os.path.join(BASE, "hj_content_sowut-data.js")
    with open(ruta, encoding="utf-8") as fh:
        bruto = fh.read()
    i = bruto.find("{")
    if i < 0:
        raise ValueError("hj_content_sowut-data.js no contiene un objeto JSON")
    datos = json.loads(bruto[i:].rstrip().rstrip(";"))
    msgs = datos.get("messages")
    if not isinstance(msgs, list):
        raise ValueError("window.SOWUT.messages no es una lista")
    return msgs


def cargar_glosas() -> dict[int, dict[str, str]]:
    """Del CREATOR-LOG saca {id: {cat, glosa, tags}}. La tabla es `| id | date | cat | msg | que es | tags |`."""
    ruta = os.path.join(BASE, "hj_docs_CREATOR-LOG.md")
    out: dict[int, dict[str, str]] = {}
    with open(ruta, encoding="utf-8") as fh:
        for linea in fh:
            if not linea.startswith("|"):
                continue
            celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
            if len(celdas) < 6 or not celdas[0].isdigit():
                continue
            out[int(celdas[0])] = {"cat": celdas[2], "glosa": celdas[4], "tags": celdas[5]}
    return out


def texto_de(m: dict[str, Any]) -> str:
    """Tipado defensivo: `text` puede ser None en los 34 mensajes de solo-media."""
    t = m.get("text")
    return t if isinstance(t, str) else ""


def _regex_de(pat: str) -> re.Pattern[str]:
    """Una sola palabra alfanumerica exige limite de palabra; las frases, no.

    Sin esto, `king` pesca `making`, `cracking` y `thinking`: medido, 12 de 12
    coincidencias de `king` eran basura de ese tipo.
    """
    if re.fullmatch(r"[a-z0-9]+", pat):
        return re.compile(r"\b" + re.escape(pat) + r"\b", re.I)
    return re.compile(re.escape(pat), re.I)


_RX: dict[str, list[tuple[str, re.Pattern[str]]]] = {
    g: [(p, _regex_de(p)) for p in pats] for g, pats in GRUPOS.items()
}


def grupos_que_tocan(txt: str) -> list[str]:
    return [g for g, pares in _RX.items() if any(rx.search(txt) for _, rx in pares)]


def patrones_que_tocan(txt: str, grupo: str) -> list[str]:
    return [p for p, rx in _RX[grupo] if rx.search(txt)]


def pregunta_del_usuario(m: dict[str, Any], indice: dict[int, dict[str, Any]]) -> str:
    """Si el mensaje de Jrk responde a otro, intenta recuperar a que responde.

    El corpus es SOLO de @SoWut, asi que el mensaje citado casi nunca esta
    dentro: se dice explicitamente en vez de inventar la pregunta.
    """
    rt = m.get("reply_to")
    if rt in (None, "", 0):
        return ""
    if isinstance(rt, dict):
        t = rt.get("text")
        if isinstance(t, str) and t.strip():
            h = rt.get("handle") or "?"
            return "%s: %s" % (h, t.strip())
        rid = rt.get("id")
    else:
        rid = rt
    if isinstance(rid, int) and rid in indice:
        return "(responde al mensaje %d del propio creador)" % rid
    return "(responde al mensaje %s, que NO esta en el corpus de @SoWut)" % rid


def respuestas_de(m: dict[str, Any], limite: int = 2) -> list[str]:
    rs = m.get("replies")
    if not isinstance(rs, list):
        return []
    out = []
    for r in rs[:limite]:
        if not isinstance(r, dict):
            continue
        t = r.get("text")
        if isinstance(t, str) and t.strip():
            out.append("%s: %s" % (r.get("handle") or "?", t.strip()))
    return out


def main() -> int:
    msgs = cargar_json()
    glosas = cargar_glosas()
    indice = {m["id"]: m for m in msgs if isinstance(m.get("id"), int)}

    # clasificar
    por_grupo: dict[str, list[dict[str, Any]]] = {g: [] for g in GRUPOS}
    vistos: set[int] = set()
    for m in msgs:
        txt = texto_de(m)
        if not txt.strip():
            continue
        gs = grupos_que_tocan(txt)
        for g in gs:
            por_grupo[g].append(m)
        if gs:
            vistos.add(m["id"])

    L: list[str] = []
    a = L.append
    a("# INTEL verificado del creador sobre la Fase 3.2\n")
    a("> Solo mensajes de **@SoWut / \"Jrk Bgrt\"**, el creador. Fuente primaria:")
    a("> `hj_content_sowut-data.js` (%d mensajes, 2019&ndash;2026). La glosa de cada" % len(msgs))
    a("> mensaje viene de `hj_docs_CREATOR-LOG.md` y es **del proyecto, no del autor**.\n")
    a("> **Por que este fichero existe:** `hj_docs_WALKTHROUGH.md` lo escribieron solvers y ya")
    a("> se le detectaron errores sobre las partes abiertas. Aqui no hay opinion de la")
    a("> comunidad: solo la voz del creador, con su id y su fecha para que se pueda comprobar.\n")
    a("**Resumen:** %d de %d mensajes del creador tocan alguno de los 4 grupos.\n"
      % (len(vistos), len(msgs)))
    a("| Grupo | Mensajes |")
    a("|---|---|")
    for g in GRUPOS:
        a("| %s | %d |" % (g, len(por_grupo[g])))
    a("")

    for g in GRUPOS:
        a("\n---\n")
        a("## %s\n" % g)
        a("Patrones buscados: %s\n" % ", ".join("`%s`" % p for p in GRUPOS[g]))
        if not por_grupo[g]:
            a("**Sin mensajes del creador que toquen este grupo.**\n")
            continue
        for m in por_grupo[g]:
            mid = m["id"]
            gl = glosas.get(mid, {})
            a("### `#%s` &middot; %s &middot; cat `%s`\n"
              % (mid, m.get("date", "?"), gl.get("cat") or m.get("cat") or "?"))
            a("- **Patrones que coinciden:** %s"
              % ", ".join("`%s`" % p for p in patrones_que_tocan(texto_de(m), g)))
            q = pregunta_del_usuario(m, indice)
            if q:
                a("- **Contexto:** %s" % q)
            a("- **Jrk:** %s" % texto_de(m).replace("\n", " / "))
            if gl.get("glosa"):
                a("- *Glosa del proyecto (no del autor):* %s" % gl["glosa"])
            if gl.get("tags"):
                a("- *Tags:* %s" % gl["tags"])
            for r in respuestas_de(m):
                a("- *Respuesta de la comunidad:* %s" % r)
            a("")

    # CREATOR-INTEL: solo recuento, es editorial
    ruta_intel = os.path.join(BASE, "hj_docs_CREATOR-INTEL.md")
    a("\n---\n")
    a("## Nota sobre `hj_docs_CREATOR-INTEL.md`\n")
    if os.path.exists(ruta_intel):
        with open(ruta_intel, encoding="utf-8") as fh:
            it = fh.read()
        a("Son %d B de material **curado por el proyecto** (los \"Tres Libros\"). Recuento de"
          % len(it))
        a("terminos, para saber donde mirar, pero **no se cita como voz del autor**:\n")
        a("| Termino | Apariciones |")
        a("|---|---|")
        for p in ["architect", "beaufort", "3.2", "sad board", "fourty",
                  "decentraland", "brute", "intertwined"]:
            a("| `%s` | %d |" % (p, it.lower().count(p)))
    else:
        a("**No encontrado en disco.**")
    a("")

    # OJO: escribe a un fichero PROPIO. `INTEL_JRK_FASE32_VERIFICADO.md` lo genero
    # otra sesion a las 21:18 y no se pisa: esta implementacion es una segunda,
    # independiente, para verificacion cruzada de los recuentos.
    ruta = os.path.join(BASE, "INTEL_JRK_FASE32_VERIFICADO_2.md")
    with open(ruta, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("escrito INTEL_JRK_FASE32_VERIFICADO_2.md (%d lineas)" % len(L))
    print("mensajes del creador que tocan los 4 grupos: %d de %d" % (len(vistos), len(msgs)))
    for g in GRUPOS:
        print("  %-42s %d" % (g, len(por_grupo[g])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
