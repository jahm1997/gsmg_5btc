with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx1 = text.find('id="modal-herramientas"')
idx2 = text.find('id="modal-ideas"')
chunk1 = text[idx1:idx2]

# Let's count properly:
# <div id="modal-herramientas" class="modal-full">  -> 1
#   <div class="modal-body" ...>                    -> 2
#     ...
#     <div style="font-size:13.5px;line-height:1.6;"> -> 3
# And at the end:
#   </div> -> closes 3? Or closes something else?
# Where are the closing divs for modal-body and modal-herramientas?
# They are MISSING before <!-- MODAL IDEAS Y EXPERIMENTOS -->!
# Because modal-body and modal-herramientas were NOT closed,
# modal-ideas is NESTED INSIDE modal-herramientas!
print('Look at chunk1[-100:]: ')
print(repr(chunk1[-100:]))

