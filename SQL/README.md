# Píndoles d’SQL

Lliçons curtes d’SQL en català, amb el mateix motor, la mateixa veu i la mateixa estructura
de **guia pas a pas** que les sèries de [Docker](../Docker/README.md),
[Terminal](../Terminal/README.md) i [Web](../Desenvolupament%20Web/README.md).

La sèrie té tres parts:

1. **SQL amb SQLite (lliçons 0 a 35).** L’SQL que funciona a tots els motors, amb SQLite, que
   no necessita cap servidor: la base de dades és un fitxer.
2. **MySQL (lliçons 36 a 47)** i **PostgreSQL (lliçons 48 a 59).** Dos blocs independents: cada
   un comença instal·lant el seu motor i no dona per vist l’altre. L’alumne en tria un o tots dos.
3. **Quin motor triar (lliçó 60).** Repàs dels tres.

## Estat

- **Pla de 61 lliçons**, numerades del 0 al 60.
- **Lliçó 3, prototip produït amb veu:** fixa l’aspecte («Fitxa») i el format de la resta, com la 5
  de Docker. Sortides reals de `sqlite3` 3.45.1 (`ubuntu:24.04`, el d’Ubuntu i WSL).
- **Lliçons 0 a 60, produïdes sense veu**, amb les sortides reals de la mateixa sessió (i de
  `sqlite3` 3.54.0 a macOS, a la lliçó 1). Les de MySQL (36 a 47), amb `mysql:8.4` (8.4.13) a
  Docker, i les de PostgreSQL (48 a 59), amb `postgres:18` (18.6).
- Per decidir: l’aspecte (tema i capçalera).

## Exemple comú

Una carpeta `HelloSQL` a la carpeta personal d’`ermessenda`, amb la base de dades d’una
biblioteca, `library.db`, que creix al llarg de la sèrie:

| Taula | Columnes | Des de |
| --- | --- | ---: |
| `books` | `id`, `title`, `year` (i `copies`, des de la 26) | 3 |
| `members` | `id`, `name`, `email`, `joined` | 6 |
| `authors` | `id`, `name`, `born` | 21 |
| `loans` | `id`, `book_id`, `member_id`, `loaned`, `returned` (`NULL` si no s’ha retornat) | 22 |
| `book_authors` | `book_id`, `author_id` | 25 |

- Les dades són llibres de literatura catalana («Mirall trencat», «La plaça del Diamant»), i
  `ermessenda` n’és una sòcia. Els préstecs sense retornar donen els `NULL` i el `LEFT JOIN`.
- [`recursos/library.sql`](recursos/library.sql) crea la base de dades sencera (lliçó 7). Cada lliçó comença amb la que deixa
  l’anterior, i qui hi arribi de nou la pot recrear amb aquest fitxer. `library.sql` és l’estat
  de la lliçó 7: les taules i els canvis posteriors es fan a la mateixa lliçó.
- Canvis de dades al llarg del bloc: la 18 torna a carregar `library.sql` i dona un correu a la
  Núria; la 19 esborra el Pere; la 20 afegeix la Laia i canvia el correu del Jaume.
- A la lliçó 22, `~/.sqliterc` s’amplia amb `PRAGMA foreign_keys = ON`.
- La 30 crea la vista `open_loans` i el préstec 5 (la Laia, el dia de la gravació), i la 34 hi
  afegeix tres llibres des de [`recursos/new_books.csv`](recursos/new_books.csv).
- El bloc de MySQL comença amb [`recursos/library-mysql.sql`](recursos/library-mysql.sql) (lliçó 37),
  i la 38 hi crea `loans` amb `DATE` i `FOREIGN KEY`. El contenidor s’engega amb `LANG=C.UTF-8`:
  sense, el client desa els accents malament (`Núria` ocupa 6 caràcters).
