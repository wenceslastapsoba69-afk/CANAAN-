# CANAAN — application Android

Application Android de la marketplace CANAAN. Elle ouvre le site CANAAN en plein écran, avec l'icône et les
couleurs de la marque, grâce à la bibliothèque officielle de Google pour les sites installables
(Trusted Web Activity). Tout le contenu reste celui du site : une modification publiée sur le site apparaît
aussitôt dans l'application, sans nouvelle version à installer.

- **Android visé : 16 (API 36)**, la version exigée depuis le 31 août 2026. C'est ce qui évite le blocage
  « Appli non sécurisée bloquée : conçue pour une version plus ancienne d'Android ».
- Android minimum : 6.0. Identifiant : `bf.canaan.app`.

## Installer l'application

Ouvrir la page **Releases** du dépôt sur le téléphone, télécharger `CANAAN.apk`, puis l'ouvrir.
Lien direct vers la dernière version : `https://github.com/<compte>/<dépôt>/releases/latest/download/CANAAN.apk`.

## Construction automatique

Chaque modification de la branche `main` lance la construction sur GitHub (onglet **Actions**) :
l'APK, l'AAB pour Google Play et le fichier `assetlinks.json` sont publiés dans **Releases**.
Aucun ordinateur n'est nécessaire.

| Réglage | Où | Rôle |
| --- | --- | --- |
| `canaanHost` | `gradle.properties` | Adresse publiée du site, sans `https://` |
| `CANAAN_SIGNING_KEY` | Secret du dépôt (Settings → Secrets and variables → Actions) | Clé de signature officielle |

Sans le secret, la construction produit une **version d'essai** signée avec une clé jetable : elle s'installe,
mais chaque version d'essai doit être désinstallée avant la suivante. Avec le secret, toutes les versions
portent la même signature et se mettent à jour sans désinstaller.

**La clé de signature ne doit jamais être perdue ni partagée** : sans elle, impossible de publier une mise à
jour de l'application déjà installée chez les clients. Elle n'est jamais enregistrée dans ce dépôt.

## Plein écran (sans barre d'adresse)

Le site doit publier le fichier `docs/assetlinks.json` à l'adresse `https://<site>/.well-known/assetlinks.json`
(dossier `public/.well-known/` du projet web). Tant qu'il n'est pas en ligne, l'application fonctionne mais
affiche une petite barre d'adresse en haut.

## Position et alertes

Le site propose « Ajouter ma position » en commandant et « Activer » pour les alertes. L'application relaie ces deux
questions (`DelegationService`) : c'est Android qui les pose, au nom de CANAAN, seulement après l'appui de la personne.
Rien n'est demandé à l'ouverture, et l'application ne lit jamais la position d'elle-même.

Permissions : Internet, position approximative et précise, notifications. La construction s'arrête si une autre apparaît.

## Icônes

Les icônes reprennent le logo du site (dégradé de la marque, « C » en Bricolage Grotesque).
Pour les régénérer : `python3 tools/render_icons.py` (Playwright et Pillow nécessaires).

## Distribution hors Google Play

Google impose progressivement la vérification de l'identité des développeurs pour les applications installées
hors Google Play : en vigueur depuis le 30 septembre 2026 au Brésil, en Indonésie, à Singapour et en Thaïlande,
extension mondiale prévue en 2027. Avant le lancement public, il faudra soit créer un compte dans
l'Android Developer Console et y enregistrer `bf.canaan.app`, soit publier l'application sur Google Play
(fichier `CANAAN.aab`).
