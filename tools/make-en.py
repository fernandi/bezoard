#!/usr/bin/env python3
"""Génère la version anglaise du prototype v2 : v2/index.html -> en/index.html.

À relancer après chaque modification de la v2 :   python3 tools/make-en.py
La logique propre à la langue (analyseur des réveils, réponses de l'IA, micro en-US, clavier QWERTY)
est dans v2/index.html, derrière LANG. Ici, seulement les textes, remplacés tels quels.
Le script signale chaque texte qu'il ne trouve plus (la v2 a changé) et les textes français restants.
"""
import re, sys, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / 'v2' / 'index.html').read_text(encoding='utf-8')

# (français, anglais), appliqués dans l'ordre : les plus longs d'abord quand l'un contient l'autre.
PAIRS = [
  # ---------- page, chemins ----------
  ('<html lang="fr">', '<html lang="en">'),
  ('<title>Bezoar v2 — Suggestion objet et action</title>', '<title>Bezoar — Object and action suggestions (EN)</title>'),
  ('content="Bezoar v2"', 'content="Bezoar EN"'),
  ("'img/aujourdhui.jpg'", "'../v2/img/aujourdhui.jpg'"),
  ("'img/hier.jpg'", "'../v2/img/hier.jpg'"),

  # ---------- panneau (bureau) ----------
  ('<h1>Bezoar v2</h1>', '<h1>Bezoar v2 · English</h1>'),
  ("Suggestion objet et action · d'après Figma, page Déclinaisons", 'Object and action suggestions · from Figma, Déclinaisons page'),
  ('>Écran<', '>Screen<'),
  ('>Mettre en veille<', '>Sleep<'),
  ('>Réveiller<', '>Wake<'),
  ('>Journal</button>', '>Log</button>'),
  ('> Face ID réussit<', '> Face ID succeeds<'),
  ('>Parcours<', '>Flows<'),
  ('>Écrire à Maman<', '>Write to Mom<'),
  ('>Commencer par @<', '>Start with @<'),
  ('>Itinéraire</button>\n        <button @click="demo(\'rév\')">Réveils</button>', '>Directions</button>\n        <button @click="demo(\'ala\')">Alarms</button>'),
  ("demo('16 bd Be')", "demo('16 bd Be')"),
  ('>Ouvrir une app (« ins »)<', '>Open an app (“ins”)<'),
  ("<button @click=\"demo('réveil 7h')\">« réveil 7h »</button>", "<button @click=\"demo('alarm 7am')\">“alarm 7am”</button>"),
  ("<button @click=\"demo('réveil 7h toute la semaine')\">… toute la semaine</button>", "<button @click=\"demo('alarm 7am every weekday')\">… every weekday</button>"),
  ('>Note</button>\n        <button @click="ring()">Le lendemain, 7:00<', '>Note</button>\n        <button @click="ring()">Next morning, 7:00<'),
  ("simulateDictation('réveil 7 heures mais uniquement demain')\">Dictée simulée : réveil<", "simulateDictation('alarm at seven but only tomorrow')\">Simulated dictation: alarm<"),
  ('>Journal de la dictée (aussi : appui long sur un micro)<', '>Dictation log (also: long press on a mic)<'),
  ('>Repos<', '>Home<'),
  ('>Contact choisi<', '>Chosen contact<'),
  ('>Texte libre<', '>Free text<'),
  ('>UX adaptive<', '>Adaptive UX<'),
  ("Réveil et adresse : texte libre, puis UX adaptive quand on ouvre l'outil (Réveils, Plans).", 'Alarm and address: free text, then adaptive UX once the tool is opened (Alarms, Maps).'),
  ("Clavier de l'ordinateur", 'Computer keyboard'),
  ('<li><b>Taper</b> écrit dans le téléphone</li>', '<li><b>Typing</b> writes into the phone</li>'),
  ('<li><b>Entrée</b> choisit la 1re suggestion ou envoie</li>', '<li><b>Enter</b> picks the first suggestion or sends</li>'),
  ('<li><b>Maj + Entrée</b> va à la ligne</li>', '<li><b>Shift + Enter</b> adds a line break</li>'),
  ('<li><b>Micro</b> : dictée réelle dans Chrome ou Safari sur localhost (la commande part seule en fin de phrase)</li>', '<li><b>Mic</b>: real dictation in Chrome or Safari (the command is sent on its own at the end of the sentence)</li>'),
  ("<li><b>Espace</b> réveille l'écran en veille</li>", '<li><b>Space</b> wakes the screen</li>'),
  ('<li><b>Glisser vers le haut</b>, molette ou <b>Page ↓</b> : journal (Page ↑ ou tirer vers le bas pour revenir)</li>', '<li><b>Swipe up</b>, scroll wheel or <b>Page ↓</b>: log (Page ↑ or pull down to go back)</li>'),
  ('<li><b>Échap</b> revient au repos, puis met en veille</li>', '<li><b>Esc</b> goes back home, then to sleep</li>'),

  # ---------- plan ----------
  ('<span class="chip"><span class="ic" v-html="icon(\'pin\')"></span>Plan</span>', '<span class="chip"><span class="ic" v-html="icon(\'pin\')"></span>Map</span>'),
  ("toast('Partager le lieu')", "toast('Share place')"),
  ('></span>Itinéraire</button>', '></span>Directions</button>'),
  ('>Afficher dans…</button>', '>Show in…</button>'),
  ("toast('Ajouté à une note')", "toast('Added to a note')"),

  # ---------- réveils ----------
  ('></span>Ouvrir Réveils</button>', '></span>Open Alarms</button>'),
  ('></span>Ouvrir Réveil</button>', '></span>Open Alarm</button>'),
  ('<span class="chip"><span class="ic" v-html="icon(\'alarm\')"></span>Réveils</span>', '<span class="chip"><span class="ic" v-html="icon(\'alarm\')"></span>Alarms</span>'),
  ('<span class="anote">Ajouter une note</span>', '<span class="anote">Add a label</span>'),
  ("if (hit('Réveils')) out.push({ type:'alarms', icon:'alarm', label:'Réveils', sub: alarms.filter(a=>a.on).length + ' actif' + (alarms.filter(a=>a.on).length>1?'s':'') });",
   "if (hit('Alarms')) out.push({ type:'alarms', icon:'alarm', label:'Alarms', sub: alarms.filter(a=>a.on).length + ' active' });"),
  ("if (word('Réveils')) as.unshift({ key:'reveils', icon:'alarm', label:'Réveils', sub:'Outil', kind:'alarms', sc:score('Réveils')+0.5 });",
   "if (word('Alarms')) as.unshift({ key:'reveils', icon:'alarm', label:'Alarms', sub:'Tool', kind:'alarms', sc:score('Alarms')+0.5 });"),
  ("return 'Une fois';", "return 'Once';"),
  ("return 'Tous les jours';", "return 'Every day';"),
  ("return short ? 'Lun – ven' : 'Lundi — Vendredi';", "return short ? 'Mon – Fri' : 'Monday — Friday';"),
  ("return short ? 'Sam – dim' : 'Samedi — Dimanche';", "return short ? 'Sat – Sun' : 'Saturday — Sunday';"),
  ("DAYSFULL[d[0]] + ' uniquement'", "DAYSFULL[d[0]] + ' only'"),
  ("const DAYS2 = ['Lu','Ma','Me','Je','Ve','Sa','Di'];", "const DAYS2 = ['Mo','Tu','We','Th','Fr','Sa','Su'];"),
  ("const DAYS3 = ['Lun','Mar','Mer','Jeu','Ven','Sam','Dim'];", "const DAYS3 = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];"),
  ("const DAYSFULL = ['Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi','Dimanche'];", "const DAYSFULL = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];"),
  ("const MONTHS = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];", "const MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];"),
  ("text:'Réveil modifié, je le désactiverai demain une fois l’alarme arrêtée.', note:'Une action à venir enregistrée'", "text:'Alarm updated. I’ll turn it off tomorrow once you stop it.', note:'Upcoming action saved'"),
  ("text:'Réveil modifié.'", "text:'Alarm updated.'"),
  ("text:'Réveil modifié, je le désactiverai une fois l’alarme arrêtée.', note:'Une action à venir enregistrée'", "text:'Alarm updated. I’ll turn it off once you stop it.', note:'Upcoming action saved'"),
  ("text:'Réveil modifié : du lundi au vendredi.'", "text:'Alarm updated: Monday to Friday.'"),
  ("text:'Réveil désactivé.'", "text:'Alarm turned off.'"),
  ("text:'Je peux régler l’heure, les jours, ou le désactiver.'", "text:'I can change the time, the days, or turn it off.'"),
  ("name:'Désactiver le réveil de ' + fmt(a), preview:'Une fois l’alarme arrêtée', when:'demain ' + fmt(a)", "name:'Turn off the ' + fmt(a) + ' alarm', preview:'Once the alarm is stopped', when:'tomorrow ' + fmt(a)"),
  ('<div class="info">12° · Premier rendez-vous 9h30, Point Projet Rare</div>', '<div class="info">54°F · First meeting 9:30, Rare project check-in</div>'),
  ('>Encore 9 min<', '>Snooze 9 min<'),
  ('>Arrêter<', '>Stop<'),
  ("toast('Sonnera de nouveau à '", "toast('Will ring again at '"),
  ("toast('Réveil désactivé, comme demandé la veille')", "toast('Alarm turned off, as asked last night')"),

  # ---------- note ----------
  ("toast('Partager, déplacer, supprimer…')", "toast('Share, move, delete…')"),
  ("toast('Mise en forme')", "toast('Formatting')"),
  ("toast('Note enregistrée : ' + title)", "toast('Note saved: ' + title)"),
  ("toast('Note enregistrée')", "toast('Note saved')"),
  ('>Enregistrer la note<', '>Save note<'),

  # ---------- conversation, canal ----------
  ("toast('Joindre un fichier')", "toast('Attach a file')"),
  ("toast('Infos du contact (piste)')", "toast('Contact info (idea)')"),
  ('<div class="cm-t">Canal par défaut</div>', '<div class="cm-t">Default channel</div>'),
  ('<span class="cm-l">Vue agrégée</span>', '<span class="cm-l">Merged view</span>'),
  ("toast('Appel ' + chip.c.name + '…')", "toast('Calling ' + chip.c.name + '…')"),
  ("toast('Visio ' + chip.c.name + '…')", "toast('Video call with ' + chip.c.name + '…')"),
  ("status:'Distribué'", "status:'Delivered'"),
  ("m.status = 'Lu'", "m.status = 'Read'"),
  ("status: from==='me' ? 'Lu' : ''", "status: from==='me' ? 'Read' : ''"),
  ("when:'aujourd’hui'", "when:'today'"),

  # ---------- saisie, suggestions, recherche ----------
  ('class="listening">Je vous écoute…<', 'class="listening">Listening…<'),
  ('class="sempty">Aucun résultat sur le téléphone<', 'class="sempty">No results on the phone<'),
  ('<div class="sugg-t">Commencer par</div>', '<div class="sugg-t">Start with</div>'),
  ('></span>Ouvrir dans Plans</button>', '></span>Open in Maps</button>'),
  ("toast('Ouvre Google Maps (app extérieure)')", "toast('Opens Google Maps (external app)')"),
  ('></span>Ouvrir dans Google Maps</button>', '></span>Open in Google Maps</button>'),
  ("toast('Ouvre le carnet de contacts')\">Ouvrir contacts<", "toast('Opens the address book')\">Open contacts<"),
  ("toast('Plus d’actions')", "toast('More actions')"),
  ('></span>Chercher sur le web</button>', '></span>Search the web</button>'),
  ('></span>Rechercher</button>', '></span>Search</button>'),
  ("return cmd.value ? '' : 'Suggestions';", "return cmd.value ? '' : 'Suggestions';"),
  ("text.value ? 'Contacts' : 'Contacts récents'", "text.value ? 'Contacts' : 'Recent contacts'"),
  ("sub:'Contact', c:cs[0]", "sub:'Contact', c:cs[0]"),
  ("{ label:'Bus proches', run:() => toast('Bus proches de ' + place.value.name + ' : 20, 65, 96') }", "{ label:'Nearby buses', run:() => toast('Buses near ' + place.value.name + ': 20, 65, 96') }"),
  ("{ label:'Itinéraire Bus', icon:'route'", "{ label:'Bus directions', icon:'route'"),
  ("{ label:'Métro proche', run:() => toast('Chemin Vert · ligne 8') }", "{ label:'Nearby metro', run:() => toast('Chemin Vert · line 8') }"),
  ("{ label:'Itinéraire Métro', icon:'route'", "{ label:'Metro directions', icon:'route'"),
  ("{ label:'Itinéraire', icon:'route', run:() => route() }, { label:'Afficher dans…', run:() => showIn() }", "{ label:'Directions', icon:'route', run:() => route() }, { label:'Show in…', run:() => showIn() }"),
  ("[t0, t0 + ' définition', t0 + ' wikipédia', t0 + ' actualités']", "[t0, t0 + ' meaning', t0 + ' wikipedia', t0 + ' news']"),
  ("sec.push({ title:'Recherches récentes',", "sec.push({ title:'Recent searches',"),
  ("sec.push({ title:'Applications fréquentes', rows: ['Instagram','Météo','Calendrier']", "sec.push({ title:'Frequent apps', rows: ['Instagram','Weather','Calendar']"),
  ("sub:'Application', kind:'app'", "sub:'App', kind:'app'"),
  ("label:'Rechercher « ' + raw + ' »', sub:'sur le web'", "label:'Search “' + raw + '”', sub:'on the web'"),
  ("sec.push({ title:'Meilleurs résultats', rows:best });", "sec.push({ title:'Top hits', rows:best });"),
  ("sec.push({ title:'Sur le web', rows:web });", "sec.push({ title:'On the web', rows:web });"),
  ("[['Contacts', cs], ['Applications', as], ['Notes', ns], ['Messages et appels', ms], ['Lieux', pl], ['Historique du navigateur', hist]]", "[['Contacts', cs], ['Apps', as], ['Notes', ns], ['Messages and calls', ms], ['Places', pl], ['Browser history', hist]]"),
  ("openApp({ name:'Navigateur', detail: q ? '« ' + q + ' »' : '', color:'#26282c' })", "openApp({ name:'Browser', detail: q ? '“' + q + '”' : '', color:'#26282c' })"),
  ("openApp({ name:'Navigateur', detail: text.value.trim() ? '« ' + text.value.trim() + ' »' : '', color:'#26282c' })", "openApp({ name:'Browser', detail: text.value.trim() ? '“' + text.value.trim() + '”' : '', color:'#26282c' })"),
  ("openApp({ name:'Navigateur', detail:'« ' + s.label + ' »', color:'#26282c' })", "openApp({ name:'Browser', detail:'“' + s.label + '”', color:'#26282c' })"),
  ("openApp({ name:'Navigateur', detail:'« ' + text.value.trim() + ' »', color:'#26282c' })", "openApp({ name:'Browser', detail:'“' + text.value.trim() + '”', color:'#26282c' })"),
  ("toast(o.label + ' : pas encore prototypé')", "toast(o.label + ': not prototyped yet')"),
  ("toast('Ouvre le mail « ' + it.preview + ' »')", "toast('Opens the email “' + it.preview + '”')"),
  ("toast('Ouvre « ' + r.it.name + ' »')", "toast('Opens “' + r.it.name + '”')"),
  ("toast('Lampe torche')", "toast('Flashlight')"),
  ("toast('Itinéraire (non designé)')", "toast('Directions (not designed)')"),
  ("toast('Rouvre l’échange « ' + it.name + ' »')", "toast('Reopens the conversation “' + it.name + '”')"),
  ("toast('Appareil photo')", "toast('Camera')"),

  # ---------- verrou, dictée ----------
  ("'Face ID non reconnu · touchez le cadenas'", "'Face ID not recognized · tap the lock'"),
  ("'Déverrouillage en cours…'", "'Unlocking…'"),
  ("<b>Dictée · build {{ BUILD }}</b>", "<b>Dictation · build {{ BUILD }}</b>"),
  ("Touchez un micro pour commencer. Appui long sur un micro pour cacher.", "Tap a mic to start. Long press a mic to hide."),
  ("toast(dlog.show ? 'Journal de la dictée affiché' : 'Journal de la dictée caché')", "toast(dlog.show ? 'Dictation log shown' : 'Dictation log hidden')"),
  ("dl('écoute démarrée')", "dl('listening started')"),
  ("dl('micro ouvert')", "dl('mic open')"),
  ("dl('son détecté')", "dl('sound detected')"),
  ("dl('parole détectée')", "dl('speech detected')"),
  ("dl('premier texte reçu')", "dl('first text received')"),
  ("dl('erreur : ' + e.error)", "dl('error: ' + e.error)"),
  ("toast('Micro refusé par le navigateur')", "toast('Microphone blocked by the browser')"),
  ("toast('Je n’ai rien entendu')", "toast('I didn’t hear anything')"),
  ("toast('Dictée : ' + e.error)", "toast('Dictation: ' + e.error)"),
  ("dl('fin de l’écoute')", "dl('listening ended')"),
  ("toast('Dictée indisponible ici : ouvrez la page dans Chrome ou Safari')", "toast('Dictation not available here: open the page in Chrome or Safari')"),
  ("dl('écoute n° ' + sessions + (IOS ? ' · iPhone, phrase par phrase' : ' · en continu'))", "dl('session ' + sessions + (IOS ? ' · iPhone, sentence by sentence' : ' · continuous'))"),
  ("dl('la précédente n’est pas finie : on attend sa fin')", "dl('previous one not finished: waiting for it')"),
  ("dl('pas de fin reçue : écoute neuve')", "dl('no end received: fresh session')"),
  ("dl(fresh ? 'écoute neuve (secours)' : 'écoute créée')", "dl(fresh ? 'fresh session (fallback)' : 'session created')"),
  ("dl('écoute réutilisée')", "dl('session reused')"),
  ("dl('démarrage refusé : ' + err.message); toast('Dictée impossible, retouchez le micro')", "dl('start refused: ' + err.message); toast('Dictation failed, tap the mic again')"),
  ("dl('rien reçu en 6 s : on coupe'); toast('Je n’entends rien, retouchez le micro')", "dl('nothing in 6 s: stopping'); toast('I can’t hear anything, tap the mic again')"),
  ("dl('arrêt demandé')", "dl('stop requested')"),

  # ---------- journal ----------
  ('<h2 class="jtitle">À venir</h2>', '<h2 class="jtitle">Upcoming</h2>'),
  ('class="jtag">IA<', 'class="jtag">AI<'),
  ('class="jempty">Rien à afficher<', 'class="jempty">Nothing to show<'),
  ("class=\"jend\">Début de l'historique<", 'class="jend">Beginning of history<'),
  ('class="jph">Rechercher dans le journal<', 'class="jph">Search the log<'),
  ("{ id:'all', label:'Tout' }, { id:'upcoming', label:'À venir' }, { id:'unread', label:'Non lu' }, { id:'call', label:'Appels' },",
   "{ id:'all', label:'All' }, { id:'upcoming', label:'Upcoming' }, { id:'unread', label:'Unread' }, { id:'call', label:'Calls' },"),
  ("{ id:'mail', label:'Mails' }, { id:'note', label:'Notes' }, { id:'ai', label:'IA' },", "{ id:'mail', label:'Mail' }, { id:'note', label:'Notes' }, { id:'ai', label:'AI' },"),
  ('title:"Aujourd\'hui"', "title:'Today'"),
  ("title:'Hier'", "title:'Yesterday'"),
  ("title:'Il y a 2 jours'", "title:'2 days ago'"),
  ("title:'La semaine dernière'", "title:'Last week'"),
  ("t:'lun.'", "t:'Mon'"), ("t:'dim.'", "t:'Sun'"), ("t:'sam.'", "t:'Sat'"),
  ("preview:'De la ratatouille aussi'", "preview:'Ratatouille too'"),
  ("preview:'Beaumarchais, à tout à l’heure'", "preview:'Beaumarchais, see you later'"),
  ("preview:'Tu as vu le discours de Macron ?'", "preview:'Did you see Macron’s speech?'"),
  ("name:'Rassembler des données', t:'16:02', preview:'Voici une approche par type de contenu…'", "name:'Gathering data', t:'16:02', preview:'Here’s an approach by content type…'"),
  ("preview:'Appel manqué'", "preview:'Missed call'"),
  ("name:'Ma todo list', t:'10:15', preview:'appeler le plombier, rendre les livres'", "name:'My to-do list', t:'10:15', preview:'call the plumber, return the books'"),
  ("name:'Facture Heretique', preview:'Hermès IDO', unread", "name:'Heretique invoice', preview:'Hermès IDO', unread"),
  ("preview:'Tu ramènes le dessert ?'", "preview:'Are you bringing dessert?'"),
  ("name:'Téléphone sans navigateur', t:'18:05', preview:'recettes de cuisine au supermarché, horaires…'", "name:'A phone without a browser', t:'18:05', preview:'recipes at the supermarket, opening hours…'"),
  ("preview:'Appel sortant · 6 min'", "preview:'Outgoing call · 6 min'"),
  ("preview:'boîtes à musique bientôt « finies »'", "preview:'music boxes almost “done”'"),
  ("name:'Facture Heretique', preview:'Hermès IDO — relance'", "name:'Heretique invoice', preview:'Hermès IDO — reminder'"),
  ("preview:'On se voit samedi ?'", "preview:'See you Saturday?'"),
  ("preview:'Appel entrant · 14 min'", "preview:'Incoming call · 14 min'"),
  ("name:'Comparer deux forfaits', t:'13:30', preview:'Le second est plus avantageux si…'", "name:'Comparing two plans', t:'13:30', preview:'The second one is better if…'"),
  ("preview:'Votre e-billet Paris → Lyon'", "preview:'Your e-ticket Paris → Lyon'"),
  ("preview:'Les photos sont trop belles'", "preview:'The photos are so good'"),
  ("name:'Revoir le brief', t:'Mon', preview:'relire la partie usages'", "name:'Review the brief', t:'Mon', preview:'reread the use-case section'"),
  ("name:'Banque', preview:'Votre relevé de novembre est disponible'", "name:'Bank', preview:'Your November statement is available'"),
  ("{ icon:'phone', name:'Rappeler Maman', preview:'Demandé hier soir', when:'ce soir 19h', ai:true }", "{ icon:'phone', name:'Call Mom back', preview:'Asked last night', when:'tonight 7pm', ai:true }"),

  # ---------- application extérieure ----------
  ('class="appnote">Application non prototypée<', 'class="appnote">App not prototyped<'),
  ('class="apphint">Glisser vers le haut pour revenir au clavier<', 'class="apphint">Swipe up to go back to the keyboard<'),

  # ---------- données ----------
  ("{ id:'maman', name:'Maman', sub:'Mobile',\n    convo:[['them','Tu passes ce soir ?'],['me','Oui normalement, vers 19h'],['them','Super, je fais une ratatouille']],\n    replies:['Parfait, à tout de suite !','Ok, sois prudent'] },",
   "{ id:'maman', name:'Mom', sub:'Mobile',\n    convo:[['them','Are you coming tonight?'],['me','Yes, probably around 7'],['them','Great, I’m making ratatouille']],\n    replies:['Perfect, see you soon!','Ok, be careful'] },"),
  ("convo:[['me','On fait quoi ce soir ?'],['them','De la ratatouille aussi']], replies:['Je ramène le pain']", "convo:[['me','What are we doing tonight?'],['them','Ratatouille too']], replies:['I’ll bring bread']"),
  ("convo:[['them','Tu as vu le lien ?']], replies:['Tu me dis ?']", "convo:[['them','Did you see the link?']], replies:['Let me know?']"),
  ("convo:[['me','Tu as récupéré les clés ?'],['them','Oui, je les laisse chez le gardien']], replies:['Top, merci !']", "convo:[['me','Did you get the keys?'],['them','Yes, I’ll leave them with the concierge']], replies:['Great, thanks!']"),
  ("sub:'Travail', convo:[], replies:['Haha oui']", "sub:'Work', convo:[], replies:['Haha yes']"),
  ("replies:['À plus']", "replies:['See you']"),
  ("replies:['Oui !']", "replies:['Yes!']"),
  ("replies:['Grave']", "replies:['Totally']"),
  ("replies:['Je te rappelle']", "replies:['I’ll call you back']"),
  ("sub:'Lieu · 12 min', long:'Paris 12ème', eta:'12 min à pied'", "sub:'Place · 12 min', long:'Paris 12', eta:'12 min walk'"),
  ("long:'Paris 11ème', eta:'21 min en métro'", "long:'Paris 11', eta:'21 min by metro'"),
  ("' min en ' + (h % 3 ? 'métro' : 'bus')", "' min by ' + (h % 3 ? 'metro' : 'bus')"),
  ("{ id:'coffre', title:'To-do Coffre', sub:'Note',\n    text:'To-do Coffre\\n\\n\\nRécap\\n\\n- boîtes à musique bientôt « finies »\\n- contacter des pros avec -> hermès, louis vuitton, fabernovel\\n- leur parler du ' },",
   "{ id:'coffre', title:'To-do Coffre', sub:'Note',\n    text:'To-do Coffre\\n\\n\\nRecap\\n\\n- music boxes almost “done”\\n- reach out to pros -> hermès, louis vuitton, fabernovel\\n- tell them about ' },"),
  ("{ id:'todo',  title:'Ma todo list', sub:'Note', text:'Ma todo list\\n\\n- appeler le plombier\\n- rendre les livres\\n- ' },", "{ id:'todo',  title:'My to-do list', sub:'Note', text:'My to-do list\\n\\n- call the plumber\\n- return the books\\n- ' },"),
  ("{ id:'brief', title:'Revoir le brief', sub:'todo perso', text:'Revoir le brief\\n\\n- relire la partie usages\\n- envoyer à l’équipe\\n- ' },", "{ id:'brief', title:'Review the brief', sub:'personal to-do', text:'Review the brief\\n\\n- reread the use-case section\\n- send to the team\\n- ' },"),
  ("sub:'Application'", "sub:'App'"),
  ("{ name:'Météo', sub:'12° · Nuageux', color:'#26303a' }, { name:'Calendrier', sub:'Point Projet Rare 9h30', color:'#2e2e2e' },", "{ name:'Weather', sub:'54°F · Cloudy', color:'#26303a' }, { name:'Calendar', sub:'Rare project check-in 9:30', color:'#2e2e2e' },"),
  ("{ name:'Livres',", "{ name:'Books',"),
  ("{ name:'Appareil photo',", "{ name:'Camera',"),
  ("{ name:'Calculatrice',", "{ name:'Calculator',"),
  ("{ name:'Réglages',", "{ name:'Settings',"),
  ("{ name:'Banque', sub:'App'", "{ name:'Bank', sub:'App'"),
  ("{ id:'map',      icon:'map',     label:'Plan',               sub:'Lieux, adresses' },", "{ id:'map',      icon:'map',     label:'Map',                sub:'Places, addresses' },"),
  ("{ id:'web',      icon:'globe',   label:'Navigateur',         sub:'Chercher sur le web' },", "{ id:'web',      icon:'globe',   label:'Browser',            sub:'Search the web' },"),
  ("{ id:'apps',     icon:'app',     label:'Applications',       sub:'Ouvrir une app' },", "{ id:'apps',     icon:'app',     label:'Apps',               sub:'Open an app' },"),
  ("{ id:'files',    icon:'folder',  label:'Fichiers',           sub:'Documents, pièces jointes' },", "{ id:'files',    icon:'folder',  label:'Files',              sub:'Documents, attachments' },"),
  ("{ id:'dial',     icon:'dial',    label:'Composer un numéro', sub:'Clavier téléphonique' },", "{ id:'dial',     icon:'dial',    label:'Dial a number',      sub:'Phone keypad' },"),
  ("{ id:'settings', icon:'sliders', label:'Réglages rapides',   sub:'Wi-Fi, lampe, mode avion' },", "{ id:'settings', icon:'sliders', label:'Quick settings',     sub:'Wi-Fi, flashlight, airplane mode' },"),
  ("{ id:'agenda',   icon:'cal',     label:'Agenda',             sub:'Créer un rendez-vous' },", "{ id:'agenda',   icon:'cal',     label:'Calendar',           sub:'Create an event' },"),
  ("{ id:'photos',   icon:'photo',   label:'Photos',             sub:'Chercher dans ses images' },", "{ id:'photos',   icon:'photo',   label:'Photos',             sub:'Search your pictures' },"),
  ("{ id:'pay',      icon:'pay',     label:'Paiement',           sub:'Envoyer de l’argent à un contact' },", "{ id:'pay',      icon:'pay',     label:'Payment',            sub:'Send money to a contact' },"),
  ("{ id:'translate',icon:'translate',label:'Traduire',          sub:'Un mot, une phrase' },", "{ id:'translate',icon:'translate',label:'Translate',          sub:'A word, a sentence' },"),
  ("map:  { icon:'map',   open:'Ouvrir Plans',         empty:'Lieux récents', title:'Adresses' },", "map:  { icon:'map',   open:'Open Maps',            empty:'Recent places', title:'Addresses' },"),
  ("web:  { icon:'globe', open:'Ouvrir le navigateur', empty:'Recherches récentes', title:'Dans le navigateur' },", "web:  { icon:'globe', open:'Open the browser',     empty:'Recent searches', title:'In the browser' },"),
  ("apps: { icon:'app',   open:'',                     empty:'Applications', title:'Applications' },", "apps: { icon:'app',   open:'',                     empty:'Apps', title:'Apps' },"),
  ("const WEB_RECENTS = ['Révolution', 'horaires piscine Pontoise', 'recette ratatouille', 'météo week-end'];", "const WEB_RECENTS = ['French Revolution', 'Pontoise pool hours', 'ratatouille recipe', 'weekend weather'];"),
  ("{ t:'Emmanuel Macron — Wikipédia', d:'fr.wikipedia.org' }, { t:'Le Monde — Actualités', d:'lemonde.fr' },", "{ t:'Emmanuel Macron — Wikipedia', d:'en.wikipedia.org' }, { t:'Le Monde in English', d:'lemonde.fr' },"),
  ("{ t:'Ratatouille, la vraie recette', d:'marmiton.org' }, { t:'Horaires des piscines', d:'pontoise.fr' },", "{ t:'Ratatouille, the real recipe', d:'bbcgoodfood.com' }, { t:'Swimming pool hours', d:'pontoise.fr' },"),
  ("{ t:'Révolution française — Wikipédia', d:'fr.wikipedia.org' }, { t:'Météo Paris', d:'meteofrance.com' },", "{ t:'French Revolution — Wikipedia', d:'en.wikipedia.org' }, { t:'Paris weather', d:'weather.com' },"),
  ("macr: ['macron', 'macron actualités', 'macron discours', 'macron âge'],", "macr: ['macron', 'macron news', 'macron speech', 'macron age'],"),
  ("rev:  ['révolution française', 'révolution industrielle', 'réveil matin'],", "rev:  ['revolution', 'french revolution', 'industrial revolution'],"),
  ("ins:  ['instagram', 'instagram connexion', 'insee'],", "ins:  ['instagram', 'instagram login', 'insta stories'],"),
  ("const SEARCHES = [ { label:'Révolution', sub:'recherche récente' } ];", "const SEARCHES = [ { label:'French Revolution', sub:'recent search' } ];"),
  ("Maman", "Mom"),
]

