# ANÁLISIS `dbbi` MATRIZ `7 × 7` ALINEADA (49 TOKENS Y 42 PARES CORREGIDOS)

Regla aplicada: **CERO barridos AES**. Reconstrucción exacta del desplazamiento en filas `F5` y `F6`.

- **Corte antiguo (tirando `C12` en las 7 filas, 42 pares):** `IC = 0.05343`, únicos = `24`

## 1. LAS 4 VARIANTES EXACTAS DE LA MATRIZ `7 × 7` Y LOS 7 SINGLES

### 1.1 Variante `(F5_single=C08, F6_single=C08)`
- **7 Singles:** `ggefbde` | `a=1..9`: `7756245` | `a=0..8`: `6645134`
- **42 pares corregidos:** `IC = 0.06736` (vs antiguo `0.05343`), únicos = `23`
- **49 tokens (`7 × 7`):** `IC = 0.05102`, únicos = `28`

| Fila | T0 | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|---|
| F0 | `db` | `bi` | `bf` | `bh` | `cc` | `be` | **`g`** |
| F1 | `bi` | `ha` | `be` | `be` | `ih` | `be` | **`g`** |
| F2 | `ge` | `ge` | `be` | `bb` | `ge` | `hh` | **`e`** |
| F3 | `bh` | `hf` | `ba` | `bf` | `dh` | `be` | **`f`** |
| F4 | `fc` | `db` | `bf` | `cc` | `cg` | `bf` | **`b`** |
| F5 | `ee` | `gg` | `ec` | `be` | **`d`** | `ci` | `bf` |
| F6 | `bf` | `fg` | `ig` | `be` | **`e`** | `ea` | `be` |

- **Top 10 pares en 42:** `be`:9, `bf`:6, `ge`:3, `db`:2, `bi`:2, `bh`:2, `cc`:2, `ha`:1, `ih`:1, `bb`:1

### 1.2 Variante `(F5_single=C08, F6_single=C10)`
- **7 Singles:** `ggefbda` | `a=1..9`: `7756241` | `a=0..8`: `6645130`
- **42 pares corregidos:** `IC = 0.06852` (vs antiguo `0.05343`), únicos = `22`
- **49 tokens (`7 × 7`):** `IC = 0.05102`, únicos = `28`

| Fila | T0 | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|---|
| F0 | `db` | `bi` | `bf` | `bh` | `cc` | `be` | **`g`** |
| F1 | `bi` | `ha` | `be` | `be` | `ih` | `be` | **`g`** |
| F2 | `ge` | `ge` | `be` | `bb` | `ge` | `hh` | **`e`** |
| F3 | `bh` | `hf` | `ba` | `bf` | `dh` | `be` | **`f`** |
| F4 | `fc` | `db` | `bf` | `cc` | `cg` | `bf` | **`b`** |
| F5 | `ee` | `gg` | `ec` | `be` | **`d`** | `ci` | `bf` |
| F6 | `bf` | `fg` | `ig` | `be` | `ee` | **`a`** | `be` |

- **Top 10 pares en 42:** `be`:9, `bf`:6, `ge`:3, `db`:2, `bi`:2, `bh`:2, `cc`:2, `ee`:2, `ha`:1, `ih`:1

### 1.3 Variante `(F5_single=C10, F6_single=C08)`
- **7 Singles:** `ggefbie` | `a=1..9`: `7756295` | `a=0..8`: `6645184`
- **42 pares corregidos:** `IC = 0.06736` (vs antiguo `0.05343`), únicos = `23`
- **49 tokens (`7 × 7`):** `IC = 0.05102`, únicos = `28`

| Fila | T0 | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|---|
| F0 | `db` | `bi` | `bf` | `bh` | `cc` | `be` | **`g`** |
| F1 | `bi` | `ha` | `be` | `be` | `ih` | `be` | **`g`** |
| F2 | `ge` | `ge` | `be` | `bb` | `ge` | `hh` | **`e`** |
| F3 | `bh` | `hf` | `ba` | `bf` | `dh` | `be` | **`f`** |
| F4 | `fc` | `db` | `bf` | `cc` | `cg` | `bf` | **`b`** |
| F5 | `ee` | `gg` | `ec` | `be` | `dc` | **`i`** | `bf` |
| F6 | `bf` | `fg` | `ig` | `be` | **`e`** | `ea` | `be` |

- **Top 10 pares en 42:** `be`:9, `bf`:6, `ge`:3, `db`:2, `bi`:2, `bh`:2, `cc`:2, `ha`:1, `ih`:1, `bb`:1

