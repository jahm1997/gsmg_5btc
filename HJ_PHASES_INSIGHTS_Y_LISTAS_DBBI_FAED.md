=== BLOQUE 1: VOLCADO ÍNTEGRO DE LOS 5 ARCHIVOS `hj_*` RESTANTES ===

--- ARCHIVO: `hj_assets_js_views_reference.js` (2,686 bytes, 46 líneas) ---
```javascript
// views/reference.js — every canonical value in one place, copyable, grouped by phase.

import { PHASES } from '../../../content/phases.js';
import { esc, on, qs, copy, refTable } from '../util.js';

const ADDRESSES = [
  { label: 'Prize (main, unclaimed)', value: '1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe' },
  { label: 'Prize balance now', value: '~1.25634510 BTC (was 5 BTC, halved twice)' },
  { label: 'Split-off (halvings, unspent)', value: '17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa' },
];

export default async function referenceView() {
  const blocks = PHASES.map(p => `
    <div class="card" style="margin-bottom:16px">
      <div class="spread"><h3 style="margin:0">${esc(p.num)} · ${esc(p.codename)}</h3>
        <a class="pill ${p.status === 'solved' ? 'teal' : 'gold'}" href="#/walkthrough?p=${encodeURIComponent(p.codename)}" style="text-decoration:none">open in walkthrough →</a></div>
      ${p.verified ? `<p class="mono faint" style="font-size:11.5px;margin:.4em 0 0">${esc(p.verified)}</p>` : ''}
      <div style="margin-top:10px;overflow-x:auto">${refTable(p.reference)}</div>
    </div>`).join('');

  const html = `
  <section class="section"><div class="wrap">
    <div class="sec-head"><div class="sec-num">REFERENCE</div><h2>Every value, in one place</h2>
      <p>All the canonical constants — addresses, passphrases, SHA-256 keys, AES salts, decoded strings — each copyable. Cross-checked against the <a href="https://github.com/HosterjackAGV/gsmg-5btc-puzzle/blob/main/docs/VERIFIED-SOLUTIONS.md" target="_blank" rel="noopener">verification audit</a>; every "open in walkthrough →" jumps to that phase in the <a href="#/walkthrough">full walkthrough</a>. For the creator's own rules and hints, see <a href="#/intel">The Three Books</a>.</p></div>

    <div class="row" style="margin-bottom:18px">
      <input class="cin" id="ref-search" placeholder="filter values…" style="max-width:320px" spellcheck="false">
    </div>

    <div class="card" style="margin-bottom:16px"><h3 style="margin:0 0 10px">Addresses</h3><div style="overflow-x:auto">${refTable(ADDRESSES)}</div></div>
    <div id="ref-blocks">${blocks}</div>
  </div></section>`;

  function mount(root) {
    on(root, 'click', '.copy', (e, b) => copy(b.dataset.copy, b));
    const search = qs('#ref-search', root);
    if (search) search.addEventListener('input', () => {
      const q = search.value.toLowerCase();
      qs('#ref-blocks', root).querySelectorAll('tr').forEach(tr => {
        tr.style.display = !q || tr.textContent.toLowerCase().includes(q) ? '' : 'none';
      });
    });
  }

  return { title: 'Reference', html, mount };
}
```

--- ARCHIVO: `hj_content_matrix.js` (2,347 bytes, 5 líneas) ---
```javascript
// matrix.js — Phase 0 genesis grid (re-verified pixel-exact against puzzle.png).
// grid[r][c] is 0/1 (black=1, white=0); blue/yellow/fefefe are [row,col] colored-cell
// lists read straight from the image; spiral is the counter-clockwise reading order;
// decoded is the URL it yields. (blue=15, yellow=9, fefefe=1 cell at (7,4) 0-based / (8,5) from 1.)
export const MATRIX = {"grid":[[0,0,1,1,0,1,0,0,1,0,1,1,0,0],[1,1,1,1,0,0,1,1,1,0,1,0,1,1],[1,1,0,1,1,1,0,1,0,0,1,0,0,1],[0,1,1,0,1,0,0,0,0,1,1,1,0,1],[0,1,1,0,0,0,1,1,0,0,0,1,1,0],[1,0,0,1,1,0,0,0,1,0,0,0,1,1],[1,0,0,1,1,1,0,0,0,1,0,0,0,0],[1,1,1,0,0,0,0,0,0,0,1,0,0,0],[0,0,0,1,1,1,0,1,1,1,1,1,0,1],[1,1,1,1,1,1,0,0,1,1,0,0,0,1],[1,1,0,1,0,0,0,0,0,1,1,0,1,1],[1,1,1,1,0,0,1,0,1,0,1,1,0,0],[0,1,0,1,1,1,0,1,0,0,0,1,1,0],[0,1,1,0,1,1,0,1,1,0,1,0,1,1]],"blue":[[0,5],[1,2],[1,10],[2,7],[3,4],[4,1],[6,3],[7,0],[8,5],[8,13],[9,2],[11,8],[12,1],[13,2],[13,10]],"yellow":[[0,13],[4,9],[5,6],[5,10],[6,11],[7,12],[9,6],[10,7],[12,9]],"spiral":[[0,0],[1,0],[2,0],[3,0],[4,0],[5,0],[6,0],[7,0],[8,0],[9,0],[10,0],[11,0],[12,0],[13,0],[13,1],[13,2],[13,3],[13,4],[13,5],[13,6],[13,7],[13,8],[13,9],[13,10],[13,11],[13,12],[13,13],[12,13],[11,13],[10,13],[9,13],[8,13],[7,13],[6,13],[5,13],[4,13],[3,13],[2,13],[1,13],[0,13],[0,12],[0,11],[0,10],[0,9],[0,8],[0,7],[0,6],[0,5],[0,4],[0,3],[0,2],[0,1],[1,1],[2,1],[3,1],[4,1],[5,1],[6,1],[7,1],[8,1],[9,1],[10,1],[11,1],[12,1],[12,2],[12,3],[12,4],[12,5],[12,6],[12,7],[12,8],[12,9],[12,10],[12,11],[12,12],[11,12],[10,12],[9,12],[8,12],[7,12],[6,12],[5,12],[4,12],[3,12],[2,12],[1,12],[1,11],[1,10],[1,9],[1,8],[1,7],[1,6],[1,5],[1,4],[1,3],[1,2],[2,2],[3,2],[4,2],[5,2],[6,2],[7,2],[8,2],[9,2],[10,2],[11,2],[11,3],[11,4],[11,5],[11,6],[11,7],[11,8],[11,9],[11,10],[11,11],[10,11],[9,11],[8,11],[7,11],[6,11],[5,11],[4,11],[3,11],[2,11],[2,10],[2,9],[2,8],[2,7],[2,6],[2,5],[2,4],[2,3],[3,3],[4,3],[5,3],[6,3],[7,3],[8,3],[9,3],[10,3],[10,4],[10,5],[10,6],[10,7],[10,8],[10,9],[10,10],[9,10],[8,10],[7,10],[6,10],[5,10],[4,10],[3,10],[3,9],[3,8],[3,7],[3,6],[3,5],[3,4],[4,4],[5,4],[6,4],[7,4],[8,4],[9,4],[9,5],[9,6],[9,7],[9,8],[9,9],[8,9],[7,9],[6,9],[5,9],[4,9],[4,8],[4,7],[4,6],[4,5],[5,5],[6,5],[7,5],[8,5],[8,6],[8,7],[8,8],[7,8],[6,8],[5,8],[5,7],[5,6],[6,6],[7,6],[7,7],[6,7]],"fefefe":[[7,4]],"decoded":"gsmg.io/theseedisplanted"};
```

