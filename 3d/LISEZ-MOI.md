# Objets 3D Mandat Zéro

Les fichiers à imprimer sont dans `stl/`, déjà posés dans le bon sens, en millimètres. Plateau de 20 × 20 cm minimum.
Réglages : PLA, couches de 0,2 mm, buse de 0,4 mm, 3 parois, remplissage 12 %.
Les temps viennent d'une simulation avec des vitesses prudentes (PrusaSlicer). Une imprimante récente va plus vite.

## Série unicolore, faite pour ton imprimante

| Objet | Fichiers | Fil | Temps | Supports |
|---|---|---|---|---|
| 6. Le bloc M-Z | `6-bloc-MZ0` | 53 g | 4 h | oui |
| 7. La lanterne | `7-lanterne` (blanc), `7-lanterne-socle` | 92 g | 12 h | non |
| 8. L'image cachée | `8-image-cachee` (blanc obligatoire) | 49 g | 6 h 30 | non |
| 9. L'éventail | `9-eventail-lame-A` × 4, `9-eventail-lame-B` × 4, `9-eventail-axe`, `9-eventail-capuchon` | 44 g | 5 h 45 | non |
| 10. Le vase | `10-vase` | 95 g | 7 h | non |

- **Lanterne** : bougie LED seulement. Une vraie flamme ferait fondre le plastique et peut prendre feu.
- **Image cachée** : imprimer debout, comme le fichier est posé, remplissage 100 %, lentement (40 mm/s). Le côté lisse vers toi, une lampe LED derrière. Photo : Soleil1409, CC BY-SA 4.0, à citer si vous la montrez ; le fichier dérivé garde la même licence.
- **Éventail** : enfiler les lames sur l'axe, tétons vers le haut, en alternant A, B, A, B. Chaque téton entre dans la rainure de la lame du dessus. Finir par le capuchon avec une goutte de colle, sans serrer.

## Première série

Les objets 1, 3 et 5 se font aussi avec une couleur par impression. L'hémicycle et le badge demandent des changements de fil ; en une seule couleur, ils restent lisibles en relief.

| Objet | Fichiers | Fil | Temps | Supports |
|---|---|---|---|---|
| 1. Le mot qui change | `1-mot-socle` (blanc), `1-mot-piston-mandat` (bleu), `1-mot-zero` (or) | 160 g | 14 h 45 | oui, sur les deux rangs de lettres |
| 2. L'hémicycle à huit | `2-piece-1` à `2-piece-8`, `2-socle` | 72 g | 7 h 50 | non |
| 3. Le projecteur | `3-projecteur` (noir) | 57 g | 4 h 05 | non |
| 4. Le badge | `4-badge-face`, `4-badge-dos` | 5 g | 35 min | non |
| 5. Le pot à stylos | `5-pot`, `5-bagues` (les 3 bagues, or) | 103 g | 17 h | non |

## Troisième série : à peindre au Posca et à offrir

Une seule couleur de fil, de préférence du blanc mat.

| Objet | Fichier | Fil | Temps | Supports |
|---|---|---|---|---|
| 11. Ton siège (porte-téléphone) | `11-siege` | 118 g | 7 h 50 | non ; le logiciel signale un petit surplomb, cocher « supports sur le plateau seulement » en cas de doute |
| 12. Place libre (plaque de rue) | `12-plaque` | 57 g | 5 h 20 | non |
| 14. Le logo en gradins | `14-logo-gradins` | 89 g | 7 h 15 | non |
| 13. Le film sculpté | `13-film-sculpte` | environ 200 g | 31 h | oui, organiques ; pièce difficile, à garder pour la fin |

Réglages simulés : couches de 0,2 mm, 2 parois, remplissage 10 %.

Peindre : poncer très légèrement, dépoussiérer, commencer par le fond, laisser sécher, finir par les reliefs avec une pointe moyenne. Un vernis mat en bombe protège la peinture (dehors, avec un masque).
Siège : le téléphone se pose debout, jusqu'à 86 mm de large avec sa coque. Le câble monte par le trou de l'assise et sort derrière.
Logo en gradins : colorier le dessus plat de chaque siège et les lettres. Il tient debout, ou s'accroche par le trou du dos à une vis à tête de 8 mm au plus.
Plaque : deux vis de 4 mm, ou de l'adhésif double face.

## Changer de fil pendant l'impression (facultatif)

Dans le logiciel d'impression, ajoute un « changement de filament » à ces hauteurs.

- Pièces de l'hémicycle : bleu, blanc à 0,6 mm, bleu à 1 mm, blanc à 3 mm, or à 4,6 mm. Les deux premiers changements colorent la lettre au dos ; on peut s'en passer.
- Socle de l'hémicycle : bleu, blanc à 6,4 mm, or à 7,6 mm.
- Face du badge : bleu, blanc à 1,6 mm, or à 2,4 mm.

## Montage

1. **Mot** : coller les deux rangs de lettres dans leurs creux. Se placer à gauche pour PISTON ZÉRO, à droite pour MANDAT ZÉRO, à environ 45°.
2. **Hémicycle** : les pièces se posent dans l'ordre 1 à 8, de gauche à droite. Le trou sous chaque pièce sert à la pousser du doigt. Retournées et remises en arc, elles écrivent ENSEMBLE.
3. **Projecteur** : petit côté sur le flash, grand côté vers le plafond, dans le noir. L'image est aussi large que la distance.
4. **Badge** : pastille NFC NTAG213 de 25 mm dans le creux du dos, puis coller la face. Programmer l'adresse avec une appli gratuite d'écriture NFC, avant de coller. Ne pas utiliser de pastille métallique.
5. **Pot** : enfiler les bagues sur le 4e tube du grand rang, le 7e du rang du milieu et le 3e du petit rang, en comptant depuis la gauche.

## À savoir

Rien n'a encore été imprimé : les modèles sont vérifiés par calcul seulement. Commencer par deux lames de l'éventail (une A, une B), le badge ou une pièce de l'hémicycle.
La netteté du projecteur dépend du flash du téléphone. Petites pièces : pas pour les jeunes enfants.

Modifier : `python3 3d/outils/modeles.py` `modeles2.py` et `modeles3.py` refont les STL, `blender -b -P 3d/outils/rendu.py -- huit image.png 1400 1050 110` refait une image.