- El bloc de PostgreSQL comença amb [`recursos/library-postgres.sql`](recursos/library-postgres.sql)
  (lliçó 49, `GENERATED ALWAYS AS IDENTITY`), i la 50 hi crea `loans`. La 51 crea l’esquema
  `archive`, la 52 el rol `app` (que fa el préstec 6), la 53 la Laia (id 7) i la 56 el Marc
  (id 9). La 58 hi insereix 10.000 llibres amb `generate_series` i després els esborra.
- Els blocs de MySQL i PostgreSQL comencen portant-hi `library.sql`: el que falla és la
  primera llista de diferències (lliçons 37 i 49).
- **Els noms de taules, columnes i fitxers són sempre en anglès**, perquè la veu anglesa els
  llegeixi sencers. Les dades (títols, noms) poden ser en català.

## Instal·lar als tres sistemes

Com a la sèrie de Terminal: **una sola lliçó d’instal·lació per motor**, amb la targeta dels
tres sistemes (una fila per sistema, que s’encén quan la veu el nomena). A Windows, sempre
WSL i l’app Ubuntu, com a la lliçó 1 de Terminal. Mai una demostració sencera per a cada
sistema: a partir de la instal·lació, les ordres són les mateixes.

| Motor | Ubuntu i WSL | macOS | Altres Linux |
| --- | --- | --- | --- |
| SQLite (lliçó 1) | `sudo apt install sqlite3` | ja hi és (`sqlite3 --version`) | `dnf`, `pacman` |
| MySQL (lliçó 36) | `docker run … mysql:8.4` | igual | igual |
| PostgreSQL (lliçó 48) | `docker run … postgres:18` | igual | igual |

- Per a SQLite cal la **3.39 o posterior** (`RIGHT JOIN` i `FULL JOIN`). Ubuntu 24.04 porta la
  3.45, i macOS 26, la 3.54. La lliçó 1 en comprova la versió.
- MySQL i PostgreSQL s’engeguen **amb Docker**, com a les lliçons 20 i 28 de Docker: la mateixa
  ordre i la mateixa sortida als tres sistemes, i res a desinstal·lar després. En un pas de la
  lliçó, la targeta mostra la instal·lació nativa (`apt install`, `brew install`), en una frase
  per sistema.

## Diferències de notació

Petits canvis com `||` i `CONCAT()`, o les cometes dobles, apareixen **als dos llocs, cada un
amb una funció diferent**:

- **A les lliçons d’SQLite, una targeta de motors** (com la de sistemes de Terminal): tres
  files, SQLite, MySQL i PostgreSQL, amb la forma de cada un. Surt **només a la lliçó on
  apareix la notació** i la veu la nomena en una frase («a MySQL, s’escriu amb CONCAT»).
  No s’executa res en els altres motors. Així, qui ja fa servir MySQL a classe no s’hi
  entrebanca, i la resta sap que la diferència existeix.
- **Quan hi ha una forma que funciona a tots tres, la lliçó fa servir aquesta** (`COALESCE`, no
  `IFNULL`; `CURRENT_DATE`, no `date('now')`), i la targeta només surt quan no n’hi ha cap.
- **Als blocs de MySQL i PostgreSQL, s’executen.** La lliçó de portar `library.sql` (37 i 49)
  troba de veritat les que trenquen l’script, i cada diferència es comprova quan surt.
- **La taula d’aquí sota** és la xuleta completa, i serà també un `guia.md` de la sèrie.