--- ARCHIVO: `hj_assets_js_views_intel.js` (3,122 bytes, 51 líneas) ---
```javascript
// views/intel.js — "The Three Books" (Creator Intel): the creator's direct logical rules
// (Rulebook), his coded hints + verified decodes (Hintbook), and every decoded-but-unused
// piece of the walkthrough (Openbook). Renders docs/CREATOR-INTEL.md (collapsible), builds a TOC.

import { renderMarkdown } from '../md.js';
import { qs, qsa, on, copy } from '../util.js';

export default async function intelView() {
  let md = '';
  try { const r = await fetch('docs/CREATOR-INTEL.md', { cache: 'no-store' }); if (r.ok) md = await r.text(); } catch {}
  const docHtml = md ? renderMarkdown(md)
    : '<div class="note warn"><h4>Creator Intel unavailable</h4><p>Could not load <span class="mono">docs/CREATOR-INTEL.md</span>. Serve over http (not file://).</p></div>';

  const html = `
  <section class="section"><div class="wrap">
    <div class="sec-head"><div class="sec-num">CREATOR INTEL</div><h2>The Three Books</h2>
      <p>Everything the puzzle's creator (<b>@SoWut / "Jrk Bgrt"</b>) has <b>directly</b> handed solvers — sieved from all <b>445</b> of his messages (2019–2026) and cross-checked against the confirmed walkthrough — split into three books: the <b>📕 Rulebook</b> (his direct logical constraints, with irony/banter quarantined), the <b>📗 Hintbook</b> (every hint he delivered in code + its verified decode), and the <b>📘 Openbook</b> (every decoded-but-unused piece of the whole walkthrough — the unspent ammunition for the open endgame). Everything is collapsible; open a book to read.</p>
      <div class="row" style="margin-top:6px">
        <a class="btn ghost sm" href="#/walkthrough">📖 Full walkthrough</a>
        <a class="btn ghost sm" href="#/reference">📋 Reference sheet</a>
        <a class="btn ghost sm" href="#/tried">🧪 What was tried</a>
      </div></div>

    <div class="wt-grid">
      <nav class="wt-toc" id="in-toc"></nav>
      <article class="md" id="in-doc">${docHtml}</article>
    </div>
  </div></section>`;

  function mount(root) {
    const doc = qs('#in-doc', root), toc = qs('#in-toc', root);
    on(root, 'click', '.copy', (e, b) => copy(b.dataset.copy, b));

    // table-of-contents from the top-level headings (the three books are h1/h2 with ids)
    if (doc && toc) {
      const heads = qsa('h1, h2', doc).filter(h => h.id);
      toc.innerHTML = `<div class="wt-toc-h">Contents</div>` +
        heads.map(h => `<button type="button" class="wt-toc-link wt-${h.tagName.toLowerCase()}" data-t="${h.id}">${h.textContent}</button>`).join('');
      on(toc, 'click', '.wt-toc-link', (e, b) => {
        const t = qs('#' + (window.CSS && CSS.escape ? CSS.escape(b.dataset.t) : b.dataset.t), root) || document.getElementById(b.dataset.t);
        if (t) {
          // open the enclosing <details> book so the target is visible, then scroll
          for (let p = t; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true;
          t.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      });
    }
  }

  return { title: 'The Three Books', html, mount };
}
```

--- ARCHIVO: `hj_assets_js_views_insights.js` (13,553 bytes, 93 líneas) ---
```javascript
// views/insights.js — "Summary of trials & the insight chain". For each phase:
//   A = trials that carried no insight (the record, collapsed), and
//   B = trials that carried an insight (with the insight spelled out).
// Then C = the complete chain of insights connected into one usable line of reasoning.

import { ATTEMPTS, PHASE_ORDER, PHASE_LABELS, OUTCOMES, byPhase } from '../../../content/attempts.js';
import { esc, qs, qsa } from '../util.js';
import { toItem, initSearch, fmtDate } from '../components/search.js';

// ── C: the connected chain of thought (authored from the 38 verified insights) ──
// Each step cites the trial entries it rests on (deep-links into #/tried).
const CHAIN = [
  { t: `<b>The crypto is fully pinned and the data is authentic.</b> An independent EVP_BytesToKey(SHA-256)+AES-256-CBC harness reproduces Phase 2→3→3.2 byte-for-byte, and the cosmic prize blob appears verbatim on the real 2023-archived SalPhaseIon page. So every attack below runs against genuine, complete data — the puzzle is real, not a transcription artifact.`,
    refs: ['chain-reproduce-phase2-3-32-byteexact', 'cosmic-txt-authenticity-archived-2023', 'verify-embedded-salphaseion-equals-repo'] },
  { t: `<b>The endgame gates on two values + one combine, with zero feedback.</b> The cosmic key needs <code>yellowblueprimes</code>, <code>yinyang</code>, <i>and</i> the combine operation all simultaneously correct; any two-of-three-perfect guess is indistinguishable from random noise. Blind key-spraying is therefore hopeless — progress requires a value that opens a small blob to create a foothold/oracle.`,
    refs: ['cosmic-no-partial-progress-oracle', 'keysweep-pkcs7-chance-calibration'] },
  { t: `<b>The four ingredients are LABELS, not literal words.</b> The soup's 104-bit chunk between <code>dbbi</code> and <code>faed</code> decodes byte-exactly to the literal word "matrixsumlist" (and another to "enter"). By the same self-labeling logic, <code>yellowblueprimes</code> and <code>yinyang</code> are labels whose <i>values must be computed</i> — which is exactly why every literal-word recipe failed.`,
    refs: ['cosmic-matrixsumlist-literal-vs-numeric', 'recover-dbbi-faed-salphaseion-soup-exact'] },
  { t: `<b>The 2023 "reverse-binary" hint is the Rosetta Stone, and its method is the message.</b> Recovered byte-exact from jrk's post (161 = 7×23 bytes), it names the four ingredients and its decode is an <i>involution</i> — a self-inverse end-to-end mirror, the same shape as Beaufort (encrypt = decrypt) and the yin-yang's 180° symmetry — so the final <b>combine is self-inverse/symmetric, not exotic</b>, and the hint quietly performs the combine it "withholds" (zero-separator concatenation, then a mirror). Its token lengths even sort the tokens: the three ×13 lengths flag the KNOWN tokens, the rest are prime-powers with bases <b>{2,3,5,7}</b> — "the prime part" — and "promised" is an anagram of PRIMES+DO. Yet every value these readings imply sweeps to noise, which pins the bottleneck on the <code>yinyang</code> <i>value</i>, not the combine.`,
    refs: ['reverse-binary-hint-involution-prime-length-structure'] },
  { t: `<b>dbbi/faed are NOT those values, and are not text at all.</b> All 362,880 (9!) symbol→digit mappings of dbbi decode to garbage; 91 bits cannot hold a 16-char word; faed's Index of Coincidence pins at ~0.118 (random) under every cipher. dbbi behaves like a structured <i>numeric</i> value, faed like high-entropy key/value data — and the creator said faed "may be for another puzzle." The community's "dbbi→yellowblueprimes / faed→yinyang" decode program is dead.`,
    refs: ['dbbi-all-9factorial-substitutions', 'dbbi-binary-prime-value-map', 'dbbi-symbol-frequency-analysis', 'faed-ic-near-random-118', 'faed-format-alignment-compression'] },
  { t: `<b>So the values come from the GENESIS (Phase 0), exactly as the creator's hints say.</b> "Go back to the first puzzle piece," "Yellow has a number and so does Blue," "the prime part" → primes {2,3,5,7}, "some characters need to be zeroed out," and "fefefe = 101010." The 15 blue + 9 yellow cells are deliberately placed on URL byte-boundaries — a built-in <i>pointer</i> mechanism, not incidental coloring. <code>yellowblueprimes</code> is a genesis-derived <i>number</i>.`,
    refs: ['genesis-grid-byte-boundary-pointer', 'hint-image-decoding-primes-fefefe-doors-toe'] },
  { t: `<b>…but the genesis grid hides no separate string.</b> The colored cells are exactly the URL characters' bit-parity, and across all 8 spiral orientations/polarities the grid yields exactly one text reading (the URL). So <code>yellowblueprimes</code> is a <i>derivation</i> (a number from the yellow/blue cells filtered by primes {2,3,5,7}), not a hidden word. The planted <code>#FEFEFE</code> cell sits at grid (row 7, col 4) — counting from <b>0</b>; that's <b>row 8, column 5</b> counting from 1 — a dual-prime index (spiral 163 counted from 0, row-major 103 counted from 1); concretely on-theme, still unexplained.`,
    refs: ['ledger-colored-cells-24bit-message', 'ledger-exhaustive-reread-14x14-matrix', 'genesis-fefefe-cell-located-7-4'] },
  { t: `<b>The prize key is RANDOM — there is no phrase shortcut.</b> "1GSMG1…" is a brute-forced <i>vanity</i> prefix, so the private key is random and cannot be derived from any passphrase. Every brainwallet / split-key / address-derivation path is ruled out: the key exists only inside the cosmic blob.`,
    refs: ['vanity-address-kills-brainwallet'] },
  { t: `<b>The blobs are independent — no "scattered-AES" shortcut.</b> The four AES blobs have their own random salts, share no 16-byte ciphertext block, and XOR to noise. They are independent containers; the puzzle's linkage lives in key-derivation/narrative, not in combining the blobs. Each needs its own passphrase.`,
    refs: ['blob-independence-conclusion', 'blob-repeated-block-shared-block-scan', 'blob-xor-two-80byte-blobs', 'blob-multi-blob-detection-scattered-signature'] },
  { t: `<b>There is no hidden stage and no external rescue.</b> Wayback has no post-cosmic page (the 64-hex "stage" URLs are just the SPA shell); the genesis QR is only the prize-address link — and it is a perfectly standard Byte/UTF-8/level-L QR that reproduces byte-exactly from that URL, so even its error-correction and format bits hide nothing; the famous "SOLVED" posts are fabricated (their keys fail on the real blob). The creator's "another door" is not a discoverable URL.`,
    refs: ['wayback-cdx-gsmg-urls-spa-shell', 'genesis-qr-decoded-blockchain-link', 'genesis-qr-standard-reproduced-from-url'] },
  { t: `<b>Two under-exploited artifacts remain.</b> A fourth, orphaned OpenSSL blob (salt <code>74c974e3</code>, from a hex "Salted__" gsmg.io URL path) and an on-chain layer of 50 OP_RETURN messages (mostly solver dust, a few suggestive phrases) are catalogued but unsolved.`,
    refs: ['urlblob-4th-orphaned-blob-salt-74c974e3', 'opreturn-50-messages-discovered', 'opreturn-soup-token-concat'] },
];
// The actionable conclusion that the chain points to.
const CONCLUSION = [
  `The only foothold <i>with feedback</i> is a small 80-byte blob. <b>salph_inner</b> is bracketed in the soup by "thispassword", "enter", and "four first hint is your last command" → its key is most likely a <i>local</i> value. <b>p32_trailing</b> is self-verifying with no <i>community</i> attack history — though this session has now run the chess-board construction and every phase-3.2-derived string against it (null), so it too is largely exhausted from the <i>known</i> material.`,
  `Compute <code>yellowblueprimes</code> from the genesis along the creator's own emphasis — "the prime part" and <code>fefefe = 101 010</code> — i.e. the yellow &amp; blue cell numbers filtered by primes, with "zero out" / "fefefe" as the indexing rule (note: neither the small set {2,3,5,7} nor the grid-native A007522 set is <i>creator-confirmed</i>; both are our readings) — and validate each candidate by whether <code>sha256(candidate)</code> opens a small blob. (The genesis-<i>numeric</i> candidates reachable from the coloured-cell + primes rule, woven through the full 24-order recipe, are now themselves swept — null — so the missing value lies <i>outside</i> the obvious index/count readings.)`,
  `The creator says "once you hit a yin-yang you'll solve it the same day," and "very last step is a true giveaway" → the combine is trivial; essentially <i>all</i> remaining difficulty is the <code>yinyang</code> value (most plausibly the genesis blue↔yellow duality, or the "Cosmic Duality" book).`,
  `Two creator-named routes stay under-explored: the <b>"theory of everything"</b> alternate path (only its Pi/π reading was ever scripted) and the <b>"another door"</b> — which the Wayback sweep shows is <i>not</i> a discoverable URL, so it must be an in-data branch (an acrostic, or <code>faed</code> as the "second half for another puzzle").`,
  `<b>Bottom line, freshly re-verified.</b> An independent focused re-attack this session — the computed genesis-value recipe, the p32_trailing chess construction, reshaped <code>dbbi</code>/<code>faed</code> field-decode, and the salph_inner oracle — reconfirms the wall from every angle. The barrier is a missing <i>value</i> (the true <code>yinyang</code>) plus lost live infrastructure, not a computation anyone has skipped. This catalog is exhaustion-complete for the known material; the next real move needs a source of feedback that no longer exists locally.`,
];

