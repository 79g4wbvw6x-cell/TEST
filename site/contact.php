<?php
// Formulaire de contact de Mandat Zéro : vérifie le message, puis l'envoie par e-mail.
declare(strict_types=1);

$cfg  = require __DIR__ . '/config.php';
date_default_timezone_set('Europe/Paris');
mb_internal_encoding('UTF-8');
$json = stripos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false;

function reponse(bool $ok, string $message, int $code, bool $json): void
{
    http_response_code($code);
    if ($json) {
        header('Content-Type: application/json; charset=utf-8');
        header('Cache-Control: no-store');
        echo json_encode(['ok' => $ok, 'message' => $message], JSON_UNESCAPED_UNICODE);
    } elseif ($ok) {
        header('Location: merci.html', true, 303);
    } else {
        header('Content-Type: text/html; charset=utf-8');
        echo '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           . '<title>Mandat Zéro</title><body style="font:18px/1.6 system-ui,sans-serif;max-width:560px;margin:15vh auto;padding:0 20px;color:#141B2D;background:#F4EFE4">'
           . '<p>' . htmlspecialchars($message, ENT_QUOTES, 'UTF-8') . '</p><p><a href="/#contact" style="color:#141B2D">Revenir au formulaire</a></p>';
    }
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    reponse(false, 'Méthode non autorisée.', 405, $json);
}

// Pièges à robots : champ caché rempli, ou formulaire envoyé en moins de 3 secondes.
// On fait comme si tout allait bien, pour ne rien leur apprendre.
$t = (int) ($_POST['t'] ?? 0);
if (trim((string) ($_POST['site_web'] ?? '')) !== '' || ($t > 0 && (microtime(true) * 1000 - $t) < 3000)) {
    reponse(true, 'Merci.', 200, $json);
}

$ligne   = fn(string $v): string => trim(preg_replace('/[\r\n\t]+/', ' ', $v));
$prenom  = $ligne((string) ($_POST['prenom'] ?? ''));
$email   = $ligne((string) ($_POST['email'] ?? ''));
$message = trim(str_replace("\r\n", "\n", (string) ($_POST['message'] ?? '')));
$sujets  = ['rejoindre' => 'Je veux rejoindre', 'partenaire' => 'Élu·e ou partenaire', 'presse' => 'Presse', 'autre' => 'Autre'];
$sujet   = $sujets[(string) ($_POST['sujet'] ?? '')] ?? 'Autre';

if ($prenom === '' || mb_strlen($prenom) > 60) {
    reponse(false, 'Il manque ton prénom.', 422, $json);
}
if (!filter_var($email, FILTER_VALIDATE_EMAIL) || mb_strlen($email) > 160) {
    reponse(false, 'Ton adresse e-mail semble incorrecte.', 422, $json);
}
if (mb_strlen($message) < 10 || mb_strlen($message) > 4000) {
    reponse(false, 'Ton message doit faire entre 10 et 4 000 caractères.', 422, $json);
}
if (($_POST['accord'] ?? '') !== '1') {
    reponse(false, 'Coche la case pour qu’on puisse te répondre.', 422, $json);
}

// Limite d'envoi par visiteur (adresse IP hachée, jamais stockée en clair)
$fichier = sys_get_temp_dir() . '/mz-contact-' . hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . __DIR__) . '.json';
$envois  = is_file($fichier) ? (json_decode((string) file_get_contents($fichier), true) ?: []) : [];
$envois  = array_values(array_filter($envois, fn($x) => is_int($x) && $x > time() - 3600));
if (count($envois) >= (int) $cfg['limite_heure']) {
    reponse(false, 'Tu as déjà envoyé plusieurs messages. Réessaie dans une heure.', 429, $json);
}

$objet = '[Mandat Zéro] ' . $sujet . ' · ' . $prenom;
$corps = "Sujet : $sujet\nPrénom : $prenom\nE-mail : $email\nEnvoyé le : " . date('d/m/Y à H:i') . "\n\n" . $message . "\n\n"
       . "-- \nMessage reçu depuis le formulaire du site. Répondre à cet e-mail répond directement à $prenom.\n";
$entetes = [
    'From'                      => mb_encode_mimeheader('Mandat Zéro', 'UTF-8', 'Q') . ' <' . $cfg['expediteur'] . '>',
    'Reply-To'                  => $email,
    'MIME-Version'              => '1.0',
    'Content-Type'              => 'text/plain; charset=UTF-8',
    'Content-Transfer-Encoding' => '8bit',
    'X-Mailer'                  => 'Mandat Zero',
];

$envoye = mail($cfg['destinataire'], mb_encode_mimeheader($objet, 'UTF-8', 'Q'), $corps, $entetes, '-f' . $cfg['expediteur']);

if (!$envoye) {
    reponse(false, 'L’envoi n’a pas fonctionné. Écris-nous directement à ' . $cfg['destinataire'] . '.', 500, $json);
}

$envois[] = time();
@file_put_contents($fichier, json_encode($envois), LOCK_EX);
reponse(true, 'Merci, ton message est bien arrivé.', 200, $json);
