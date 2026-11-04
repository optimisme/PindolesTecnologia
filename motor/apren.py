"""Pantalla «Què aprendràs»: el que ensenyarà la lliçó, just després de la capçalera.

És opcional. Una lliçó la mostra si el seu `llico.yaml` porta `apren`, amb tres punts:

    apren:
      - Què és la UX i què és la UI.
      - Com es relacionen.
      - Per què una mala experiència fa marxar l’usuari.

Les lliçons que no en porten es produeixen exactament igual que abans. Cada sèrie hi posa
dues crides: `narra` al guió, abans del punt de partida, i `dibuixa` a les vistes, al costat
del resum. La pantalla és com la del resum: tot surt, apareixen els punts numerats un a un
mentre la veu els llegeix, i després l’esquema torna a entrar.
"""

ETIQUETA = 'QUÈ APRENDRÀS'
PRESENTACIO = 'Què aprendràs en aquesta lliçó.'
TORNADA = {'retard': .5, 'escalonat': .05, 'escalonat_max': .6}


def punts(ll):
    """Els punts de la lliçó, o una llista buida si no en té."""
    valor = ll.get('apren') or []
    return [valor] if isinstance(valor, str) else list(valor)


def narra(g, ll, plain):
    """La veu presenta la pantalla i en llegeix els punts; després la pantalla es buida.
    Sense `apren`, no fa res i el guió queda com sempre."""
    llista = punts(ll)
    if not llista:
        return
    estat = {'punts': [plain(p) for p in llista], 'visibles': 0}
    g.diu(PRESENTACIO, minim=1.6, apren=estat)
    for k, punt in enumerate(llista, 1):
        g.diu(punt, apren={**estat, 'visibles': k})
    g.t += .6
    g.clau(TORNADA, apren=None)
    g.t += 1.4


def dibuixa(a, tema, text, rect, estil):
    """Objectes de la pantalla amb els ajudants `text` i `rect` de les vistes de la sèrie."""
    W = tema.mida[0]
    # Docker no té `sobre_accent`: el seu accent porta text blanc.
    sobre = 'sobre_accent' if 'sobre_accent' in tema.colors else '#FFFFFF'
    amplada = tema.font(26, 'negreta').getlength(ETIQUETA) + 56
    rect('apren:pill', W / 2 - amplada / 2, 170, amplada, 56, 'accent', radi=28, **estil)
    text('apren:etiqueta', W / 2, 198, ETIQUETA, 26, sobre, pes='negreta', ancora='mm', z=1, **estil)
    mida = 40
    while mida > 28 and max(tema.font(mida, 'mitja').getlength(p) for p in a['punts']) + 70 > W - 160:
        mida -= 2
    ample = max(tema.font(mida, 'mitja').getlength(p) for p in a['punts']) + 70
    x0 = (W - ample) / 2
    for i, punt in enumerate(a['punts'][:a.get('visibles', len(a['punts']))]):
        y, pas = 320 + i * 96, {**estil, 'retard': .6}
        rect(f'apren:{i}', x0 - 6, y - 26, 52, 52, 'accent', radi=26, **pas)
        text(f'apren:{i}:numero', x0 + 20, y, str(i + 1), 26, sobre, pes='negreta', ancora='mm', z=1, **pas)
        text(f'apren:{i}:text', x0 + 70, y, punt, mida, pes='mitja', ancora='lm', **pas)
