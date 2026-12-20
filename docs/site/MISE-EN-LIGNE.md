# Mettre le site Mandat Zéro en ligne chez OVH

Tout le site est dans le dossier `site/`. C'est **le contenu de ce dossier** qu'on envoie chez OVH, sans le dossier lui-même.

## 1. Acheter le domaine et l'hébergement

1. Sur ovhcloud.com, prends une offre d'**hébergement web** (l'offre « Perso » suffit). Elle inclut un nom de domaine gratuit la première année et des adresses e-mail.
2. Choisis le domaine (par exemple `mandatzero.fr`). Réserve-le **au nom de l'association** (n° RNA W662015270), pas au nom d'une personne : il restera à l'asso même si le bureau change.
3. Dans l'espace client OVH, va dans **Web Cloud → Hébergements → ton hébergement → Multisite**. Vérifie que le domaine et sa version `www.` y sont, avec **SSL activé** (c'est gratuit, Let's Encrypt). Il faut parfois attendre quelques heures.

## 2. Créer l'adresse e-mail

Dans **Web Cloud → E-mails**, crée :

- `contact@ton-domaine.fr` : c'est elle qui reçoit les messages du formulaire ;
- `site@ton-domaine.fr` : elle sert seulement d'expéditeur au formulaire. Tu peux aussi en faire une redirection vers `contact@`.

## 3. Remplacer ce qui reste à compléter

Ouvre les fichiers avec un éditeur de texte (Bloc-notes, TextEdit en mode texte, ou VS Code) :

| Fichier | Quoi changer |
|---|---|
| `config.php` | les deux adresses e-mail |
| `index.html`, `robots.txt`, `sitemap.xml` | `www.votre-domaine.fr` → ton vrai domaine |
| `mentions-legales.html` | l'adresse du siège, le prénom et nom du ou de la présidente, puis `votre-domaine.fr` |
| `confidentialite.html` | `votre-domaine.fr` |

Astuce : dans VS Code, « Rechercher dans les fichiers » `votre-domaine` puis `todo` montre tout ce qu'il reste. Les passages surlignés en jaune dans les mentions légales sont ceux à remplir ; une fois remplis, enlève les balises `<span class="todo">` autour.

Les mentions légales sont **obligatoires** pour un site d'association (adresse du siège et directeur ou directrice de la publication).

## 4. Envoyer les fichiers

1. Dans l'espace client : **Hébergement → FTP-SSH**. Note le serveur, l'identifiant, et définis un mot de passe.
2. Installe **FileZilla** (gratuit). Connecte-toi avec ces informations, port 21 (ou SFTP port 22).
3. À droite, ouvre le dossier **`www`**. Supprime la page d'attente d'OVH s'il y en a une.
4. À gauche, ouvre le dossier `site/` du projet, sélectionne **tout son contenu** (y compris le fichier caché `.htaccess` : dans FileZilla, menu Serveur → « Forcer l'affichage des fichiers cachés ») et glisse-le dans `www`.

## 5. Vérifier

- `https://ton-domaine.fr` affiche l'histoire, la carte, l'appli et le formulaire.
- Envoie-toi un message avec le formulaire : il doit arriver dans `contact@`. Si rien n'arrive, regarde les spams, puis vérifie l'adresse `expediteur` de `config.php` : elle doit être sur ton domaine.
- `https://ton-domaine.fr/nimporte-quoi` affiche la page « Cette place est vide. ».
- Colle le lien dans WhatsApp ou Messenger : l'aperçu montre l'hémicycle et « Ta place t'attend. ».

Le formulaire demande **PHP 7.4 ou plus récent**. C'est le cas par défaut chez OVH ; sinon, ça se règle dans Hébergement → Informations générales → Version PHP.

## Ce que fait chaque fichier

| Fichier | Rôle |
|---|---|
| `index.html` | la page principale |
| `contact.php` + `config.php` | le formulaire de contact (vérification, anti-robots, 5 messages par heure maximum par visiteur, envoi par e-mail) |
| `merci.html` | affichée après l'envoi si le navigateur n'a pas JavaScript |
| `mentions-legales.html`, `confidentialite.html` | pages légales |
| `404.html` | page des liens cassés |
| `appli/` | le prototype de l'appli, jouable dans le site |
| `fonts/` | les polices, hébergées sur le site (aucun appel à Google, donc pas de bandeau cookies) |
| `.htaccess` | HTTPS obligatoire, page 404, sécurité, mise en cache |
| `favicon.svg`, `*.png`, `site.webmanifest` | icônes de l'onglet et de l'écran d'accueil du téléphone |
| `partage.jpg` | l'image qui s'affiche quand on partage le lien |
| `robots.txt`, `sitemap.xml` | pour Google |

Le site ne dépose aucun cookie et n'utilise aucun outil de statistiques : pas besoin de bandeau cookies.

## Outils (pour régénérer certaines parties)

Dans `docs/site/outils/` :

- `appli.sh` recopie le prototype `app/index.html` dans `site/appli/` après une modification ;
- `pages.py` régénère les pages légales, la 404 et la page merci (attention : il écrase ce que tu as rempli à la main, remplis plutôt directement dans `pages.py` puis relance-le) ;
- `icones.js` régénère les icônes et l'image de partage (avec Playwright) ;
- `carte.py` refait les points de la carte de France à partir d'un fichier GeoJSON des départements.
