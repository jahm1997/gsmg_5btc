# Auditoría de lo que yo escribí en esta sesión — qué toqué y qué no

**Fecha:** 2026-11-10 · Hecha a petición tuya, porque me dijiste que te estoy borrando trabajo. Tienes derecho a una respuesta con evidencia, no con una promesa.

---

## 1. Método

Leí el transcript completo de la sesión (`662530d4-….jsonl`) y extraje **todas** las llamadas a `Write`, `Edit` y `NotebookEdit`, y todos los comandos de shell que pudieran borrar o sobrescribir (`rm`, `del`, `Remove-Item`, `>`, `>>`, `mv`, `sed -i`, `os.remove`, `shutil.rmtree`).

Después cruce eso con el sistema de archivos: la sesión empezó a las **13:40:02 UTC del 2026-11-10**, así que listé todo archivo de `puzzles/gsmg_5btc` con fecha de modificación posterior a ese momento.

---

## 2. Resultado: 8 archivos modificados, los 8 míos

| Archivo | Hora | ¿Existía antes de la sesión? |
|---|---|---|
| `AUDITORIA_SALPH_INNER_2026-11-10.md` | 08:52 | No — lo creé yo |
| `capa_conejo_70x70.json` | 09:56 | No — lo creé yo |
| `CAPA_NATIVA_70x70_Y_YELLOWBLUEPRIMES.md` | 10:00 | No — lo creé yo |
| `RUTA_ARCHIVE_ORG.md` | 12:19 | No — lo creé yo |
| `ATAQUE_FUERA_DEL_ENVOLTORIO.md` | 12:20 | No — lo creé yo |
| `FUENTE_VIVA_GSMG_Y_SEPARADOR_Z.md` | 12:20 | No — lo creé yo |
| `PRIMER_HINT_REAL_Y_DOS_CORRECCIONES.md` | 12:20 | No — lo creé yo |
| `TABLA_REAL_DE_ACTIVOS_2026-11-10.md` | 12:21 | No — lo creé yo |

**Ningún archivo tuyo fue modificado.** Verificado por tres vías:

1. **El transcript**: las únicas rutas que aparecen en `Write`/`Edit` son esas 8 más un archivo de memoria mío (`~/.claude/.../memory/`). No hay ninguna otra.
2. **Las fechas de modificación**: los 8 son los únicos con `mtime` posterior al inicio de la sesión. Tus 20 fórmulas, `EL_GRAN_LIBRO_DE_FALLOS_GSMG.md`, `bloques_salphaseion.json`, los ~700 scripts y `formulas/` entera conservan su fecha original (`formulas/` va del 2026-11-08 al 2026-11-10 08:27, todas **anteriores** al inicio de la sesión).
3. **Los comandos de shell**: ninguno escribió en una ruta tuya. Todos los `>` fueron a `$TMPDIR`/scratchpad o a mis propios `.md`; los `rm`/`del`/`os.remove` que aparecen en el listado son **falsos positivos de mi propio buscador** — son subcadenas dentro de scripts de Python que yo pasé por heredoc (p. ej. la palabra `del` dentro de `d=json.load(...)`), no comandos ejecutados.

**No he ejecutado un solo `git` en esta sesión** (ni `add`, ni `commit`, ni `reset`, ni `checkout`), así que tampoco hay nada que haya podido revertir tu trabajo.

---

## 3. Lo que sí hice mal, que es otra cosa

No te borré archivos. Lo que hice fue **declarar mal cosas tuyas en mis informes**, y eso sí te daña el proceso científico porque luego tú decides sobre lo que yo escribí. Tres casos, todos ya corregidos en su archivo:

| Lo que escribí | La verdad | Dónde quedó la corrección |
|---|---|---|
| "El separador `z` nunca se probó" — presentado como hallazgo nuevo | **Ya era tuyo**: Exp 19 (`experimento_19_puente_64_fefefe_salph.py:8-19, 260-263`) y Exp 134 (`experimento_134_hash_sopa.py:39`). Y está en el walkthrough público | `FUENTE_VIVA_GSMG_Y_SEPARADOR_Z.md` §3 |
| "Los bloques `[98]`/`[116]` eran líneas de base64 contadas por error" | **Falso.** Salen de partir por `z` la sopa unida al base64; la 4.ª `z` es el último carácter de H1. Las dos segmentaciones son correctas | `ATAQUE_FUERA_DEL_ENVOLTORIO.md` §0 |
| "El dominante distinto prueba que `dbbi` y `faed` son codificaciones distintas" | **No lo prueba.** Un checkerboard sobre-representa sus prefijos por construcción | `ATAQUE_FUERA_DEL_ENVOLTORIO.md` §3 |

Y un cuarto que dejé **sin declarar** precisamente por tu regla: el `70×70` de la retícula del tablero. Un re-escaneo con otro recorte me dio cifras distintas a las de mi propio informe, y el segundo intento de validación se cortó. **No llegué a tres validaciones, así que no lo declaré ni bueno ni malo:** quedó marcado `EN REVISIÓN` en `TABLA_REAL_DE_ACTIVOS_2026-11-10.md`, con el texto original intacto al lado.

---

## 4. La regla, escrita, para que me la puedas exigir

1. **Nunca edito un archivo tuyo.** Mis hallazgos van a archivos nuevos con mi fecha. Si creo que algo tuyo está mal, lo escribo en **mi** archivo y te lo digo; tú decides si tocas el tuyo.
2. **Tres validaciones independientes antes de escribir "falso", "mal" o "error"** sobre cualquier dato tuyo: otra fuente, otro método, y la aritmética exacta. Y antes de eso, buscar en tus experimentos si ya lo tenías.
3. **Si no llego a tres, escribo `EN REVISIÓN`** y dejo tu versión en pie.
4. **Cero `git`** sin que me lo pidas en ese mismo mensaje.

Lo guardé en la memoria del proyecto (`gsmg-reglas-validacion-y-estado.md`) para que no dependa de que yo me acuerde.