| Lliçó | Què | SQLite | MySQL | PostgreSQL |
| ---: | --- | --- | --- | --- |
| 2 | Ordres del client | `.tables`, `.schema` | `SHOW TABLES`, `DESCRIBE` | `\dt`, `\d` |
| 3 | Identificador automàtic | `INTEGER PRIMARY KEY` | `INT AUTO_INCREMENT PRIMARY KEY` | `INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY` |
| 5 | Tipus estrictes | accepta `'hello'` en un `INTEGER` | el rebutja (mode estricte) | el rebutja |
| 5 | Booleans | `0` i `1` | `BOOLEAN` = `TINYINT(1)` | `true` i `false` |
| 5 | Text | `TEXT` | `VARCHAR(n)` | `TEXT` o `VARCHAR(n)` |
| 7 | Comentaris | `-- ` | `-- ` amb espai obligatori | `-- ` |
| 10 | Unir text | `'a' \|\| 'b'` | `CONCAT('a', 'b')` (`\|\|` és `OR`) | `'a' \|\| 'b'` |
| 10 | Cometes dobles | nom de columna (o text, si no n’hi ha cap) | text | nom de columna |
| 10 | Noms amb espais | `"my col"` | `` `my col` `` | `"my col"` |
| 10 | `LIKE` i majúscules | no les distingeix | no les distingeix | les distingeix; `ILIKE` no |
| 13 | `UPPER('plaça')` | `PLAçA` (només ASCII) | `PLAÇA` | `PLAÇA` |
| 13 | `7 / 2` | `3` | `3.5000` (`DIV` per a l’enter) | `3` |
| 13 | Longitud amb accents | `length('Mercè')` = 5 | `CHAR_LENGTH`; `LENGTH` compta bytes (6) | `length` = 5 |
| 16 | Columnes fora del `GROUP BY` | ho permet | error (`ONLY_FULL_GROUP_BY`) | error |
| 20 | Començar una transacció | `BEGIN` | `START TRANSACTION` o `BEGIN` | `BEGIN` |
| 22 | Claus foranes | `PRAGMA foreign_keys = ON` | sempre actives (InnoDB) | sempre actives |
| 24 | `FULL JOIN` | des de la 3.39 | no n’hi ha | sí |
| 26 | Canviar el tipus d’una columna | no es pot: taula nova | `MODIFY COLUMN` | `ALTER COLUMN … TYPE` |
| 28 | `INTERSECT` i `EXCEPT` | sí | des de la 8.0.31 | sí |
| 31, 46, 58 | Pla d’una consulta | `EXPLAIN QUERY PLAN` | `EXPLAIN`, `EXPLAIN ANALYZE` | `EXPLAIN`, `EXPLAIN ANALYZE` |
| 30 | Canviar una vista | `DROP VIEW` i `CREATE VIEW` | `CREATE OR REPLACE VIEW` | `CREATE OR REPLACE VIEW` |
| 32 | Dates | text ISO, `date('now', '+7 days')` | `DATE`, `DATE_ADD` | `date`, `+ interval '7 days'` |
| 33 | Funcions de finestra | des de la 3.25 | des de la 8.0 | sí |
| 34 | Importar un CSV | `.import` | `LOAD DATA` | `\copy` |
| 37 | `DEFAULT` amb una funció | `DEFAULT CURRENT_DATE` | `DEFAULT (CURRENT_DATE)` | `DEFAULT CURRENT_DATE` |
| 37 | `UNIQUE` en un text | `TEXT UNIQUE` | `VARCHAR(n) UNIQUE` | `TEXT UNIQUE` |
| 38 | Dates impossibles (`'2026-02-30'`) | les desa com a text | les rebutja | les rebutja |
| 41, 53 | Inserir o actualitzar | `ON CONFLICT` | `ON DUPLICATE KEY UPDATE` | `ON CONFLICT` |
| 39, 52 | Usuaris | — | `CREATE USER 'app'@'%'` | `CREATE ROLE app LOGIN` |
| 42, 55 | Codi al servidor | — | `CREATE PROCEDURE` i `CALL` | `CREATE FUNCTION` i `SELECT` |
| 43, 56 | Disparadors | `BEGIN … END` | un per a `INSERT` i un altre per a `UPDATE` | una funció; un sol `INSERT OR UPDATE` |
| 45, 57 | Llegir un JSON | `details ->> '$.shelf'` | `details ->> '$.shelf'` | `details ->> 'shelf'` (`jsonb`) |
| 47, 59 | Còpia de seguretat | `.dump` o copiar el fitxer | `mysqldump` (`--routines`, `--events`) | `pg_dump` (amb les funcions) |
| 51 | Esquemes | — | esquema = base de dades | `CREATE SCHEMA`, `search_path` |

