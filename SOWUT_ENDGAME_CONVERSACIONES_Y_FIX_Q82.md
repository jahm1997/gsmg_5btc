# CONVERSACIONES ENDGAME (`sowut-data.js`) Y CORRECCIÓN `Q=82` (`EXP 643`)

## TAREA 1: CONVERSACIONES COMPLETAS DE `hj_content_sowut-data.js` (207 mensajes de 510)

### `#74` · 2019-04-20 16:18 · `META` · tags=`['P0']`
- **Jrk (@SoWut):** Ok.. somebody has cracked the first code.
- **Respuestas:** `#76` @vladimirtsyplyayev: How you know? There is no transaction at address. | `#108` @EwoutM: You will make a guide when it’s done? | `#109` @Crypr0king: How ?
- *Nota:* First public words: someone cracked the genesis image (Phase 0 → the URL) within a day of launch.

### `#75` · 2019-04-20 16:19 · `META` · tags=`['P0']`
- **Jrk (@SoWut):** that was way faster than expected.
- *Nota:* Progress was faster than the team expected.

### `#77` · 2019-04-20 16:21 · `META` · tags=`['P0']`
- **Jrk (@SoWut):** The first part. Maybe the puzzle has multiple stages 😉.
- **Respuestas:** `#78` @vladimirtsyplyayev: You said puzzle is private key from address with 5 BTC
- *Nota:* Confirms the puzzle has multiple stages.

### `#79` · 2019-04-20 16:22 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** It is.
- **Respuestas:** `#80` @vladimirtsyplyayev: So, how you know? Somebody tell you in pm that?
- *Nota:* Short confirmation to a solver's question about the stage structure.

### `#225` · 2019-04-22 19:48 · `HINT` · tags=`['P1']`
- **Jrk (@SoWut):** 5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75
- **Respuestas:** `#256` @Pixel75: what is this?
- *Nota:* The first hint ever: sha256 of the Phase 1 password, so answers can be tested offline. Preimage = theflowerblossomsthroughwhatseemstobeaconcretesurface.

### `#226` · 2019-04-22 19:49 · `HINT` · tags=`['P1']`
- **Jrk (@SoWut):** just try hit your options against that hash.
- *Nota:* Instruction for #225: hash your candidate passwords and compare against the released hash.

### `#866` · 2019-05-17 22:39 · `HINT` · tags=`['P3']`
- **Jrk (@SoWut):** Dear all, somebody pointed out that there might be a mistake in phase III and that is correct unfortunately. The mistake makes it nearly impossible to solve unless you'd know where to add 1 extra character between the 3 answers. My sincerest apologies for this, I'll fix this a soon as I've found a decent spot to do so as I'm on holiday atm. Again, 1000 times sorry, I'm aware I might have wasted a lot of time for some :-(...
- **Respuestas:** `#868` @phcyh: Phase 3 is the 2nd aes right?
- *Nota:* Admits a mistake in Phase III that makes it nearly impossible to solve without a fix.

### `#867` · 2019-05-17 22:43 · `HINT` · tags=`['P3']`
- **Jrk (@SoWut):** Here's the hint in order to bypass the mistake: /  / giveit = givetit
- **Respuestas:** `#10362` @silver_anth: this message
- *Nota:* The fix: giveit = givetit (a typo in the Phase 3 material). The hash-confirmed Phase 3 answer is giveitjustonesecond.

### `#869` · 2019-05-18 00:04 · `CONFIRM` · tags=`['P3']`
- **Jrk (@SoWut):** Correct.
- *Nota:* Confirms a solver's reading of the typo fix.

### `#874` · 2019-05-18 02:30 · `HINT` · tags=`['P3']`
- **Jrk (@SoWut):** The issue is within the 3th phase. Not in going from 2 to 3.
- *Nota:* The issue is inside Phase 3 itself, not in the 2→3 transition.

### `#875` · 2019-05-18 02:30 · `HINT` · tags=`['P3']`
- **Jrk (@SoWut):** Once you have to work with give(t)it you'll know.
- *Nota:* You will recognise the typo once you work with give(t)it.

### `#881` · 2019-05-18 16:31 · `META` · tags=`['HINT2020']`
- **Jrk (@SoWut):** In case the private key hasn't been found in 2019 we'll release a tiny hint at the start of 2020, that will be the final hint. Can the private key be retrieved without that hint? Yes.
- **Respuestas:** `#1637` id:370469246: See here | `#15003` id:5939972373: AS YOU CAN SEE THIS WAS JUST 2019, NOW TO ANSWER THE QUESTION CAN THE PK BE RETREIVED WITHOUT THAT HINT? YES!!!!! YOU DO NOT NECESSARILY NEED THE HINT TO RETREI
- *Nota:* Policy: if unsolved in 2019 a 'tiny' final hint comes at the start of 2020; the key CAN be retrieved without it.

### `#886` · 2019-05-18 16:49 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** Nope
- *Nota:* 'Nope' to a follow-up (more hints beyond the promised one).

### `#952` · 2019-05-27 03:20 · `CONFIRM` · tags=`['P1']`
- **Jrk (@SoWut):** Ok you found a song. Do have a clue on how to proceed on the webpage?
- **Respuestas:** `#70729` @piandonehalf: .
- *Nota:* Confirms the song (The Warning by Logic) is the Phase 1 lead; nudges toward the hidden form on the page.

### `#1465` · 2019-09-22 23:00 · `CONFIRM` · tags=`['P2']`
- **Jrk (@SoWut):** 7 parts right?
- **Respuestas:** `#1475` id:884485205: I have not tried to find the other 2 to 7 parts until I solve aes#1. At least I figured out the "technical part" for decryption with openssl. Now I only need to
- *Nota:* '7 parts right?' — acknowledges a seven-part structure a solver described. Relevant to Phase 2's seven parts and the Architect's 'seven intertwined passwords'.

### `#1487` · 2019-09-26 15:35 · `HINT` · tags=`['DOOR']`
- **Jrk (@SoWut):** There may indeed a piece be found outside the main puzzle.
- **Respuestas:** `#1488` id:370469246: Thank you for your clarification! Is it somehow referenced somewhere in all the texts leading up to and including 3.2 or is it a whole new part requiring luck t | `#13240` @rb_6969: Here | `#24975` @rb_6969: Here. 21 September 2019
- *Nota:* There may be a piece outside the main puzzle. Later confirmed by the Decentraland audio clue (HASHTHETEXT) and the 'another door' hints.

### `#1537` · 2019-10-13 18:38 · `META` · tags=`['P0']`
- **Jrk (@SoWut):** Gsmg.io/puzzle
- **Respuestas:** `#1539` id:515967736: Is there a manual? What do i need to do?
- *Nota:* Posts the puzzle image link gsmg.io/puzzle (image attached).

### `#1602` · 2019-12-03 17:55 · `HINT` · tags=`['P3']`
- **Jrk (@SoWut):** giveit = givetit
- *Nota:* Repeats the typo fix giveit = givetit.

### `#1638` · 2019-12-31 10:30 · `META` · tags=`['HINT2020']`
- **Responde a (`#1632` @silver_anth):** @SoWut any set time for the hint to drop? I have less than two hours till 2020 😎
- **Jrk (@SoWut):** Hahaha, you're on it. Not an exact time, but it will be posted in this channel. It's at the start of 2020 indeed, way before the halving.
- *Nota:* The 2020 hint will be posted in this channel at the start of 2020, before the halving.

### `#1703` · 2020-01-13 16:40 · `META` · tags=`['HINT2020']`
- **Jrk (@SoWut):** Hint to be expected within a few days. Note: not trolling with scripted cake this time.
- **Respuestas:** `#1705` id:750026879: this cake google exactly first aes pass right in result list, as a page name, just find a "same picture" by google. :))) its a hint for "hint". | `#14552` id:5939972373: Why is nobody talking about this Jrk had said it's not a scripted cake this time
- *Nota:* The promised 2020 hint is days away; 'not trolling with scripted cake this time'.

### `#1710` · 2020-01-14 10:38 · `HINT` · tags=`['P0', 'DOOR', 'HINT2020']`
- **Jrk (@SoWut):** Roses are White but often Red. / Yellow has a number and so does Blue. / Go back to the first puzzle piece without further ado. /  / It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. /  / Hush hush.
- **Respuestas:** `#4096` @SoWut: This one 👆. | `#4101` id:750026879: first piece is a zero piece? hard to count all steps. in usual talking first mean first, but in puzzle first is a "crypto logic", and rabbit is a zero step. so  | `#14195` id:5939972373: If this hint came up on the 14th of January about 3 or 4 months before the picture piece from decentraland ever showed up | `#14199` id:5939972373: we will half it says the prize wasn't halved by then which means the Roses are white hint was definitely for halfandbetterhalf phase see when the hint for roses | `#14553` id:5939972373: Then he gave this hint And it was all during the time when nobody could solve half and better half And not even close to the time of the Bitcoin halving Not eve | `#14559` id:5939972373: The nest of the puzzle is the first picture
- *Nota:* THE 2020 hint (poem): 'Yellow has a number and so does Blue. Go back to the first puzzle piece... it might have shown you only one door'. Points at the genesis image's blue/yellow cells and at a second door.

### `#1711` · 2020-01-14 10:38 · `META` · tags=`['HINT2020']`
- **Jrk (@SoWut):** Good luck 👍
- **Respuestas:** `#1713` id:750026879: crazy holy rabbit
- *Nota:* Good luck after the hint.

### `#1729` · 2020-01-27 16:00 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** Would be nice, not required
- *Nota:* Something a solver asked about is 'nice, not required'.

### `#1837` · 2020-02-22 20:30 · `HINT` · tags=`['DCL', 'DOOR']`
- **Jrk (@SoWut):** Only -41,-17 matters
- **Respuestas:** `#17526` @janusz_baran: 3398717423028438554530123627613875835633986495969597423490929302771479 * 6264200187401285096151654948264442219302037178623509019111660653946049 | `#68486` @kamsqe: ^
- *Nota:* 'Only -41,-17 matters': the Decentraland parcel holding the audio clue (puzzlepiece.mp3 → HASHTHETEXT).

### `#2013` · 2020-02-25 18:07 · `CONFIRM` · tags=`['P32']`
- **Jrk (@SoWut):** 3.2 is a thing btw
- **Respuestas:** `#54474` @Zskach: .
- *Nota:* '3.2 is a thing': Phase 3.2 exists (the EBCDIC/Beaufort/VIC stage).

### `#2905` · 2020-03-25 00:19 · `CONFIRM` · tags=`['P0']`
- **Responde a (`#2899` id:750026879):** 1. rabbit hole marked (rabbit looking to this point). 2. usual spiral solve showed. 3. rabbit nest is white box at center.
- **Jrk (@SoWut):** Interesting 😜
- **Respuestas:** `#2906` @insideyourpinealgland: hello! @SoWut Jrk Bgrt... is the complete pk hidden in the final chapter of this beautiful puzzle or the pk is also divided into pieces and will only get the la
- *Nota:* 'Interesting' to a solver's genesis-image theory (rabbit marks a point, spiral reading). Non-committal.

### `#2918` · 2020-03-25 01:22 · `CONFIRM` · tags=`['P32']`
- **Responde a (`#2911` @AndyFroz):** Some people refer to you saying that you confirmed that the PK is in the last cipher of 3.2 decoded. Can you confirm?
- **Jrk (@SoWut):** There must at least be something hidden in there.
- **Respuestas:** `#14581` id:5939972373: This was a response to someone asking if the last blob in the 3.2 phase holds the private key
- *Nota:* 'There must at least be something hidden in there' — confirms hidden content in the Phase 3.2 material (the trailing 80-byte blob is the prime candidate).

