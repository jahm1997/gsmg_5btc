with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Fix #mb CSS: set z-index: 10000; display: none;
# Currently: #mb{position:fixed;inset:0;background:#000a;backdrop-filter:blur(3px);display:none;z-index:50;padding:40px 20px;overflow:auto}
# Replace with:
# #mb{position:fixed;inset:0;background:#000c;backdrop-filter:blur(6px);display:none;z-index:10000;padding:40px 20px;overflow:auto}
text = text.replace(
    '#mb{position:fixed;inset:0;background:#000a;backdrop-filter:blur(3px);display:none;z-index:50;padding:40px 20px;overflow:auto}',
    '#mb{position:fixed;inset:0;background:#000c;backdrop-filter:blur(6px);display:none;z-index:10000;padding:40px 20px;overflow:auto}'
)

# 2. Fix unclosed div in modal-ideas:
# Look before `<div id="mb">`:
target_end_ideas = """    </div>
  </div>
</div>

<div id="mb">"""

replacement_end_ideas = """    </div>
  </div>
</div>
</div>

<div id="mb">"""

if target_end_ideas in text:
    text = text.replace(target_end_ideas, replacement_end_ideas)
    print("Closed modal-ideas unclosed div successfully!")
else:
    print("Warning: target_end_ideas not found exactly, searching alternative...")

# 3. Add fallback in JS for card click:
# Currently:
#   n.addEventListener('click',()=>{
#     const k=PISTAS[n.id]; if(!k){return;}
# Replace so that if PISTAS[n.id] is not defined, it shows a clean modal with the card's inner content and title!
old_click_listener = """  n.addEventListener('click',()=>{
    const k=PISTAS[n.id]; if(!k){return;}
    let h=`<h3>${k.t}</h3><div class="st">${k.s}</div>`;
    if(k.img){h+=`<figure class="shot"><img src="${k.img}" alt="${k.t}" loading="lazy"><figcaption>${k.cap||''}</figcaption></figure>`;}
    h+='<h5>LAS PISTAS QUE LLEVARON AQUÍ</h5><ul>';
    k.c.forEach(([a,b])=>{h+=`<li><b>${a}:</b> ${b.replace(/<q>/g,'<div class="q">').replace(/<\/q>/g,'</div>')}</li>`;});
    h+='</ul>';
    const to=n.dataset.to; if(to){h+=`<h5>ALIMENTA A</h5><div>${to.split(',').map(i=>PISTAS[i]?PISTAS[i].t:i).join(' · ')}</div>`;}
    document.getElementById('mc').innerHTML=h;
    document.getElementById('mb').classList.add('on');
  });"""

new_click_listener = """  n.addEventListener('click',()=>{
    const k=PISTAS[n.id];
    let h='';
    if(k){
      h=`<h3>${k.t}</h3><div class="st">${k.s}</div>`;
      if(k.img){h+=`<figure class="shot"><img src="${k.img}" alt="${k.t}" loading="lazy"><figcaption>${k.cap||''}</figcaption></figure>`;}
      h+='<h5>LAS PISTAS QUE LLEVARON AQUÍ</h5><ul>';
      k.c.forEach(([a,b])=>{h+=`<li><b>${a}:</b> ${b.replace(/<q>/g,'<div class="q">').replace(/<\\/q>/g,'</div>')}</li>`;});
      h+='</ul>';
      const to=n.dataset.to; if(to){h+=`<h5>ALIMENTA A</h5><div>${to.split(',').map(i=>PISTAS[i]?PISTAS[i].t:i).join(' · ')}</div>`;}
    } else {
      h=`<div style="padding:10px;">${n.innerHTML}</div>`;
    }
    document.getElementById('mc').innerHTML=h;
    document.getElementById('mb').classList.add('on');
  });"""

if old_click_listener in text:
    text = text.replace(old_click_listener, new_click_listener)
    print("Enhanced card click listener so ALL cards open the modal!")
else:
    print("Warning: old_click_listener not found exactly.")

# 4. In openModal(id), ensure we close all other modals first so they NEVER open simultaneously!
old_modal_funcs = """function openModal(id) {
  document.getElementById(id).classList.add('on');
}
function closeModal(id) {
  document.getElementById(id).classList.remove('on');
}"""

new_modal_funcs = """function openModal(id) {
  document.querySelectorAll('.modal-full, #mb').forEach(m => m.classList.remove('on'));
  const el = document.getElementById(id);
  if (el) el.classList.add('on');
}
function closeModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.remove('on');
}"""

if old_modal_funcs in text:
    text = text.replace(old_modal_funcs, new_modal_funcs)
    print("Updated openModal/closeModal to guarantee isolated display!")
else:
    print("Warning: old_modal_funcs not found exactly.")

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("MAPA_GSMG.html guardado exitosamente!")