### 1.4 Variante `(F5_single=C10, F6_single=C10)`
- **7 Singles:** `ggefbia` | `a=1..9`: `7756291` | `a=0..8`: `6645180`
- **42 pares corregidos:** `IC = 0.06852` (vs antiguo `0.05343`), únicos = `22`
- **49 tokens (`7 × 7`):** `IC = 0.05102`, únicos = `28`

| Fila | T0 | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|---|
| F0 | `db` | `bi` | `bf` | `bh` | `cc` | `be` | **`g`** |
| F1 | `bi` | `ha` | `be` | `be` | `ih` | `be` | **`g`** |
| F2 | `ge` | `ge` | `be` | `bb` | `ge` | `hh` | **`e`** |
| F3 | `bh` | `hf` | `ba` | `bf` | `dh` | `be` | **`f`** |
| F4 | `fc` | `db` | `bf` | `cc` | `cg` | `bf` | **`b`** |
| F5 | `ee` | `gg` | `ec` | `be` | `dc` | **`i`** | `bf` |
| F6 | `bf` | `fg` | `ig` | `be` | `ee` | **`a`** | `be` |

- **Top 10 pares en 42:** `be`:9, `bf`:6, `ge`:3, `db`:2, `bi`:2, `bh`:2, `cc`:2, `ee`:2, `ha`:1, `ih`:1


---

## 2. TRADUCCIÓN NUMÉRICA (CASO A `a=1..9` Y CASO B `a=0..8`)

### 2.x Variante `(F5=C08, F6=C08)`

- **Caso A (`a=1..9`) `dec mod 26`:** `QDACHZDDZZUZXXZWXKCIVAWZLQAHLADZBZNAAPTZZZ`
- **Caso A (`a=1..9`) `Base9 (0..80) mod 26`:** `CROQUNRLNNBNGGNKGSQQJOINVCOUYOOIMNAOOZANKN`
- **Caso A (`a=1..9`) `Base9 (0..80) mod 27` (`0=_`):** `AQNPTMQIMMYMDDMJDPPNINGMTANTXNMFKMZNNXXMIM`
- **Caso A (`a=1..9`) `X+Y -> A=1..Z=26`:** `FKHJFGKIGGQGLLGDLPJNCHLGIFHFJHJNHGLHHMPGFG`
- **Caso B (`a=0..8`) `dec (10X+Y) mod 26`:** `FSPRWOSSOOJOMMOLMZRXKPLOAFPWAPSOQOCPPEIOOO`
- **Valores directos en `0..25` sin módulo:** `dec_B`: `23/42`, `Base9`: `24/42`

**Matriz `7 × 7` en `Caso B` (`a=0..i=8`, pares `10X+Y`, singles `X`):**

| Fila | C0 | C1 | C2 | C3 | C4 | C5 | C6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| F0 | 31 | 18 | 15 | 17 | 22 | 14 | [6] |
| F1 | 18 | 70 | 14 | 14 | 87 | 14 | [6] |
| F2 | 64 | 64 | 14 | 11 | 64 | 77 | [4] |
| F3 | 17 | 75 | 10 | 15 | 37 | 14 | [5] |
| F4 | 52 | 31 | 15 | 22 | 26 | 15 | [1] |
| F5 | 44 | 66 | 42 | 14 | [3] | 28 | 15 |
| F6 | 15 | 56 | 86 | 14 | [4] | 40 | 14 |

### 2.x Variante `(F5=C08, F6=C10)`

- **Caso A (`a=1..9`) `dec mod 26`:** `QDACHZDDZZUZXXZWXKCIVAWZLQAHLADZBZNAAPTZDZ`
- **Caso A (`a=1..9`) `Base9 (0..80) mod 26`:** `CROQUNRLNNBNGGNKGSQQJOINVCOUYOOIMNAOOZANON`
- **Caso A (`a=1..9`) `Base9 (0..80) mod 27` (`0=_`):** `AQNPTMQIMMYMDDMJDPPNINGMTANTXNMFKMZNNXXMMM`
- **Caso A (`a=1..9`) `X+Y -> A=1..Z=26`:** `FKHJFGKIGGQGLLGDLPJNCHLGIFHFJHJNHGLHHMPGJG`
- **Caso B (`a=0..8`) `dec (10X+Y) mod 26`:** `FSPRWOSSOOJOMMOLMZRXKPLOAFPWAPSOQOCPPEIOSO`
- **Valores directos en `0..25` sin módulo:** `dec_B`: `23/42`, `Base9`: `24/42`

**Matriz `7 × 7` en `Caso B` (`a=0..i=8`, pares `10X+Y`, singles `X`):**