### `#3902` · 2020-05-11 19:26 · `CONFIRM` · tags=`['PRIZE', 'P32']`
- **Responde a (`#3901` @x7x7x7x6):** the half of prize went to better half
- **Jrk (@SoWut):** Well spotted
- *Nota:* 'The half of the prize went to better half' → 'Well spotted'. Confirms the second address (17ucy…) is the 'better half' of the VIC line 'the private keys belong to half and better half'.

### `#3923` · 2020-05-11 20:31 · `HINT` · tags=`['DOOR', 'PRIZE']`
- **Jrk (@SoWut):** Let's see what bitcoin is worth the next halving and who knows what you'll find after opening the 2nd door. The price is in half, but what does it mean 🤔.
- **Respuestas:** `#3927` @insideyourpinealgland: are you going to put the other half to its compressed address? 😅 | `#17268` id:5260693904: link to reinforce my point | `#22360` id:1690548820: weirdo | `#28215` @ate88888: . | `#41454` @Mr_Robbit: It was the yin and yang, I meditated for 30 minutes and was focusing on solving two problems at once, and I wasn't trying anything. But there was one path that  | `#54334` @Zskach: .
- *Nota:* 'Who knows what you'll find after opening the 2nd door. The price is in half, but what does it mean' — ties the second door to the halved prize.

### `#4094` · 2020-05-20 22:54 · `META` · tags=`['HINT2020']`
- **Responde a (`#4076` @timofey_bondarenko):** The January hint is missing on github, isn't it?
- **Jrk (@SoWut):** It is
- *Nota:* Confirms the January 2020 hint was missing from the GitHub hints repo.

### `#4096` · 2020-05-20 23:36 · `META` · tags=`['HINT2020']`
- **Responde a (`#1710` @SoWut):** Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more
- **Jrk (@SoWut):** This one 👆.
- *Nota:* Re-points to the 2020 poem as the official hint.

### `#4102` · 2020-05-21 02:40 · `CONFIRM` · tags=`['P0']`
- **Jrk (@SoWut):** answer is there
- **Respuestas:** `#4104` @AndyFroz: Do you mean the answer to another door from the 1st piece? | `#15685` id:5260693904: placeholder | `#17265` id:5260693904: link to first
- *Nota:* 'Answer is there' (the material needed is already in the first puzzle piece).

### `#4105` · 2020-05-21 06:12 · `HINT` · tags=`['P0', 'HINT2020']`
- **Jrk (@SoWut):** First or zero
- **Respuestas:** `#17266` id:5260693904: link to second
- *Nota:* 'First or zero': the 'first puzzle piece' of the poem is Phase 0, the genesis image.

### `#4590` · 2020-08-02 16:56 · `META` · tags=`['DOOR']`
- **Jrk (@SoWut):** Really nobody managed to find the extra door, didn't expect that after the earlier pace of cracking things.
- **Respuestas:** `#4602` @codecrafting: Many people stopped working on it when you cut the prize in half. (Whether or not it is actually cut in half we can speculate all day). But bottom line is, at t | `#17269` id:5260693904: link showing surprise | `#41729` @rgvji0: Are you Sure ? Or Are Someone Only waiting for Right moment | `#54335` @Zskach: .
- *Nota:* Aug 2020: nobody has found the extra door; he expected it after the earlier pace.

### `#4688` · 2020-08-12 13:10 · `HINT` · tags=`['DOOR', 'HINT2020']`
- **Jrk (@SoWut):** Indeed remarkable with the hints stating the path pretty obvious...
- **Respuestas:** `#4692` @iceland2k14: Everyone must be missing the obvious 😁
- *Nota:* Remarkable that the door is unfound 'with the hints stating the path pretty obvious' — the 2020 poem describes the path plainly.

### `#4694` · 2020-08-12 18:23 · `META` · tags=`['SAL']`
- **Jrk (@SoWut):** There's 1 club that passed but they are stuck in the next phase.
- *Nota:* Aug 2020: one club passed [3.2] but is stuck in the next phase (SalPhaseIon).

### `#4696` · 2020-08-12 19:18 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** Correct
- *Nota:* 'Correct' to a solver's statement.

### `#4771` · 2020-10-01 12:41 · `META` · tags=`['SAL']`
- **Jrk (@SoWut):** I've just been notified that number 2 has made it to the next stage.
- *Nota:* Oct 2020: a second team reached the next stage.

### `#5717` · 2021-01-21 11:35 · `HINT` · tags=`['SAL']`
- **Jrk (@SoWut):** Not to give any hints but a few might not require the internet anymore.
- **Respuestas:** `#5746` @TrinitasUnitas: Must be meaning we need to input something in his gsmg site. That could be why he can monitor our progress. Thoughts anyone? | `#7789` id:750026879: 👆 | `#35842` @eeriesignals: "Few". 01/21/2021 Salph has not yet been discovered.
- *Nota:* 'A few might not require the internet anymore': the remaining stages can be solved offline with material already in hand.

### `#5966` · 2021-03-01 11:34 · `HINT` · tags=`['PRIMES', 'SAL']`
- **Jrk (@SoWut):** You are at the prime part already???
- **Respuestas:** `#10129` id:6249502156: this was referring to 3.2.2?
- *Nota:* 'You are at the prime part already???' — reply to a solver asking which primes (2,3,5,7) to use. Confirms a prime-number step exists.

### `#5969` · 2021-03-01 11:35 · `META` · tags=`['PRIMES']`
- **Jrk (@SoWut):** Oh wait, shouldn't have said that. That might have been a hint 🤔.
- *Nota:* Admits #5966 leaked a hint.

### `#6491` · 2021-03-14 06:58 · `META` · tags=`['SAL']`
- **Jrk (@SoWut):** Fyi. Another person (or team) made it to salph.
- **Respuestas:** `#6492` @iceland2k14: 😳😳 | `#6493` @zilvetto: Salph? You trolling us? :)) | `#6508` id:419791047: So don't you think it's time for a hint on matrixsumlist? | `#6512` id:750026879: pls... is salph related to hint about "roses are..."? 🐇
- *Nota:* Mar 2021: another team reached 'salph' (SalPhaseIon). Names the stage.

### `#6495` · 2021-03-14 09:25 · `CONFIRM` · tags=`['SAL']`
- **Responde a (`#6493` @zilvetto):** Salph? You trolling us? :))
- **Jrk (@SoWut):** Nope
- **Respuestas:** `#6496` @zilvetto: I always wonder how when you tell us that someone (or a team) has reached a certain step - you don't necessarily know that :) makes me thinkthis information you
- *Nota:* Not trolling about salph.