function refLinks(ids) {
  const map = Object.fromEntries(ATTEMPTS.map(a => [a.id, a.title]));
  return ids.filter(id => map[id]).map(id => `<a class="chain-ref" href="#/tried/${encodeURIComponent(id)}" title="${esc(map[id])}">↳ ${esc(map[id].slice(0, 38))}${map[id].length > 38 ? '…' : ''}</a>`).join('');
}

export default async function insightsView() {
  const phaseBlocks = PHASE_ORDER.map(ph => {
    const items = byPhase(ph);
    if (!items.length) return '';
    const B = items.filter(a => a.outcome === 'verified-insight');
    const A = items.filter(a => a.outcome !== 'verified-insight');
    const bHtml = B.length ? `
      <h4 class="sum-h sum-b">💡 Insights gained <span class="faint">· ${B.length}</span></h4>
      <ul class="sum-insights">${B.map(a => `<li data-id="${esc(a.id)}"><a href="#/tried/${encodeURIComponent(a.id)}" class="sum-title">${esc(a.title)}</a>${a.author ? ` <span class="tbadge badge-author sm" title="The author — verified Telegram @handle">👤 ${esc(a.author)}</span>` : ''}${a.date ? ` <span class="sum-date">📅 ${esc(fmtDate(a))}</span>` : ''}<div class="sum-ins">${esc(a.insight)}</div></li>`).join('')}</ul>` : '';
    const aHtml = A.length ? `
      <details class="sum-noins"><summary>No insight · ${A.length} trials (tested, ruled out)</summary>
      <ul class="sum-alist">${A.map(a => { const o = OUTCOMES[a.outcome] || OUTCOMES['unverified']; return `<li data-id="${esc(a.id)}"><a href="#/tried/${encodeURIComponent(a.id)}">${esc(a.title)}</a> <span class="tbadge ${o.cls} sm">${o.label}</span>${a.author ? ` <span class="tbadge badge-author sm" title="The author — verified Telegram @handle">👤 ${esc(a.author)}</span>` : ''}${a.date ? ` <span class="sum-date">📅 ${esc(fmtDate(a))}</span>` : ''}</li>`; }).join('')}</ul></details>` : '';
    return `<section class="sum-phase phase-card phase-${ph}"><div class="phase-tag">${({ genesis: 'Phase 0', mrrobot: 'Phase 2', architect: 'Phase 3.2', salphaseion: 'Endgame' })[ph] || ph}</div><h3 id="sum-${ph}">${esc(PHASE_LABELS[ph])}</h3>${bHtml}${aHtml}</section>`;
  }).join('');

  const chainHtml = CHAIN.map((s, i) => `<li class="chain-step"><div class="chain-n">${i + 1}</div><div class="chain-body"><p>${s.t}</p><div class="chain-refs">${refLinks(s.refs)}</div></div></li>`).join('');
  const conclHtml = CONCLUSION.map(c => `<li>${c}</li>`).join('');

  const html = `
  <section class="section"><div class="wrap">
    <div class="sec-head"><div class="sec-num">SUMMARY</div><h2>Trial summary &amp; the insight chain</h2>
      <p>For each phase: the trials that carried <b>no insight</b> (tested and ruled out) and the trials that carried an <b>insight</b> — with the insight spelled out. At the end, all the insights are connected into one <b>usable chain of reasoning</b> that says where the solve most likely lives. Every item links to its full input / method / output in <a href="#/tried">What was tried</a>.</p>
    </div>

    <div id="search-host"></div>

    ${phaseBlocks}

    <hr style="margin:34px 0">
    <div class="sec-head"><div class="sec-num">THE CHAIN</div><h2 id="chain">Every insight, connected — a line of reasoning you can use</h2>
      <p>The verified insights above do not solve the puzzle, but together they form a coherent argument about <i>where</i> the answer must be. Read top to bottom:</p></div>
    <ol class="chain">${chainHtml}</ol>

    <div class="card chain-concl" style="margin-top:18px">
      <h3 style="margin-top:0">⇒ What the chain points to (the usable conclusion)</h3>
      <ol class="concl-list">${conclHtml}</ol>
    </div>
  </div></section>`;

  function mount(root) {
    try { initSearch(root, 'insights', ATTEMPTS.map(a => toItem(a, PHASE_LABELS[a.phase])), { phases: PHASE_ORDER }); } catch (e) { console.error('search', e); }
  }
  return { title: 'Insights', html, mount };
}
```

--- ARCHIVO: `hj_content_phases.js` (29,343 bytes, 275 líneas) ---
```javascript
// phases.js — the game's data spine.
//
// One entry per "door". Each phase carries: narrative, from-zero concepts, a
// complete step-by-step solution, a live interactive door, and its canonical
// reference values. Views render purely from this data, so adding/curating a
// phase never touches UI code.
//
// door.type:
//   'answer'  → local string match (no crypto): door.accept = [normalized strings]
//   'decrypt' → live AES: door.blob + door.prehash + door.answer (the canonical input)
//   'open'    → unsolved frontier: a recipe tester that logs verified attempts
//
// status: 'solved' | 'frontier' (partially open) | 'open' (fully unsolved)

