================================================================================
EXP 639: COMPRESION DE DIGRAFOS A '0' EN dbbi (91) Y faed (570)
================================================================================

### 1. LOS 84 TOKENS DE dbbi BAJO ESCAPES a(1) Y d(4)

Tokens (84): db b i b f b h c c b e g b i h ab e b e i h b e g g e g e b e b b g e h h e b h h f b ab f dh b e f f c db b f c c c g b f b e e g g e c b e dc i b f b f f g i g b e e e ab e

| Caso | Modo | Len dig | Bytes | Ratio | Racha | ASCII | Hex (primeros 24B) |
|---|---|---:|---:|---:|---:|---|---|
| a) 3 'ab' -> '0' (88 dig) | B10 dir | 88 | 37B | 0.405 | 5 | `......j.Ik\Y6..\..,.+....h.w.A.:...kQ` | `0881099303ce6ac7496b5c5936f1065c07f82cfb2ba5e39d` |
| a) 3 'ab' -> '0' (88 dig) | B10 rev | 88 | 37B | 0.486 | 4 | `.*\.=#..L..p.d.Wym...6..C"Tw.C..M...h` | `0a2a5cb53d23e6a24ce19670d664cc57796da3a0083682ea` |
| a) 3 'ab' -> '0' (88 dig) | B9 dir | 88 | 35B | 0.314 | 3 | `+*;.....L{..........?.9.K...6)...M.` | `2b2a3bd1fa0fecfa4c7bce9fd80eb7f7c5ea8a983fab3988` |
| b) 4 'd*' -> '0' (87 dig) | B10 dir | 87 | 36B | 0.333 | 3 | `....h.......W.....N.....%^A.C=...O1u` | `0f102ea868ded2b7da95b7b4578dd8071de74e0aad1582f5` |
| b) 4 'd*' -> '0' (87 dig) | B10 rev | 87 | 37B | 0.297 | 2 | `..y<..b...H.gq..A.Y%......}...... ...` | `010c793ccadc62febdb348e367717f1a41e95925008c048b` |
| b) 4 'd*' -> '0' (87 dig) | B9 dir | 87 | 34B | 0.471 | 5 | `S..Z.1.<Cx.z.#.#k...8.....z..N.K.L` | `530da25aa7311c3c43782e7af1239a236be58f9238dbe295` |
| c) 7 'a*/d*' -> '0' (84 dig) | B10 dir | 84 | 35B | 0.229 | 1 | `.....4..(..=..%.2.........f.......Q` | `03db2ec2aa34efaa28e4ee3d9193251f32db14ecf0abf988` |
| c) 7 'a*/d*' -> '0' (84 dig) | B10 rev | 84 | 35B | 0.314 | 3 | `B..,.........}...r.[2.......YUT.s..` | `429ed72c92bc8b1be9f3c8e2c67d17e61e72c05b32d8c3f0` |
| c) 7 'a*/d*' -> '0' (84 dig) | B9 dir | 84 | 33B | 0.303 | 3 | `.*\..2....B.z..]...........lhC.(.` | `1d2a5cd50932d3e5a48c42007a0e115dd681090993901600` |
| d1) ab->0, db->0, dc->0, dh->'' | B10 dir | 83 | 34B | 0.353 | 4 | `b..D8~]...l.......+..-..c..a:....Q` | `62b7e044387e5dd0e3b16c8e8eb6e98515e92bdabd2d18f0` |
| d1) ab->0, db->0, dc->0, dh->'' | B10 rev | 83 | 35B | 0.400 | 2 | `..{..yA.d1.}..O0....... +._.,.T.s..` | `06a97beadb79411c6431fa7d13d94f309f13bdfafda88620` |
| d1) ab->0, db->0, dc->0, dh->'' | B9 dir | 83 | 33B | 0.242 | 2 | `.=..r..5........m,......R.Z....h.` | `033d988972ccc235f5d6b2000d8fc90a6d2ca0dfc4e7c081` |
| d2) ab->0, d*->'' | B10 dir | 80 | 33B | 0.242 | 3 | `.........A.....skJ..B...w......kQ` | `fcb800aea51a89c4d64115e7d3bfc6736b4aadb642a1a984` |
| d2) ab->0, d*->'' | B10 rev | 80 | 34B | 0.353 | 4 | `....T.uw.s0.#4vq...@...u...\......` | `01b49a9a54db7577c47330a123347671fac5ad40b815e775` |
| d2) ab->0, d*->'' | B9 dir | 80 | 32B | 0.344 | 4 | `.=....F2qD.b$.b...t....f.....2..` | `0a3deebbe2ec463271449162248a621aa1bc74911c19d666` |
| d3) 7 'a*/d*' -> '' (77 dig) | B10 dir | 77 | 32B | 0.406 | 4 | `@.-;....;8r....9$PK...|.....|@..` | `40b22d3b0b8d10833b3872fe899fe03924504bb999c97c91` |
| d3) 7 'a*/d*' -> '' (77 dig) | B10 rev | 77 | 32B | 0.281 | 3 | `z.....8..9_i.3..r....`...h......` | `7ad1c4ebc7fc38d2b1395f69f433babe72b6140d0860c818` |
| d3) 7 'a*/d*' -> '' (77 dig) | B9 dir | 77 | 31B | 0.290 | 5 | `......(lU{;.s(..i...........v..` | `0398bbc7c608286c557b3b0c7328d6c8698f1fa99eb5de8f` |
| e) 10 'be' -> '0' (81 dig) | B10 dir | 81 | 34B | 0.412 | 4 | `.Dvqz......@..W.w.Gf..LU+.....-Y..` | `0e4476717a1c02a18ffacd40a015571f779b4766c3ed4c55` |
| e) 10 'be' -> '0' (81 dig) | B10 rev | 81 | 33B | 0.273 | 3 | `........X.0....5...W...3.!....-kh` | `85edf3b7d5a480cd58b130d0c4b4cf350babb657ffe01e33` |
| e) 10 'be' -> '0' (81 dig) | B9 dir | 81 | 32B | 0.250 | 2 | `.h...4...5.;......1...^i.....T..` | `9768e502dc34c6d18135f63b0bd3988504133199bfed5e69` |
| f) 'be'+'bf' -> '0' (75 dig) | B10 dir | 75 | 31B | 0.419 | 4 | `.Z..Qx.B%e.G6q?.....M.C....Q...` | `ef5ac1e55178184225650e4736713fcfe19bfc1c4df943ac` |
| f) 'be'+'bf' -> '0' (75 dig) | B10 rev | 75 | 31B | 0.290 | 5 | `........w...v...Vj..>}"*X......` | `08c6f6cccbdae91c77d411c876e38dd9566a86e43e7d222a` |
| f) 'be'+'bf' -> '0' (75 dig) | B9 dir | 75 | 30B | 0.367 | 4 | `...._.....j....K%...O6..y.}_4m` | `12ab940c5f1ce5c993866aa81292124b25dbc90f4f3617cf` |

### 2.1 Top 20 colapsos de digrafos en `dbbi` (43 digrafos presentes, pares evaluados=903)

| # | Regla | Dig | Bytes | Ratio | Racha | ASCII (preview) | Hex (primeros 16B) |
|---:|---|---:|---:|---:|---:|---|---|
| 1 | `cc+gi->DEL (rev)` | 85 | 36B | 0.556 | **10** | `..J..$...Q/..S3K-iJe3]O.7..2R1....bh` | `02af4ad8cc24c0ad9e512f94dd53334b` |
| 2 | `cc+ig->DEL (rev)` | 85 | 36B | 0.556 | **10** | `..J..$...Q/..S3K-iJe3]O.7..2R1....bh` | `02af4ad8cc24c0ad9e512f94dd53334b` |
| 3 | `cb+hf->0 (dir)` | 88 | 37B | 0.541 | **10** | `.......O..4F.@.l=....$+bNf#9r7Q..#|1u` | `08810992ec9fc54f7fe234460c40f46c` |
| 4 | `eb+eh->0 (rev)` | 86 | 36B | 0.556 | **9** | `...z...Lg..0.#.q.]#.0X(xVRA72..*...h` | `1ad8ec7aafa3804c678f2e30ad231171` |
| 5 | `be+cc->0 (rev)` | 79 | 33B | 0.455 | **9** | `.V....H..?684o\xlh..aw.....f....h` | `0156dc0984b248f7d03f3638346f5c78` |
| 6 | `eb+ib->DEL (dir)` | 79 | 33B | 0.636 | **8** | `$....rv=!>.(y.gU..6.|.;Vm%.D8a..u` | `247fb797e772763d213e2e2879e06755` |
| 7 | `ff+hh->0 (rev)` | 87 | 37B | 0.568 | **8** | `..y<.O..,Gi.'....xb...U.`$sb$S;p.H{.h` | `010c793cca4fb3ad2c4769f027b2ad8d` |
| 8 | `bb->DEL (dir)` | 85 | 36B | 0.556 | **8** | `..,U&..w.4x...4..0&g$4(eB..'..l0..1u` | `02892c5526b20577b33478c7fd143401` |
| 9 | `bb+bg->DEL (dir)` | 85 | 36B | 0.556 | **8** | `..,U&..w.4x...4..0&g$4(eB..'..l0..1u` | `02892c5526b20577b33478c7fd143401` |
| 10 | `bi+eb->DEL (dir)` | 79 | 33B | 0.545 | **8** | `$....Z..j&[zD&r$.d..^../".mJ...1u` | `247fb797e95afb856a265b7a44267224` |
| 11 | `eb+fc->DEL (dir)` | 79 | 33B | 0.545 | **8** | `$.M.S.....EQ|..Il....v_`q-~ o..1u` | `24864def53eab3b497af45517cee9449` |
| 12 | `hc+ib->DEL (rev)` | 85 | 36B | 0.528 | **8** | `..J...ZaP...)..d4...c. .K.f:zvA|0(.P` | `02af4ad911905a6150d9e0b52990bc64` |
| 13 | `ee+ib->0 (rev)` | 87 | 37B | 0.514 | **8** | `..rRN.Kc/IHwC~...;..V...d~9.-]... ...` | `010c72524e914b632f494877437ebc90` |
| 14 | `eg+eh->0 (dir)` | 86 | 36B | 0.500 | **8** | `..7:.....#..u.B..(..{...Tl{6M5fh.l1u` | `15c5373ae9d2c3fdca23d2bb758942a9` |
| 15 | `bb->0 (dir)` | 88 | 37B | 0.486 | **8** | `.:.9.t.k X+A{ [..u.j..F..h.....5...1u` | `083ab4399174946b20582b417b205bb8` |
| 16 | `bb+bg->0 (dir)` | 88 | 37B | 0.486 | **8** | `.:.9.t.k X+A{ [..u.j..F..h.....5...1u` | `083ab4399174946b20582b417b205bb8` |
| 17 | `ba+eh->DEL (dir)` | 87 | 36B | 0.472 | **8** | `..(M.=.....:.....E5szCzAW...P.....1u` | `d9b4284d2e3de1c80f052e3aad97c4f8` |
| 18 | `be+bi->0 (dir)` | 79 | 33B | 0.455 | **8** | `$KkW5(0<.V.i....#..<b........-Y..` | `244b6b573528303c9f56a669c702eca4` |
| 19 | `bb+ec->0 (dir)` | 87 | 36B | 0.611 | **7** | `...[Xu=..j...<_EX.$Kb:CB=..%8.r.G.1u` | `d2ab9f5b58753de9a26ab9bf833c5f45` |
| 20 | `bb+ed->0 (dir)` | 87 | 36B | 0.611 | **7** | `...[Xu=..j...<_EX.$Kb:CB=..@.e2.T.1u` | `d2ab9f5b58753de9a26ab9bf833c5f45` |

### 2.2 Top 15 colapsos de digrafos en `faed` (81 digrafos presentes, pares evaluados=3240)

| # | Regla | Dig | Bytes | Ratio | Racha | ASCII (preview) | Hex (primeros 16B) |
|---:|---|---:|---:|---:|---:|---|---|
| 1 | `ec+gh->0 (dir)` | 554 | 230B | 0.426 | **14** | `..;.1i.V_.. al..f4..z.......^..}T3(..di.[..$.G..` | `c8913ba231699a565fe31120616c02b4` |
| 2 | `ee+hh->DEL (dir)` | 538 | 224B | 0.397 | **14** | `..=W.f.4..X.x..*z..A....Y...|.TgH..9....Q.G...V?` | `05a53d5716668634e4d658a47812f12a` |
| 3 | `gc+hb->DEL (rev)` | 548 | 228B | 0.386 | **13** | `..j.ot......>*q..`-N..)..]...e.....p5s.qA.uE....` | `08856ad06f74e11cc193c8c73e2a7187` |
| 4 | `bc+hf->DEL (rev)` | 552 | 230B | 0.339 | **13** | `.L.._..D...#....:Q......_.y.V.:.....r?.....|...q` | `014cdb9b5fbbd144fdbfb12315b90dea` |
| 5 | `df+eh->0 (dir)` | 555 | 231B | 0.429 | **12** | `...Sjb.:.~.J.d.....i.SK.l$^./!.v.. ....V._%O....` | `07d5ac536a62d83a0f7ec94aac64b187` |
| 6 | `ce+ib->0 (dir)` | 556 | 231B | 0.403 | **12** | `NX.K[M@I.t....1.w.....~....p4....3.BsM.s.:..J..7` | `4e58bb4b5b4d4049bd74b2b0a60e310e` |
| 7 | `ad+hh->DEL (dir)` | 546 | 227B | 0.401 | **12** | `!.L...py...*...7.X.T...+_.w$S|..#..K?.)... .....` | `21a64cf68615707909a2da2ac3a21f37` |
| 8 | `fg+ia->DEL (dir)` | 544 | 226B | 0.336 | **12** | `V$...j.2%.....Z....4.y.~...R.....N..6.......x..T` | `56249c10b36a1a3225f8999c82195af3` |
| 9 | `bg+db->DEL (rev)` | 550 | 229B | 0.463 | **11** | `.T..k...;...;..[O..DAa........K....t;..:.I....5.` | `03541db96b89a7ef3b9db9e63ba31f5b` |
| 10 | `ah+ib->DEL (rev)` | 536 | 223B | 0.448 | **11** | `.^|VY2.}..s.d...8y.../)W.]....h_.....,)7...I....` | `095e7c565932a37dd1187309648f9a15` |
| 11 | `ea+ga->DEL (dir)` | 536 | 223B | 0.444 | **11** | `.s._..0.<Yfg..!...U...X..|.>F....NN......xrP3{^s` | `0e73d05f1bab30a33c596667fec621a1` |
| 12 | `ai+gh->0 (dir)` | 554 | 230B | 0.430 | **11** | `..;.1i.V_.. al..f4...n^(2~jgJjRp..h.6.....!>....` | `c8913ba231699a565fe31120616c02b4` |
| 13 | `fa+hh->DEL (rev)` | 538 | 224B | 0.429 | **11** | `.....LD.Ap.u.r.X......g~w$....V......P=.>p.>S7..` | `03a8e9c5844c44fc4170e8759a72a158` |
| 14 | `bd+gd->DEL (rev)` | 554 | 230B | 0.426 | **11** | `......4xR../.L.._......\......C............]q.A.` | `8205c91af8b134785282c72faf4cadbe` |
| 15 | `ed+ee->DEL (rev)` | 536 | 223B | 0.413 | **11** | `.^~^..MK..Aq.U.}..dm.\..+C.........!..T..s<F.^.}` | `095e7e5e1f124d4b0b8d4171d355107d` |