### `#6509` · 2021-03-14 15:19 · `META` · tags=`['PRIMES', 'SAL']`
- **Responde a (`#6508` id:419791047):** So don't you think it's time for a hint on matrixsumlist?
- **Jrk (@SoWut):** I gave an unforseen hint already 🤷‍♂
- **Respuestas:** `#6510` @zilvetto: You're really good at hints. We like them so much that we want more 😸 | `#61204` @CoruNethron: and this
- *Nota:* Asked for a hint on matrixsumlist: 'I gave an unforeseen hint already' (= #5966, the prime part).

### `#6541` · 2021-03-19 11:07 · `META` · tags=`['SAL']`
- **Jrk (@SoWut):** If know about 3 people/teams.
- *Nota:* Knows of about 3 people/teams at salph.

### `#6712` · 2021-03-22 16:53 · `META` · tags=`['SAL']`
- **Jrk (@SoWut):** Nr 5 in salph
- *Nota:* Number 5 reached salph.

### `#6884` · 2021-04-01 06:57 · `HINT` · tags=`['DOOR']`
- **Jrk (@SoWut):** Hint: "another door might be found on {1 },{4} ,{21}"
- **Respuestas:** `#6890` id:750026879: is a space after 1 are important? | `#6894` @oomaruu: April fool's ? 😄 | `#6971` @janusz_baran: ofTEN ? :D:D | `#7528` id:1783233127: Is this an actual hint we can use please? I’m asking because it was mentioned on April 1st | `#14529` @Golkariyan: April fool's OR Real? | `#22447` id:5260693904: Another door might be found on.... This hint/trolling (whichever stance you take looking at this post by JRK) was actually made on March 31st - not on April foo
- *Nota:* April 1st: 'another door might be found on {1},{4},{21}'. Possibly an April-fools joke (#7529), yet a1z26 gives A,D,U and the Phase 3.2 VIC markers were 1 and 4.

### `#6913` · 2021-04-01 13:29 · `LORE` · tags=`['DOOR']`
- **Jrk (@SoWut):** R=18 / A=1 / B=2 /  / Could also be 21 or 1812 bit 🧐. Sometimes I'm glad I don't have to solve this puzzle myself.
- **Respuestas:** `#6925` @PversusZomBeeez: i am really appreciated you design this puzzle, if i was the designer not only the failue player but even the winners path ends in madness... for example if i w | `#6954` id:750026879: o=0 \__/ | `#7532` id:1783233127: is this also joke? | `#7535` id:1783233127: this was also on april first, so maybe joke? | `#39170` @janusz_baran: this is ostensibly a hint to a1z26 and to sumlist. I am still thinking of HUNDRED FOURTY and in the octal code we have such values, this sie refers to d b b i a | `#40733` @skarl5: Y =9 >>yellow B=14 >>blue We can read it with the same logic of the hint 914 or 149
- *Nota:* Riffs on letter↔number values (R=18 A=1 B=2; '21 or 1812 bit'), i.e. a1z26 games around #6884.

### `#7244` · 2021-04-10 17:49 · `META` · tags=`['SAL']`
- **Jrk (@SoWut):** Fyi, another person or team reached salph today.
- **Respuestas:** `#7246` @insideyourpinealgland: but i didn't told you i already made it..
- *Nota:* Apr 2021: another team reached salph.

### `#7418` · 2021-04-16 12:08 · `CONFIRM` · tags=`['P0', 'DOOR']`
- **Responde a (`#7416` @rb_6969):** Just do what is told all the time over and over. Go to the first puzzle piece (image) and hash all the text you see. But mind that the author is a bit picky what he considers to be text.
- **Jrk (@SoWut):** Good point
- *Nota:* 'Good point' to: do what the hints say, go back to the first puzzle piece.

### `#7529` · 2021-04-18 18:24 · `META` · tags=`['DOOR']`
- **Responde a (`#7528` id:1783233127):** Is this an actual hint we can use please? I’m asking because it was mentioned on April 1st
- **Jrk (@SoWut):** Do you know what usually happens on the first of april?
- **Respuestas:** `#7530` id:1783233127: that s what I was asking for, thanks | `#67158` @everyonefallsthefirsttime: .
- *Nota:* 'Do you know what usually happens on the first of April?' — casts #6884 as a joke.

### `#7830` · 2021-08-10 20:51 · `CONFIRM` · tags=`['SAL', 'COS']`
- **Responde a (`#7826` @AndyFroz):** Hackers would not help here. Puzzle creators do not store the private key online 😉
- **Jrk (@SoWut):** Technically we do 😁
- *Nota:* 'Technically we do' store the private key online.

### `#7832` · 2021-08-11 10:55 · `CONFIRM` · tags=`['SAL', 'COS']`
- **Responde a (`#7831` @AndyFroz):** Do you mean the encrypted private key stored online?
- **Jrk (@SoWut):** The one to be found by solving the puzzle yes
- **Respuestas:** `#7835` @insideyourpinealgland: that's what everybody thought.. i guess...
- *Nota:* The encrypted private key found by solving the puzzle is stored online.

### `#7834` · 2021-08-11 11:07 · `CONFIRM` · tags=`['SAL', 'COS']`
- **Jrk (@SoWut):** And the solver will find a way to 'decrypt' it.
- *Nota:* The solver will find a way to decrypt it — the endgame is decrypting a stored, encrypted key (the AES blobs).

### `#7914` · 2021-12-03 03:41 · `HINT` · tags=`['DOOR']`
- **Responde a (`#7913` id:750026879):** give a hint, pls, with the first day of winter 2021-2022 :) omikron collapse a time to solve.
- **Jrk (@SoWut):** There is / Another / D / O / O / R
- **Respuestas:** `#7918` id:750026879: 👍 | `#7922` id:750026879: Did Brown Beings Invented? | `#24258` @ate88888: JRK saying there's another door after: 1. Phase3 solved and stuck on AES 3.2.3 2. SalPhaseIon found | `#37249` @theseedisplanted: Room 101 (101 is a prime number)
- *Nota:* 'There is Another D O O R'.

### `#7998` · 2021-12-26 20:11 · `META` · tags=`['PRIMES']`
- **Jrk (@SoWut):** Oh well, why not. A mini mini hint. Ready 🐰?
- **Respuestas:** `#8022` id:750026879: 🙈 | `#8023` id:750026879: as U like python, may be its will be wonderful try to solve python based puzzle. (stage 2 at QBC puzzle, a 1st stage solution, to get to python code, will be at
- *Nota:* Christmas 2021: a mini mini hint is coming.

### `#8000` · 2021-12-26 20:18 · `HINT` · tags=`['PRIMES', 'DOOR', 'ZERO']`
- **Jrk (@SoWut):** The previous "there is another door hint" is still a thing. We're not sure if anyone has found another door so far, and we can't check that... We've seen prime numbers being mentioned; well, that is definitely an aspect which is required to proceed. Furthermore, along the way, some characters need to be 'zeroed out'.. Best of luck and happy holidays! 🥂
- **Respuestas:** `#8004` id:750026879: happy NY²² !!! | `#8024` @zilvetto: And there's just no way that could have been thought of by simply following the natural flow of the puzzle, without the additional hints? 🧐 | `#17270` id:5260693904: confirmation that "another door still exists" | `#28220` @ate88888: . | `#30225` @ate88888: which characters need to be zeroed out? 😁 | `#39821` @janusz_baran: are you also drinking today ? characters to be zeroed out is from dbbi faed is : B,E,G,I xDD from the word beginning hehehe
- *Nota:* Christmas 2021 hint: the other door is still a thing; prime numbers are required to proceed; 'along the way some characters need to be zeroed out'.

### `#8301` · 2022-12-02 12:14 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** It is meant to be solved.
- *Nota:* 'It is meant to be solved.'

### `#8307` · 2022-12-02 12:36 · `META` · tags=`[]`
- **Jrk (@SoWut):** There might be a hint coming but not too soon.
- *Nota:* A hint might come, not soon.

### `#8309` · 2022-12-02 22:45 · `BANTER` · tags=`[]`
- **Responde a (`#8308` id:690769341):** What is easier? To find the answer to this puzzle or to discover the physics Theory of Everything?
- **Jrk (@SoWut):** I'm not exactly sure how long it would take to discover that theory so I can't really tell 🤔.
- *Nota:* Theory-of-everything quip (see 2023: 'still a valid path').

### `#8311` · 2022-12-11 15:30 · `CONFIRM` · tags=`['COS']`
- **Responde a (`#8310` @barrystyle):** 
- **Jrk (@SoWut):** .... That is very specific
- **Respuestas:** `#8320` @zeroxcolombo: It was inevitable | `#8441` @barrystyle: i now understand the significance of this | `#25967` @jazzy2b: also with yin yang could it be referring the number 69? Jrk Bgrt said it was "specific" but the picture of the yin yang is actually the incorrect way to draw yi | `#48645` @fck_tic: What is specific here ? | `#68793` @loginwashere: Was it about the book or the yin yang ☯️ concept itself?
- *Nota:* To barrystyle's image of the Time-Life book 'Cosmic Duality': 'That is very specific'.

### `#8315` · 2022-12-11 15:33 · `CONFIRM` · tags=`['COS']`
- **Jrk (@SoWut):** If the puzzle is solved you'll see how scary specific that is 😂
- **Respuestas:** `#16839` id:1690548820: here | `#64218` id:1465192424: THIS MESSAGE
- *Nota:* 'If the puzzle is solved you'll see how scary specific that is' — the Cosmic Duality book is close to the solution.

### `#8328` · 2023-01-09 04:52 · `CONFIRM` · tags=`['COS']`
- **Jrk (@SoWut):** @barrystyle, provided a very specific hint already.
- **Respuestas:** `#8329` @janusz_baran: sumlist matrix -contains prime numbers ? xD
- *Nota:* '@barrystyle provided a very specific hint already' — the Time-Life 'Cosmic Duality' book cover (#8310).

### `#8330` · 2023-01-09 10:10 · `HINT` · tags=`['PRIMES']`
- **Jrk (@SoWut):** At least prime number is very important to get any further.
- **Respuestas:** `#8333` @Mikejones90212: C'mon man give us something more I'm on almost 3 years of this puzzle that turned my hair grey and my wife left me | `#10881` id:5939972373: read it yourself here I didn't say it | `#26225` @Mikejones90212: Number or numbers it's like correcting fourty and forty
- *Nota:* 'At least prime number is very important to get any further.' Third creator statement on primes.

### `#8339` · 2023-01-11 08:45 · `NOISE` · tags=`[]`
- **Responde a (`#8333` @Mikejones90212):** C'mon man give us something more I'm on almost 3 years of this puzzle that turned my hair grey and my wife left me
- **Jrk (@SoWut):** (media/sticker)
- *Nota:* Emoji, sticker or reaction without text.

### `#8340` · 2023-01-11 08:46 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Mini apologies for this Jeremy gif, couldn't help myself.
- *Nota:* Apology for a gif.

### `#8342` · 2023-01-12 00:23 · `META` · tags=`['HINT2023']`
- **Jrk (@SoWut):** Rumour has it a new hint is to be expected within 2 months from now.
- **Respuestas:** `#8343` @Coinbaas_dotcom: Pohh | `#8482` id:1526224701: so any new hint for the past two months🥹
- *Nota:* A new hint expected within two months (it came 23 Feb 2023).

### `#8349` · 2023-01-12 11:02 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** We obviously did this to have a chance at ending up in the Guinness Book for creating the lamest puzzle ever.
- **Respuestas:** `#8350` id:690769341: Are chances to solve less than 2^-256? | `#36472` @ate88888: You've already won. Please take the money prize out and give us the solution to the puzzle so we know this is solveable.
- *Nota:* 'Lamest puzzle ever' joke.

### `#8352` · 2023-01-12 11:07 · `CONFIRM` · tags=`['SAL']`
- **Jrk (@SoWut):** I checked a certain GitHub yesterday, for whoever set that up, nicely done. You guys are really getting close.
- **Respuestas:** `#52820` @piandonehalf: ^
- *Nota:* He read a community GitHub write-up: 'nicely done, you guys are really getting close' (Jan 2023).

### `#8353` · 2023-01-12 11:08 · `BANTER` · tags=`[]`
- **Responde a (`#8350` id:690769341):** Are chances to solve less than 2^-256?
- **Jrk (@SoWut):** At least higher than sqrt(-1).
- **Respuestas:** `#8355` id:690769341: Imaginary puzzle has an imaginary answer?
- *Nota:* 'Higher than sqrt(-1)'.

### `#8354` · 2023-01-12 11:09 · `HINT` · tags=`['TOE']`
- **Jrk (@SoWut):** Focussing on the theory of everything is also still a valid path to reaching the private key.
- **Respuestas:** `#8357` id:690769341: Theory of everything doesn't exist yet | `#8362` @nb_stranger: Great hint, I trying to apply it long time, but… | `#17274` id:5260693904: link to actual theory post | `#69640` @coinionaire: I wonder if that is still valid or just cornered so weirdly that you cannot reach it from the current stage
- *Nota:* 'Focussing on the theory of everything is also still a valid path to reaching the private key.' An alternate route exists.

### `#8356` · 2023-01-12 11:10 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** An imaginary puzzle would.
- *Nota:* 'An imaginary puzzle would.'

### `#8358` · 2023-01-12 11:13 · `NOISE` · tags=`[]`
- **Responde a (`#8308` id:690769341):** What is easier? To find the answer to this puzzle or to discover the physics Theory of Everything?
- **Jrk (@SoWut):** (media/sticker)
- **Respuestas:** `#8359` id:690769341: 🤔
- *Nota:* Emoji, sticker or reaction without text.

### `#8360` · 2023-01-12 11:15 · `META` · tags=`['PRIZE']`
- **Jrk (@SoWut):** Just be clear. My apologies for this puzzle not to be too easy. I'm aware it might appear unsolvable, but it's not. If you find the answer now, the remaining 2.5 btc is well deserved... Or 5, who knows.
- **Respuestas:** `#8361` @AndyFroz: Why 5 btc? Was the half (2.5 btc) transferred to another puzzle address? 😊And the solver could receive prizes from both addresses... | `#8363` @TrinitasUnitas: I think it's a great puzzle! 😁Every time I have a little bit of extra time, i try to solve it. Nothing yet tho but I'm not giving up. Try hold it unsolved longe | `#27219` id:1077040807: one rabbi will say yes the other rabbi will say no | `#29724` @ate88888: based on this messages , i believe there is several private keys and the total prize is still the same. | `#29759` @Devo6589: Jrk this is a beautiful puzzle I’ve been solving for weeks, and I know I’m so close..I’ve found every clue and utilized every tool I’ve understood everything as
- *Nota:* The puzzle may look unsolvable but is not; the remaining 2.5 BTC goes to whoever solves it.

### `#8364` · 2023-01-12 16:05 · `META` · tags=`['PRIZE']`
- **Responde a (`#8361` @AndyFroz):** Why 5 btc? Was the half (2.5 btc) transferred to another puzzle address? 😊And the solver could receive prizes from both addresses...
- **Jrk (@SoWut):** Every btc halving the price will half too.
- **Respuestas:** `#24382` id:5260693904: here | `#24387` id:5260693904: oh and this is for confirmation of if the prize will get halved again or not too (unless this is actually about the "price" and possibly a hint) | `#59078` @piandonehalf: ^
- *Nota:* Halving policy restated.

### `#8368` · 2023-01-12 17:47 · `NOISE` · tags=`[]`
- **Responde a (`#8367` id:690769341):** Who knows...
- **Jrk (@SoWut):** 👆
- *Nota:* Emoji, sticker or reaction without text.

### `#8385` · 2023-01-25 14:59 · `NOISE` · tags=`[]`
- **Jrk (@SoWut):** 42
- **Respuestas:** `#8386` @nb_stranger: It’s true | `#8389` @TrinitasUnitas: More like 14 | `#8435` @janusz_baran: thanks for expanding my fantasies :D | `#24483` id:5730436650: he means the answer for everything
- *Nota:* Emoji, sticker or reaction without text.

### `#8438` · 2023-02-02 14:47 · `BANTER` · tags=`[]`
- **Responde a (`#8436` @barrystyle):** LOL I swear you euro types have something wrong with you
- **Jrk (@SoWut):** I'm staying out of this one 😅
- **Respuestas:** `#8439` @janusz_baran: Is there something in my drunken thoughts that I wrote ? XDDDDD
- *Nota:* Staying out of a squabble.

### `#8446` · 2023-02-23 23:20 · `HINT` · tags=`['COS', 'HINT2023']`
- **Jrk (@SoWut):** 00100110 10100110 11001110 10010110 10110110 11110110 01001110 00001110 10011110 10000110 11101110 10000110 10100110 01101110 10010110 11100110 10100110 10101110 01001110 00101110 10000110 11001110 10010110 00001110 10100110 00101110 11001110 00101110 11001110 10000110 00110110 10011110 01001110 10100110 01101110 00101110 10010110 11100110 01110110 10010110 10100110 10100110 11001110 00101110 11110110 01110110 10100110 01001110 10101110 11110110 10011110 00101110 10101110 01000110 11001110 10100110 10011110 10100110 01001110 10101110 11110110 10011110 01100110 11110110 00101110 01110110 11110110 01001110 01100110 01110110 10010110 11001110 00101110 10010110 00100110 01001110 11110110 11101110 11001110 11001110 10000110 00001110 10100110 00010110 00101110 10011110 10000110 11101110 10000110 10100110 01101110 10010110 11100110 00101110 01110110 11110110 11101110 10100110 11101110 11100110 01110110 10000110 10011110 01110110 10010110 10011110 10100110 11000110 10010110 11110110 00010110 11000110 10010110 00010110 11000110 01001110 10000110 10100110 01001110 11110110 01100110 10100110 01000110 11001110 00100110 01001110 11110110 11101110 00101110 11001110 10000110 00110110 00101110 11001110 10010110 00110110 10110110 10101110 11001110 00011110 10010110 01001110 00101110 10000110 10110110 11001110 10100110 10110110 10010110 01001110 00001110 10100110 10101110 00110110 01000110 11101110 11110110 00110110 00110110 10100110 10011110
- **Respuestas:** `#8573` @PversusZomBeeez: givetitonesecond to see the qr code but do not forget to convert the space... oh! you should choose some. | `#11341` id:5939972373: well not everyone on this group knew check it bro | `#23473` @theseedisplanted: I think it is content of Cosmic Duality | `#39578` @CoruNethron: Here | `#40727` @sha256ppy: first reference to yingyang | `#52921` @Zskach: this
- *Nota:* THE master hint (binary, bit-reversed then byte-reversed): yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang wewontgiveawaythepassword itsinfrontofyoureyesbutyourenotseeingit verylaststepisatruegiveaway promised.

### `#8472` · 2023-03-03 09:47 · `NOISE` · tags=`[]`
- **Jrk (@SoWut):** 🐰
- *Nota:* Emoji, sticker or reaction without text.

### `#8483` · 2023-04-08 02:53 · `NOISE` · tags=`[]`
- **Responde a (`#8448` id:419791047):** reversed binary: yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyangwewontgiveawaythepassworditsinfrontofyoureyesbutyourenotseeingitverylaststepisatruegiveawaypromised
- **Jrk (@SoWut):** 👆🤷‍♂
- *Nota:* Emoji, sticker or reaction without text.

### `#8491` · 2023-04-14 17:41 · `META` · tags=`[]`
- **Jrk (@SoWut):** It can be solved, albeit very difficult as you have to understand how to interpret all the hints. Currently we are not planning to release any new hints soon.
- **Respuestas:** `#8493` @zilvetto: what if I told you that you can release a hint without planning? 😆 | `#9113` id:6249502156: according to this it's about how we connect and interpret the hints | `#11344` id:5939972373: sure those hints were all in riddles
- *Nota:* Solvable but very difficult: you must interpret ALL the hints; no new hints soon.

### `#8569` · 2023-06-10 06:39 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** Correct. / - / No. / - / Can't say anything about this.
- **Respuestas:** `#8576` @PversusZomBeeez: nice trip.
- *Nota:* Three answers to a solver's three questions: 'Correct. No. Can't say anything about this.' (question text not preserved).

### `#8773` · 2023-08-03 19:50 · `META` · tags=`['COS']`
- **Responde a (`#8771` @zilvetto):** @SoWut please shine us some 'light'
- **Jrk (@SoWut):** Ok ok ok ok. I can't hold this one any longer.
- *Nota:* 'I can't hold this one any longer' — precedes #8774.

### `#8774` · 2023-08-03 19:51 · `HINT` · tags=`['COS', 'SAL']`
- **Jrk (@SoWut):** Are you really looking for just the btc...?
- **Respuestas:** `#8784` @zilvetto: is this the hint? sorry, this puzzle made me trust noone, not even myself, so just want to be clear 😁 | `#8821` id:6249502156: Dang it!! still can't figure what it means | `#25218` @theseedisplanted: b = 2 t = 20 c = 3 2203 is a prime | `#26232` @theseedisplanted: I found what that means | `#26241` @theseedisplanted: right now we are not only looking for the BTC, but also for Satoshi, which is the second prime for the duality problem | `#28234` @ate88888: .
- *Nota:* 'Are you really looking for just the btc...?' — implies the endgame yields more than a coin (community reads it against the 'btcseed' find and the 'obscure intel' of #24627).

### `#8787` · 2023-08-03 20:28 · `CONFIRM` · tags=`['COS']`
- **Responde a (`#8784` @zilvetto):** is this the hint? sorry, this puzzle made me trust noone, not even myself, so just want to be clear 😁
- **Jrk (@SoWut):** Might be. Wish I had said nothing though.
- **Respuestas:** `#8789` @zilvetto: at least the chatroom is a little more active now :-)!
- *Nota:* #8774 'might be' a hint; wishes he had said nothing.

### `#8795` · 2023-08-03 20:33 · `CONFIRM` · tags=`['SAL']`
- **Responde a (`#8791` id:6249502156):** But you can confirm if there is indeed a 3rd door that is yet to be found right?
- **Jrk (@SoWut):** I saw that you guys got really really far already.
- *Nota:* 'You guys got really really far already' (Aug 2023).

### `#8796` · 2023-08-03 20:34 · `CONFIRM` · tags=`['SAL', 'COS']`
- **Jrk (@SoWut):** Actually, the hardest part is done.
- **Respuestas:** `#11347` id:5939972373: yeah this is a hint and the simplest is harder than the hardestest | `#24893` @ate88888: dbbi/faed should be not that hard.. | `#54264` @Zskach: . | `#57489` @theseedisplanted: @gartleycash | `#65426` @piandonehalf: hardest part is d one | `#68494` @satecenter: .
- *Nota:* 'Actually, the hardest part is done.' What remained after Aug 2023 is easier than what had been solved.

### `#9586` · 2023-08-06 11:22 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** It wasn't cryptic enough before?
- *Nota:* 'It wasn't cryptic enough before?'

### `#9592` · 2023-08-06 12:05 · `META` · tags=`[]`
- **Responde a (`#9588` id:6249502156):** Do you wish for puzzle to get solved or you would want it to stay as it is until the next halving?
- **Jrk (@SoWut):** I wish only for that the puzzle provided some exciting pieces of information. That others have learned something new and that for some it is simply entertaining. I hope that the person who connects the last pieces for the 'main price' will thus get its hands on the private key and hold or spend it wisely, but mostly enjoy it. And lastly, I hope to witness the day that the last scene of mr. Robot becomes a reality.
- **Respuestas:** `#13236` @rb_6969: That is a valid question since phase 3 was reached. Jrk mentioned that pieces will be connected to solve the main puzzle. | `#13892` @Saberto_0th: I just binged the whole series. In the last scene the real Elliot awakens having conquered his demons. | `#13899` id:5939972373: Elliot Alderson - Mr Robot Thomas Anderson - Neo - Matrix Wassup with Anderson and the creator of the puzzle? | `#24381` id:5260693904: here | `#24982` @theseedisplanted: Jrk also mentioned mr. Robot in a message | `#28235` @ate88888: .
- *Nota:* What he wishes for: that the puzzle taught and entertained.

### `#9593` · 2023-08-06 12:05 · `BANTER` · tags=`[]`
- **Responde a (`#9591` @silver_anth):** is Jrk a secret cyber criminal?
- **Jrk (@SoWut):** In the eye of the beholder, for sure 😊.
- *Nota:* Cyber-criminal joke.

### `#9595` · 2023-08-06 12:09 · `META` · tags=`[]`
- **Jrk (@SoWut):** Technically my friends and family can get to all my data if they'd work together. In that scenario, don't expect a halving of the price.
- **Respuestas:** `#67041` @soliizx: me too
- *Nota:* Friends and family together could reach his data; then no halving.

### `#9597` · 2023-08-06 12:11 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Hahaha good one. I thought of a 24h Killswitch, but nah. Can't be bothered :D! Instead.
- **Respuestas:** `#9618` @zilvetto: do it. and set the timer to Forever
- *Nota:* Kill-switch joke.

### `#9599` · 2023-08-06 12:12 · `HINT` · tags=`['COS']`
- **Jrk (@SoWut):** Probably the last hint: /  / Once you hit a "ying yang", you'll be able to solve it the same day.
- **Respuestas:** `#9602` id:775005331: @SoWut hit or hint? | `#35827` @Purupc: And people don't create a ying yang type rabbits or anything, i guess we will probably see it process itself ...just a microstep needed and it will be domino co | `#41517` @Heellrzz: ☯️ | `#55474` @Zskach: . | `#64410` @king1000b: Any hint after reaching this?
- *Nota:* 'Probably the last hint: Once you hit a ying yang, you'll be able to solve it the same day.' The yinyang step is the giveaway; what precedes it is the wall.

### `#9601` · 2023-08-06 12:13 · `META` · tags=`[]`
- **Responde a (`#9598` @mpegmpeg):** I won’t lie, after such an obscure puzzle that the best teams haven’t been able to solve yet, a warning that you might go MIA makes it sound a bit sketchy…
- **Jrk (@SoWut):** Chance is small though. Merely an fyi, bit dramatic as stated earlier.
- *Nota:* Chance of him disappearing is small; just an fyi.

### `#9603` · 2023-08-06 12:14 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** Both?
- *Nota:* 'Both?' (ambiguous reply).

### `#9607` · 2023-08-06 12:19 · `CONFIRM` · tags=`['SAL', 'COS']`
- **Responde a (`#9605` @silver_anth):** @SoWut any chance you can tell us if there is another URL to find? otherwise I am going to do a big brute force haha
- **Jrk (@SoWut):** No need. You have all the info.
- *Nota:* Another URL to find? 'No need. You have all the info.'

### `#9608` · 2023-08-06 12:19 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Good to see you again btw.
- *Nota:* Greets a returning solver.

### `#9611` · 2023-08-06 12:20 · `META` · tags=`[]`
- **Jrk (@SoWut):** No hints 🤡
- *Nota:* No hints.

### `#9615` · 2023-08-06 12:21 · `META` · tags=`[]`
- **Responde a (`#9609` @silver_anth):** I've been lurking for years recharging, finally want to get back in and solve this
- **Jrk (@SoWut):** My hat off to you, and you know why 🫡.
- **Respuestas:** `#57320` @piandonehalf: ^ , ask your admin
- *Nota:* Hat off to an early solver ('you know why').

### `#9616` · 2023-08-06 12:21 · `META` · tags=`[]`
- **Responde a (`#9613` @silver_anth):** Jrk, can you confirm that you will give no hints?
- **Jrk (@SoWut):** Only fair ones. And to everyone.
- **Respuestas:** `#9621` @SoWut: To answer your question 'fully', from here on, high likely no hints anymore. But if somehow you all can't solve it from here in the next few years (which I deem
- *Nota:* Only fair hints, and to everyone.

### `#9621` · 2023-08-06 12:43 · `META` · tags=`[]`
- **Responde a (`#9616` @SoWut):** Only fair ones. And to everyone.
- **Jrk (@SoWut):** To answer your question 'fully', from here on, high likely no hints anymore. But if somehow you all can't solve it from here in the next few years (which I deem unlikely given the state of the solving process), then I might feel the need to give an additional hint, as I couldn't happily live with the idea that some would think that this was a scam. Note, that I hope not to have to give another hint as it would probably be a give away. Good luck to you all!
- **Respuestas:** `#9622` @zilvetto: thank you for a great puzzle Jrk | `#9623` @nb_stranger:  | `#9624` @zilvetto: and my usual - "You're going to help us Mr Anderson, whether you like it, or not" 😅 | `#37328` @theseedisplanted: few years passed. maybe it is time to release a hint?
- *Nota:* From here on most likely no more hints; if unsolved in the next few years he may reconsider.

### `#9627` · 2023-08-06 12:49 · `CONFIRM` · tags=`['SAL']`
- **Responde a (`#9626` @zilvetto):** unless Jrk thinks we already know something, which we do not
- **Jrk (@SoWut):** Something was solved rather... remarkable.
- **Respuestas:** `#9628` @zeroxcolombo: Has anyone passed the salvation part? | `#9634` id:1239434587: When did this happen.. may I ask? | `#17149` id:1690548820: im very curious what he meant by this | `#33667` @eeriesignals: Let's not forget that although the puzzle is unsolved, it's been years and we may have a solution in the group, but with some minor bug | `#51800` @piandonehalf: said after someone solved oi ciphers | `#56520` @aRandomString: Read from there, a few messages
- *Nota:* 'Something was solved rather... remarkable' (Aug 2023).

### `#9629` · 2023-08-06 12:53 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** Partly.
- *Nota:* 'Partly.' — a solver's claim is partly right.

### `#9631` · 2023-08-06 12:56 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** I won't!
- *Nota:* 'I won't!'

### `#9632` · 2023-08-06 13:00 · `META` · tags=`[]`
- **Jrk (@SoWut):** Ok, although I somehow feel the need to have my eyes at this chat all for sudden it's time for me to shut up again and see my little ones play in an obstacle parc here on France. Ciao!
- **Respuestas:** `#9633` @zilvetto: ❤️ | `#51799` @piandonehalf: ^
- *Nota:* Signing off for the day.

### `#9636` · 2023-08-06 17:23 · `META` · tags=`[]`
- **Responde a (`#9634` id:1239434587):** When did this happen.. may I ask?
- **Jrk (@SoWut):** I have no clue.
- *Nota:* No clue when something happened.

### `#9639` · 2023-08-06 18:39 · `CONFIRM` · tags=`['SAL']`
- **Jrk (@SoWut):** Correct. Well, technically, you'll need the internet to claim the prize in the end 🤔.
- **Respuestas:** `#26784` id:6399649937: .
- *Nota:* 'Correct' — no internet needed, except to claim the prize at the end.

### `#12653` · 2023-08-29 18:06 · `CONFIRM` · tags=`[]`
- **Responde a (`#12580` @Saberto_0th):** Jrk has stated that the blockchain messages are not his and are not part of the puzzle
- **Jrk (@SoWut):** Correct
- *Nota:* The blockchain (OP_RETURN) messages are NOT his and NOT part of the puzzle.

### `#16624` · 2023-11-24 14:05 · `CONFIRM` · tags=`['SAL', 'COS']`
- **Jrk (@SoWut):** There's a question multiple people have asked me. "Given the available knowledge, is internet still required to solve it?" /  / Nope
- **Respuestas:** `#16627` id:5730436650: the only thing we need to know if the yellow blue primes is decode for the dbddi or we still need to decode this part | `#21718` id:1690548820: this is interesting and | `#35846` @eeriesignals: Salph is discovered and is in the "public domain".
- *Nota:* 'Given the available knowledge, is internet still required to solve it?' → Nope.

### `#20223` · 2024-01-26 17:21 · `CONFIRM` · tags=`['KEY']`
- **Responde a (`#20221` id:6501279574):** Please say me what format key we are all searching? Answer only this question, maybe PM.
- **Jrk (@SoWut):** Regular Bitcoin Private key
- **Respuestas:** `#20225` id:6501279574: Thank you | `#22033` id:1690548820: this means
- *Nota:* Key format: 'Regular Bitcoin Private key'.

### `#23159` · 2024-03-26 17:05 · `LORE` · tags=`['COS']`
- **Responde a (`#23155` @Linux1010):** Tell me one thing, @SoWut. Are you a one or a zero? This is the question you need to ask yourself. Are you a yes or a no? Will you act or not? You won't give any hints: you have decided to do nothing, to say no, to be my
- **Jrk (@SoWut):** I prefer superpositions 😉.
- **Respuestas:** `#23161` @Linux1010: Sure, there are grays... but when you come right down to it, at its core, beneath every choice, there's either a one or a zero. At the moment you have chosen to
- *Nota:* 'Are you a one or a zero?' → 'I prefer superpositions.' Duality theme.

### `#23200` · 2024-03-27 16:41 · `CONFIRM` · tags=`['P0']`
- **Responde a (`#23193` @Mr_Robbit):** What do you think this picture looks like?
- **Jrk (@SoWut):** Sqaures and a rabbit?
- **Respuestas:** `#23204` @Heellrzz: I noticed that people no longer talk about anyone progressing in Puzzle | `#23210` @Mr_Robbit: I saw a yinyang picture | `#23212` @Mr_Robbit: Claude3 vs gpt4 | `#23213` @Mr_Robbit: One of the prime is crucial | `#23214` @Mr_Robbit: But I can't find a scheme to verify it, I seem to have found it in dbbib but again I'm not sure | `#23264` @eaZy_dizzy: The rabbit tells you where to start from And where you’re heading and the yellow blue primes tells you in what direction
- *Nota:* The genesis picture 'looks like squares and a rabbit' — no hidden picture claimed.

### `#24627` · 2024-04-20 00:15 · `HINT` · tags=`['COS', 'PRIZE']`
- **Jrk (@SoWut):** For those that still haven't solved the puzzle. There are few prizes to win besides the banter in this chat. A private key, some 'obscure' intel, or what I hope most of you have discovered by now, the most obvious reason to make sure you hold on to Bitcoin 😉.
- **Respuestas:** `#24791` @theseedisplanted: So the private key is shared in the chat? | `#24798` @theseedisplanted: he clearly said “a private key” | `#24843` id:6043738308: when will the next hint come ? | `#34039` @wSmoothOperator: Is this still a thing @SoWut
- *Nota:* Prizes still to win: 'a private key, some obscure intel, or what I hope most of you [got]' — the solution contains intel besides the key.

### `#32579` · 2024-11-29 10:28 · `HINT` · tags=`['COS']`
- **Jrk (@SoWut):** At this point, I don't know what to hint, without ruining it for those that might find it. If you guys got 1 microstep further, the puzzle will likely be solved the same day. /  / I could come up with some empty cryptic bs hint, but that would be lame too. /  / And in the end, good puzzles don't need hints, hence this puzzle appears to be a tiny bit shitty sometimes.
- **Respuestas:** `#32583` @theseedisplanted: so 1 microstep further brings us to "yinyang" | `#32584` @OthersideAI: All those hints are like similar poles of a magnet that do not attract each other. | `#32586` @BeastStep: Difference: a way in which people or things are different. If you understand the difference between the red rose and the black, then you have the knowledge of d | `#32589` @OthersideAI: ...IT REMAINS A BURDEN TO SEDULOUSLY AVOID IT IT IS NOT UNEXPECTED... is the double IT a typo , cause in the movie it is AVOIDED ????
- *Nota:* 'If you guys got 1 microstep further, the puzzle will likely be solved the same day' (Nov 2024). The wall is one small step.

### `#32613` · 2024-11-29 10:47 · `LORE` · tags=`[]`
- **Responde a (`#32600` @Saberto_0th):** What character do I have to imagine myself as?
- **Jrk (@SoWut):** I think I'll be going for ASCII 127 myself. But not overly dramatic.
- **Respuestas:** `#32615` @theseedisplanted: ourfirsthintisyourlastcommand = your last command = last command in the ASCII table is 'DEL' (delete) with ASCII value of 127 which is a prime number | `#32616` @Saberto_0th: Are you telling me to go rub one out? | `#32635` @BeastStep: Is the valid mnemonic from the binary code of the matrix a coincidence? | `#42638` @CoruNethron: Double 127 would be 0xFE as well
- *Nota:* 'I'll be going for ASCII 127 myself' (DEL) — a joke about which character to be.

### `#32640` · 2024-11-29 10:57 · `BANTER` · tags=`[]`
- **Responde a (`#32617` @aRandomString):** So Jrk, are you safe or the MIA thing is a possibility still ?
- **Jrk (@SoWut):** I think I'm fine - gladly I don't feel that weird anxiety anymore. However, I do expect that in about 18 years my government might have to notify me that I've been 'under investigation' for a while. But don't worry about me; me, family and friends are doing great!
- *Nota:* He is fine; government joke.

### `#32644` · 2024-11-29 10:58 · `META` · tags=`[]`
- **Responde a (`#32627` @silver_anth):** Jrk can't even say a joke without it being seen as a hint hahaha
- **Jrk (@SoWut):** This is so true. I must say, with that in mind, it makes typing any message here a bit more challenging.
- **Respuestas:** `#32646` @BeastStep: We can introduce the rule "do not ask the admins for hints" )) | `#32898` @BeastStep: .
- *Nota:* Every joke gets read as a hint, which makes posting hard.

### `#32647` · 2024-11-29 11:00 · `ADMIN` · tags=`[]`
- **Jrk (@SoWut):** Admins
- *Nota:* Admins.

### `#32659` · 2024-11-29 11:02 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Happiness.
- **Respuestas:** `#32662` @Saberto_0th: Definitely a hint | `#32663` @TLkLrg: Hate 😂
- *Nota:* Happiness.

### `#32671` · 2024-11-29 11:06 · `BANTER` · tags=`[]`
- **Responde a (`#32666` @Saberto_0th):** That's actually a good idea. It's an infinite key
- **Jrk (@SoWut):** You only need the last number of pi and it might get you somewhere.
- **Respuestas:** `#32673` @TLkLrg: For that we need ramanujan | `#32674` @OthersideAI: Don't get us more confused than we already are , searching for nothing 😂 | `#72939` @GIGAPOWER01: 😑
- *Nota:* 'You only need the last number of pi.'

### `#32687` · 2024-11-29 11:13 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** I already have gray hair unfortunately.
- **Respuestas:** `#32706` @Saberto_0th: Look into NMN. Pretty good supplement for alot of age related things and very safe
- *Nota:* Gray hair.

### `#32690` · 2024-11-29 11:15 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Maybe Bryan Johnson has an answer for my hair.
- **Respuestas:** `#32694` @Saberto_0th: Ohhh I love that guy!
- *Nota:* Bryan Johnson joke.

### `#32695` · 2024-11-29 11:20 · `BANTER` · tags=`[]`
- **Responde a (`#32686` @Mikejones90212):** what is that ^ @SoWut 0
- **Jrk (@SoWut):** Pimeyes leads me to a festival thingy in the Netherlands. Is this a puzzle?
- **Respuestas:** `#32855` @Mikejones90212: I can't believe you know about Pimeyes heh
- *Nota:* Pimeyes joke.

### `#32699` · 2024-11-29 11:23 · `CONFIRM` · tags=`['P0']`
- **Responde a (`#32696` @theseedisplanted):** why does the puzzle have 2 different pages (/PUZZLE and /puzzle), you never said anything about it?
- **Jrk (@SoWut):** Not sure why but I suppose it doesn't affect the puzzle.
- **Respuestas:** `#32708` id:7731476133: Well there has to be a reason considering one of the pages says GSMG MEGANIGMA and the image doesn't contain the QR code. I refuse to believe that it doesn't af
- *Nota:* /PUZZLE and /puzzle pages: the difference 'doesn't affect the puzzle'.

### `#32701` · 2024-11-29 11:25 · `META` · tags=`[]`
- **Jrk (@SoWut):** Could be, it has been years and we had a few FE guys working on it.
- **Respuestas:** `#32702` @OthersideAI: FEFE 😅😂 | `#42637` @CoruNethron: Could I join em?
- *Nota:* Front-end devs worked on the site over the years.

### `#32705` · 2024-11-29 11:28 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Yeah, what can I say? In a way, it's a pretty smart by mr Sailor, and Bitcoin is built to withstand this shenanigans anyway.
- *Nota:* Saylor quip.

### `#32707` · 2024-11-29 11:29 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Yeah NAD is great.
- *Nota:* Supplements.

### `#32711` · 2024-11-29 11:30 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** I only take ~80 supplements daily, nothing crazy 😅.
- **Respuestas:** `#32712` id:7731476133: I'm getting up there now after being chronically sick for over 2 years. | `#42636` @CoruNethron: If you would take two times more for a three days in row... (~0x80) + (~0x80) is FE And three days... it's FEFEFE !
- *Nota:* Supplements.

### `#32715` · 2024-11-29 11:32 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Blueprint is sort of the leading list at this point.
- **Respuestas:** `#32730` @silver_anth: can't agree with melatonin being on that list. that can really screw with your circadian rhythm and suppress your natural production of it
- *Nota:* Blueprint.

### `#32719` · 2024-11-29 11:34 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** I mean, if you guys don't solve it anytime soon I'll have to try and stay alive till the year 2145.
- **Respuestas:** `#32721` @BeastStep: You can entrust this to your children. | `#32860` @conner2183: why stay alive till year 2145 and not say alive to year 2146 🤔
- *Nota:* Stay alive till 2145.

### `#32724` · 2024-11-29 11:37 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** I explain them a lot but I don't want them to know about BTC yet, having this unhealthy fear for btc kidnapping.
- **Respuestas:** `#32725` id:7731476133: Oh. That explains the you going missing part.
- *Nota:* Kids and BTC.

### `#32728` · 2024-11-29 11:39 · `BANTER` · tags=`[]`
- **Responde a (`#32726` id:7731476133):** What did you doo 🤣
- **Jrk (@SoWut):** Enjoying life, mostly 😉.
- *Nota:* Enjoying life.

### `#32741` · 2024-11-29 11:47 · `BANTER` · tags=`[]`
- **Responde a (`#32730` @silver_anth):** can't agree with melatonin being on that list. that can really screw with your circadian rhythm and suppress your natural production of it
- **Jrk (@SoWut):** Yeah, heard this argument before. Haven't used it myself for years. Bryan is a bit.. extreme, and his team of doctors probably concluded that it's good for him. Also, there aren't many studies that have concluded that long term low dose usage would do any damage. /  / In the end there's no perfect static setup, as we're all a bit different.
- **Respuestas:** `#32750` @silver_anth: yeah this is definitely true, we barely understand the million differences in our genetics between each person and how our bodies will behave differently to any
- *Nota:* Melatonin.

### `#32748` · 2024-11-29 11:51 · `BANTER` · tags=`[]`
- **Responde a (`#32735` @silver_anth):** I'm taking a year off at the moment but was working in internal medicine
- **Jrk (@SoWut):** Another doctor in my room states that these are indeed the typical puzzle doctors 😉.
- **Respuestas:** `#32749` @Saberto_0th: Your puzzle is a challenging chronic illness
- *Nota:* Puzzle doctors.

### `#32755` · 2024-11-29 11:54 · `BANTER` · tags=`[]`
- **Responde a (`#32752` @Saberto_0th):** AI in 20 years will help
- **Jrk (@SoWut):** Already better than many doctors... especially for discovering very unlikely cases.
- *Nota:* AI vs doctors.

### `#32767` · 2024-11-29 12:03 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** I'd quit that if you want quality sleep. I used it so much, my body can't deal with it anymore. After a week or 2 you'll start dreaming again.
- *Nota:* Sleep advice.

### `#32770` · 2024-11-29 12:05 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Ah sorry, I missed that. I used a gram daily, for years. 😅
- **Respuestas:** `#62447` @Tarmo_K: this mention among other substance related comments
- *Nota:* A gram daily.

### `#32772` · 2024-11-29 12:06 · `NOISE` · tags=`[]`
- **Responde a (`#32763` @aRandomString):** Did you try with the basics arch?, Eat well, exercise, etc..
- **Jrk (@SoWut):** 🫡
- *Nota:* Emoji, sticker or reaction without text.

### `#32773` · 2024-11-29 12:13 · `META` · tags=`[]`
- **Jrk (@SoWut):** Ok, I'm off people 👻. Be good, stay healthy, stack sats and enjoy life.  /  / Ciao! /  / And good luck Admins! (And many thanks in advance, please be fair 😉).
- **Respuestas:** `#59632` @piandonehalf: best hint he offered so far
- *Nota:* Signs off; good luck to the new admins.

### `#39200` · 2025-04-28 16:48 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Ah, no hints? Ok, that's also fine.
- **Respuestas:** `#39202` @prashykr: Pls go ahead 😃 | `#39203` id:368262269: we finaly meet again | `#39209` @ate88888: you shouldn’t listen to that wannabe “smart guy” | `#39573` @zilvetto: exchange a hint for a meme featuring you 🥳
- *Nota:* 'No hints? Ok, that's also fine.'

### `#39206` · 2025-04-28 16:51 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** I have to say, that touching grass thingy is pretty nice.
- **Respuestas:** `#39207` @prashykr: Got it 😂😂😂😂, thanks | `#39215` @silver_anth: this will be the next jrk message interpreted as a hint. calling it now | `#39799` @ate88888: thanks for the hint
- *Nota:* Touching grass.

### `#39208` · 2025-04-28 16:52 · `LORE` · tags=`[]`
- **Responde a (`#39205` @k_ng_1):** Jrk, what do you think about ethereum, is it worth holding 25% in eth or bitcoin only?
- **Jrk (@SoWut):** Yeah, tricky question. You can try to time it (I stopped doing that), but if you understand the puzzle you'll discover that I'd suggest btc only, and don't gamble.
- *Nota:* 'If you understand the puzzle you'll discover that I'd suggest btc only, and don't gamble.' The puzzle carries a Bitcoin-only message.

### `#39217` · 2025-04-28 16:55 · `META` · tags=`[]`
- **Jrk (@SoWut):** I was hinted when eth was 2$. Saw the "DAO" unfold live in front of my eyes with 8000 holders on slack; was allowed to double my eth with all the left over etc, and then swap it to btc. Good old times.
- **Respuestas:** `#40269` id:5730436650: the same of this line
- *Nota:* His ETH/DAO history.

### `#39219` · 2025-04-28 16:56 · `META` · tags=`['PRIZE']`
- **Jrk (@SoWut):** If I'd ever take the funds (I won't), I wouldn't even tell the answer 😈.
- **Respuestas:** `#39220` @theseedisplanted:  | `#39222` @BeastStep:  | `#39473` @ate88888: this guy is an evil | `#39569` @CoruNethron: Best plan ever to solve a puzzle. 1. You take away funds. 2. After enough belikins we start to honestly share all our best ideas here 3. Profit | `#39932` id:5730436650: in the yellow blue prime hint .. he siad we (won't ) give away the password
- *Nota:* He won't take the funds, and wouldn't tell the answer if he did.

### `#39224` · 2025-04-28 16:57 · `HINT` · tags=`['COS']`
- **Jrk (@SoWut):** Did anyone found yingyang? I don't think so, you guys are so smart, when yingyang is reached, 2 hours max.
- **Respuestas:** `#39227` @viceversasx: Yin-yang or yingyang? | `#39233` @silver_anth: is yinyang found after decoding an AES ciphertext? | `#40171` @k_ng_1: and im sorry for the last question about "hit" -> as it's clear here that he did use a more correct wording recently | `#54909` @Zskach: . | `#67175` @andersonvm: How many yingyangs?
- *Nota:* 'Did anyone find yingyang? I don't think so... when yingyang is reached, 2 hours max.' (Apr 2025) The yinyang stage was still unreached; after it the end is quick.

### `#39229` · 2025-04-28 16:58 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Im with alcohol, dont blame me for more typos.
- **Respuestas:** `#55256` @Zskach: .
- *Nota:* Alcohol and typos.

### `#39232` · 2025-04-28 16:59 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Alcohol, and answering this chat go hand in hand somehow.
- **Respuestas:** `#39239` @prashykr: Yup, B**** one | `#70321` @kamsqe: 👀
- *Nota:* Alcohol and this chat.

### `#39234` · 2025-04-28 17:00 · `META` · tags=`[]`
- **Responde a (`#39221` @theseedisplanted):** why you guys added that after 6 years?
- **Jrk (@SoWut):** Que?
- **Respuestas:** `#39235` @theseedisplanted: "<!-- Nice to see you around! Good luck little bunny hunter 😉 -->" | `#39243` @theseedisplanted: I know what you mean. They are "side quest" | `#50457` @piandonehalf: ^
- *Nota:* 'Que?' — did not understand a question about something added after six years.

### `#39237` · 2025-04-28 17:01 · `CONFIRM` · tags=`['COS']`
- **Responde a (`#39233` @silver_anth):** is yinyang found after decoding an AES ciphertext?
- **Jrk (@SoWut):** It’s the next phase, but I await the day someone finally gets there.
- **Respuestas:** `#39240` @sha256ppy: hahahah another one | `#39248` @migaraX: This | `#39783` @theseedisplanted: how can you know that we are at next phase? you said you cant track our progress anymore..
- *Nota:* 'Is yinyang found after decoding an AES ciphertext?' → 'It's the next phase, but I await the day someone finally gets there.' Yinyang is a PHASE after a decryption, not yet reached.

### `#39241` · 2025-04-28 17:02 · `LORE` · tags=`['P32']`
- **Jrk (@SoWut):** Ok, the "better half" is hungry. Which means I'm off 🤗
- **Respuestas:** `#39244` @viceversasx: Sayonara | `#39245` @migaraX: Enjoy, see ya next halving | `#39252` @BeastStep: Is there any answer to primes and ying yang in Lewis Carroll's books? | `#39268` @theseedisplanted: so better half is "husband, wife" or "lovely one" | `#39596` @dgoschmidt: jawbreaker better half lyrics The monster inside me He can't be talked out of anything He's got an appetite Oh no, he's hungry now I just gotta restrain him The | `#39934` id:5730436650: this when he talk about his wife is hungry .. and said (better half ) so the second half its a wife ..
- *Nota:* 'The better half is hungry' — he calls his partner 'better half'; cf. the VIC line 'the private keys belong to half and better half'.

### `#49175` · 2025-09-16 02:24 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** Yes
- *Nota:* 'Yes' (question not preserved).

### `#53342` · 2026-01-01 03:20 · `HINT` · tags=`['HINT2026']`
- **Jrk (@SoWut):** 01001000 01100001 01110000 01110000 01111001 00100000 01101110 01100101 01110111 00100000 01111001 01100101 01100001 01110010 00100001 00100000 01001101 01100001 01101011 01100101 00100000 01110100 01101000 01100101 00100000 01100010 01100101 01110011 01110100 00100000 01101111 01100110 00100000 01100101 01110110 01100101 01110010 01111001 01110100 01101000 01101001 01101110 01100111 00101110 00100000 01001111 01101000 00101100 00100000 01100001 01101110 01100100 00100000 01101000 01100101 01110010 01100101 00100111 01110011 00100000 01100001 00100000 00100010 01110100 01101001 01101110 01111001 00100000 01101000 01101001 01101110 01110100 00100010 00100000 00111100 00110011 00101110
- **Respuestas:** `#53344` @rgvji0: Hahahaha | `#53345` @rgvji0: Happy new year make the best of everything oh and here s a tiny hint <3 | `#53353` @Zskach: Oh, and here's a 'tiny hint' <3 hehe | `#53368` id:7017223323: . | `#53380` @Zskach:  | `#62319` @SellTheDipBro: https://cyberchef.org/#recipe=From_Binary('Space',8)&input=MDEwMDEwMDAgMDExMDAwMDEgMDExMTAwMDAgMDExMTAwMDAgMDExMTEwMDEgMDAxMDAwMDAgMDExMDExMTAgMDExMDAxMDEgMDExM
- *Nota:* New Year 2026 binary: 'Happy new year! Make the best of everything. Oh, and here's a tiny hint <3'. Standard 8-bit ASCII; the 'tiny hint' is the message itself (a tease).

### `#60312` · 2026-03-04 01:29 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** Bingo
- **Respuestas:** `#60317` @d1rtybyrd: so this is about making friends and working together to build a friend ship rather than waste our time being selfish to one another right?
- *Nota:* 'Bingo' to a preceding statement.

### `#60314` · 2026-03-04 01:30 · `HINT` · tags=`['COS', 'PRIZE']`
- **Jrk (@SoWut):** I only need to look at the address. If any of you reaches the next phase, the price is taken in no-time.
- **Respuestas:** `#60319` @CoruNethron: I'll better share my findings and watch the address as well then. 😁 | `#60320` @theseedisplanted: but the problem is that we just lose direction, even confirming 'dbbi... / faed...' are decipherable will help us to understand
- *Nota:* 'I only need to look at the address. If any of you reaches the next phase, the price is taken in no-time.' Reaching the next phase ends the puzzle quickly.

### `#60326` · 2026-03-04 01:36 · `CONFIRM` · tags=`[]`
- **Responde a (`#60323` @d1rtybyrd):** i must ask you does the binary contact info from the website jrk.agency have anything to do with the puzzle jrk.xlsx?
- **Jrk (@SoWut):** Nope. You're not the first to ask.
- *Nota:* The binary contact info on the jrk.agency website is NOT part of the puzzle.

### `#66551` · 2026-07-13 00:27 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Hell yes
- *Nota:* Hell yes.

### `#66555` · 2026-07-13 00:30 · `META` · tags=`['PRIZE']`
- **Jrk (@SoWut):** Anyway, if bip360 is going to be a thing. I have to come up with something.
- *Nota:* If BIP-360 happens he must do something about the prize address.

### `#66559` · 2026-07-13 00:34 · `META` · tags=`[]`
- **Responde a (`#66557` id:7731476133):** Or was it just a spur of the moment decision
- **Jrk (@SoWut):** Well this nearly perfectly phrases it. Yes, I was busy with gsmg and quite obviously linked it too it, but I was in a crazy mood and honestly I still don't know how I got this weird idea to make a puzzle. The rickroll effect inspired me to make an actual puzzle, just to see if I could. It wasn’t a PR stunt until I realized it after I published it. The others didnt fully understand/agree for what I remember.
- *Nota:* Creation story: built while busy with GSMG, in a 'crazy mood'; he doesn't know how he got there.

### `#66560` · 2026-07-13 00:35 · `BANTER` · tags=`[]`
- **Responde a (`#66554` @CoruNethron):** Oh, he is drunk! Load all the social engineering scripts into your ChatGPT's guys!
- **Jrk (@SoWut):** Yeah, fire away.
- *Nota:* 'Fire away.'

### `#66561` · 2026-07-13 00:37 · `META` · tags=`[]`
- **Jrk (@SoWut):** I have these moment where I get into a frenzy and zone in with 800%. A day later I can hardly understand what I have done 🫤. And that is not a joke.
- **Respuestas:** `#66597` id:142464266: Au/ADHD has entered the chat 👋
- *Nota:* He builds in 800% frenzies and can't understand his work a day later — explains the rushed typos.

### `#66564` · 2026-07-13 00:45 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** I don't know right now.
- *Nota:* Don't know.

### `#66568` · 2026-07-13 00:47 · `META` · tags=`[]`
- **Jrk (@SoWut):** Most of you know the puzzle WAAAY better than me at this point. I have a hidden laptop which I haven't touched in years. On that thing... is the actual answer....
- **Respuestas:** `#66569` @zilvetto: please, could you stop drinking/hinting? 😂 if not, at least give us the location so we could drink/hint together | `#70831` @rgvji0: Maybe 15-16 years ago ?
- *Nota:* Solvers know the puzzle better than him now; the actual answer sits on a hidden laptop untouched for years.

### `#66571` · 2026-07-13 00:49 · `META` · tags=`[]`
- **Jrk (@SoWut):** Some of you, can find me. Quite a few in this chat, already met me.
- *Nota:* Some solvers can find him; many have met him.

### `#66573` · 2026-07-13 00:51 · `HINT` · tags=`['KEY']`
- **Jrk (@SoWut):** My close friends have the best chance of solving it (a few tried). But they don't have the skills some of you do.
- *Nota:* 'My close friends have the best chance of solving it... but they don't have the skills some of you do.' The key derives from personally knowable information plus skill.

### `#66574` · 2026-07-13 00:51 · `HINT` · tags=`['KEY']`
- **Jrk (@SoWut):** NOTE: that is a hint.
- **Respuestas:** `#66863` id:95333711: Says "no (more) hints". Provides "hint". | `#66866` @frfiejfoerijfoerjfoe: do you guys think it might be related to this rabbit which is very famous in Netherlands or I am just going insane? https://en.wikipedia.org/wiki/Miffy | `#66874` @ukholboev: Does the close-friends hint apply to a specific public puzzle artifact? If so which artifact? | `#70031` @coinionaire: musical note as said
- *Nota:* 'NOTE: that is a hint' — marks #66573 as a hint.

### `#66576` · 2026-07-13 00:52 · `NOISE` · tags=`[]`
- **Jrk (@SoWut):** Hi
- *Nota:* Emoji, sticker or reaction without text.

### `#66578` · 2026-07-13 00:52 · `NOISE` · tags=`[]`
- **Jrk (@SoWut):** 💯
- *Nota:* Emoji, sticker or reaction without text.

### `#66581` · 2026-07-13 00:53 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Beer, red wine and champagne.
- *Nota:* Drinks.

### `#66582` · 2026-07-13 00:54 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** It kills braincells.
- *Nota:* Braincells.

### `#66584` · 2026-07-13 00:55 · `META` · tags=`[]`
- **Jrk (@SoWut):** Welcome. I feel it a bit off knowing the url (and thus the original puzzle) is "gone".
- *Nota:* Feels off that the original URL is gone.

### `#66586` · 2026-07-13 00:56 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** Nope.
- *Nota:* 'Nope' (question not preserved).

### `#66588` · 2026-07-13 01:01 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** Yes
- *Nota:* 'Yes' (question not preserved).

### `#66589` · 2026-07-13 01:03 · `CONFIRM` · tags=`[]`
- **Jrk (@SoWut):** And IIFF I'm somehow still wrong, which I'm most likely not as I've verified many times back then after some sad rushed mistakes, it's all still solvable with a few stable qubits.
- **Respuestas:** `#66591` @aRandomString: Im sure the IF here boosts confidence 😂 | `#67305` @satecenter: @CoruNethron
- *Nota:* He verified the puzzle many times after the rushed mistakes; it is all still solvable.

### `#66590` · 2026-07-13 01:04 · `META` · tags=`['PRIZE']`
- **Jrk (@SoWut):** But... Bip360 anyone. Thoughts?
- **Respuestas:** `#66594` id:7731476133: Bip360 is a good step forward against quantum computing, but unless you're talking to developers that are passionate about actually working on it, regular peopl | `#66611` @Worldmaker_No1: Bip361, and lets get satoshis bitcoins frozen😁 | `#66880` @piandonehalf: merkle root is the balancing function, same way block header contains the merkle root of the transaction list in that block( which warrants the immutability of 
- *Nota:* BIP-360 thoughts.

### `#66592` · 2026-07-13 01:08 · `HINT` · tags=`['COS']`
- **Responde a (`#66556` id:7731476133):** You know what. @SoWut this isn't a request for a hint but I don't think anyone ever really asked you this publicly. What was your inspiration / desire to create this puzzle?
- **Jrk (@SoWut):** Oh... and before I fall asleep. I want to assume it is quite clear I held quite a secret in my head which I seriously wanted to share with the planet... for those who can understand what I meant...
- **Respuestas:** `#67383` @soliizx: I don't think so. He's talking about an idea👆🏻
- *Nota:* 'I held quite a secret in my head which I seriously wanted to share with the planet... for those who can [find it]' — the payload is a secret, not just a key.

### `#66593` · 2026-07-13 01:10 · `HINT` · tags=`['COS', 'PRIZE']`
- **Jrk (@SoWut):** The "5" btc was never the actual prize. That was only a tiny fraction.
- **Respuestas:** `#66599` @aRandomString: sorry, but what is the point on saying this? Nobody knows how to solve and much less about this.... will only hook more ppl up | `#66661` @Pomyk: You mean you're the Satoshi and the puzzle leads to your "lost" coins? 😁 | `#66876` @PoW_yt: So why cut the reward in half with every Bitcoin halving? It only discourages people and makes it seem like you’re taking the money back | `#67002` @mpegmpeg: this bitcoin maxi stuff is the reason no one serious likes this puzzle tbh; we get it, you bought bitcoin early and held, well done | `#70503` @andersonvm: Can you confirm the total prize? | `#70796` @satecenter: 3 times with this
- *Nota:* 'The 5 btc was never the actual prize. That was only a tiny fraction.'

### `#66595` · 2026-07-13 01:11 · `META` · tags=`['PRIZE']`
- **Jrk (@SoWut):** (And yes, the btc is still available before you fire any questions).
- **Respuestas:** `#67387` @fck_tic: if you can understand this message then you can conclude that to whom he is hinting ? that the btc is there, as we can also check the block chain that prize is 
- *Nota:* The BTC is still available.

### `#66596` · 2026-07-13 01:12 · `META` · tags=`[]`
- **Responde a (`#66594` id:7731476133):** Bip360 is a good step forward against quantum computing, but unless you're talking to developers that are passionate about actually working on it, regular people don't care about anything that doesn't affect price go up/
- **Jrk (@SoWut):** A nation state will at some point hack the currently lost coins, and then keep OR sell it.
- **Respuestas:** `#66598` id:5332961382: gsmg.io/theseedisplanted->423427(len words) is prime. Is this a coincidence? | `#66608` id:7731476133: I didn't think about it that way, you're totally right lmfao | `#70030` @coinionaire: Logical Operation | `#70832` @rgvji0: OR something Else at this time unbeliveable will Happen
- *Nota:* Nation states will crack lost coins.

### `#66600` · 2026-07-13 01:17 · `CONFIRM` · tags=`['COS']`
- **Responde a (`#66599` @aRandomString):** sorry, but what is the point on saying this? Nobody knows how to solve and much less about this.... will only hook more ppl up
- **Jrk (@SoWut):** Some already found it. And understood not to risk it... 🤐
- **Respuestas:** `#67381` id:2104527981: So if I'm reading between the lines, @SoWut it's Satoshi — the solution to the enigma is his original wallet... Hence the dilemma: if you make a move, disappoin
- *Nota:* 'Some already found it. And understood not to risk it... 🤐' — claims some people found the secret and chose not to act.

### `#66604` · 2026-07-13 01:20 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Iykyk
- *Nota:* Iykyk.

### `#66606` · 2026-07-13 01:22 · `BANTER` · tags=`[]`
- **Responde a (`#66605` @aRandomString):** 👍👍 good luck with your alcohol
- **Jrk (@SoWut):** Thanks, already nearly sober again. It's only alcohol, not lsd or ayahuasca with mao-inhibitors.
- *Nota:* Nearly sober.

### `#66609` · 2026-07-13 01:29 · `META` · tags=`[]`
- **Jrk (@SoWut):** Going dark again. Might be in a specific Ibiza club the 15th. HI, ciao and cheers you all ❤️!
- **Respuestas:** `#66610` @hi7d2111362: <3 = ❤️ = ? 😵‍💫 | `#66633` @silver_anth: damn I was 1 month too early, have a good party in the bathroom bar 🕺 | `#66873` id:95333711: Ho was it at Hï ?
- *Nota:* Going dark; may be in an Ibiza club on the 15th.

### `#66884` · 2026-07-16 22:06 · `BANTER` · tags=`[]`
- **Responde a (`#66699` @Nesso81):** @SoWut we'll see you there
- **Jrk (@SoWut):** Where were you?
- **Respuestas:** `#66887` @frfiejfoerijfoerjfoe: IS THIS A HINT???🤪🤪🤪 | `#66901` @Nesso81: I'm very shy, so I didn't dare speak to you—though I did spend the whole night looking for your laptop😂
- *Nota:* Ibiza: where were you?

### `#66889` · 2026-07-16 22:08 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Hello
- **Respuestas:** `#66890` @ThunderTrue: Hi
- *Nota:* Hello.

### `#66891` · 2026-07-16 22:09 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** I saw people were waiting for drunk me.
- **Respuestas:** `#66895` id:8580723420: Hi there, welcome | `#66896` @ThunderTrue: Did you look at them the same way you did in the chat?
- *Nota:* People waited for drunk him.

### `#66893` · 2026-07-16 22:10 · `META` · tags=`[]`
- **Jrk (@SoWut):** Hmm. Meta hunting. Like it.
- *Nota:* 'Meta hunting. Like it.' — solvers tracking him in real life.

### `#66898` · 2026-07-16 22:12 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Had my eyes closed, but still saw double.
- **Respuestas:** `#66899` @ThunderTrue: Do you also find it hard to get going in the morning after events like that? | `#66900` @piandonehalf: 3rd eye still open i guess
- *Nota:* Saw double.

### `#66903` · 2026-07-16 22:19 · `LORE` · tags=`['DOOR']`
- **Responde a (`#66901` @Nesso81):** I'm very shy, so I didn't dare speak to you—though I did spend the whole night looking for your laptop😂
- **Jrk (@SoWut):** Well, it's hidden in a room with a hidden door.
- **Respuestas:** `#66997` @Nesso81: Could the key be under the carpet?
- *Nota:* 'It's hidden in a room with a hidden door' — reply about the club, phrased like the 'another door' hint.

### `#66904` · 2026-07-16 22:20 · `BANTER` · tags=`[]`
- **Responde a (`#66899` @ThunderTrue):** Do you also find it hard to get going in the morning after events like that?
- **Jrk (@SoWut):** Nah, I'm quite practiced.
- *Nota:* Practiced.

### `#66906` · 2026-07-16 22:21 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** I should ask AI in this state.
- **Respuestas:** `#66907` @ThunderTrue: Are you planning to start another project after gsmg? | `#66908` @piandonehalf: thats not a wise move
- *Nota:* Ask AI.

### `#66909` · 2026-07-16 22:25 · `META` · tags=`['PRIZE']`
- **Jrk (@SoWut):** Imagine a piggy bank that only opens with a super-secret password. Right now, most piggy banks show a little part of the lock on the outside, and a future quantum computer could steal that part and crack it. / BIP 360 is a new kind of piggy bank: it hides the whole lock inside. You only see a 32-byte hash, no key visible at all. When you want to open it, you prove you know a secret path inside that hash. Safer against future quantum hackers.
- **Respuestas:** `#66942` @dgoschmidt: v = c[0] & 0xfe
- *Nota:* ELI5 of quantum risk to exposed public keys.

### `#66910` · 2026-07-16 22:26 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** AI knows how to explain it to my level.
- **Respuestas:** `#66911` @CryptSpike: I too know the secret code "ELI5". | `#66915` @ThunderTrue: What do you think happens first — a neural network cracks it, or the next Bitcoin halving arrives (~2028)? One's on a fixed schedule, the other isn't, so I'm cu
- *Nota:* AI explains.

### `#66912` · 2026-07-16 22:26 · `NOISE` · tags=`[]`
- **Responde a (`#66908` @piandonehalf):** thats not a wise move
- **Jrk (@SoWut):** 🤫
- *Nota:* Emoji, sticker or reaction without text.

### `#66913` · 2026-07-16 22:26 · `BANTER` · tags=`[]`
- **Responde a (`#66911` @CryptSpike):** I too know the secret code "ELI5".
- **Jrk (@SoWut):** ELI4.5 is meta.
- **Respuestas:** `#66914` @CryptSpike: That was the sound of 300 thirsty nerds running to their PCs to type "TRY 4.5 ON EVERYTHING RELATING TO GSMG"
- *Nota:* ELI4.5.

### `#66931` · 2026-07-16 22:32 · `BANTER` · tags=`['PRIMES']`
- **Responde a (`#66917` @CryptSpike):** I don't think fractions can be prime.
- **Jrk (@SoWut):** You have to be in your prime for that.
- *Nota:* 'You have to be in your prime' pun.

### `#66935` · 2026-07-16 22:33 · `BANTER` · tags=`[]`
- **Responde a (`#66918` @PoW_yt):** What will come fast? Quantum computer cracking the puzzle address or AI proving that there is no solution for the puzzle?
- **Jrk (@SoWut):** Quantum computers AND AI, both not being sure what to answer.
- **Respuestas:** `#70029` @coinionaire: Logical operation?
- *Nota:* Quantum and AI.

### `#66938` · 2026-07-16 22:36 · `LORE` · tags=`['ARCHI']`
- **Responde a (`#66907` @ThunderTrue):** Are you planning to start another project after gsmg?
- **Jrk (@SoWut):** Well. I've been doing this life enjoying project for a while. Quite ego-centric. But in a matrix cypher kinda way I like it.
- **Respuestas:** `#66939` @CryptSpike: We call that "ketamine".
- *Nota:* 'A matrix Cypher kinda way' — Cypher, the character who chose blissful ignorance.

### `#66940` · 2026-07-16 22:36 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Nah, ketamine is immune to me by now.
- **Respuestas:** `#66941` @CryptSpike: I use it to visit my grandma from time to time.
- *Nota:* Ketamine.

### `#66944` · 2026-07-16 22:39 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** I think I do have the answer to an nearly optimal drug setup... in case anyone here would be interested.
- **Respuestas:** `#66945` @CryptSpike: If it doesn't include phenibut, that's the answer to your "nearly" problem. | `#66949` @andersonvm: Sometimes it's interesting to try to solve the puzzle and come up with new ideas while high | `#71625` @soliizx: I think I’m interested in that setup
- *Nota:* Drug setup.

### `#66948` · 2026-07-16 22:40 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Brb 🤖
- *Nota:* Brb.

### `#66951` · 2026-07-16 22:44 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** Around for so long, never heard of it. Thanks.
- **Respuestas:** `#66954` @CryptSpike: I'm very careful/selective about what I take given my....mental proclivities, and it's the one thing that I really feels like helps me in a mental, emotional an
- *Nota:* Thanks.

### `#66961` · 2026-07-16 22:50 · `LORE` · tags=`['ARCHI']`
- **Jrk (@SoWut):** Give yourself yourself and yourself will be given yourself.
- **Respuestas:** `#66963` @andersonvm: https://gsmg.io/youmeandself https://gsmg.io/youmeiandself https://gsmg.io/youmeisandself https://gsmg.io/youmeizandself | `#67150` id:8580723420: I didnt connect this to my name before now; so i hope the prize is not big
- *Nota:* 'Give yourself yourself and yourself will be given yourself' — echoes 'the entireness of yourself self' from his Architect text.

### `#66962` · 2026-07-16 22:51 · `BANTER` · tags=`[]`
- **Responde a (`#66958` @andersonvm):** Waiting for the "NOTE: that is a hint." moment
- **Jrk (@SoWut):** Latetly, I'm working with many NOTES.
- **Respuestas:** `#70027` @coinionaire: That might be musical notes?
- *Nota:* 'Lately I'm working with many NOTES' (pun on 'NOTE: that is a hint').

### `#66964` · 2026-07-16 22:52 · `NOISE` · tags=`[]`
- **Responde a (`#66955` @n04oh):** I really like Clonazepam
- **Jrk (@SoWut):** Nice
- **Respuestas:** `#66968` @n04oh: Honestly Ive never had any.
- *Nota:* Image reply: 'Nice'.

### `#66969` · 2026-07-16 22:54 · `BANTER` · tags=`[]`
- **Jrk (@SoWut):** What about 70mq lsd, 100 mg mdma and bit of ket on the end?
- **Respuestas:** `#66970` @CryptSpike:  | `#66971` @ThunderTrue: honest question for the older gen. why is it always you guys on some kind of substance, pills, booze, whatever? cause my generation kinda just doesn't, and i ge | `#66979` @andersonvm: Why not 163mq and 281mg?
- *Nota:* Drugs.

### `#70307` · 2026-09-01 11:49 · `CONFIRM` · tags=`['SAL']`
- **Jrk (@SoWut):** Pfff. Coincidence.
- **Respuestas:** `#70318` @dgoschmidt: Hi Jrk, How are you? Yellow BLUE primes = DEL FE Coincidence? | `#70343` @piandonehalf: my favorite occurrence 🥃 | `#70344` @theseedisplanted: what about “btcseed…” ? | `#70361` @satana_satana: Hello. Should reverting to the original image help? And is it true that there are false leads in the puzzle?
- *Nota:* 'Pfff. Coincidence.' — right after a claim built on the YOUWON/VIC {1,4,21} numerology (#70303).

---

## TAREA 3: CORRECCIÓN `Q=82` (Y `28`, `qwertyuiop`) EN `# X 2 S H 4 Y 0 Q B 15 #`

**Muestra de cadenas generadas (`Q=82`, `S=32`):**
- `(Q=82, B=25, H=42)`:
  - `fwd`: `# X 2 32 42 4 Y 0 82 25 15 #`
  - `rev`: `# 51 25 82 0 Y 4 42 32 2 X #` | `rev_dig`: `# 51 52 28 0 Y 4 24 23 2 X #`
- `(Q=82, B=25, H=-42)`:
  - `fwd`: `# X 2 32 -42 4 Y 0 82 25 15 #`
  - `rev`: `# 51 25 82 0 Y 4 -42 32 2 X #` | `rev_dig`: `# 51 52 28 0 Y 4 24- 23 2 X #`
- `(Q=82, B=-16, H=42)`:
  - `fwd`: `# X 2 32 42 4 Y 0 82 -16 15 #`
  - `rev`: `# 51 -16 82 0 Y 4 42 32 2 X #` | `rev_dig`: `# 51 61- 28 0 Y 4 24 23 2 X #`
- `(Q=82, B=-16, H=-42)`:
  - `fwd`: `# X 2 32 -42 4 Y 0 82 -16 15 #`
  - `rev`: `# 51 -16 82 0 Y 4 -42 32 2 X #` | `rev_dig`: `# 51 61- 28 0 Y 4 24- 23 2 X #`

**Evaluación en `gsmg_oracle.py`:**
  [PASS] ct_phase2.txt: ASCII_TEXT racha=648
  [PASS] ct_phase32.txt: ASCII_TEXT racha=447
- **Cadenas base:** `840` | **Claves únicas (`raw`/`sha256`/`dsha256`):** `2,520`
- **Evaluaciones totales (4 candados × 2 KDFs):** `20,160`
- **Paddings PKCS#7 válidos:** `86` (esperado por azar `~78.8`)
- **Hits del Oráculo:** **0**

*(Completado en 37.10s)*