| Fila | C0 | C1 | C2 | C3 | C4 | C5 | C6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| F0 | 31 | 18 | 15 | 17 | 22 | 14 | [6] |
| F1 | 18 | 70 | 14 | 14 | 87 | 14 | [6] |
| F2 | 64 | 64 | 14 | 11 | 64 | 77 | [4] |
| F3 | 17 | 75 | 10 | 15 | 37 | 14 | [5] |
| F4 | 52 | 31 | 15 | 22 | 26 | 15 | [1] |
| F5 | 44 | 66 | 42 | 14 | [3] | 28 | 15 |
| F6 | 15 | 56 | 86 | 14 | 44 | [0] | 14 |

### 2.x Variante `(F5=C10, F6=C08)`

- **Caso A (`a=1..9`) `dec mod 26`:** `QDACHZDDZZUZXXZWXKCIVAWZLQAHLADZBZRAAPTZZZ`
- **Caso A (`a=1..9`) `Base9 (0..80) mod 26`:** `CROQUNRLNNBNGGNKGSQQJOINVCOUYOOIMNDOOZANKN`
- **Caso A (`a=1..9`) `Base9 (0..80) mod 27` (`0=_`):** `AQNPTMQIMMYMDDMJDPPNINGMTANTXNMFKMBNNXXMIM`
- **Caso A (`a=1..9`) `X+Y -> A=1..Z=26`:** `FKHJFGKIGGQGLLGDLPJNCHLGIFHFJHJNHGGHHMPGFG`
- **Caso B (`a=0..8`) `dec (10X+Y) mod 26`:** `FSPRWOSSOOJOMMOLMZRXKPLOAFPWAPSOQOGPPEIOOO`
- **Valores directos en `0..25` sin módulo:** `dec_B`: `23/42`, `Base9`: `24/42`

**Matriz `7 × 7` en `Caso B` (`a=0..i=8`, pares `10X+Y`, singles `X`):**

| Fila | C0 | C1 | C2 | C3 | C4 | C5 | C6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| F0 | 31 | 18 | 15 | 17 | 22 | 14 | [6] |
| F1 | 18 | 70 | 14 | 14 | 87 | 14 | [6] |
| F2 | 64 | 64 | 14 | 11 | 64 | 77 | [4] |
| F3 | 17 | 75 | 10 | 15 | 37 | 14 | [5] |
| F4 | 52 | 31 | 15 | 22 | 26 | 15 | [1] |
| F5 | 44 | 66 | 42 | 14 | 32 | [8] | 15 |
| F6 | 15 | 56 | 86 | 14 | [4] | 40 | 14 |

### 2.x Variante `(F5=C10, F6=C10)`

- **Caso A (`a=1..9`) `dec mod 26`:** `QDACHZDDZZUZXXZWXKCIVAWZLQAHLADZBZRAAPTZDZ`
- **Caso A (`a=1..9`) `Base9 (0..80) mod 26`:** `CROQUNRLNNBNGGNKGSQQJOINVCOUYOOIMNDOOZANON`
- **Caso A (`a=1..9`) `Base9 (0..80) mod 27` (`0=_`):** `AQNPTMQIMMYMDDMJDPPNINGMTANTXNMFKMBNNXXMMM`
- **Caso A (`a=1..9`) `X+Y -> A=1..Z=26`:** `FKHJFGKIGGQGLLGDLPJNCHLGIFHFJHJNHGGHHMPGJG`
- **Caso B (`a=0..8`) `dec (10X+Y) mod 26`:** `FSPRWOSSOOJOMMOLMZRXKPLOAFPWAPSOQOGPPEIOSO`
- **Valores directos en `0..25` sin módulo:** `dec_B`: `23/42`, `Base9`: `24/42`

**Matriz `7 × 7` en `Caso B` (`a=0..i=8`, pares `10X+Y`, singles `X`):**

| Fila | C0 | C1 | C2 | C3 | C4 | C5 | C6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| F0 | 31 | 18 | 15 | 17 | 22 | 14 | [6] |
| F1 | 18 | 70 | 14 | 14 | 87 | 14 | [6] |
| F2 | 64 | 64 | 14 | 11 | 64 | 77 | [4] |
| F3 | 17 | 75 | 10 | 15 | 37 | 14 | [5] |
| F4 | 52 | 31 | 15 | 22 | 26 | 15 | [1] |
| F5 | 44 | 66 | 42 | 14 | 32 | [8] | 15 |
| F6 | 15 | 56 | 86 | 14 | 44 | [0] | 14 |


---

## 3. CRIPTOANÁLISIS MONOALFABÉTICO DIRECTO (`7 × 7` Y `7 × 6`)

### 3.x Variante `(F5=C08, F6=C08)`

