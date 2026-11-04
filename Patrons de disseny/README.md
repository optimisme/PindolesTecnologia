# Píndoles de Patrons de disseny

Sèrie de 48 lliçons, de la 0 a la 47, per entendre els patrons de disseny sense lligar-los a cap
llenguatge. Cada patró comença amb un problema de veritat, es presenta com una idea i es compara en
els llenguatges on la diferència ensenya alguna cosa. Vegeu l’[ordre de les lliçons](serie.yaml).

## A qui va dirigida

A qui ja llegeix codi en almenys un llenguatge i sap què són una funció i una estructura de dades. No
cal saber tots els llenguatges que surten: els exemples són curts i s’expliquen línia a línia.

## Com és una lliçó

1. **El problema:** codi curt que funciona, però que costa de canviar.
2. **La idea:** en pseudocodi i amb un esquema animat que mostra què passa.
3. **Com ho fa cada llenguatge:** dos o tres exemples reals, compilats i executats.
4. **Què hi guanyes:** l’efecte en el manteniment i en la seguretat, amb el que costa.
5. **Quan no fer-lo servir.**

Les lliçons de fonaments, de seguretat, de dominis i de tancament poden tenir uns altres passos, però
sempre amb el mateix ordre: primer el problema, després la idea, i cap afirmació sense un exemple.

## Guia d’estil

- **Veu:** frases curtes i directes, en català correcte i natural. Cada frase diu una sola idea i té
  menys de 170 caràcters. Sense preguntes. Sense paraules de farciment («simplement», «bàsicament»).
- **Explicar abans d’anomenar:** primer es veu què passa i després es diu el nom del patró. Els termes
  nous s’expliquen amb paraules del dia a dia. Si surt un terme d’una lliçó anterior, es recorda en
  poques paraules.
- **Anglès:** noms de patrons, llenguatges i identificadors entre `[[...]]`, si no són a `termes_angles`.
  Cap tros català de tres lletres o menys entre termes anglesos o davant d’un terme a l’inici de la
  frase («A», «I», «Amb»): la veu el llegeix sol. Es comença amb el terme: «[[Rust]] té…», o amb un tros
  més llarg: «En canvi, [[Go]]».
- **Xifres:** a la veu, amb lletres. Les línies de codi es diuen «la línia tres».
- **Codi:** curt, per poder-lo tornar a escriure. Noms de fitxers i identificadors en anglès. Màxim 54
  caràcters per línia i, si pot ser, 14 línies. Cap línia que no s’expliqui o no faci falta.
- **Un exemple propi:** cada lliçó fa servir un exemple petit del seu tema (botiga, biblioteca, joc,
  sensor, nucli) i no continua cap projecte d’una lliçó anterior.
- **Llenguatges:** el pseudocodi és per a la idea. C, C++, Java, Python, JavaScript, Go, Rust, Haskell,
  Objective-C i Erlang només surten si aporten alguna cosa nova. No s’hi posa un llenguatge per omplir.
- **Veritat:** tot el codi real s’executa amb `captura.py`, i la sortida que es veu és la real. Si
  una afirmació sobre un llenguatge, un sistema operatiu o un projecte no és segura, no s’hi posa.
- **Honestedat:** cada patró té un cost. S’ha de dir quan no convé, i els efectes en seguretat no
  s’inventen: si un patró no hi té relació, es parla només del manteniment.

## Animacions

L’esquema «Què passa» ha d’explicar, no decorar. Cada frase important canvia alguna cosa, i el que es
mou és el que passa de veritat al programa:

- un **missatge** (`envia`) viatja de qui crida a qui rep, amb les dades que porta;
- un missatge amb `ok: false` s’atura i es marca, quan una cosa es rebutja;
- les **caixes** llisquen quan canvien de lloc, i els **camps** mostren l’estat que canvia;
- la caixa que treballa s’encén (`actiu`), i la que ja no compta se’n va;
- al codi, les línies que no canvien llisquen, les que marxen es tornen vermelles i les noves surten en verd.

Mentre es comparen llenguatges, l’esquema també canvia: ensenya què fa diferent cada llenguatge.

## Producció

```bash
python "Patrons de disseny/eines/revisa.py" "Patrons de disseny/11-strategy"    # el text
python "Patrons de disseny/eines/captura.py" "Patrons de disseny/11-strategy"   # el codi, de veritat
python "Patrons de disseny/eines/llico.py" "Patrons de disseny/11-strategy" --fotos   # full de contacte
python "Patrons de disseny/eines/llico.py" "Patrons de disseny/11-strategy" --veu     # vídeo final
```

C, C++, Objective-C, Java, Python, JavaScript i Rust fan servir les eines de l’ordinador. Go, Haskell i
Erlang s’executen en un contenidor de Docker, i per això no cal instal·lar-los.
