# Píndoles de Web

Lliçons curtes de desenvolupament web en català: HTML, CSS i JavaScript, del primer
`index.html` fins a publicar el lloc. Fan servir el mateix motor, la mateixa veu i la mateixa
estructura de **guia pas a pas** que les sèries de [Docker](../Docker/README.md) i
[Terminal](../Terminal/README.md).

## Estat

- **Pla de 72 lliçons**, numerades del 0 al 71.
- **Lliçons 0 a 4 produïdes amb veu.** La lliçó 3 va ser el prototip que fixa l’aspecte i el
  format de la resta. A [serie.yaml](serie.yaml) només hi ha les lliçons que ja tenen carpeta.

| Lliçó | Tema | Guió |
| ---: | --- | --- |
| 0 | Introducció | [llico.yaml](00-introduccio/llico.yaml) |
| 1 | Com funciona una web | [llico.yaml](01-com-funciona-web/llico.yaml) |
| 2 | Carpetes i fitxers | [llico.yaml](02-carpetes-fitxers/llico.yaml) |
| 3 | Estructura d’un fitxer HTML (model de la resta) | [llico.yaml](03-estructura-html/llico.yaml) |
| 4 | Metadades | [llico.yaml](04-metadades/llico.yaml) |

- Els exemples són tan curts com es pugui, perquè qui mira el vídeo els pugui copiar.
- Els fitxers d’exemple tenen noms en anglès (`index.html`, `styles.css`, `script.js`).

## Com es veurà

- **Dues zones:** a la dreta, l’**editor**, amb pestanyes per a `index.html`, `styles.css` i
  `script.js`, on s’escriu el codi. A l’esquerra, el **navegador**: una finestra amb barra
  d’adreces que mostra el resultat. Probablement el navegador ha de ser la zona ampla, perquè
  una pàgina d’escriptori reduïda a 760 px costa de llegir.
- **Captures reals:** cada estat del navegador és una captura de Chrome sense finestra
  (Playwright), presa a l’amplada que toqui: mòbil (375), tauleta o escriptori. Així es
  poden posar mòbil i escriptori de costat per explicar `@media`.
- **Interacció:** Playwright passa el ratolí per sobre, dona el focus, fa clic en un
  `<label>` o escriu en un `<input>` abans de capturar. Per a transicions i animacions,
  atura el rellotge del navegador i en captura cada fotograma.
- **Sense xarxa:** les fonts de Google, `lottie-web` i els vídeos d’exemple es guarden al
  repositori, perquè les captures surtin sempre iguals.
- Les bombolles natives de validació del navegador no surten a les captures. Per això la
  lliçó de validació mostra els errors amb `:user-invalid` i CSS propi.

## Producció

```bash
python Web/eines/llico.py Web/03-estructura-html --fotos   # full de contacte
python Web/eines/llico.py Web/03-estructura-html           # vídeo sense veu
python Web/eines/llico.py Web/03-estructura-html --veu     # amb la veu d’Azure
```

Cal Playwright (`requirements.txt`) i Google Chrome instal·lat: les captures es fan amb el
Chrome de l’ordinador, sense descarregar cap navegador. A `llico.yaml`, cada acció `codi`
porta el fitxer sencer tal com queda; el motor compara amb la versió anterior, escriu només
les línies noves (les que només canvien de sagnat no es tornen a escriure), les explica per
parts i, en desar, torna a capturar la pàgina. El format és al començament de
[eines/llico.py](eines/llico.py).

Què hi ha fins ara, a més de l’editor i el navegador:

- **Fitxers nous:** un `codi` amb un `fitxer` que no existia obre una pestanya nova i, si
  l’explorador és visible, el nom hi surt en ambre (lliçó 2).
- **Clics:** `navegador: {clic: a}` fa clic de debò a l’element i mostra on porta, amb un punt
  que s’expandeix on s’ha fet clic (lliçons 0 i 2).
- **Telèfon:** `navegador: {mobil: true}` carrega la pàgina com Chrome en un mòbil de 375
  píxels i la mostra dins d’un telèfon (lliçó 4).
- **Servidor local:** amb `servidor: true`, les pàgines arriben d’un servidor com el de la
  lliçó 1. Cal per ensenyar `charset`: Chrome endevina la codificació d’un fitxer obert amb
  doble clic, però no la d’una pàgina servida sense codificació (lliçó 4).
- **Terminal:** una terminal a sota de l’editor, per a `python3 -m http.server` (lliçó 1).
- **Adreça:** `adreca` canvia el que diu la barra, i `nota_adreca` n’explica un tros amb una
  bafarada (`file://`, `localhost`, el port).
- **Què passa:** `esquema` posa caixes i fletxes en lloc de la pàgina (navegador i servidor,
  fitxers i pàgina), amb paquets que van i vénen.
- **Icona de la pestanya:** si la pàgina té `<link rel="icon">`, la captura també en treu la
  icona i surt a la pestanya.

