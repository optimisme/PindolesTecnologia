# Píndoles de Disseny

Lliçons curtes de disseny d’interfícies en català, amb el mateix motor, la mateixa veu i la
mateixa estructura de **guia pas a pas** que les sèries de [Terminal](../Terminal/README.md)
i [Docker](../Docker/README.md), però **sense codi**: són lliçons de teoria, i cada idea es
veu aplicada a una pantalla. L’ordre de les lliçons és a [serie.yaml](serie.yaml).

La sèrie cobreix, com a mínim, el contingut de les 11 lliçons de Disseny del mòdul de
Desenvolupament d’interfícies (DAM), però reorganitzat: primer els fonaments (maquetació,
color i tipografia) i després les plataformes, amb l’accessibilitat com a bloc propi i també
dins de les lliçons anteriors (el contrast a Color, la mida dels tocs a Mòbil).

## Estat

- **Pla de 46 lliçons**, numerades del 0 al 45.
- **Lliçó 16 escrita i produïda sense veu**: [16-contrast/llico.yaml](16-contrast/llico.yaml). És
  el model de la sèrie, com la 5 de Docker i la 4 de Terminal. La captura del pas 5 és la
  finestra del Mesurador de Color Digital llegint el botó de la mateixa targeta.
- Les eines són a `eines/`: [llico.py](eines/llico.py) (el format del `llico.yaml` és al
  principi del fitxer), [vistes.py](eines/vistes.py) (el mòbil i «Què passa») i
  [capcalera.py](eines/capcalera.py) (sintonia i targeta pròpies).
- El `web.yaml` s’afegirà quan hi hagi totes les carpetes, perquè [web/genera.py](../web/genera.py)
  comprova que hi hagi tantes carpetes com lliçons a `serie.yaml`.

```bash
.venv/bin/python Disseny/eines/llico.py Disseny/16-contrast          # revisió: subtítols, sense veu
.venv/bin/python Disseny/eines/llico.py Disseny/16-contrast --fotos  # només el full de contacte
.venv/bin/python Disseny/eines/llico.py Disseny/16-contrast --veu    # versió final amb la veu d’Azure
```

Les captures reals van a `NN-nom/captures/`.

## Què canvia respecte de les lliçons de DAM

| Lliçons de DAM | Aquesta sèrie |
| --- | --- |
| 11 lliçons llargues, una per tema | 46 vídeos curts, cadascun amb **un sol objectiu** |
| Un catàleg d’exemples d’altres aplicacions | **Una aplicació que millora lliçó a lliçó** |
| Plataformes (escriptori, mòbil) abans dels fonaments | Maquetació, color i tipografia **primer**; plataformes després |
| Accessibilitat al final | Bloc propi i, a més, dins de les lliçons anteriors |
| Teoria i, després, exercicis | Passos on **es veu la versió que no funciona i després s’arregla** |

Dos canvis deliberats: els storyboards passen de Mòbil a Fonaments (lliçó 7) i el RGBA passa
d’Imatges a Color (lliçó 13).

## Exemple comú

Una aplicació de receptes, `HelloRecipes`, que creix al llarg de la sèrie, com `HelloTerminal`
a Terminal. El nom és en anglès perquè la veu el llegeixi sencer. Té quatre pantalles: la
llista de receptes, el detall d’una recepta, els preferits i la configuració.

1. Comença lletja: sense espais, colors a l’atzar i tres fonts diferents (lliçó 8).
2. Cada bloc la millora: s’alinea i s’espaia (Maquetació), rep una paleta i passa el contrast
   (Color), té una jerarquia de text (Tipografia) i icones vectorials (Imatges).
3. Té una versió d’escriptori (Escriptori) i una de mòbil (Mòbil).
4. Al final existeix en mòbil, tauleta i escriptori (lliçó 36) i passa una revisió
   d’accessibilitat (lliçó 44).

Els fitxers de l’exemple (pantalles, paleta, icones) tenen noms en anglès: `recipe-list`,
`recipe-detail`, `favorites`, `settings`.

## Lliçons

