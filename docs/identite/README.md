# Mandat Zéro · Identité visuelle

Tout ce qu'il faut pour utiliser la marque. La règle complète est dans **Mandat-Zero-charte-graphique.pdf**.

| Dossier | Contenu |
|---|---|
| `logos/` | Symbole, logo horizontal (principal), logo vertical, logo avec signature, logotype. Chacun en **couleur** (fond clair), **inverse** (fond sombre), **encre** (une couleur) et **blanc**, en SVG et PNG transparent de 2 000 px. `avatars/` : photos de profil pour les réseaux. |
| `favicon/` | Icônes du site (`favicon.ico`, `favicon.svg`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, `site.webmanifest`) et `A-COLLER-DANS-LE-SITE.html`. |
| `animation/` | Le logo animé : trois sièges dorés circulent, quand l'un s'allume le plus ancien s'éteint. Symbole seul ou horizontal, clair ou sombre, en **ouverture** (joué une fois) ou en **boucle**. GIF et MP4. |
| `flyer/` | Flyer A5 recto verso. **À envoyer à l'imprimeur : `Mandat-Zero-flyer-A5-impression-CMJN.pdf`** (148 × 210 mm + 3 mm de fond perdu). Aperçus PNG. |
| `src/` | Les scripts qui regénèrent tout, les polices (Geist et Instrument Serif, licence libre) et la géométrie du symbole (`symbol.js`). |

## Avant d'imprimer le flyer

1. Ajouter le lien d'inscription pour générer le QR code : `LIEN="https://..." npm run flyer` dans `src/`.
2. Remplacer « Imprimé par [imprimeur] » par le nom de l'imprimeur (mention obligatoire sur un imprimé distribué au public).
3. Demander une épreuve papier avant le grand tirage, pour valider les couleurs.

## Regénérer

```bash
cd docs/identite/src
npm install
npm run tout        # ou : logos, animation, flyer, charte
```

Il faut Node, Playwright (Chromium), Python avec Pillow et segno, FFmpeg et Ghostscript.
