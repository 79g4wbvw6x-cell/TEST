<?php
// Réglages du formulaire de contact.
// contact@ doit être une vraie boîte ; site@ peut être une simple redirection vers contact@.
return [
    // Adresse qui reçoit les messages du formulaire
    'destinataire' => 'contact@mandatzero.fr',
    // Adresse d'expédition : elle doit appartenir à ton domaine (sinon OVH refuse l'envoi)
    'expediteur'   => 'site@mandatzero.fr',
    // Nombre maximum de messages par visiteur et par heure (anti-abus)
    'limite_heure' => 5,
];