## Lliçons

| Bloc | Lliçó | Tema | Objectiu |
| --- | ---: | --- | --- |
| **SQL amb SQLite** | | | |
| Preparació | 0 | Introducció | Base de dades, taula, fila i columna; SQL com a llengua comuna; SQLite (un fitxer) i MySQL i PostgreSQL (un servidor); el pla de la sèrie |
| | 1 | Instal·lar SQLite | La targeta dels tres sistemes; `sqlite3 --version` (3.39 o posterior); la carpeta `HelloSQL`; `sqlite3 library.db` i `.quit` |
| | 2 | La primera consulta | `SELECT 1 + 1;`, el punt i coma i el prompt `...>` quan falta; les ordres amb punt no són SQL: `.headers on`, `.mode box`, `.tables`; `~/.sqliterc` |
| Crear | 3 | Crear una taula | `CREATE TABLE books`, `INTEGER PRIMARY KEY`, `.schema` i `DROP TABLE` |
| | 4 | Inserir files | `INSERT INTO` amb la llista de columnes, diverses files alhora, l’`id` automàtic; error habitual: el nombre de valors no coincideix |
| | 5 | Tipus de dades | `INTEGER`, `REAL`, `TEXT` i `NULL`; `typeof()`; SQLite accepta `'hello'` en un `INTEGER`, i MySQL i PostgreSQL no |
| | 6 | Restriccions | `NOT NULL`, `UNIQUE`, `CHECK` i `DEFAULT`; la taula `members` i els errors que eviten |
| | 7 | Fitxers .sql | `library.sql`, `.read` i `sqlite3 library.db < library.sql`; comentaris amb `--`; recrear la base de dades des de zero |
| Consultar | 8 | Triar columnes | `SELECT` amb columnes, `*`, expressions i `AS` |
| | 9 | Filtrar files | `WHERE`, `=`, `<>`, `<`, `AND`, `OR`, `NOT`, `BETWEEN` i `IN` |
| | 10 | Text | Cometes simples i dobles, `LIKE` amb `%`, `\|\|` |
| | 11 | NULL | `.nullvalue NULL` (i a `~/.sqliterc`); `IS NULL` i `IS NOT NULL`; `NULL = NULL` no és cert; `COALESCE` |
| | 12 | Ordenar i limitar | `ORDER BY`, `DESC`, `LIMIT` i `OFFSET` |
| | 13 | Funcions | `UPPER`, `LOWER` (sense accents a SQLite), `LENGTH`, `SUBSTR`, `ROUND`; la divisió entera (`7 / 2`) |
| | 14 | CASE | `CASE WHEN … THEN … ELSE … END` per classificar llibres per època; sense `ELSE`, `NULL` |
| Agrupar | 15 | Agregats | `COUNT(*)` i `COUNT(columna)`, `SUM`, `AVG`, `MIN` i `MAX` |
| | 16 | GROUP BY | `DISTINCT`; agrupar per any; la columna que no és al `GROUP BY` (SQLite la deixa passar) |
| | 17 | HAVING | Filtrar grups; `WHERE` abans d’agrupar, `HAVING` després |
| Modificar | 18 | Actualitzar | `UPDATE … SET … WHERE`; error habitual: sense `WHERE`, totes les files |
| | 19 | Esborrar | `DELETE … WHERE`; comprovar primer amb un `SELECT` amb el mateix `WHERE` |
| | 20 | Transaccions | `BEGIN`, `COMMIT` i `ROLLBACK`; desfer un `DELETE` equivocat |
| Relacions | 21 | Dissenyar taules | El nom de l’autora repetit a cada llibre; separar-lo a `authors`; la idea de normalitzar, sense formes normals; l’enllaç amb `books` arriba a la 25 |
| | 22 | Claus foranes | `REFERENCES`, `PRAGMA foreign_keys = ON`, l’error d’una clau que no existeix, `ON DELETE`; la taula `loans` |
| | 23 | JOIN | `JOIN … ON` i àlies de taula; error habitual: columna ambigua (`id`) |
| | 24 | LEFT JOIN | Llibres que no s’han deixat mai (`NULL`); `RIGHT JOIN` i `FULL JOIN` en una frase |
| | 25 | Molts a molts | Un llibre amb dues autores; la taula `book_authors` i dos `JOIN` |
| Més enllà | 26 | Canviar una taula | `ALTER TABLE … ADD COLUMN copies`; `RENAME COLUMN` i `DROP COLUMN` amb una columna de prova (`phone`, `mobile`); el que SQLite no pot fer |
| | 27 | Subconsultes | `IN (SELECT …)`, una subconsulta que torna un valor i `EXISTS` |
| | 28 | Combinar consultes | `UNION` i `UNION ALL`; `INTERSECT` i `EXCEPT` en una frase |
| | 29 | WITH | Consultes amb nom (CTE) per llegir una consulta llarga per parts |
| | 30 | Vistes | `CREATE VIEW open_loans` per als préstecs pendents; una vista no copia les dades (un préstec nou hi surt); `CREATE OR REPLACE VIEW` a la targeta |
| | 31 | Índexs | `CREATE INDEX`, `EXPLAIN QUERY PLAN` (`SCAN` i `SEARCH`), el que costen |
| | 30 | Canviar una vista | `DROP VIEW` i `CREATE VIEW` | `CREATE OR REPLACE VIEW` | `CREATE OR REPLACE VIEW` |
| 32 | Dates | Text ISO (`'2026-10-25'`), comparar i ordenar dates, `CURRENT_DATE`; sumar dies, en cada bloc |
| | 33 | Funcions de finestra | `ROW_NUMBER`, `RANK` (empats als exemplars) i `OVER (PARTITION BY …)`: el llibre més nou de cada autora, amb `WITH` |
| Eines | 34 | Importar i exportar | `.import --csv new_books.csv`, `INSERT … SELECT`; `.headers on`, `.mode csv` i `.output` per exportar `open_loans` |
| Repàs | 35 | Quan alguna cosa falla | Sense ordres noves: el `...>` sense punt i coma, «no such table», «no such column», cometes, columna ambigua i `NULL` |
| **MySQL** | | | |
| Preparació | 36 | Instal·lar MySQL | `mysql:8.4` amb Docker, contrasenya, volum, la carpeta del curs i `LANG=C.UTF-8`; la instal·lació nativa a la targeta; client i servidor; l’error de connectar-s’hi massa d’hora; `SHOW DATABASES` |
| | 37 | Portar library.sql | `CREATE DATABASE`, `USE`, `source`, `SHOW TABLES` i `DESCRIBE`; el que falla (`INTEGER PRIMARY KEY`, `DEFAULT CURRENT_DATE`, `TEXT UNIQUE`) i `library-mysql.sql` |
| | 38 | Tipus de MySQL | El mode estricte rebutja `'hello'`; la taula `loans` amb `DATE`, `DEFAULT (CURRENT_DATE)` i `FOREIGN KEY`; dates impossibles i claus que no existeixen; `BOOLEAN` és `1` i `0` |
| | 39 | Usuaris i permisos | `CREATE USER 'app'@'%'`, `GRANT`, `SHOW GRANTS` i `REVOKE`; no fer servir `root` per a l’aplicació |
| | 40 | Dates a MySQL | `NOW()`, `CURDATE()`, `DATE_ADD`, `DATEDIFF` i `DATE_FORMAT`; préstecs vençuts |
| | 41 | Inserir o actualitzar | L’error de `UNIQUE`, `ON DUPLICATE KEY UPDATE` amb `AS new`, `INSERT IGNORE` i `SHOW WARNINGS`; els `id` que no es reaprofiten |
| | 42 | Procediments i funcions | `DELIMITER`, `CREATE PROCEDURE`, paràmetres i `CALL`; `CREATE FUNCTION`, que torna un valor i es fa servir dins d’un `SELECT` |
| | 43 | Disparadors | `CREATE TRIGGER … BEFORE INSERT` que passa el correu a minúscules; un `UPDATE` no el dispara, i cal un `BEFORE UPDATE` |
| | 44 | Esdeveniments | `event_scheduler`, `CREATE EVENT … ON SCHEDULE EVERY 1 DAY` que apunta els préstecs vençuts a `overdue`; `information_schema.events` i `ALTER EVENT … DISABLE` |
| | 45 | Columnes JSON | Columna `JSON` amb el prestatge i les etiquetes, `->` i `->>`, `JSON_CONTAINS`; el JSON mal escrit (error 3140) |
| | 46 | Com busca MySQL | `EXPLAIN … \G` amb `type` `ALL`, `const` i `ref`, `key` i `rows`; `EXPLAIN ANALYZE` |
| | 47 | Còpies de seguretat | `mysqldump` des de bash, restaurar a `library_copy` amb `docker exec -i … <`; `--routines` i `--events` |
| **PostgreSQL** | | | |
| Preparació | 48 | Instal·lar PostgreSQL | `postgres:18` amb Docker (com a Docker 28); la instal·lació nativa a la targeta; `psql -U postgres` |
| | 49 | Portar library.sql | `CREATE DATABASE`, `\c`, `\i`, `\dt` i `\d`; el que falla (`INTEGER PRIMARY KEY` sense id automàtic) i `library-postgres.sql` amb `GENERATED ALWAYS AS IDENTITY` |
| | 50 | Tipus de PostgreSQL | Rebutja `'hello'`; la taula `loans` amb `DATE` i `REFERENCES`; `NULL` en blanc; `7 / 2`, conversions amb `::`; `boolean` (`t` i `f`) |
| | 51 | Esquemes | `\dn` i `public`; `CREATE SCHEMA archive`, `LIKE`, `esquema.taula`; `search_path` i `RESET` |
| | 52 | Rols i permisos | `CREATE ROLE app LOGIN`, `GRANT … ON ALL TABLES IN SCHEMA public`, `\du`; `\c library app` (`=>`), el `DELETE` denegat; `REVOKE` i `\dp` |
| | 53 | ON CONFLICT | L’error de `UNIQUE`, `ON CONFLICT DO UPDATE` amb `EXCLUDED`, `RETURNING` i `DO NOTHING`; els `id` gastats |
| | 54 | Dates a PostgreSQL | `now()`, `CURRENT_DATE`, `loaned + 14`, restar dates; préstecs vençuts; `age`, `interval` i `date_trunc` per agrupar per mesos |
| | 55 | Funcions | `CREATE FUNCTION due_date` en SQL i `open_loans_count` en PL/pgSQL (`$$`, `DECLARE`, `INTO`); `\df` |
| | 56 | Disparadors | Una funció `RETURNS trigger` amb `NEW`, i `CREATE TRIGGER … BEFORE INSERT OR UPDATE … EXECUTE FUNCTION` |
| | 57 | Llistes i JSON | `jsonb`, `->`, `->>` i `@>`; columnes `text[]`, `ARRAY[…]`, `tags[1]` i `ANY` |
| | 58 | Com busca PostgreSQL | `EXPLAIN` (`Seq Scan`), 10.000 llibres amb `generate_series` i `ANALYZE`; amb índex, `Bitmap Index Scan`; `EXPLAIN ANALYZE` |
| | 59 | Còpies a PostgreSQL | `pg_dump` des de bash (blocs `COPY`), `createdb library_copy` i restaurar amb `docker exec -i … psql <` |
| **Final** | | | |
| Repàs | 60 | Quin motor triar | Sense ordres: el que és igual i el que canvia; SQLite dins d’una aplicació, MySQL per a webs, PostgreSQL per a projectes nous amb servidor |

