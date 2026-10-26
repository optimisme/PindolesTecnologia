-- The library of Píndoles d’SQL, for PostgreSQL
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS members;

CREATE TABLE books (
  id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  title TEXT,
  year INTEGER
);
INSERT INTO books (title, year) VALUES
  ('Mirall trencat', 1974),
  ('La plaça del Diamant', 1962),
  ('Solitud', 1905),
  ('Incerta glòria', 1956),
  ('Jo confesso', 2011),
  ('Les veus del Pamano', 2004),
  ('Pa negre', 2003),
  ('Canto jo i la muntanya balla', 2018);

CREATE TABLE members (
  id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name TEXT NOT NULL CHECK (name <> ''),
  email TEXT UNIQUE,
  joined DATE DEFAULT CURRENT_DATE
);
INSERT INTO members (name, email, joined) VALUES
  ('Ermessenda', 'ermessenda@example.com', '2026-09-01'),
  ('Jaume', 'jaume@example.com', '2026-09-03'),
  ('Núria', NULL, '2026-09-15'),
  ('Pere', 'pere@example.com', '2026-10-02');