out = src
missing = []
for fr, en in PAIRS:
    if fr not in out:
        missing.append(fr)
    out = out.replace(fr, en)

# pour l'anglais, le parcours « rév » devient « ala »
dest = ROOT / 'en'
dest.mkdir(exist_ok=True)
(dest / 'index.html').write_text(out, encoding='utf-8')
man = json.loads((ROOT / 'v2' / 'manifest.webmanifest').read_text(encoding='utf-8'))
man['name'] = man['short_name'] = 'Bezoar EN'
(dest / 'manifest.webmanifest').write_text(json.dumps(man, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

# textes français restants (hors commentaires) : à traduire en ajoutant une paire
code = re.sub(r'/\*.*?\*/|<!--.*?-->', '', out, flags=re.S)
code = '\n'.join(l.split('//')[0] if '//' in l and 'http' not in l else l for l in code.split('\n'))
left = sorted(set(re.findall(r"['\">][^'\"<>\n]*[àâçéèêëîïôûùüœ][^'\"<>\n]*['\"<]", code)))
SKIP = ('Jaurès', 'Résistance', 'Hermès', 'Beaumarchais', 'Aligre', 'Sébastopol', 'Ménilmontant', 'Élysées', 'Opéra', 'Méricourt', 'Célestins', 'allée', 'NFD',
        'eéèêë', 'aàâä', 'uùûü', 'iîï', 'oôö', 'cç', 'Rép', 'ème', 'hermès', 'Déclinaisons')
left = [x for x in left if not any(k in x for k in SKIP)]
# les réponses françaises de l'IA restent dans le fichier mais ne servent pas en anglais (AI_ANSWERS_EN)
fr_ai = code[code.find('const AI_ANSWERS = ['):code.find('const AI_ANSWERS_EN')]
left = [x for x in left if x.strip('\'"<>') not in fr_ai]
print('en/index.html écrit.')
if missing:
    print(f'\n{len(missing)} texte(s) introuvable(s) dans la v2 (à mettre à jour dans PAIRS) :')
    for m in missing: print('  -', m[:110].replace('\n', ' '))
if left:
    print(f'\n{len(left)} texte(s) encore en français :')
    for x in left: print('  ·', x[:110])
sys.exit(1 if missing else 0)