| Lectura | Longitud | Únicos | Mejor Score | Texto decodificado (Hill-Climbing) |
|---|---:|---:|---:|---|
| 7x6 filas | 42 | 23 | 73.9 | `LASTHEACEEVENNEPNOTFGSKEYLSHISUMBEWSSJREDE` |
| 7x6 columnas | 42 | 23 | 70.2 | `TWOMIKDWYOUTANDEECDFPMEJDLEELGOVBSHEEREDDE` |
| 7x6 espiral | 42 | 23 | 82.3 | `DMELRTTSTEETITKVEYPLOMJTTWOFBUTANDGOTHEREC` |
| 7x7 filas | 49 | 28 | 62.4 | `SWHOACLWVCCDCLIICYINGOFUHQCJXSHATHERPMC?ZHHB?CGKC` |
| 7x7 columnas | 49 | 28 | 69.1 | `IDGOUSEDPGWITHEYYVEFCOYMEAYYANGB?XLYYJYERZQQL?KEY` |
| 7x7 espiral | 49 | 28 | 72.7 | `PSTHEALLWZ?TADWAOUTFJHISVAARACATKMAB?PXIAYINGETQT` |

### 3.x Variante `(F5=C08, F6=C10)`

| Lectura | Longitud | Únicos | Mejor Score | Texto decodificado (Hill-Climbing) |
|---|---:|---:|---:|---|
| 7x6 filas | 42 | 22 | 75.8 | `ISNOMESVEECEKKEYKGOPANDELINMUNRFBEWNNTHERE` |
| 7x6 columnas | 42 | 22 | 70.8 | `CADULSEANDPCKGETTHEYOUTMERTTRBDWVISTTFTEET` |
| 7x6 espiral | 42 | 22 | 87.3 | `CANSDEEMENNEGEYINGBSHAVEEWHOFPELKCTHERNDNU` |
| 7x7 filas | 49 | 28 | 61.8 | `JTHESOUTWOOYOULLOXLQMEB?HGOVPJHSKHARZCONDHH?FORIO` |
| 7x7 columnas | 49 | 28 | 68.8 | `THISBMOHJIKTZPOEEQOWUSECODEEDYINXVMEEREOFALL??GOE` |
| 7x7 espiral | 49 | 28 | 70.1 | `QWHONEJJFCTHEYAEPSHAGOUWVEEREDEHZKE??QBUEMULINHXH` |

### 3.x Variante `(F5=C10, F6=C08)`

| Lectura | Longitud | Únicos | Mejor Score | Texto decodificado (Hill-Climbing) |
|---|---:|---:|---:|---|
| 7x6 filas | 42 | 23 | 73.9 | `LASTHEACEEVENNEPNOTFGSKEYLSHISUMBEWSSJREDE` |
| 7x6 columnas | 42 | 23 | 70.2 | `TWOMIKDWYOUTANDEECDFPMEJDLEELGOVBSHEEREDDE` |
| 7x6 espiral | 42 | 23 | 82.3 | `DMELRTTSTEETITKVEYPLOMJTTWOFBUTANDGOTHEREC` |
| 7x7 filas | 49 | 28 | 62.4 | `SWHOACLWVCCDCLIICYINGOFUHQCJXSHATHERPMC?ZHHB?CGKC` |
| 7x7 columnas | 49 | 28 | 69.1 | `IDGOUSEDPGWITHEYYVEFCOYMEAYYANGB?XLYYJYERZQQL?KEY` |
| 7x7 espiral | 49 | 28 | 72.7 | `PSTHEALLWZ?TADWAOUTFJHISVAARACATKMAB?PXIAYINGETQT` |

### 3.x Variante `(F5=C10, F6=C10)`

| Lectura | Longitud | Únicos | Mejor Score | Texto decodificado (Hill-Climbing) |
|---|---:|---:|---:|---|
| 7x6 filas | 42 | 22 | 75.8 | `ISNOMESVEECEKKEYKGOPANDELINMUNRFBEWNNTHERE` |
| 7x6 columnas | 42 | 22 | 70.8 | `CADULSEANDPCKGETTHEYOUTMERTTRBDWVISTTFTEET` |
| 7x6 espiral | 42 | 22 | 87.3 | `CANSDEEMENNEGEYINGBSHAVEEWHOFPELKCTHERNDNU` |
| 7x7 filas | 49 | 28 | 61.8 | `JTHESOUTWOOYOULLOXLQMEB?HGOVPJHSKHARZCONDHH?FORIO` |
| 7x7 columnas | 49 | 28 | 68.8 | `THISBMOHJIKTZPOEEQOWUSECODEEDYINXVMEEREOFALL??GOE` |
| 7x7 espiral | 49 | 28 | 70.1 | `QWHONEJJFCTHEYAEPSHAGOUWVEEREDEHZKE??QBUEMULINHXH` |


*(Análisis completado en 6.21s)*