### Aspecte «Nit»

Tema fosc de [serie.yaml](serie.yaml), com un editor de codi: fons `#12141B`, accent corall
`#FF8A65` per al subratllat, les bafarades, la pestanya activa i el progrés, i ambre
`#F5C26B` per marcar parts del navegador (la pestanya amb el `title`). Colors del codi:
etiquetes en blau, atributs en lila, valors en verd i comentaris en gris. La pàgina es veu
tal com la dibuixa Chrome, normalment blanca. La capçalera escriu tres línies d’HTML abans del
títol, amb una sintonia pròpia (Do major, 112 pulsacions, marimba).

## Pla de lliçons

### Preparació

| Lliçó | Tema | Què hi surt |
| ---: | --- | --- |
| 0 | Introducció | Què fan HTML, CSS i JavaScript, i què en fa el navegador |
| 1 | Com funciona una web | URL, servidor, HTTP, `file://` i `http://`, servidor local amb `python3 -m http.server` |
| 2 | Carpetes i fitxers | La carpeta del projecte, `index.html`, noms sense espais, camins relatius i `../` |
| 3 | Estructura d’un fitxer HTML | Text, etiquetes, niuament, `<!doctype html>`, `html`, `head`, `body`, `title`, comentaris |
| 4 | Metadades | Atributs, `lang`, `charset="utf-8"`, `viewport` per al mòbil, `description`, la icona de la pestanya |
| 5 | Les eines del navegador | Inspector, canviar estils en viu, simular un mòbil |
| 6 | Validar l’HTML | El validador del W3C, errors habituals, què fa el navegador amb una etiqueta mal tancada |

### Contingut HTML

| Lliçó | Tema | Què hi surt |
| ---: | --- | --- |
| 7 | Text | `h1`–`h6` en ordre, `p`, `strong`, `em`, `br`, `hr`, `blockquote`, `code` |
| 8 | Seccions | `header`, `nav`, `main`, `section`, `article`, `aside`, `footer`; quan cal `div` i `span` |
| 9 | Llistes | `ul`, `ol`, `li`, llistes niuades, una llista com a menú |
| 10 | Enllaços | `#ancora`, `mailto:`, `tel:`, `target="_self"` i `"_blank"`, `rel="noopener"`, `download` |
| 11 | Imatges | `img`, `alt`, `width` i `height`, `figure` i `figcaption`, `loading="lazy"` |
| 12 | Taules | `table`, `thead`, `tbody`, `th`, `caption` |
| 13 | Formularis | `form`, `label` amb `for`, tipus d’`input`, `name`, tipus de `button` |
| 14 | Validar formularis | `required`, `pattern`, `min`, `max`, `minlength`, `select`, `textarea`, `fieldset` |
| 15 | Accessibilitat | Text alternatiu, ordre dels títols, focus, navegar amb el teclat, `aria-label` |

### Fonaments de CSS

| Lliçó | Tema | Què hi surt |
| ---: | --- | --- |
| 16 | El primer CSS | `style=""`, `<style>`, `<link>`, anatomia d’una regla, estils per defecte del navegador |
| 17 | Selectors | Etiqueta, `.classe`, `#id`, descendent, fill, germans `+` i `~`, atributs, niuament amb `&` |
| 18 | Cascada | Cascada, especificitat, herència, `!important`: per què «el meu CSS no funciona» |
| 19 | Unitats | `px`, `%`, `em`, `rem`, `vw`, `vh`, `calc()`, `clamp()` |
| 20 | Colors | Hexadecimal, `rgb`, `hsl`, transparència, `opacity`, `currentColor` |
| 21 | Pseudoclasses | `:hover`, `:focus`, `:focus-visible`, `:active`, `:visited`, `:nth-child`, `:not` |
| 22 | Pseudoelements | `::before`, `::after`, `content`, `::marker`, `::placeholder`, `::selection` |
| 23 | Variables de CSS | `--accent`, `var()`, mode fosc amb `prefers-color-scheme` |

### La capsa i el text

| Lliçó | Tema | Què hi surt |
| ---: | --- | --- |
| 24 | Marge, vora i farciment | `margin`, `border`, `padding`, `box-sizing: border-box`, marges que s’ajunten |
| 25 | Display | `block`, `inline`, `inline-block`, `none`, el flux normal, `visibility`, `overflow` |
| 26 | Vores | Color, estil, gruix, `border-radius`, `outline` |
| 27 | Fons | Color, degradats (`linear`, `radial`, `conic`), imatge, `cover`, `repeat`, `position` |
| 28 | Ombres | `box-shadow`, `inset` (ombra interior), `text-shadow`, `drop-shadow` |
| 29 | Fonts | Fonts segures, famílies genèriques, Google Fonts, `@font-face`, `font-display` |
| 30 | Text | `font-size`, `line-height`, `letter-spacing`, `text-align`, `text-transform`, punts suspensius |
| 31 | Llistes i enllaços amb CSS | `list-style`, estats d’un enllaç, un menú de navegació |
| 32 | Formularis amb CSS | `accent-color`, `appearance`, botons, camps amb focus |
| 33 | Filtres i retalls | `filter`, `backdrop-filter`, `clip-path`, `mix-blend-mode` |