## Guia d’estil

Es manté la [guia de Docker](../Docker/README.md#guia-destil) i les adaptacions de
[Terminal](../Terminal/README.md#guia-destil): un sol objectiu per vídeo, 3 a 7 passos numerats,
sortides reals, ordres explicades per parts, els errors habituals com a passos normals i un
resum de tres idees amb una acció de pràctica. El que canvia:

### Pantalla

- **Dues zones:** a l’esquerra, **Què passa**; a la dreta, la **terminal** amb el client del
  motor (`sqlite>`, `mysql>` o `library=#`).
- **Què passa dibuixa les taules** com a graella, amb només les files que hi caben:
  - `WHERE` esvaeix les files que no compleixen la condició i ressalta les que sí;
  - `SELECT` amb columnes apaga les que no es demanen;
  - `ORDER BY` reordena les files amb una animació;
  - `GROUP BY` ajunta les files en grups de colors, i cada grup es redueix a la seva fila;
  - `JOIN` dibuixa una línia entre les files que coincideixen; al `LEFT JOIN`, les que no en
    tenen cap queden amb `NULL` en gris;
  - el que esborrarà `DELETE` es marca en vermell, amb ✕, i desapareix en executar-lo.
- **Targeta de motors:** tres files (SQLite, MySQL, PostgreSQL) amb la notació de cada un,
  només a les lliçons de la taula de diferències. Mateix aspecte que la de sistemes.
- **Ordres de diverses línies:** cada línia entra quan s’acaba d’escriure l’anterior, amb el
  prompt de continuació real (a SQLite, `(x1...>` mentre hi ha un parèntesi obert). La
  bafarada d’una línia del mig va a la seva dreta, per no tapar la següent.
- **Taules que encara no existeixen:** mentre s’explica un `CREATE TABLE`, la graella surt en
  ambre amb «encara no existeix» i les columnes entren una a una; en executar-lo, passa a ser
  una taula normal amb la pastilla «creada».
- **Resultats amb `.mode box`** a SQLite, perquè les taules de la terminal es llegeixin en el
  vídeo; MySQL i `psql` mostren el seu format.

### Veu

Com a les altres sèries: **en-US-AndrewMultilingualNeural**, català +5 %, anglès +0 %.

- Les paraules clau d’SQL es llegeixen en anglès (`SELECT`, `WHERE`, `JOIN`).
- Els símbols es diuen en català: `*` «asterisc», `;` «punt i coma», `%` «percentatge».
- Els noms de taules i columnes són a `termes_angles`; els missatges d’error, entre `[[ ]]`.
- **Opcions de les ordres:** al text de la lliçó s’escriuen com es teclegen (`-v`, `-C`,
  `--build`, `-name`), i així surten als subtítols i a les pantalles de pas. La veu les diu en
  català: «guionet ve», «guionet ce majúscula», «doble guionet [[build]]», «guionet [[name]]».
  Ho fa el motor si `serie.yaml` porta `opcions_parlades: true`: fins a tres lletres es
  lletregen (`-czf`, «guionet ce zeta efa»), a partir de quatre és una paraula en anglès, i
  una xifra es diu en català (`-9`, «guionet nou»). Una lectura diferent va a
  `formes_parlades` (`--csv: "doble guionet [[C S V]]"`). No s’escriu mai «guionet ve» al
  text, perquè els subtítols el mostrarien així.
- **Cap paraula catalana curta sola entre termes anglesos**, sobretot a l’inici de la frase:
  «A MySQL, [[AUTO_INCREMENT]]» sona «aghhh». S’escriu «MySQL fa servir [[AUTO_INCREMENT]]».
  Compte també amb les paraules catalanes que coincideixen amb un terme (`text` i `TEXT`).

## Fonts del contingut

- [Documentació d’SQLite](https://sqlite.org/docs.html) i [la seva llista de diferències](https://sqlite.org/quirks.html)
- [Manual de referència de MySQL 8.4](https://dev.mysql.com/doc/refman/8.4/en/)
- [Documentació de PostgreSQL](https://www.postgresql.org/docs/current/)
