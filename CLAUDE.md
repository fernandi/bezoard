# Bezoar — prototype de démo

Projet Heretique : imaginer un téléphone sans grille d'applications, où **le clavier est la porte d'entrée** (l'IA rend le texte efficace, le DMA ouvre les messageries, les IA remplacent des apps). Petite équipe, ~1 mois, beaucoup de versions et de variantes.

L'utilisateur écrit en français, souvent en dictée vocale : les mots peuvent être mal transcrits (ex. « bon marché » = « Beaumarchais », « fixjam » = FigJam). Réponses en français.

## Où est quoi

| Quoi | Où |
|---|---|
| Prototype v1 (code) | `index.html` — un seul fichier, Vue 3 par CDN, aucune build |
| Prototype v2 (code) | `v2/index.html` — même principe, d'après la page Déclinaisons ; local seulement pour l'instant (http://127.0.0.1:8090/v2/) |
| Prototype v2 en anglais | `en/index.html`, **généré** depuis la v2 par `python3 tools/make-en.py` (ne pas l'éditer à la main ; relancer le script après chaque changement de la v2, il signale les textes à traduire). La logique propre à la langue est dans la v2 derrière `LANG` : analyseur des réveils anglais (`parseAlarmEn`), réponses IA (`AI_ANSWERS_EN`), micro en-US, clavier QWERTY. Photos reprises de `v2/img/`. |
| Prototype v1 en ligne | https://fernandi.github.io/bezoard/ (GitHub Pages, se met à jour à chaque push sur `main`) |
| Dépôt | https://github.com/fernandi/bezoard |
| Version « Kev » (autre proto, hors de ce dépôt) | https://bezoarkev.netlify.app |
| Ancienne copie publiée sur claude.ai | https://claude.ai/artifact/FyFeV5hW9kCWUfWUEGbtcW (périmée) |
| Figma « Bezoard — recherches » | https://www.figma.com/design/JCFyZb5S5phMT5Ub3sDkch/Bezoard---recherches |
| FigJam de suivi | https://www.figma.com/board/QtSoUL2EJuoiIDFGaktHnR |

### Figma
- **Page 2** (`79:165`) : maquettes d'origine. Planche de présentation `2066:974` (journal, terminal, addictologue). Ligne de référence **Plan_0K** (`2156:5761`, puis `2156:5879`, `2156:6350`, `2156:6016`, `2156:6185`) : boutons dynamiques, suggestions d'adresse, carte + actions, adresse en puce.
- **Page Déclinaisons** (`2164:1336`) : **la version de référence pour prototyper**, titrée « SUGGESTION OBJET ET ACTION ». C'est elle que suit le prototype v2.
  - Repos : clavier + boutons Rechercher, @, Note, ⋯ et micro.
  - Écrire à un contact : saisie « Ma » → Suggestions mélangées (Maman · Contact, Marché d'Aligre · Lieu, Ma todo list · Note) → puce « @ Maman » → message → envoyé. Deux options : **texte libre** (la puce reste dans la ligne, historique au-dessus) et **UX adaptive** (puce en haut à gauche, saisie en bas entre + et Envoyer). Variante « en commençant par @ » (2b « Contacts récents », 3b « @Ma »).
  - Obtenir un itinéraire : « 16 b » → adresses → puce adresse + carte + Itinéraire / Afficher dans… ; taper « Bus » après la puce change les actions (Bus proches, Itinéraire Bus). Option UX adaptive : plan plein écran + feuille du lieu.
  - Réveils : « rév » → Réveils (objet, liste + molette), commande « réveil 7h » (pilule Ouvrir Réveil, puis échange en carte, « demain uniquement »), aperçu « réveil 7h toute la semaine », écran du lendemain 7:00.
  - Note « To-do Coffre » (Enregistrer la note ; éditeur avec Aa, liste, micro).
  - **Rechercher** (refait le 1er décembre 2026, à affiner à l'usage) : la saisie part **tout en haut à gauche derrière une loupe** et les résultats défilent dessous, façon Spotlight (meilleurs résultats, Sur le web = suggestions de saisie + « Rechercher sur le web », puis par catégorie ce qu'il y a dans le téléphone). États : 1 loupe touchée (Recherches récentes, Applications fréquentes), 2 « macr », 2b « macron » tapé puis Rechercher, 3 même écran avec « macron ». L'ancien écran « résultats avec réponse » est gardé à droite comme piste à rediscuter.
- **Page Déclinaisons_recherches** (`2189:1979`) : les autres versions, mises de côté (« SUGGESTION OBJET OU ACTION », « FULL SPEAKING MACHINE »). Contient maintenant le cadre **« Composants · Bezoar »** (`2189:1980`) : pilules, bouton rond, puce, ligne de suggestion, messages, carte, interrupteur, ligne de réveil, icônes. Styles de texte `Bezoar/…`.
- Le plan Figma à utiliser est l'équipe **Bézoard** (`team::1429612768898577733`).
- Les maquettes sont en **SF Pro Light** (20 px saisie, 18 px puces et suggestions, 15 px légendes) + symboles SF ; SF Pro reste inutilisable pour écrire via l'outil Figma de Claude : la police est listée, mais le texte n'est pas mesuré (largeur 0, ancien texte affiché). Les écrans Rechercher ont donc leurs textes en Geist. Couleurs relevées : fond #000, cartes et puces #141414, pilules #262522, bouton Envoyer #e9e5dc, légendes #595959.

### FigJam
- Trame orale de la démo V1 (intro Heretique, clavier comme point d'entrée, journal, addictologue).
- Usages à rendre démontrables, en deux bandes : **Je fais** (communiquer, se déplacer, noter et retrouver, demander à une IA, régler le téléphone, ouvrir une app extérieure) et **Ça m'arrive** (être joint, être informé, l'addictologue en zoom).

## Décisions prises sur le design
- La croix reste **en haut à droite** (ne pas la déplacer). Remplacer par ✓ est une piste à l'étude, pas une décision.
- Taper du texte sans préfixe donne des **« Suggestions » mélangées** (contact, lieu, note…). Toucher **@** limite aux contacts.
- Dans une conversation : **téléphone et visio en haut à droite**, à gauche de la croix ; un bouton **+** pour les pièces jointes ; **Envoyer** grisé tant que rien n'est tapé.
- L'historique d'une conversation se charge **au-dessus** de la ligne de saisie et s'efface en fondu vers le haut (comme dans le prototype v1).
- Infos du contact : piste = toucher la puce « @ Maman » (pas de bouton en plus).
- **Texte libre ou UX adaptive** (décidé le 1er décembre 2026) : on reste en texte libre ; on passe en UX adaptive quand on ouvre l'outil.
  - Réveil : la commande « réveil 7h » est en texte libre ; toucher Réveils ou « Ouvrir Réveils » ouvre l'UX adaptive (liste + molette).
  - Adresse : la puce reste en texte libre ; toucher la puce ouvre un menu « Ouvrir dans Plans / Ouvrir dans Google Maps » ; « Itinéraire » ouvre Plans (pas de faux itinéraire à designer).
  - Contact : **pas encore tranché**. L'utilisateur penche pour l'UX adaptive dès qu'on a choisi @Maman ; la v2 la met par défaut, avec un interrupteur dans le panneau pour comparer avec le texte libre (`?contact=libre` dans l'URL).
- **Police : SF partout** (système, `--font`), clavier et panneau compris ; plus de Geist dans le prototype.
- Rigueur visuelle demandée : une seule valeur par réglage (boutons 40 px, un fond, une taille de libellé), pictos centrés.

## Question ouverte principale
Le même champ de texte sert à plusieurs usages en tension : prise de note, message à quelqu'un, commande d'outil, question à l'IA, ouverture d'un outil, aperçu avec actions (adresse). Méthode proposée pour y travailler (pas une réponse) : corpus de phrases réelles comme banc d'essai, grille des dimensions de conception (quand le type est décidé, qui décide, où vit le résultat, rôle d'Entrée, contexte, persistance), 3-4 hypothèses contrastées comparées sur le corpus, puis tests avec des gens.

## Prototype v1 : notes techniques
- Données fictives en haut du `<script>` de `index.html` ; constante `BUILD` incrémentée à chaque mise en ligne (vérifiable dans le HTML servi).
- Web app installable (`manifest.webmanifest`, `icons/`) : plein écran depuis l'écran d'accueil iPhone.
- iOS en mode app : la fenêtre est plus courte que l'écran ; contournement par `--app-h` = `window.screen.height`. Attention : dans le `setup()` Vue, la variable `screen` (état veille/terminal) masque `window.screen`.
- Aperçu local : `.claude/launch.json` sert le dossier sur `127.0.0.1:8090` (le port 8000 est pris par un autre projet de l'utilisateur).
- Diagnostic d'affichage mobile : ajouter `#debug` à l'URL.

## Prototype v2 : notes techniques
- `v2/index.html` (Vue 3 par CDN, aucune build), `v2/manifest.webmanifest` (icônes de `../icons/`). La v1 (`index.html`) n'est pas touchée.
- Données fictives en haut du `<script>` (contacts, lieux, notes, réveils) ; constante `BUILD`.
- Repris de la v1 : démarrage en veille (toucher ou Espace pour réveiller), cadenas Face ID factice (~2 s, échec possible depuis le panneau), on peut taper pendant le déverrouillage mais pas ouvrir un contact ou un outil. Au repos, toucher le vide (hors clavier et boutons) remet en veille. Zoom au double tap bloqué (`touch-action: manipulation` + garde `touchend`).
- Journal (repris de la v1) : glisser vers le haut depuis l'écran principal, ou molette / Page ↓ ; tirer vers le bas en haut du journal, ou Page ↑, pour revenir. Cartes #141414 arrondies à 16, filtres en pilules de 40 px, précédés d'une **loupe** : la toucher (ou se mettre à taper dans le journal) transforme la barre en champ « Rechercher dans le journal » avec le clavier, filtrage en direct, × ou Échap pour sortir. Section **« À venir » tout en haut, au-dessus d'Aujourd'hui** (proposition, à valider) : actions enregistrées par l'IA, par exemple « Désactiver le réveil de 7:00 » après « demain uniquement ».
- Lignes du journal alignées sur WhatsApp / Messages : avatar rond 56 px (photos picsum choisies par l'utilisateur dans `AVATARS` : 1014, 1005, 855, 590, 342 ; les autres contacts en initiales), fond bord à bord (plus de marge ni d'arrondi), nom 17 px medium, aperçu 16 px regular #9a9aa0 sur 2 lignes, heure à droite, filet à partir du texte. Jaune `--signal` (#f2c14e) pour les indications : heure et pastille des non-lus, pastille sans nombre sur les filtres Appels, Messages, Mails quand il y a du nouveau (pas sur Tout ni Non lu, qui les regroupent).
- Suggestions : jusqu'à 8, la carte défile (3 lignes visibles). Adresses : base de fausses voies (`STREETS`) ; elles apparaissent dès qu'on tape un type de voie (rue, bd, av, av., avenue, place, quai…), avec ou sans numéro, ou un numéro suivi d'un nom (« 43 temple ») ; un numéro seul ne propose que les adresses habituelles.
- Applications courantes (`APPS` : Instagram, Snapchat, TikTok, Météo, Calendrier, Livres…) suggérées dès les premières lettres, **sans les messageries** (les messages passent par les contacts). Toucher ouvre un écran gris « Application non prototypée » ; on revient au clavier en glissant vers le haut depuis la barre du bas (geste accueil d'iOS), en la touchant, ou avec Échap.
- **Dictée** (boutons micro) : reconnaissance vocale du navigateur (`webkitSpeechRecognition`, fr-FR), texte écrit pendant qu'on parle. Une commande de réveil (« réveil 7 heures mais uniquement demain », « sept heures et demie », « 6h45 lundi », « toute la semaine ») s'affiche en aperçu dès qu'elle est comprise et part seule après 1,6 s de silence ; un message à un contact n'est jamais envoyé sans toucher Envoyer. Marche dans Chrome ou Safari sur `localhost` ; sur iPhone il faudra du HTTPS. Pas dans le navigateur intégré à l'app Claude : y utiliser le bouton « Dictée simulée » du panneau. Sur iPhone, la relance était capricieuse (2ᵉ écoute : micro orange, aucun texte) : une seule écoute réutilisée, on attend la fin de la précédente, phrase par phrase sur iPhone, coupure et écoute neuve si rien en 6 s. **Journal de la dictée** : appui long (0,8 s) sur un micro, ou bouton du panneau ; il reste affiché d'une ouverture à l'autre. Règles maison pour l'instant ; Jev (TypeSafe AI, liste d'attente) pourrait remplacer l'analyseur pour comprendre des phrases libres.
- Menu **⋯ de l'accueil** : encart « Commencer par », comme les suggestions. Plan, Navigateur et Applications marchent comme @ (puce avec icône, suggestions limitées au domaine : lieux récents et adresses / recherches récentes puis « Dans le navigateur » / toutes les apps) ; Navigateur ouvre l'écran d'app non prototypée avec la requête. Fichiers, Composer un numéro, Réglages rapides, Agenda, Photos, Paiement, Traduire sont affichés comme idées, sans fonctionner. Pas de « Demander à l'IA » : c'est le mode par défaut du champ, pas une entrée de menu.
- **@ et Recherche** : toucher @ (ou taper @) ou la loupe de l'accueil met la puce **tout en haut à gauche** (comme si on était déjà dans la messagerie ou la recherche). « Rechercher » sur un texte déjà tapé l'y fait passer. Recherche façon Spotlight (`searchResults`) : meilleurs résultats (ce qui commence par le texte, applications et contacts d'abord), Sur le web (`WEB_SUGG` + « Rechercher sur le web »), puis Contacts, Applications, Notes, Messages et appels (journal), Lieux, Historique du navigateur (`BROWSER_HISTORY`). Entrée ouvre le meilleur résultat ; le web ouvre l'écran « Navigateur » non prototypé.
- **Envoyer en texte libre = discussion avec l'IA** (même écran d'échange que les réveils, `askAI`) : points de saisie puis réponse écrite mot à mot (repris de la v1), réponses fictives par mots-clés (`AI_ANSWERS` : ratatouille, météo, résumé, traduction, rappel, Macron, bonjour) sinon `AI_DEFAULT`. Rechercher garde son bouton ; un long texte s'enregistre en note seulement avec « Enregistrer la note ».
- **Choix du canal** (d'après Figma « Contact · 6 · Envoyé » `2204:1909`, UX adaptive seulement) : puce du canal à côté de « @ Maman » (picto + chevron) ; la toucher ouvre « Canal par défaut » (numéro, WhatsApp, Signal, Instagram avec date du dernier échange, point sur le canal choisi) et l'interrupteur « Vue agrégée ». Choisir change seulement le picto ; rien n'est modélisé derrière. Données dans `CHANNELS` (les autres contacts : SMS + WhatsApp).
- Panneau à gauche (bureau) : parcours qui tapent le texte lettre par lettre, interrupteur contact texte libre / UX adaptive, raccourcis du clavier de l'ordinateur.
- Parcours : Repos → saisie → Suggestions (après un court délai) ; @ → Contacts récents ; adresse → puce + carte + actions (taper « Bus » change les actions) ; « réveil 7h » → échange avec carte, « demain uniquement » ; objet Réveils ; note ; écran du lendemain 7:00 (Arrêter désactive le réveil « uniquement »).
- Mise en ligne : pas encore décidée.