export const PHASES = [
  {
    id: 'phase-0', num: '00', codename: 'Genesis', title: 'The Seed Is Planted',
    tagline: 'A picture that hides a web address — your way in.',
    status: 'solved', difficulty: 1, xp: 60,
    concepts: ['encoding', 'image-stego', 'matrix'],
    summary: `The puzzle begins with a single image: a 14×14 grid of black and white squares with a few cells tinted blue and yellow. Read the right way, the grid spells out a web address — the first secret door. No cryptography yet, just careful looking.`,
    story: `“The seed is planted.” The very first clue is an image posted by the GSMG team. It looks like abstract art, but every pixel is deliberate. Puzzles like this are about noticing that something *ordinary* is actually *a message in disguise* — the core mindset for everything that follows.`,
    steps: [
      { h: 'Treat each tile as a bit', body: `It is <b>not</b> a scannable QR code — it’s a hand-decoded grid. Each of the 196 tiles is one <b>bit</b>: black/blue = <span class="mono">1</span>, yellow/white = <span class="mono">0</span>. Black/white is the most basic code there is — on/off, ink/no-ink.` },
      { h: 'Read it in a counter-clockwise spiral', body: `Not left-to-right like a book. Start at the upper-left and spiral <b>anti-clockwise</b>: down the left column, right along the bottom, up the right column, left along the top, then inward ring by ring (like peeling an onion).` },
      { h: 'Turn the bits into letters', body: `Chop the 196-bit string into <b>8-bit bytes</b> and convert each to its <b>ASCII</b> character. Out comes <span class="mono">gsmg.io/theseedisplanted</span> (24 characters + a little zero-padding). Visiting it opens Phase 1.` },
      { h: 'A separate clue hides in the colours', body: `Counting the <b>1-cells per row and per column</b> gives two number strings (<span class="mono">610876654997879</span> and <span class="mono">8108108736759668</span>). These are <b>not</b> needed for the URL — they’re a separate artifact, believed (not proven) to be the value behind the endgame token <span class="mono">matrixsumlist</span>. Don’t let them distract you here.` },
    ],
    lab: 'matrix',
    play: { type: 'spiral' },
    door: { type: 'answer', answer: 'gsmg.io/theseedisplanted',
            accept: ['gsmgiotheseedisplanted', 'theseedisplanted'],
            prompt: 'What web address does the grid decode to?' },
    reference: [
      { label: 'Decoded URL', value: 'gsmg.io/theseedisplanted' },
      { label: 'Row-sums → matrixsumlist (later use)', value: '610876654997879' },
      { label: 'Col-sums → matrixsumlist (later use)', value: '8108108736759668' },
    ],
    trivia: [`The colours foreshadow “yellowblueprimes”, a word you won’t need until the very end. The sums are widely believed to BE the value behind the endgame token “matrixsumlist” — but note that is an inference: what is proven is (a) the sums recompute exactly, and (b) a binary block in the SalPhaseIon soup spells the literal word “matrixsumlist”. Nothing has yet validated the link between the two.`],
    verified: '✅ Independently re-implemented: the counter-clockwise spiral of bits reproduces the URL exactly.',
  },

  {
    id: 'phase-1', num: '01', codename: 'The Warning', title: 'A Flower Through Concrete',
    tagline: 'A passphrase hidden in a poetic line.',
    status: 'solved', difficulty: 1, xp: 80,
    concepts: ['passphrase', 'wordplay'],
    summary: `The landing page is a warning and a riddle. The answer is a single long passphrase — no spaces — that becomes the link to the next door. It introduces the puzzle’s signature move: turning a sentence into one continuous lowercase string.`,
    story: `The page sets the tone: this is a test of patience and free will, not luck. The imagery of a flower blossoming “through what seems to be a concrete surface” is both the theme and, literally, the answer.`,
    steps: [
      { h: 'Find the hidden form', body: `The <span class="mono">theseedisplanted</span> page has a password box you can only see in the browser’s dev tools (press F12). Submitting the right phrase posts to <span class="mono">gsmg.io/phase1verification</span>.` },
      { h: 'Identify the song', body: `Scrambled images on the page spell <b>WAR+NING</b> and <b>LO+GIC</b> → the song “<b>The Warning</b>” by Logic. The line right after the lyric “Phase two” is: “The flower blossoms through what seems to be a concrete surface…”.` },
      { h: 'Collapse it to a passphrase', body: `Strip spaces and punctuation, lowercase it: <span class="mono break">theflowerblossomsthroughwhatseemstobeaconcretesurface</span>. This continuous-string style is how every GSMG passphrase is written.` },
      { h: 'It points onward', body: `Submitting it redirects to a long URL built from two Merovingian quotes (The Matrix Reloaded) and on to Phase 2 — the Mr. Robot stage. This stage reveals no key; it’s a navigation gate.` },
    ],
    play: { type: 'assemble', mode: 'phrase', target: 'theflowerblossomsthroughwhatseemstobeaconcretesurface',
            intro: 'Re-assemble the hidden lyric, word by word. Dragged into order and collapsed to one lowercase string, the words ARE the passphrase.',
            tokens: [{ label: 'the' }, { label: 'flower' }, { label: 'blossoms' }, { label: 'through' }, { label: 'what' }, { label: 'seems' }, { label: 'to' }, { label: 'be' }, { label: 'a' }, { label: 'concrete' }, { label: 'surface' }],
            decoys: [{ label: 'garden' }, { label: 'broken' }, { label: 'wall' }] },
    door: { type: 'answer', answer: 'theflowerblossomsthroughwhatseemstobeaconcretesurface',
            accept: ['theflowerblossomsthroughwhatseemstobeaconcretesurface'],
            prompt: 'Type the Phase-1 passphrase (one lowercase string, no spaces).' },
    reference: [
      { label: 'Passphrase', value: 'theflowerblossomsthroughwhatseemstobeaconcretesurface' },
      { label: 'Redirect URL', value: 'gsmg.io/choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself' },
    ],
    trivia: [`“Choice is an illusion created between those with power and those without” is a line from the Merovingian in The Matrix Reloaded.`],
    verified: '✅ Passphrase confirmed verbatim in both community walkthroughs; the redirect quote is sourced to Wikiquote.',
  },

  {
    id: 'phase-2', num: '02', codename: 'Mr. Robot', title: 'Seven Keys, One Password',
    tagline: 'Decrypt a real page by hashing the right word.',
    status: 'solved', difficulty: 2, xp: 140,
    concepts: ['hash', 'aes', 'openssl', 'chaining'],
    summary: `Here the puzzle gets technical. Phase 2’s page is genuinely AES-encrypted. Hashing the keyword “causality” with SHA-256 produces the exact key that decrypts it — which you can watch happen live below. Inside, seven separate clues (Mr. Robot, monetary history, Bitcoin’s genesis block, a chess position) combine into one long password that unlocks Phase 3.`,
    story: `The theme turns to control of money: Safenet HSMs, Executive Order 11110, and the message Satoshi buried in Bitcoin’s very first block. The seven answers are concatenated into a single password — and its SHA-256 hash is the door to the next room.`,
    steps: [
      { h: 'The page is encrypted with a hashed word', body: `The Phase-2 blob was encrypted by OpenSSL using <span class="mono">sha256("causality")</span> as the passphrase. So you don’t guess the 64-character key — you produce it by hashing one word. Try it in the door below.` },
      { h: 'Collect the seven clue-answers', body: `① causality · ② Safenet (the HSM brand) · ③ Luna (the HSM model) · ④ HSM · ⑤ 11110 (JFK’s Executive Order 11110) · ⑥ the Bitcoin genesis coinbase message in reversed hex · ⑦ a chess position written as a FEN string.` },
      { h: 'Concatenate into the full password', body: `Glue all seven together exactly (case-sensitive, including the <span class="mono">0x…</span> hex and the FEN with its spaces). That single string is the Phase-2 password.` },
      { h: 'Hash it to open Phase 3', body: `<span class="mono">sha256(full password)</span> = <span class="mono break">1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5</span>, the key that decrypts Phase 3. Each phase’s answer, hashed, is the next phase’s key — that’s the “chain”.` },
    ],
    play: { type: 'assemble', mode: 'concat', targetField: 'fullAnswer', reveal: 'decrypt', revealBlob: 'phase3',
            intro: 'Order the seven clue-answers to build the Phase-2 password. Get it right and you watch the key open the NEXT room (Phase 3) for real.',
            tokens: [
              { label: '① causality', value: 'causality' },
              { label: '② Safenet', value: 'Safenet' },
              { label: '③ Luna', value: 'Luna' },
              { label: '④ HSM', value: 'HSM' },
              { label: '⑤ 11110', value: '11110' },
              { label: '⑥ genesis-hex', value: '0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854' },
              { label: '⑦ chess-FEN', value: 'B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1' },
            ],
            decoys: [{ label: 'JFK', value: 'JFK' }, { label: 'satoshi', value: 'satoshi' }] },
    door: { type: 'decrypt', blob: 'phase2', salt: '06286612d43ed7ed', prehash: true,
            answer: 'causality',
            prompt: 'Type the keyword that, hashed, opens this page (hint: ①).' },
    reference: [
      { label: '① causality', value: 'causality' },
      { label: '② Safenet', value: 'Safenet' },
      { label: '③ Luna', value: 'Luna' },
      { label: '④ HSM', value: 'HSM' },
      { label: '⑤ EO 11110', value: '11110' },
      { label: '⑥ genesis coinbase (hex)', value: '0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854' },
      { label: '⑦ chess FEN', value: 'B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1' },
      { label: 'Page key = sha256(causality)', value: 'eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf' },
      { label: 'Next-phase key = sha256(full pw)', value: '1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5' },
      { label: 'AES salt', value: '06286612d43ed7ed' },
    ],
    fullAnswer: 'causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1',
    trivia: [
      `Clue ⑥ decodes to Satoshi’s headline: “The Times 03/Jan/2009 Chancellor on brink of second bailout for banks.”`,
      `⚠️ Two load-bearing details: keep the literal <span class="mono">0x</span> prefix and the <b>full</b> FEN — only that exact string hashes to the real Phase-3 key (a popular write-up truncates it at “…B5KR” and hashes wrong).`,
      `⚠️ The <span class="mono">11110</span> value is confirmed by the hash, but its meaning (JFK’s Executive Order 11110) is a community reading the walkthroughs admit was partly brute-forced.`,
    ],
    verified: '✅ sha256("causality") and sha256(full 7-part password) both recomputed and chain-decrypt the real blobs.',
  },

  {
    id: 'phase-3', num: '03', codename: 'Free Will', title: 'Three Thinkers',
    tagline: 'Three answers about determinism and design.',
    status: 'solved', difficulty: 3, xp: 180,
    concepts: ['hash', 'aes', 'riddle'],
    summary: `Phase 3 is opened by the Phase-2 password (hashed). Inside are three riddles whose answers — a visionary, a phrase, and a physics principle — concatenate into the Phase-3 password, whose hash unlocks Phase 3.2.`,
    story: `The questions probe free will versus determinism: Jacque Fresco’s resource-based future, a plea to “give it just one second”, and Heisenberg’s uncertainty principle — the physics that says the universe itself isn’t fully predetermined.`,
    steps: [
      { h: 'Open the page with Phase 2’s password', body: `Phase 3’s blob is encrypted with <span class="mono">sha256(Phase-2 full password)</span>. In the door below, hit “Reveal answer” to drop in that password and watch Phase 3 decrypt.` },
      { h: 'Solve the three riddles', body: `① <span class="mono">jacquefresco</span> (founder of The Venus Project) · ② <span class="mono">giveitjustonesecond</span> · ③ <span class="mono">heisenbergsuncertaintyprinciple</span>.` },
      { h: 'Concatenate and hash', body: `<span class="mono break">jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple</span> → <span class="mono">sha256</span> → <span class="mono break">250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c</span>, the key to Phase 3.2.` },
    ],
    play: { type: 'assemble', mode: 'concat', targetField: 'fullAnswer', reveal: 'decrypt', revealBlob: 'phase32',
            intro: 'Three thinkers, three answers. Order them to build the Phase-3 password — solve it and the Architect’s room (Phase 3.2) decrypts before your eyes.',
            tokens: [{ label: 'jacquefresco', value: 'jacquefresco' }, { label: 'giveitjustonesecond', value: 'giveitjustonesecond' }, { label: 'heisenbergsuncertaintyprinciple', value: 'heisenbergsuncertaintyprinciple' }],
            decoys: [{ label: 'determinism', value: 'determinism' }, { label: 'freewill', value: 'freewill' }, { label: 'venusproject', value: 'venusproject' }] },
    door: { type: 'decrypt', blob: 'phase3', salt: '9fbc451d13d071f4', prehash: true,
            answer: 'causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1',
            prompt: 'Open Phase 3 with the Phase-2 password (use Reveal answer).' },
    reference: [
      { label: 'Answer 1', value: 'jacquefresco' },
      { label: 'Answer 2', value: 'giveitjustonesecond' },
      { label: 'Answer 3', value: 'heisenbergsuncertaintyprinciple' },
      { label: 'Full password', value: 'jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple' },
      { label: 'Next-phase key = sha256(pw)', value: '250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c' },
      { label: 'AES salt', value: '9fbc451d13d071f4' },
    ],
    fullAnswer: 'jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple',
    trivia: [
      `⚠️ Spelling trap: it’s <span class="mono">heisenberg<b>s</b>uncertaintyprinciple</span> — <b>with</b> the internal “s”. The common spelling without it hashes to the wrong value and won’t decrypt Phase 3.2.`,
      `Riddle 2 is a Cheshire-Cat exchange (“How long is forever?”) with “giveit” prepended → giveitjustonesecond.`,
    ],
    verified: '✅ The “s” form recomputes to 250f37… and chain-decrypts Phase 3.2 (the Architect speech).',
  },

  {
    id: 'phase-3-2', num: '3.2', codename: 'The Architect', title: 'The Architect Speaks',
    tagline: 'Two classic ciphers guard a confession.',
    status: 'solved', difficulty: 4, xp: 240,
    concepts: ['beaufort', 'vic-cipher', 'aes'],
    summary: `The hardest solved stage. Phase 3.2’s page hides a message behind two historical ciphers: a Beaufort cipher keyed “THEMATRIXHASYOU”, and a VIC cipher (a Cold-War pencil-and-paper system). Decoded, the Architect admits the prize keys belong to “half and better half” — a couple — who “also need funds to live”.`,
    story: `Styled after The Matrix’s Architect, this stage is a confession wrapped in spy-grade cryptography. The VIC cipher in particular was famously used by a real Soviet agent; here it carries the puzzle’s most human line.`,
    steps: [
      { h: 'Open the page with Phase 3’s password', body: `Phase 3.2’s blob is encrypted with <span class="mono">sha256(Phase-3 password)</span>. Reveal & decrypt below.` },
      { h: 'Undo the Beaufort layer', body: `A Beaufort cipher (a cousin of Vigenère) with the key <span class="mono">THEMATRIXHASYOU</span> peels off the first layer.` },
      { h: 'Undo the VIC layer', body: `A VIC cipher using the straddling-checkerboard alphabet <span class="mono break">FUBCDORA.LETHINGKYMVPS.JQZXW</span> with digits “1 and 4” turns the number string into letters.` },
      { h: 'Read the confession', body: `Out comes: <em>“IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE.”</em> This is the clue that the endgame combines two halves — yin & yang.` },
    ],
    lab: 'cipher',
    play: { type: 'assemble', mode: 'concat', reveal: 'decrypt', keyFromAnswer: true, revealBlob: 'phase32',
            target: 'halfandbetterhalf',
            intro: 'Peel away the Beaufort + VIC layers and the Architect confesses who holds the keys. Assemble the line that defines the whole endgame — then watch the real page decrypt.',
            tokens: [{ label: 'half' }, { label: 'and' }, { label: 'better' }, { label: 'half' }],
            decoys: [{ label: 'whole' }, { label: 'worse' }, { label: 'other' }] },
    door: { type: 'decrypt', blob: 'phase32', salt: 'eefc4c5befc1656a', prehash: true,
            answer: 'jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple',
            prompt: 'Open Phase 3.2 with the Phase-3 password (use Reveal answer).' },
    reference: [
      { label: 'Beaufort key', value: 'THEMATRIXHASYOU' },
      { label: 'VIC alphabet', value: 'FUBCDORA.LETHINGKYMVPS.JQZXW' },
      { label: 'VIC digits', value: '1 and 4' },
      { label: 'Decoded message', value: 'IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE' },
      { label: 'AES salt', value: 'eefc4c5befc1656a' },
      { label: 'Trailing blob salt (p32_trailing · UNDECODED)', value: 'b45a5e3d827593ca' },
    ],
    trivia: [
      `“Half and better half” → two complementary halves → the yin/yang motif that defines the final answer.`,
      `A first sub-step decodes raw bytes via IBM EBCDIC code page 1141 (hinted by “one for one, four for one” → the digits 1 and 4).`,
      `⚠️ Sources disagree on the exact VIC checkerboard ordering (FUBCDORA.LETHINGKYMVPS.JQZXW vs a slightly different trailing order). The decoded message is the same; the board notation isn’t universal.`,
    ],
    verified: '✅ Beaufort key and the “half and better half” VIC message confirmed across sources; salt extracted from the file.',
  },

  {
    id: 'salphaseion', num: '04', codename: 'SalPhaseIon', title: 'The Inner Sanctum',
    tagline: 'Partly cracked — two encoded blocks still resist.',
    status: 'frontier', difficulty: 5, xp: 300,
    concepts: ['base-9', 'spectrogram', 'aes', 'open-problem'],
    summary: `Reached via a Decentraland spectrogram clue (“HASHTHETEXT”) and an entry hash, SalPhaseIon is a “soup” of letters split by the letter z. Four chunks are cracked — matrixsumlist, enter, lastwordsbeforearchichoice, thispassword — but two chunks (nicknamed dbbi and faed) refuse to decode. They are hypothesized to spell yellowblueprimes and yinyang, but that is a community guess, not a result.`,
    story: `“SalPhaseIon” = Sal-Phase-Ion, a pun on the word salt. The team scattered the last ingredients here. This is the edge of the map: solid ground, then fog — and a lot of false confidence.`,
    steps: [
      { h: 'Find the entrance (Decentraland → spectrogram)', body: `A box in the GSMG plot in Decentraland (LAND −41,−17) plays <span class="mono">audio_source.wav</span>. Split the stereo, phase-invert one channel, mix to mono, then view it as a <b>spectrogram</b> — the word <span class="mono">HASHTHETEXT</span> appears in the high frequencies. Hashing the opening image’s text <span class="mono break">GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe</span> (59 chars, no trailing newline) gives <span class="mono break">89727c…152f6a32</span> → the SalPhaseIon URL.` },
      { h: 'Split the soup by “z”', body: `The page is a long string from a tiny alphabet. Split it wherever a <span class="mono">z</span> appears to get separate chunks.` },
      { h: 'Decode the four solved chunks', body: `Some chunks use only a/b → read as 8-bit binary ASCII → <span class="mono">matrixsumlist</span> and <span class="mono">enter</span>. Others use a–i plus o → map a=1…i=9, o=0, read as a big number → hex → ASCII → <span class="mono">lastwordsbeforearchichoice</span> and <span class="mono">thispassword</span>.` },
      { h: 'The two blocks that resist (open problem)', body: `<span class="mono">dbbi</span> is <b>91 symbols</b> long (91 = 7×13), <span class="mono">faed</span> is <b>570 symbols</b> long. ⚠️ “91 in base-9” means <b>91 symbols</b>, not the number 91. The popular guess that they spell <span class="mono">yellowblueprimes</span> and <span class="mono">yinyang</span> is <b>unconfirmed</b> — the dead-end ledger records that “yellowblueprimes” is absent from dbbi in every tested base, and faed’s statistics look near-random. <b>This is genuinely unsolved.</b>` },
      { h: 'Where you come in', body: `Use the door below as a recipe tester: every candidate runs through the real crypto and is logged. This is the live frontier — your verified tries map what’s been ruled out.` },
    ],
    play: { type: 'assemble', mode: 'explore', target: 'matrixsumlistenterlastwordsbeforearchichoicethispassword',
            intro: 'Four chunks of the SalPhaseIon “soup” are already cracked — assemble them in solving order. The decoy tiles are the two blocks that still resist (dbbi, faed): those are the live frontier in the door below.',
            tokens: [{ label: 'matrixsumlist' }, { label: 'enter' }, { label: 'lastwordsbeforearchichoice' }, { label: 'thispassword' }],
            decoys: [{ label: 'yellowblueprimes' }, { label: 'yinyang' }] },
    door: { type: 'open', blob: 'salphaseion', salt: '3ab585348552415d',
            prompt: 'Test a candidate recipe for the inner SalPhaseIon block.' },
    reference: [
      { label: 'Spectrogram answer', value: 'HASHTHETEXT' },
      { label: 'Decentraland coords', value: '-41,-17  ·  audio asset: puzzlepiece.mp3' },
      { label: 'Entry text (59 chars, no newline)', value: 'GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe' },
      { label: 'Entry hash (= URL)', value: '89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32' },
      { label: '✅ Decoded · matrixsumlist', value: 'matrixsumlist' },
      { label: '✅ Decoded · enter', value: 'enter  (a/b binary → ASCII; not a cosmic ingredient)' },
      { label: '✅ Decoded · lastwords…', value: 'lastwordsbeforearchichoice' },
      { label: '✅ Decoded · thispassword', value: 'thispassword  (a–i/o field-decode; not a cosmic ingredient)' },
      { label: '⚠️ Open block · dbbi', value: 'dbbi  (91 symbols)  → guessed: yellowblueprimes (unconfirmed)' },
      { label: '⚠️ Open block · faed', value: 'faed  (570 symbols)  → guessed: yinyang (unconfirmed)' },
      { label: 'Inner blob salt', value: '3ab585348552415d' },
    ],
    trivia: [`⚠️ The dbbi→yellowblueprimes / faed→yinyang mapping is a hypothesis, not a decode — and the repo’s own dead-end ledger contradicts it. Treat it as a lead to test, not a fact.`],
    verified: '⚠️ Four tokens confirmed; the two open blocks and their guessed meanings are unverified.',
  },

  {
    id: 'cosmic', num: '05', codename: 'Cosmic Duality', title: 'The Final Lock',
    tagline: 'Unsolved. Decrypt this and ~1.256 BTC is yours.',
    status: 'open', difficulty: 5, xp: 0,
    concepts: ['aes', 'wif', 'bitcoin', 'open-problem'],
    summary: `The last box. Cosmic Duality is a real AES blob that, when decrypted with the correct recipe, is expected to reveal a Bitcoin private key (a WIF string starting with 5, K, or L) that controls the prize wallet — originally 5 BTC, now ~1.25 BTC after two Bitcoin-style halvings, and never swept by any solver. The believed recipe is sha256(yellowblueprimes · matrixsumlist · lastwordsbeforearchichoice · yinyang) — but that combine-step is a hypothesis, and two ingredients (yellowblueprimes, yinyang) aren’t even confirmed. No one has produced a valid decryption. This is the prize.`,
    story: `A reverse-binary “master hint” from the creators lists the ingredients and ends with taunts: “we won’t give away the password”, “it’s in front of your eyes but you’re not seeing it”, “the very last step is a true giveaway”, “promised”. The duality — yin/yang, blue/yellow, half/better-half — is the whole theme converging on one key.`,
    steps: [
      { h: 'The believed operation', body: `<span class="mono break">privkey = decrypt(Cosmic, sha256(yellowblueprimes·matrixsumlist·lastwordsbeforearchichoice·yinyang))</span>. Two ingredients are confirmed; two are inferred from the dbbi/faed blocks.` },
      { h: 'What a solve looks like', body: `A correct passphrase makes the AES padding validate AND yields readable text — specifically a WIF key beginning with 5/K/L. Anything else fails with invalid padding. The page detects a real unlock automatically.` },
      { h: 'Your move', body: `Test recipes below. Every attempt is run through the real crypto, logged with an exact fingerprint, and (when you submit) re-verified by CI so no two people waste effort on the same idea. The first verified Cosmic unlock wins outright.` },
    ],
    play: { type: 'assemble', mode: 'recipe',
            intro: 'The believed final recipe hashes four ingredients together to unlock Cosmic Duality. Drag them into order and hit Run — it tests the REAL blob and logs your attempt to the shared frontier. (Two ingredients are still unconfirmed, so expect “fail” — for now. The first valid decryption wins the prize (~1.25 BTC).)',
            tokens: [{ label: 'yellowblueprimes' }, { label: 'matrixsumlist' }, { label: 'lastwordsbeforearchichoice' }, { label: 'yinyang' }],
            decoys: [{ label: 'enter' }, { label: 'thispassword' }, { label: 'promised' }] },
    door: { type: 'open', blob: 'cosmic', salt: '2d3f6fe06dc950e6',
            prompt: 'Test a candidate recipe for the Cosmic Duality blob.' },
    reference: [
      { label: 'Master hint (reverse-binary, 2023-02-23)', value: 'yellowblueprimes · matrixsumlist · lastwordsbeforearchichoice · yinyang · wewontgiveawaythepassword · itsinfrontofyoureyesbutyourenotseeingit · verylaststepisatruegiveaway · promised' },
      { label: '⚠️ Candidate recipe (unproven)', value: 'privkey = decrypt(Cosmic, sha256(yellowblueprimes·matrixsumlist·lastwordsbeforearchichoice·yinyang))' },
      { label: 'Cosmic Duality salt', value: '2d3f6fe06dc950e6' },
      { label: 'Prize address (unclaimed)', value: '1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe' },
      { label: 'Prize balance now', value: '~1.25634510 BTC (5 BTC, halved twice)' },
    ],
    trivia: [
      `⚠️ A competing theory (GitHub issue #56) proposes an XOR of seven token-hashes instead — which don’t even include yellowblueprimes/yinyang. Neither recipe has ever opened the blob.`,
      `No solver has ever swept the prize wallet — that, not any forum post, is the only proof the puzzle is open.`,
    ],
    verified: '✅ Salt extracted from the file; the blob is real. ⚠️ The recipe and ingredients are unproven hypotheses.',
  },
];