### 3. TRASPLANTE DE POSICIONES DE 'o' DE `agda` ([6, 31, 51]) Y `cfob` ([2, 9, 13, 14, 19, 23, 24]) A `dbbi` (91)

| Trasplante | Dig | Bytes | Ratio | Racha | ASCII | Hex (primeros 20B) |
|---|---:|---:|---:|---:|---|---|
| agda_o replace L->R | 91 | 38B | 0.342 | 3 | `!8.^..5.?..k...!....4 }.........C...1u` | `21380c5eb8cd350e3fff036b86fdc221a4d2bde5` |
| agda_o insert L->R | 94 | 39B | 0.359 | 3 | `...6.I..P.|....3....)-...... ..>@+...1u` | `81c2ef36ed49c18850ce7cd985ad9433daecddb5` |
| cfob_o replace L->R | 91 | 38B | 0.395 | 4 | `!..HeIk...g..h...$.>.......P..NmJ...1u` | `210fd64865496b1b8d9967ffac68b595f624833e` |
| cfob_o insert L->R | 98 | 41B | 0.415 | 3 | `..>.7....fF.......fc.$n9..1..8x..NmJ...1u` | `13ad3edf37f6f5b2c366461d92d2fb0e99a36663` |
| agda+cfob(62) replace L->R | 91 | 38B | 0.368 | 3 | `!8.^..5.?..k...!....4 }....>....4.U.G.` | `21380c5eb8cd350e3fff036b86fdc221a4d2bde5` |
| agda+cfob(62) insert L->R | 101 | 42B | 0.429 | 2 | `MX.">.J.6....@&.jx...s..U.;!..ld.....:.\..` | `4d5807223eae4ac5369e1b858d40268a6a78d7e3` |
| agda+cfob(63) replace L->R | 91 | 38B | 0.368 | 3 | `!8.^..5.?..k...!....4 }.....(..D.\..1.` | `21380c5eb8cd350e3fff036b86fdc221a4d2bde5` |
| agda+cfob(63) insert L->R | 101 | 42B | 0.405 | 2 | `MX.">.J.6....@&.jx...s..U.;!.}.!.......p..` | `4d5807223eae4ac5369e1b858d40268a6a78d7e3` |
| agda+cfob(62) replace R->L | 91 | 38B | 0.447 | 2 | `(.>.&/.o>."..0I..9...[v.b.5..'.m...P..` | `28f73ecf262fbf6f3eb922e8b93049d6d63995d0` |
| agda+cfob(62) insert R->L | 101 | 42B | 0.357 | 3 | `_a..EQ.E...i...Tv9........0].IL.y.......u.` | `5f6184b7455110450c03846900f983547639c9b8` |
| cfob_at_end replace | 91 | 38B | 0.395 | 2 | `!8.fF.QC...]...j+....Z.....&....;.U.G.` | `21380d6646de514396caba5dd41cf76a2ba07f07` |
| cfob_at_end insert | 98 | 41B | 0.293 | 2 | `...h........F.e.}..F.R....YD.._|....:.\..` | `13cccf689ab4a9f2e7c484d6461a65ee7dd1f146` |

