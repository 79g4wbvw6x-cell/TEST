#!/bin/sh
# Copie l'appli (app/) dans le site, avec les polices du site.
# L'appli ne s'ouvre que dans le téléphone du site : ouverte seule, elle renvoie vers la page.
# L'espace partenaire est copié à côté, sans lien depuis le site : c'est là qu'arrive un QR code scanné.
cd "$(dirname "$0")/../../.." || exit 1
mkdir -p site/appli/img
page() { # fichier, script de tête
  printf '<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<meta name="robots" content="noindex">\n<link rel="icon" href="../favicon.svg" type="image/svg+xml">\n<link rel="stylesheet" href="../fonts/fonts.css">\n%s\n' "$2"
  sed 1d "app/$1" | grep -v 'fonts.googleapis.com\|fonts.gstatic.com'
  printf '\n</html>\n'
}
page index.html '<script>if(window.parent===window)location.replace("../#essai");else document.documentElement.classList.add("embed")</script>' > site/appli/index.html
page partenaire.html '' > site/appli/partenaire.html
cp app/commun.js site/appli/
cp app/img/*.webp site/appli/img/
