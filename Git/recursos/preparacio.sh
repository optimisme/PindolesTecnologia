# Funcions per a la `preparacio` de les lliçons: es carreguen a cada sessió.
llibres() {   # book-club amb N commits (per defecte, 3); deixa la sessió a dins
  local n=${1:-3}
  mkdir book-club && cd book-club && git init -q
  printf 'Dune\nSolaris\n' > books.txt
  git add books.txt && git commit -qm "Add the book list"
  [ "$n" -ge 2 ] && { printf 'Dune\nSolaris\nKindred\n' > books.txt; git commit -qam "Add Kindred"; }
  [ "$n" -ge 3 ] && { printf '# Book Club\n' > README.md; git add README.md; git commit -qm "Add a README"; }
  return 0
}
github() {    # el repositori de GitHub de la carpeta on som, amb tot pujat
  local repo=/srv/github/ermessenda/book-club.git
  mkdir -p "$(dirname "$repo")"
  git init -q --bare --shared=0777 "$repo"
  cat > "$repo/hooks/post-receive" <<'FI'
#!/bin/sh
while read vell nou ref; do
  case "$ref" in refs/heads/main) ;; refs/heads/*)
    if [ "$vell" = 0000000000000000000000000000000000000000 ]; then
      b=${ref#refs/heads/}
      echo; echo "Create a pull request for '$b' on GitHub by visiting:"
      echo "     https://github.com/ermessenda/book-club/pull/new/$b"; echo
    fi;; esac
done
FI
  chmod +x "$repo/hooks/post-receive"
  git remote add origin git@github.com:ermessenda/book-club.git
  [ -z "$(git rev-parse -q --verify HEAD)" ] || git push -q -u origin main 2>/dev/null
}
gh_fusiona() { # GitHub fusiona la branca $1 a main amb un commit de fusió, amb el missatge $2
  local t; t=$(mktemp -d)
  git clone -q git@github.com:ermessenda/book-club.git "$t/r" 2>/dev/null
  git -C "$t/r" merge -q --no-ff -m "$2" "origin/$1" 2>/dev/null
  git -C "$t/r" push -q origin main 2>/dev/null
  rm -rf "$t"
}
