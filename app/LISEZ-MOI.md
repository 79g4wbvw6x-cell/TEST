# L'appli Mandat Zéro (prototype)

- `duo.html` : la démo à deux téléphones. À gauche le jeune, à droite l'élue. Ce que fait l'un arrive chez l'autre. C'est le fichier à ouvrir en réunion.
- `index.html` : l'appli du jeune seule.
- `partenaire.html` : l'espace de l'élu ou de l'association seul.
- `commun.js` : départements et sièges, missions, niveaux, QR code.

Double-clic pour ouvrir. Rien n'est envoyé sur internet, la progression reste dans le navigateur. Les élus, les jeunes, les missions et les portes sont des exemples.

Ce qui manque pour une vraie appli : des comptes, une base de données, l'envoi des mails et la vérification des élus.

Règles appliquées : celles du livret (missions 10, 50 et 150 points ; niveaux à 500, 1 250 et 2 500 points, avec des preuves).
Après une modification : `sh docs/site/outils/appli.sh` recopie l'appli dans le site.