| Bloc | Lliçó | Tema | Objectiu | De DAM |
| --- | ---: | --- | --- | --- |
| Fonaments | 0 | Introducció (`introduccio`) | Què és una interfície; interfícies visuals i conversacionals; què veurem a la sèrie | 00 |
| | 1 | UX i UI (`ux-ui`) | La diferència i la relació; el cicle de la UX; bones i males experiències (els senyals d’un camí, respondre una trucada des de qualsevol aparell) | 00 |
| | 2 | D’on venim (`historia`) | Sketchpad, NLS i «la mare de totes les demos», Xerox Alto i Bravo (WYSIWYG), la visita d’Apple, Breakout | 01 |
| | 3 | Les guies d’interfície (`guies`) | Les Human Interface Guidelines del 1987 a avui, Material Design, GNOME i elementary; per què importa la coherència | 01 |
| | 4 | Principis que no caduquen (`principis`) | Metàfores, l’usuari té el control, veure i assenyalar, resposta, desfer, simplicitat i claredat | 01 |
| | 5 | El temps i l’usuari (`temps`) | 0,1 s, 1 s i 10 s: quan l’usuari nota l’espera | 01 |
| | 6 | Design thinking (`design-thinking`) | Empatitzar, definir, idear, prototipar, provar i tornar a començar, aplicat a `HelloRecipes` | 00 |
| | 7 | Del paper al prototip (`prototip`) | Storyboard de les pantalles i la navegació de l’aplicació; primer, baixa fidelitat | 03 |
| Maquetació | 8 | Planificar la pantalla (`planificar`) | Zones i jerarquia visual abans de cap detall | 08 |
| | 9 | Alinear (`alinear`) | Vores compartides; alineació visual i alineació matemàtica | 08 |
| | 10 | Espaiar (`espaiar`) | La llei de la proximitat; l’espai diu què va junt | 08 |
| | 11 | Un sistema d’espais (`sistema-espais`) | Una escala de 4 i 8; l’espai al voltant dels títols | 08 |
| | 12 | Agrupar (`agrupar`) | Grups, seccions i color per separar-les; desplaçament horitzontal i desplegables | 08 |
| Color | 13 | Com es fa un color (`rgb`) | L’espectre, el RGB, el RGBA i la transparència | 05, 07 |
| | 14 | El cercle cromàtic (`cercle-cromatic`) | Colors complementaris i anàlegs; colors i emocions | 05 |
| | 15 | Una paleta (`paleta`) | Primari, secundari, accent i neutres; la paleta de `HelloRecipes` | 05 |
| | 16 | Contrast (`contrast`) | El contrast que guia la mirada; les ràtios 4,5:1 i 3:1, mesurades | 05, 10 |
| | 17 | Mode clar i fosc (`mode-fosc`) | Avantatges, què fa servir cada tipus d’aplicació; comprovar el contrast en tots dos modes | 05 |
| Tipografia | 18 | Fonts i famílies (`fonts`) | Tipus de lletra i font; amb gràcia, de pal sec i monoespaiades; fonts del sistema, de tercers i segures | 06 |
| | 19 | Pes i mida (`pes-mida`) | El pes, la cursiva i una escala de mides | 06 |
| | 20 | Anatomia i línia base (`linia-base`) | Les parts d’una lletra; alinear textos de mides diferents | 06 |
| | 21 | Jerarquia amb text (`jerarquia`) | Tipografia i color junts; pantalles de benvinguda | 06 |
| Imatges | 22 | Píxels (`pixels`) | Imatges de mapa de bits, com fa els píxels una pantalla, l’antialiàsing | 07 |
| | 23 | Densitat (`densitat`) | DPI i PPI, pantalles retina, @1x, @2x i @3x, **dp i punts** | 07 |
| | 24 | Vectors (`vectors`) | Gràfics vectorials, vectoritzar, icones vectorials; la història dels mapes | 07 |
| Escriptori | 25 | L’escriptori (`escriptori`) | La metàfora de l’escriptori, escriptoris històrics, les resolucions al llarg dels anys | 02 |
| | 26 | Anatomia d’una finestra (`finestra`) | Menú, barra de títol, barra d’eines, totes dues juntes, barra d’estat | 02 |
| | 27 | Organitzar el contingut (`pestanyes-sidebar`) | Pestanyes, cinta d’opcions, barres laterals a l’esquerra i a la dreta | 02 |
| | 28 | Diàlegs i popovers (`dialegs`) | Quan bloquejar i quan no; quin element triar | 02 |
| Mòbil | 29 | La pantalla del mòbil (`mobil`) | Sistema de fitxers amagat, aplicacions a pantalla completa, tornar enrere, gestos | 03 |
| | 30 | Llistes i graelles (`llistes`) | Llistes i graelles; zones de toc de 48 dp i 44 punts | 03 |
| | 31 | Barres de navegació (`navegacio`) | Barra superior, barra de pestanyes (de 3 a 5 seccions), calaix (drawer); com triar | 03 |
| | 32 | Capes (`capes`) | Ombres i elevació, glassmorphism, Liquid Glass i el seu problema de contrast | 03, 05 |
| | 33 | Avisar l’usuari (`avisos`) | Alerta, action sheet i snackbar: bloquejar o no | 03 |
| Adaptar | 34 | Formats de pantalla (`formats`) | Mides i orientació | 04 |
| | 35 | Responsive i adaptive (`responsive-adaptive`) | Les dues maneres, les capacitats de l’aparell, combinar-les | 04 |
| | 36 | Un disseny, tres pantalles (`tres-pantalles`) | `HelloRecipes` en mòbil, tauleta i escriptori | 04 |
| Moviment | 37 | Com funciona una animació (`animacio`) | Fotogrames per segon; vídeo i animació; paràmetres; acceleració (easing) | 09 |
| | 38 | Animacions que expliquen (`animacions-utils`) | Microinteraccions, progrés (determinat i indeterminat), navegació, explicar una història | 09 |
| Accessibilitat | 39 | Disseny per a tothom (`accessibilitat`) | Limitacions permanents, temporals i de situació; WCAG, els quatre principis i els nivells; la Llei europea d’accessibilitat | 10 |
| | 40 | Veure-hi bé (`veure-hi`) | No confiar només en el color; text que es pot ampliar fins al 200 % | 10 |
| | 41 | Sense ratolí (`teclat`) | L’ordre del tabulador, el focus visible, trampes de teclat, dreceres | 10 |
| | 42 | Lectors de pantalla (`lectors-pantalla`) | Què diu el lector; textos alternatius bons i dolents; imatges decoratives | 10 |
| | 43 | Moviment, formularis i paraules (`formularis`) | Moviment reduït, parpellejos, errors que expliquen com arreglar-los, llenguatge clar | 10 |
| | 44 | Comprovar-ho (`comprovar`) | Teclat, lector de pantalla, zoom, escala de grisos i eines automàtiques | 10 |
| Repàs | 45 | Revisar una pantalla (`revisar`) | Sense conceptes nous: una pantalla espatllada s’arregla amb tota la sèrie | totes |