### 4. EVALUACION EN `gsmg_oracle.py` (4 CANDADOS, CONTROLES POSITIVOS OBLIGATORIOS)

  [PASS] ct_phase2.txt: ASCII_TEXT racha=648
  [PASS] ct_phase32.txt: ASCII_TEXT racha=447

- **Claves únicas evaluadas:** `272` | **Evaluaciones totales:** `2,176` | **Hits del Oráculo (`>=24` ASCII / EBCDIC / secp256k1 / baja entropía):** **0**
- **Casos con padding PKCS#7 válido:** `5` (esperado por azar `~8.5`)
  - `[ct_salphaseion.txt | md5]` P1 f) 'be'+'bf' -> '0' (75 dig) B10 rev dec [sha256] -> len=79B, racha=4, ratio=0.405, hex=`ddb800eac07babf2e6cbfd25ab9335ca5d3345a4446f61a5`, ascii=`.....{.....%..5.]3E.Doa..f....I0;Q...t..W...w.~....o....`
  - `[ct_cosmic.txt | sha256]` P1 d2) ab->0, d*->'' B10 rev raw [sha256] -> len=1327B, racha=7, ratio=0.388, hex=`ef36041ca807d21264cd2376490f0ef208b1c072f1c221c0`, ascii=`.6......d.#vI......r..!..1..7..F..~...RA....+.A.x:..F.}.`
  - `[ct_cosmic.txt | md5]` P2 faed ed+ee->DEL (rev) dec [sha256] -> len=1327B, racha=6, ratio=0.359, hex=`341e7da16701874fab5ffd80b81884fd173b7c7ac05efbce`, ascii=`4.}.g..O._.......;|z.^.....6.k..).........J....-.}..K...`
  - `[ct_cosmic.txt | sha256]` P3 agda+cfob(63) insert L->R bytes -> len=1327B, racha=8, ratio=0.375, hex=`0d10fab67bacdb31799bf4484cd96b28f3c78c41bbb2d393`, ascii=`....{..1y..HL.k(...A......{.$..:k_+di=[..bk.:..sj.X..a?(`
  - `[ct_urlblob.txt | sha256]` P1 d3) 7 'a*/d*' -> '' (77 dig) B9 dir raw -> len=95B, racha=3, ratio=0.389, hex=`d5cca896b8c18edd455ce6cdef5e779540b26305e160c608`, ascii=`........E\...^w.@.c..`...?..L...W....6x.>?..9N..T.L'...P`

*(Completado en 4.03s)*
