# génère les pages secondaires du site (mentions, confidentialité, 404, merci)
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../site')
LOGO = ''.join(
    f'<circle cx="{(9.5+7*ri)*__import__("math").cos(__import__("math").pi - __import__("math").pi*k/(n-1)):.2f}" cy="{-(9.5+7*ri)*__import__("math").sin(__import__("math").pi - __import__("math").pi*k/(n-1)):.2f}" r="2.45" fill="{"#B08A3E" if [ri,k] in [[2,3],[0,2],[1,6]] else "currentColor"}"/>'
    for ri, n in enumerate([5, 9, 13]) for k in range(n))
def page(fn, title, desc, body, robots='index,follow', dark=False):
    B = '/' if fn == '404.html' else ''
    H = '/' if fn == '404.html' else './'
    html = f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="{'#0A0D16' if dark else '#F4EFE4'}">
<link rel="icon" href="{B}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{B}favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{B}apple-touch-icon.png">
<link rel="stylesheet" href="{B}fonts/fonts.css">
<style>
:root{{--ink:#141B2D;--paper:#F4EFE4;--deep:#0A0D16;--stone:#6f6a5c;--gold:#B08A3E;--sans:Geist,system-ui,-apple-system,"Segoe UI",sans-serif}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:{'var(--deep)' if dark else 'var(--paper)'};color:{'var(--paper)' if dark else 'var(--ink)'};font:17px/1.6 var(--sans);-webkit-font-smoothing:antialiased;min-height:100vh;min-height:100svh;display:flex;flex-direction:column}}
a{{color:inherit}}
.top{{display:flex;justify-content:space-between;align-items:center;padding:calc(22px + env(safe-area-inset-top,0px)) max(4vw,20px) 0}}
.top svg{{width:38px;display:block}}
.pill{{display:inline-flex;align-items:center;gap:10px;height:44px;padding:0 20px;border-radius:999px;font-size:15px;font-weight:500;text-decoration:none;border:1px solid {'rgba(244,239,228,.18)' if dark else 'rgba(20,27,45,.16)'};transition:background .2s}}
.pill:hover{{background:{'rgba(244,239,228,.08)' if dark else 'rgba(20,27,45,.05)'}}}
.pill i{{width:6px;height:6px;border-radius:50%;background:#D8BC7A}}
main{{flex:1;width:100%;max-width:760px;margin:0 auto;padding:12vh max(5vw,20px) 10vh}}
h1{{font-size:clamp(44px,6.4vw,88px);line-height:.95;letter-spacing:-.055em;font-weight:500}}
h1 span{{display:block;color:{'#8E93A3' if dark else '#9a8f78'}}}
.lead{{margin-top:24px;font-size:clamp(18px,1.6vw,21px);color:{'#9EA3B3' if dark else 'var(--stone)'};max-width:560px}}
h2{{margin-top:56px;font-size:22px;letter-spacing:-.02em;font-weight:500}}
main p,main li{{margin-top:12px;color:#3d4152}}
main ul{{padding-left:20px}}
main a{{text-underline-offset:3px}}
.todo{{background:#f3e3b8;border-radius:6px;padding:1px 6px;color:#6b4e12;font-weight:500}}
main .cta{{margin-top:40px;color:inherit}}
.foot{{display:flex;justify-content:space-between;gap:16px 28px;flex-wrap:wrap;padding:28px max(5vw,20px) calc(28px + env(safe-area-inset-bottom,0px));font-size:14px;color:{'#8E93A3' if dark else 'var(--stone)'};border-top:1px solid {'rgba(244,239,228,.08)' if dark else 'rgba(20,27,45,.08)'}}}
.foot nav{{display:flex;gap:24px;flex-wrap:wrap}}
.foot a{{text-decoration:none}}
</style>
</head>
<body>
<header class="top"><a href="{H}" aria-label="Mandat Zéro, accueil"><svg viewBox="-27 -27 54 29" aria-hidden="true">{LOGO}</svg></a><a class="pill" href="{H}"><i></i>Retour au site</a></header>
<main>
{body}
</main>
<footer class="foot"><span>Mandat Zéro · association loi 1901</span><nav aria-label="Informations légales"><a href="{B}mentions-legales.html">Mentions légales</a><a href="{B}confidentialite.html">Confidentialité</a><a href="{H}#contact">Contact</a></nav></footer>
</body>
</html>
'''
    open(os.path.join(OUT, fn), 'w').write(html)

T = lambda s: f'<span class="todo">{s}</span>'
MAIL = '<a href="mailto:contact@mandatzero.fr">contact@mandatzero.fr</a>'

page('mentions-legales.html', 'Mentions légales · Mandat Zéro', 'Mentions légales du site de l’association Mandat Zéro.', f'''<h1>Mentions <span>légales.</span></h1>
<h2>Éditeur du site</h2>
<p>Mandat Zéro, association régie par la loi du 1<sup>er</sup> juillet 1901, déclarée en préfecture des Pyrénées-Orientales le 7 mai 2026.<br>
Numéro RNA : W662015270<br>
Siège social : 17 rue Marie Laurencin, 66430 Bompas, France<br>
Contact : {MAIL}</p>
<h2>Directeur de la publication</h2>
<p>Nolan Villedieu Borrat, président de l’association.</p>
<p>L’association est co-présidée par Nolan Villedieu Borrat et Giovani Py.</p>
<h2>Hébergement</h2>
<p>OVH SAS, 2 rue Kellermann, 59100 Roubaix, France. Téléphone : 1007.</p>
<h2>Propriété intellectuelle</h2>
<p>Les textes, le logo, les illustrations et les animations de ce site appartiennent à l’association Mandat Zéro. Toute reproduction sans autorisation est interdite. Les polices Geist et Instrument Serif sont utilisées sous licence SIL Open Font License.</p>
<h2>Neutralité</h2>
<p>Mandat Zéro est une association transpartisane. Elle n’est liée à aucun parti politique et ne soutient aucun candidat.</p>
<h2>Données personnelles</h2>
<p>Pour savoir ce que nous faisons des informations envoyées par le formulaire de contact, consulte la page <a href="confidentialite.html">Confidentialité</a>.</p>''')

page('confidentialite.html', 'Confidentialité · Mandat Zéro', 'Comment l’association Mandat Zéro protège tes données personnelles.', f'''<h1>Tes données, <span>simplement.</span></h1>
<p class="lead">Pas de publicité, pas de pistage, pas de cookies. Nous ne collectons que ce que tu nous envoies toi-même.</p>
<h2>Ce que nous recevons</h2>
<p>Quand tu remplis le formulaire de contact : ton prénom, ton adresse e-mail, le sujet choisi et ton message. Rien d’autre.</p>
<h2>Pourquoi</h2>
<p>Uniquement pour te répondre. La base légale est ton consentement, que tu donnes en cochant la case du formulaire.</p>
<h2>Qui les voit</h2>
<p>Les membres du bureau de l’association, et personne d’autre. Tes données ne sont jamais vendues ni prêtées. Le site et la messagerie sont hébergés par OVH, en France.</p>
<h2>Combien de temps</h2>
<p>Nous gardons tes messages au maximum trois ans après notre dernier échange, puis nous les supprimons.</p>
<h2>Cookies et mesure d’audience</h2>
<p>Ce site ne dépose aucun cookie et n’utilise aucun outil de mesure d’audience. Les polices sont hébergées sur notre propre serveur, sans appel à un service extérieur.</p>
<p>Le prototype de l’appli garde ta progression dans la mémoire de ton navigateur, sur ton appareil uniquement. Nous n’y avons pas accès. Tu peux l’effacer depuis l’onglet Profil du prototype.</p>
<h2>Tes droits</h2>
<p>Tu peux à tout moment demander à consulter, corriger ou supprimer tes données, ou retirer ton consentement, en écrivant à {MAIL}. Nous répondons sous un mois.</p>
<p>Si tu estimes que tes droits ne sont pas respectés, tu peux saisir la CNIL sur <a href="https://www.cnil.fr" rel="noopener">cnil.fr</a>.</p>
<h2>Si tu as moins de 15 ans</h2>
<p>Demande à l’un de tes parents de nous écrire avec toi.</p>''')

page('404.html', 'Page introuvable · Mandat Zéro', 'Cette page n’existe pas.', '''<h1>Cette place <span>est vide.</span></h1>
<p class="lead">La page que tu cherches n’existe pas, ou plus. La tienne, si.</p>
<p class="cta"><a class="pill" href="/"><i></i>Revenir au début</a></p>''', robots='noindex', dark=True)

page('merci.html', 'Message envoyé · Mandat Zéro', 'Ton message est bien arrivé.', '''<h1>Merci. <span>Ton message est bien arrivé.</span></h1>
<p class="lead">On te répond très vite, à l’adresse que tu nous as donnée.</p>
<p class="cta"><a class="pill" href="./"><i></i>Revenir au site</a></p>''', robots='noindex')
print('ok')
