with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect CSS for #mb:
# #mb { position: fixed; inset: 0; background: #000a; backdrop-filter: blur(3px); display: none; z-index: 50; padding: 40px 20px; overflow: auto }
# #mb.on { display: block }
# Why did clicking a card not open the card modal?
# Let's check:
# 1. Is #mb nested inside an unclosed div with display: none?
# YES! Look at trace_all_unclosed:
# Unclosed divs before #mb:
# <div class="modal-body" style="border-color:#fbbf24;">
# And that modal-body is inside <div id="modal-ideas" class="modal-full"> !
# And what is the display of .modal-full by default?
# .modal-full { display: none; } !!!
# Because #mb was ACCIDENTALLY NESTED inside modal-ideas (which has display: none),
# when you clicked any card, #mb got class "on", but since its PARENT (modal-ideas) had display: none, #mb NEVER SHOWED UP!
# And when you clicked the button to open modal-ideas, because #mb was inside it,
# BOTH modals were displayed at once!
print('ROOT CAUSE FOUND: #mb was inside modal-ideas, and modal-ideas was not properly closed!')