## Guia d’estil

Del [Docker](../Docker/README.md#guia-destil) i del [Terminal](../Terminal/README.md) es
mantenen un sol objectiu per vídeo, cap pregunta a la locució, passos numerats, tres idees
finals i una acció de pràctica. El que canvia és que no hi ha terminal ni codi.

### 1. Què ensenyem: teoria aplicada a una pantalla

- **Sense codi.** Cap lliçó mostra HTML, CSS, Flutter ni cap altre llenguatge. Les mesures
  (espais en dp, mides de lletra, ràtios de contrast) són dades de disseny i sí que surten.
- Cada idea es veu **aplicada a `HelloRecipes`** o a una captura real (vegeu
  [Captures](#captures-i-drets-dautor)). Primer la versió que no funciona, després l’arreglada.
- Les xifres són **reals**: una ràtio de contrast es calcula amb els colors que surten a la
  pantalla; una mida en dp, amb la pantalla que es veu.

### 2. Estructura

Ordre d’una lliçó:

1. **Capçalera**, com a les altres sèries.
2. **Què aprendràs**: tres punts amb el que ensenyarà la lliçó, llegits per la veu. És el camp
   `apren` del `llico.yaml`, que dibuixa [motor/apren.py](../motor/apren.py). És el
   contrapunt del resum: al principi, què sabràs fer; al final, les tres idees apreses.
3. **Punt de partida** (`inici_parlat`).
4. **De 3 a 7 passos numerats**, amb la pantalla de pas («PAS N DE M»). L’error habitual és
   un pas normal: primer es veu la versió dolenta, amb la ✕ vermella només on es veu el
   problema, i després la bona.
5. **Resum** de tres idees i una acció de **pràctica** que no demana programar («Mesura el
   contrast dels botons d’una aplicació que facis servir»).

```yaml
titol: Contrast
capcalera: [Contrast, Mesura si el text es llegeix]
apren:
  - Què és la ràtio de contrast.
  - Quins mínims demana la WCAG per al text.
  - Com es mesura amb una eina.
inici_parlat: ...
passos: [...]
resum: [...]
practica: ...
```

Cada punt d’`apren` és una frase curta que cap en una línia (el motor redueix la lletra fins
a 28 píxels si cal). Els punts no repeteixen els títols dels passos: diuen què sabràs, no
què farem.

### 3. Pantalla

```text
 Disseny: Lliçó 16 · Contrast                            Pas 2 de 5  ━━━━━━━──────
┌───────────────────────────────┐ ┌──────────────────────────────────────────────┐
│ QUÈ PASSA                     │ │            ┌──────────────────┐              │
│                               │ │            │ HelloRecipes     │              │
│   Aa   gris sobre blanc       │ │            │ ──────────────── │              │
│        2,3 : 1   ✕            │ │            │ Truita de patates│              │
│   ▕██████░░░░░░░░░▏ 4,5:1     │ │            │ 25 min           │ ← 2,3:1      │
│                               │ │            │ [ Desa ]         │              │
│   Aa   gris fosc sobre blanc  │ │            └──────────────────┘              │
│        7,1 : 1   ✓            │ │                 Pantalla                     │
└───────────────────────────────┘ └──────────────────────────────────────────────┘
                    (franja reservada als subtítols)
```

- **Només dues zones.** A l’esquerra, **Què passa**: el principi en acció (mesures entre
  elements, la quadrícula, la ràtio de contrast amb el seu indicador, el cercle cromàtic,
  la línia base). A la dreta, **Pantalla**: un mòbil o una finestra amb `HelloRecipes` o
  amb una captura real, al lloc de la terminal.
- Els elements de la pantalla es mouen, canvien de color o guanyen espai mentre la veu ho
  explica, com les ordres que s’escriuen a Terminal. Les guies que es posen damunt (mesures,
  quadrícula, línia base) són del color `destacat`.
- **Tema «Paper»** de [serie.yaml](serie.yaml): clar, amb un taronja fosc per a l’acció. Una
  sèrie que ensenya contrast l’ha de complir: tots els colors de text passen el 4,5:1 sobre
  el fons.
- **Subtítols** a la franja inferior, sempre visibles i mai tapats.

### 4. Veu

- Els termes de disseny sense una forma catalana estesa es diuen en anglès (`termes_angles` a
  [serie.yaml](serie.yaml)): UX, UI, responsive, snackbar... La resta, en català: «barra de
  pestanyes», «calaix», «cinta d’opcions».
- Els noms d’aplicacions i sistemes (macOS, Android, GNOME) es diuen tal com s’escriuen.
- Cap «A» ni «I» sola entre dos termes en anglès: la veu anglesa les llegeix en anglès.

## Captures i drets d’autor

Les captures reals ajuden, però una interfície és obra d’algú. La regla és fer servir la
mínima captura que explica la idea, comentar-la i citar-ne l’origen.

**Què fem servir, per ordre de preferència:**

1. **Pantalles pròpies:** `HelloRecipes` i els exemples de la sèrie, fets per nosaltres. No
   tenen cap problema de drets i es poden espatllar i arreglar a voluntat.
2. **Programari lliure:** GNOME, KDE, elementary OS, LibreOffice i similars. Les seves
   llicències permeten mostrar-ne la interfície; cal comprovar la de cada projecte i citar-lo.
3. **Captures d’aplicacions comercials** (macOS, Windows, Android, iOS) **només per analitzar
   o criticar** un element concret: una barra de títol, un diàleg, un problema de contrast.
   La Llei de propietat intel·lectual (article 32) permet incloure fragments d’obres alienes
   per analitzar-les o comentar-les amb finalitat docent, citant-ne la font i l’autor, i
   només en la mesura que ho justifiqui aquesta finalitat. No és un permís general: la
   captura ha de ser l’objecte del comentari, no un decorat.

**Què no fem:**

- Cap logotip ni marca com a decoració (ni a la capçalera ni a la miniatura).
- Cap captura sencera d’una aplicació quan n’hi ha prou amb un element.
- Cap imatge de la documentació oficial (guies d’Apple, Material Design) copiada: es
  redibuixa la idea i s’enllaça la font a la descripció del vídeo.
- Cap captura que no es comenti a la veu.

**Captures sense dades personals (macOS):**

- Fer-les des d’un **usuari de proves** del Mac, amb el nom `Ermessenda Carcassona`, sense
  compte d’Apple, sense correu i amb el fons de pantalla per defecte.
- Capturar **una sola finestra**, no la pantalla sencera: `screencapture -w` (o Maj+Cmd+4 i
  després Espai). Si cal que no hi surti l’ombra, `screencapture -o -w`.
- Abans de desar-la, mirar que no hi surti: nom de l’ordinador, nom d’usuari, foto,
  correus, la xarxa Wi-Fi, el número de sèrie, documents recents, notificacions ni
  l’historial del navegador. A la configuració, les seccions de compte (Apple ID, iCloud) no
  es capturen.
- Mode clar i mode fosc, i la mida de lletra per defecte, tret que la lliçó tracti d’això.
- A la descripció del vídeo: «Captures de macOS © Apple Inc., per analitzar-ne el disseny».

Per a un ús més llarg que un fragment comentat (per exemple, una lliçó sencera recorrent una
aplicació comercial), cal demanar permís al titular: Apple ho gestiona a la seva pàgina de
[Rights and Permissions](https://www.apple.com/legal/contact/rights-permissions.html).