export const PHASE_IDS = PHASES.map(p => p.id);
export const getPhase = (id) => PHASES.find(p => p.id === id) || null;
export const phaseIndex = (id) => PHASES.findIndex(p => p.id === id);

/** A phase is "unlocked" (recommended to play) once the previous one is cracked. */
export function isUnlocked(id, state) {
  const i = phaseIndex(id);
  if (i <= 0) return true;
  const prev = PHASES[i - 1];
  return !!(state.cracked[prev.id]) || prev.status !== 'solved';
}

export const SOLVED_COUNT = PHASES.filter(p => p.status === 'solved').length;
```

=== BLOQUE 2: HUELLA DACTILAR DE FRECUENCIAS Y DECODIFICACIÓN VITERBI ===

--- 2.1 Comparación de histogramas `a..i` (%) ---
dbbi (91) : {'a': 3, 'b': 25, 'c': 8, 'd': 4, 'e': 18, 'f': 10, 'g': 10, 'h': 8, 'i': 5}
faed (570): {'a': 54, 'b': 49, 'c': 52, 'd': 49, 'e': 69, 'f': 57, 'g': 107, 'h': 58, 'i': 75}

| Esquema | Corpus | a% | b% | c% | d% | e% | f% | g% | h% | i% | cos(dbbi) | cos(faed) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **REAL** | **dbbi (91)** | 3.3 | 27.5 | 8.8 | 4.4 | 19.8 | 11.0 | 11.0 | 8.8 | 5.5 | 1.000 | — |
| **REAL** | **faed (570)** | 9.5 | 8.6 | 9.1 | 8.6 | 12.1 | 10.0 | 18.8 | 10.2 | 13.2 | — | 1.000 |
| `ASCII_dec_no0` | ENG_UPPER | 0.7 | 15.7 | 14.1 | 4.7 | 4.7 | 15.2 | 18.6 | 17.4 | 8.9 | 0.816 | 0.883 |
| `ASCII_dec_no0` | ENG_lower | 52.4 | 11.7 | 8.7 | 5.1 | 3.8 | 4.0 | 4.0 | 3.2 | 7.2 | 0.370 | 0.524 |
| `ASCII_dec_no0` | HEX_lower | 18.0 | 6.8 | 2.8 | 8.8 | 30.7 | 3.3 | 7.3 | 5.8 | 16.6 | 0.697 | 0.789 |
| `ASCII_dec_no0` | HEX_UPPER | 3.5 | 3.5 | 3.6 | 9.4 | 33.6 | 23.4 | 10.4 | 6.4 | 6.2 | 0.732 | 0.751 |
| `ASCII_dec_no0` | Base64 | 28.7 | 6.6 | 4.7 | 6.9 | 10.4 | 8.5 | 13.4 | 12.7 | 8.0 | 0.608 | 0.835 |
| `ASCII_oct_no0` | ENG_UPPER | 53.9 | 14.5 | 4.6 | 14.8 | 5.0 | 2.9 | 4.2 | 0.0 | 0.0 | 0.367 | 0.482 |
| `ASCII_oct_no0` | ENG_lower | 37.5 | 3.3 | 2.8 | 23.5 | 15.4 | 12.3 | 5.2 | 0.0 | 0.0 | 0.428 | 0.601 |
| `ASCII_oct_no0` | HEX_lower | 25.7 | 5.7 | 5.3 | 22.8 | 5.6 | 26.1 | 8.9 | 0.0 | 0.0 | 0.489 | 0.662 |
| `ASCII_oct_no0` | HEX_UPPER | 29.7 | 6.9 | 7.3 | 6.7 | 6.5 | 33.3 | 9.7 | 0.0 | 0.0 | 0.514 | 0.642 |
| `ASCII_oct_no0` | Base64 | 42.2 | 10.2 | 6.8 | 8.1 | 10.7 | 13.9 | 8.1 | 0.0 | 0.0 | 0.496 | 0.617 |
| `ASCII_base9_08` | ENG_UPPER | 14.9 | 16.0 | 4.8 | 13.7 | 3.5 | 10.0 | 6.2 | 16.0 | 14.9 | 0.730 | 0.842 |
| `ASCII_base9_08` | ENG_lower | 2.8 | 33.5 | 15.5 | 22.5 | 4.5 | 9.5 | 3.4 | 3.9 | 4.3 | 0.805 | 0.615 |
| `ASCII_base9_08` | HEX_lower | 4.6 | 27.1 | 16.5 | 7.4 | 2.7 | 18.0 | 13.2 | 5.6 | 4.7 | 0.868 | 0.764 |
| `ASCII_base9_08` | HEX_UPPER | 2.9 | 3.2 | 6.2 | 9.0 | 6.5 | 25.5 | 18.0 | 25.4 | 3.4 | 0.610 | 0.790 |
| `ASCII_base9_08` | Base64 | 10.3 | 27.3 | 10.1 | 10.5 | 8.7 | 7.6 | 6.5 | 9.3 | 9.7 | 0.916 | 0.798 |
| `ASCII_base9_bij` | ENG_UPPER | 4.8 | 5.5 | 15.5 | 3.9 | 11.4 | 7.0 | 21.6 | 13.5 | 16.8 | 0.709 | 0.951 |
| `ASCII_base9_bij` | ENG_lower | 34.3 | 16.1 | 21.7 | 3.9 | 9.5 | 3.4 | 3.9 | 4.3 | 2.8 | 0.596 | 0.635 |
| `ASCII_base9_bij` | HEX_lower | 29.6 | 14.1 | 7.4 | 2.7 | 20.2 | 11.1 | 5.6 | 4.7 | 4.6 | 0.724 | 0.735 |
| `ASCII_base9_bij` | HEX_UPPER | 3.2 | 6.2 | 9.0 | 6.5 | 28.3 | 15.2 | 25.4 | 3.4 | 2.9 | 0.773 | 0.846 |
| `ASCII_base9_bij` | Base64 | 22.0 | 10.9 | 11.3 | 8.6 | 9.0 | 6.1 | 10.5 | 10.5 | 11.0 | 0.718 | 0.893 |
| `A1Z26_dec_no0` | ENG_UPPER | 30.9 | 21.1 | 4.5 | 5.7 | 14.7 | 4.2 | 1.1 | 10.2 | 7.5 | 0.712 | 0.678 |
| `A1Z26_dec_no0` | ENG_lower | 30.9 | 21.1 | 4.5 | 5.7 | 14.7 | 4.2 | 1.1 | 10.2 | 7.5 | 0.712 | 0.678 |
| `A1Z26_base9_08` | ENG_UPPER | 8.7 | 28.0 | 23.1 | 3.1 | 11.2 | 8.4 | 3.5 | 6.3 | 7.7 | 0.885 | 0.707 |
| `A1Z26_base9_08` | ENG_lower | 8.7 | 28.0 | 23.1 | 3.1 | 11.2 | 8.4 | 3.5 | 6.3 | 7.7 | 0.885 | 0.707 |

--- 2.2 Decodificación Viterbi / DP de `dbbi` (91) y `faed` (570) ---
- `dbbi_fwd_A1Z26_dec_no0(a=1..9)_ENG_lower` (len=91, sc=245.0): `dttitfthcctegtihateteihteggegetettgehhethhftatfdhteffcdttfcccgtfteeggectedcitftffgigteeeate`
- `dbbi_fwd_A1Z26_dec_no0(a=1..9)_ENG_UPPER` (len=91, sc=72.8): `dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe`
- `dbbi_fwd_A1Z26_base9(a=0..8)_ENG_lower` (len=91, sc=220.0): `dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe`
- `dbbi_fwd_A1Z26_base9(a=0..8)_ENG_UPPER` (len=91, sc=72.8): `dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe`
- `dbbi_rev_A1Z26_dec_no0(a=1..9)_ENG_lower` (len=91, sc=245.0): `etaeeetgigfftfticdetceggeetftgcccfttdcffethdftatfhhtehhegttetegeggethietetahitgetcchtftittd`
- `dbbi_rev_A1Z26_dec_no0(a=1..9)_ENG_UPPER` (len=91, sc=72.8): `ebaeeebgigffbfbicdebceggeebfbgcccfbbdcffebhdfbabfhhbehhegbbebegeggebhiebebahibgebcchbfbibbd`
- `dbbi_rev_A1Z26_base9(a=0..8)_ENG_lower` (len=91, sc=220.0): `ebaeeebgigffbfbicdebceggeebfbgcccfbbdcffebhdfbabfhhbehhegbbebegeggebhiebebahibgebcchbfbibbd`
- `dbbi_rev_A1Z26_base9(a=0..8)_ENG_UPPER` (len=91, sc=72.8): `ebaeeebgigffbfbicdebceggeebfbgcccfbbdcffebhdfbabfhhbehhegbbebegeggebhiebebahibgebcchbfbibbd`
- `faed_fwd_A1Z26_dec_no0(a=1..9)_ENG_lower` (len=570, sc=1494.0): `faedggeedfctdathhggcadcfeddgfdgtgigaaedggiafaecghggcdaihehahtahigceifgtfgefgaifatifagaegeacg...`
- `faed_fwd_A1Z26_dec_no0(a=1..9)_ENG_UPPER` (len=570, sc=456.0): `faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacg...`
- `faed_fwd_A1Z26_base9(a=0..8)_ENG_lower` (len=570, sc=1445.0): `faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacg...`
- `faed_fwd_A1Z26_base9(a=0..8)_ENG_UPPER` (len=570, sc=456.0): `faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacg...`
- `faed_rev_A1Z26_dec_no0(a=1..9)_ENG_lower` (len=570, sc=1494.0): `cihiihafhdiahatcdtittitiithhacctghetfideihciietgaggiaafgigheededftftiitdetftaechectctggiffai...`
- `faed_rev_A1Z26_dec_no0(a=1..9)_ENG_UPPER` (len=570, sc=456.0): `cihiihafhdiahabcdbibbibiibhhaccbghebfideihciiebgaggiaafgigheededfbfbiibdebfbaechecbcbggiffai...`
- `faed_rev_A1Z26_base9(a=0..8)_ENG_lower` (len=570, sc=1445.0): `cihiihafhdiahabcdbibbibiibhhaccbghebfideihciiebgaggiaafgigheededfbfbiibdebfbaechecbcbggiffai...`
- `faed_rev_A1Z26_base9(a=0..8)_ENG_UPPER` (len=570, sc=456.0): `cihiihafhdiahabcdbibbibiibhhaccbghebfideihciiebgaggiaafgigheededfbfbiibdebfbaechecbcbggiffai...`

=== BLOQUE 3: EVALUACIÓN EN `gsmg_oracle.py` + CHEQUEO RÁPIDO ÚLTIMO BLOQUE CBC ===
Controles positivos:
  [PASS] ct_phase2.txt: ASCII_TEXT racha=648
  [PASS] ct_phase32.txt: ASCII_TEXT racha=447
- Cadenas reconstruidas únicas (Bloque 2): 16
- Claves EVP únicas: 72 | Evaluaciones EVP: 576
- Paddings PKCS#7 válidos (EVP): 4 (esperado azar ~2.2)
- Hits EVP del Oráculo: 0
- Claves crudas 32B (Fast Last-Block CBC): 8 | Evaluaciones: 32
- Paddings válidos (Fast CBC): 0 (esperado azar ~0.1) | ASCII en último bloque: 0

(Completado en 5.05s)