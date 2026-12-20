<?php
// Réglages du formulaire de contact. À adapter une fois le domaine et la boîte mail créés.
return [
    // Adresse qui reçoit les messages du formulaire
    'destinataire' => 'contact@votre-domaine.fr',
    // Adresse d'expédition : elle doit appartenir à ton domaine (sinon OVH refuse l'envoi)
    'expediteur'   => 'site@votre-domaine.fr',
    // Nombre maximum de messages par visiteur et par heure (anti-abus)
    'limite_heure' => 5,
];
