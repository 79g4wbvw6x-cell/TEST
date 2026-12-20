#!/bin/sh
# Copie le prototype (app/index.html) dans le site, avec les polices du site.
# Le prototype ne s'ouvre que dans le téléphone du site : ouvert seul, il renvoie vers la page.
cd "$(dirname "$0")/../../.." || exit 1
mkdir -p site/appli/img
{ printf '<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<meta name="robots" content="noindex">\n<link rel="icon" href="../favicon.svg" type="image/svg+xml">\n<link rel="stylesheet" href="../fonts/fonts.css">\n<script>if(window.parent===window)location.replace("../#essai");else document.documentElement.classList.add("embed")</script>\n'
  grep -v 'fonts.googleapis.com\|fonts.gstatic.com' app/index.html
  printf '\n<style>html.embed .sbar{display:flex!important}html.embed #app{--top:54px!important}</style>\n</html>\n'; } > site/appli/index.html
cp app/img/*.webp site/appli/img/