### Disposició

| Lliçó | Tema | Què hi surt |
| ---: | --- | --- |
| 34 | Posicionament | `static`, `relative`, `absolute`, `fixed`, `sticky`, `inset`, `z-index` |
| 35 | Flexbox | `display: flex`, direcció, `wrap`, `gap`, `grow`, `shrink`, `basis` |
| 36 | Justify i align | Els dos eixos: `justify-content`, `align-items`, `align-self` |
| 37 | Grid | `grid-template-columns`, `fr`, `repeat()`, `minmax()`, `auto-fit` |
| 38 | Àrees de grid | `grid-template-areas`, col·locar elements |
| 39 | Flex dins de grid | Muntar una pàgina sencera: grid per a la pàgina, files flex a dins |
| 40 | Disseny responsiu | Primer el mòbil, `@media`, punts de tall, mòbil i escriptori de costat |
| 41 | Imatges responsives | `srcset`, `sizes`, `picture`, `object-fit`, `aspect-ratio` |
| 42 | Consultes de contenidor | `container-type`, `@container` |

### Moviment i interactivitat sense JavaScript

| Lliçó | Tema | Què hi surt |
| ---: | --- | --- |
| 43 | Transformacions | `translate`, `rotate`, `scale`, `transform-origin` |
| 44 | Transicions | `transition`, durada, corbes, què es pot animar |
| 45 | Animacions | `@keyframes`, `animation`, repeticions; transicions o animacions, quan triar cada una |
| 46 | Desplaçament | `scroll-behavior`, `scroll-snap`, `scroll-margin` |
| 47 | Errors de validació amb CSS | `:invalid`, `:user-invalid`, `:valid`, `:placeholder-shown`, missatges amb `~` |
| 48 | Interactivitat amb `<label>` | `:checked ~`: menú hamburguesa, pestanyes, acordió, amb transicions |
| 49 | El selector `:has()` | Estils segons el contingut: una targeta marcada, un formulari amb errors |
| 50 | Details, dialog i popover | `details` i `summary`, `dialog`, l’atribut `popover` |
| 51 | Àudio i vídeo | `audio`, `video`, `controls`, `poster`, `track` per als subtítols |
| 52 | Iframes | Incrustar un mapa o un vídeo, `loading="lazy"`, `sandbox` |
| 53 | Dibuixar amb SVG | `viewBox`, `rect`, `circle`, `line`, `path` |
| 54 | SVG i CSS | Icones, `fill`, `stroke`, `currentColor`, animar un SVG |
| 55 | Animacions Lottie | `lottie-web`, carregar un fitxer `.json`, reproduir i aturar |

### JavaScript

| Lliçó | Tema | Què hi surt |
| ---: | --- | --- |
| 56 | El primer script | `<script defer>`, `console.log`, la consola del navegador |
| 57 | Valors i variables | `let`, `const`, nombres, textos, plantilles amb `${}` |
| 58 | Decisions i repeticions | `if`, funcions, llistes (arrays), `for…of` |
| 59 | El DOM | L’arbre d’elements, `querySelector`, `querySelectorAll` |
| 60 | Esdeveniments | `addEventListener`, `click`, `input`, `keydown`, l’objecte de l’esdeveniment |
| 61 | Canviar textos | `textContent`, `innerHTML` i el seu risc, treballar amb textos |
| 62 | Canviar atributs | `getAttribute`, `setAttribute`, `dataset`, `src`, `href`, `disabled` |
| 63 | Canviar el CSS | `classList.toggle` per activar animacions, `animationend`, `style.setProperty` |
| 64 | Canviar els fills | `createElement`, `append`, `remove`, `<template>`, una llista a partir d’un array |
| 65 | Formularis amb JavaScript | `submit`, `preventDefault`, `FormData`, `setCustomValidity` |
| 66 | Temporitzadors | `setTimeout`, `setInterval`, un compte enrere |
| 67 | Recordar dades | `localStorage`: recordar el mode fosc |
| 68 | Carregar dades | `fetch` i un fitxer `data.json`, amb el servidor local de la lliçó 1 |
| 69 | Depurar | Errors a la consola, punts d’aturada, `debugger` |

### Tancament

| Lliçó | Tema | Què hi surt |
| ---: | --- | --- |
| 70 | Projecte final | Un lloc petit que fa servir tot el que hem vist |
| 71 | Publicar | GitHub Pages, o servir el lloc amb un contenidor d’nginx (lliga amb la sèrie de Docker) |
