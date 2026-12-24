# Spécification : application de réassort v1

Intention : [intent.md](intent.md) — résultats R1 (ajout d'un achat), R2 (baisse automatique), R3 (liste « à monter »), R4 (liste de courses et alerte), R5 (produits modifiables).
Faits et décisions : réponses et relectures des gestionnaires du 24/12/2026 (tâche RAS-4). Maquette jetable jointe à la tâche, hors dépôt.

## Comportement attendu
**Dotation d'accueil.** Les consommables mis dans l'appartement sont une dotation prévue pour les 3 premières nuits environ. Elle ne dépend ni de la durée du séjour, ni du nombre de voyageurs ; ensuite, le voyageur achète lui-même.
**Manque** (mesure du succès de l'intention) : un produit absent de la dotation à l'arrivée d'un voyageur. Un voyageur qui a fini sa dotation pendant son séjour n'est pas un manque.

Deux sortes de photos, à ne jamais confondre : la **photo du ticket** (supprimée, E3 et sécurité) et la **photo du produit** (conservée, E14).

| N° | Exigence | Critère vérifiable | Sert |
|---|---|---|---|
| E1 | Seuls les deux comptes gestionnaires accèdent à l'application. | Sans session valide, toute page et toute photo de produit renvoient vers la connexion ; aucun écran d'inscription n'existe. | Tous |
| E2 | Comptage par lieu (cave ou appartement) : la quantité saisie remplace la quantité calculée et retire la marque « à recompter ». | Après un comptage de 12, le stock du lieu vaut 12 ; le comptage est daté et signé du compte. | R2 |
| E3 | Photo du ticket papier lue par Claude Haiku 5.5 : lignes des produits suivis (produit + quantité en unités de stock) marquées « reconnu » ou « douteux », autres lignes « ignoré ». L'écran demande de cadrer le ticket sans numéro de carte bancaire ni de carte de fidélité. | Sur 10 tickets fictifs, au moins 9 lignes de produits suivis sur 10 sont correctes, et une ligne incertaine est toujours marquée « douteux ». | R1 |
| E4 | Rien n'entre en stock avant « Valider » ; chaque ligne est modifiable, supprimable, et une ligne peut être ajoutée à la main. | Abandonner l'écran ne change aucun stock ; valider ajoute exactement les quantités affichées à la cave. | R1 |
| E5 | Achat entièrement à la main, sans photo. | Un achat saisi sans photo ajoute ses quantités à la cave. | R1 |
| E6 | Un séjour = une date d'arrivée et une date de départ. Rien d'autre. | Le formulaire n'a que ces deux champs. | R2, R3 |
| E7 | Baisse automatique le jour du départ, selon F1, sur l'appartement seulement. | Le jour du départ après 8 h, `appart` a baissé de `q` ; `cave` est inchangée. | R2 |
| E8 | Liste « à monter » pour chaque séjour, selon F3 ; « Marquer comme monté » déplace les quantités de la cave vers l'appartement. | L'exemple ci-dessous donne 5 pour A et 9 pour B. | R3 |
| E9 | Liste de courses selon F2, avec une quantité à acheter couvrant 4 semaines. | Dans l'exemple, le produit entre dans la liste le 9 janvier avec « acheter 21, soit 1 boîte » ; il en sort après un achat validé ou un comptage suffisant. | R4 |
| E10 | Alerte par robot Telegram au seul gestionnaire désigné, si un produit est entré dans la liste depuis le dernier envoi ; rappel le lundi si la liste n'est pas vide. Elle part au premier passage à partir de 8 h, heure de Paris (Europe/Paris, été comme hiver), si aucun envoi n'a réussi ce jour-là. | Au plus un envoi réussi par jour, jamais avant 8 h heure de Paris, le 1er janvier comme le 1er juillet ; l'autre gestionnaire ne reçoit rien. | R4 |
| E11 | Les gestionnaires ajoutent, modifient ou archivent un produit : nom, unité, taille du paquet, `q`, quantité en place, photo du produit. | Une modification change les calculs dès le calcul suivant, sans toucher au stock compté. | R5 |
| E12 | Historique des mouvements par produit (comptage, achat, baisse, monté, écart, correction). | Chaque changement de stock a une ligne datée avec son origine et son compte. | R2 |
| E13 | Sauvegarde quotidienne : copie cohérente de la base et des photos de produits, envoyée vers un stockage S3 hors du serveur. | Une copie datée du jour existe sur le stockage S3 ; une restauration complète (base + photos) a été essayée et réussie avant la mise en ligne. | Tous |
| E14 | Chaque produit peut avoir une photo du produit, prise directement avec l'appareil photo du téléphone, affichée dans Compter, À monter et Courses, et remplaçable ou supprimable. | La photo enregistrée est réduite (au plus 800 px de côté) et ne contient plus de données de localisation ; la remplacer ou la supprimer efface l'ancien fichier. | R5 |

## Formules
Notation pour un produit p : `q(p)` consommation par séjour, `en_place(p)` quantité de la dotation (au moins `⌈q(p)⌉`), `cave(p)`, `appart(p)`, `total(p) = cave(p) + appart(p)`.

**F1 — baisse.** Une seule règle : chaque séjour consomme `q(p)`, quelle que soit sa durée. Un produit qui dure plusieurs séjours a une fraction (`1/k`, ex. 0,2 ; 0,25 ; 0,33). Le stock garde les décimales ; l'écran arrondit à l'unité supérieure.
Le jour du départ, `appart(p) ← appart(p) − q(p)`. La cave n'est jamais touchée. Si le résultat est négatif : `appart(p) ← 0`, l'écart est noté dans l'historique et le produit est marqué « à recompter ».

**F2 — alerte à 2 semaines.** Chaque jour, `besoin14(p) = q(p) × n`, où `n` est le nombre de séjours pas encore déduits dont l'arrivée est dans les 14 prochains jours (séjour en cours compris), porté à au moins `S = ⌈3 × 14 / 30⌉ = 2` (rythme de 3 séjours par mois). Le produit entre dans la liste si `total(p) < besoin14(p)`. Quantité à acheter : `⌈2 × besoin14(p) − total(p)⌉`, arrondie au paquet supérieur (4 semaines).

**F3 — à monter pour un séjour s.**
- `appart_prévu(p) = max(0, appart(p) − q(p) × nombre de séjours pas encore déduits dont le départ est au plus tard le jour d'arrivée de s)` ;
- `à_monter(p, s) = max(0, en_place(p) − ⌈appart_prévu(p)⌉)`, plafonné par `cave(p)`.
Un flacon entamé compte comme présent. Si la cave ne suffit pas, la ligne affiche « manque n » en rouge et le produit entre aussitôt dans la liste de courses.

**Exemple** (pastilles lave-vaisselle : q = 9, en place 9, boîte de 40). Le 1er janvier : cave 20, appartement 4. Séjour A du 5 au 9 janvier, séjour B du 9 au 16 janvier.
- 1er janvier : besoin 2 × 9 = 18 pour un total de 24 : pas d'achat.
- Pour A : `appart_prévu = 4`, monter `9 − 4 = 5` (cave 15, appartement 9).
- Pour B : A part le jour où B arrive, donc `appart_prévu = max(0, 9 − 9) = 0`, monter 9 (cave 6, appartement 18).
- 9 janvier, après la baisse de A : appartement 9, cave 6. Total 15 pour un besoin de 18 (B en cours + 1 séjour supposé) : le produit entre dans la liste, à acheter `⌈36 − 15⌉ = 21`, soit 1 boîte.
- 16 janvier, après la baisse de B : appartement 0, cave 6.

## Cas d'erreur
- **Ticket mal lu** : les lignes incertaines sont « douteuses » (fond orange) et doivent être confirmées ; toute ligne se corrige, s'ajoute ou se retire. Si la lecture échoue ou dépasse 30 s, l'écran passe en saisie à la main avec un message clair. Aucune quantité n'est ajoutée sans validation (E4).
- **Alerte non partie** : chaque passage horaire suivant réessaie jusqu'à un envoi réussi dans la journée. Dès le premier échec, un bandeau rouge « Alerte non envoyée le … » reste en haut de l'application jusqu'au prochain envoi réussi. La liste de courses reste la référence dans l'application.
- **Séjour annulé ou modifié** : avant son départ, il sort des calculs (F2, F3) sans toucher au stock. Après la baisse, l'annulation crée un mouvement inverse sur l'appartement, visible dans l'historique.
- **Stock calculé négatif** : seul l'appartement peut le devenir. Il est ramené à 0, l'écart est noté et le produit passe « à recompter » en haut de l'écran de comptage.

## Écrans et parcours
Quatre écrans, une barre en bas (voir la maquette), chacun avec la photo du produit en vignette quand elle existe : **Compter** (cave ou appartement, boutons − et +, quantité calculée en rappel, produits « à recompter » en tête) ; **Achat** (consigne de cadrage, photo du ticket → vérification → valider, ou saisie à la main) ; **À monter** (prochain séjour, cases à cocher, « Marquer comme monté ») ; **Courses** (produits, date de manque prévue, quantité à acheter, état de la dernière alerte). Plus **Séjours** (E6) et **Produits** (E11, prise de la photo du produit), depuis un menu.

## Données
- **Produit** : nom, catégorie, unité de stock, taille du paquet, `q`, quantité en place, « remplacé seulement s'il est fini », « à recompter », photo du produit (fichier réduit, sans localisation), archivé. **Stock** par produit et lieu ; **Mouvement** (date, produit, lieu, quantité, origine, compte) ; **Séjour** (arrivée, départ, état) ; **Achat** (date, lignes validées) ; **Compte** (2, dont un « reçoit les alertes »).
- Valeurs de départ, toutes ajustables (E11). Format : `q` / en place.
  - **Accueil (dotation)** : eau 4/4 ; essuie-tout 1/1, remplacé seulement s'il est fini ; mini-confitures 4/4 ; mini-pâte à tartiner 4/4 ; mini-miel 2/2 ; thé-infusions 10/10 ; capsules de café 10/10 ; bâtonnets de sucre 10/10 ; mini-biscuits 8/8 ; papier toilette 6/6 (1 par jour et par WC, 2 WC) ; gel douche 2/2 et shampoing 2/2 (distincts du cadeau) ; cadeau voyageur 4/4 (1 sachet de 3 mini-produits par chambre, emporté) ; mini-sacs poubelle chambre 4/4 ; sacs poubelle 0,33/1 rouleau.
  - **Entretien** : pastilles lave-vaisselle 9/9 ; pastilles lave-linge 6/6 ; éponges 2/2 ; liquide vaisselle 0,5/1, remplacé seulement s'il est fini ; liquide de rinçage 0,2/1 ; sel régénérant 0,2/1 ; savon sol 0,1/1 ; nettoyant vitres 0,25/1 ; vinaigre 0,25/1 ; spray salle de bain détartrant 0,25/1 ; spray multisurface 0,25/1 ; gel WC 0,25/1.
  - Pour une fourchette (« 1 tous les 5 à 10 séjours »), la valeur prudente est gardée : liquide de rinçage 1/5, gel WC 1/4, sacs poubelle 1 rouleau/3 séjours.
- Aucune donnée de voyageur. Aucune photo de ticket conservée. Aucune photo réelle (ticket ou produit) dans le dépôt.

## Choix techniques et raisons
Prix vérifiés sur les sites officiels le 24/12/2026. Volumes supposés : environ 10 tickets et 30 alertes par mois au plus.

| Besoin | Choix | Raison | Option écartée |
|---|---|---|---|
| Application | Une seule application web Python/Django, pages rendues par le serveur, ajoutable à l'écran d'accueil ; prise de photo par le champ fichier « appareil photo » du navigateur | Comptes, sessions et écrans d'administration (E11) fournis d'office ; un seul déploiement Coolify | Interface séparée (React) + API : deux projets pour deux utilisateurs |
| Données | SQLite et dossier des photos de produits dans un volume persistant Coolify | Un fichier et un dossier, aucun serveur de base à gérer | PostgreSQL : un service de plus pour un volume minime |
| Sauvegarde (E13) | Chaque jour, copie cohérente par la commande de sauvegarde intégrée de SQLite, plus les photos de produits, envoyée vers le stockage S3 déjà configuré dans Coolify s'il existe ; essai de restauration avant la mise en ligne | Le serveur efface chaque nuit les volumes des applications arrêtées : une copie hors serveur est indispensable | Copie dans le même volume : perdue avec lui |
| Tâche planifiée | Tâche Coolify lancée chaque heure : baisses, calcul de la liste, alerte au premier passage à partir de 8 h (Europe/Paris), nettoyage des photos de tickets | L'heure de Paris est respectée été comme hiver, et un passage manqué est rattrapé au suivant | Planificateur dans l'application : se perd au redémarrage |
| Lecture du ticket | API Claude, modèle Claude Haiku 5.5, sortie structurée avec la liste des produits suivis | Lit l'image et fait la correspondance « PQ DBL 12R → papier toilette » en un appel. Prix : 0,10 $ par million de jetons en entrée, 0,50 $ en sortie ; estimation : moins de 0,001 $ par ticket. Pas d'offre gratuite : achat minimum de 5 $ de crédit ([tarifs](https://platform.claude.com/docs/en/about-claude/pricing), 24/12/2026). Validité du crédit non vérifiée. | Google Cloud Vision : 1 000 lectures gratuites par mois puis 1,50 $ les 1 000 ([tarifs](https://cloud.google.com/vision/pricing), 24/12/2026), mais texte brut, correspondance à coder. Mistral OCR : 2 à 4 $ les 1 000 pages ([tarifs](https://docs.mistral.ai/inference/pricing), 24/12/2026). |
| Alerte | Robot Telegram | API gratuite pour écrire à ses utilisateurs ([FAQ](https://core.telegram.org/bots/faq), 24/12/2026) ; aucune démarche d'entreprise | WhatsApp, ci-dessous |

**WhatsApp, écarté pour la v1** ([Meta, tarifs](https://developers.facebook.com/docs/whatsapp/pricing) et [Meta, démarrage](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started), 24/12/2026).
- Ce qu'il exige : un compte d'entreprise Meta, une application Meta, un numéro d'envoi vérifié et distinct du numéro qui reçoit, un modèle de message approuvé, l'accord du destinataire et un moyen de paiement.
- Ce qu'il coûte : chaque message délivré est payant. Le tarif France « utilitaire » n'a pas pu être vérifié, car la grille officielle ne s'affiche que de façon interactive. Un site tiers cite 0,0712 € par message, sans préciser la catégorie.

**Total des services externes** : environ 0,01 $ par mois pour les tickets et 0 € pour Telegram, plus 5 $ de crédit Claude payés une fois. Le stockage S3 n'est pas compris : son prix reste à confirmer (vigilance 1). Le serveur Coolify n'est pas compté.

## Sécurité et confidentialité
- Deux comptes créés par une commande d'administration, sans inscription publique ; mot de passe d'au moins 12 caractères, stocké haché ; session de 30 jours ; HTTPS fourni par Coolify.
- Un seul compte a la case « reçoit les alertes » ; l'identifiant Telegram du destinataire est enregistré dans l'application, jamais dans le dépôt.
- **Photo du ticket** : l'écran demande de cadrer sans numéro de carte bancaire ni de fidélité. La photo est gardée en fichier temporaire, hors sauvegarde. Elle est supprimée dès la validation ou l'abandon, et au plus tard 24 h après l'envoi (nettoyage par la tâche planifiée). Seules les lignes validées sont conservées. Chez le fournisseur de lecture, les données de l'API sont effacées sous 30 jours, sauf exceptions : conservation choisie par le client, contrôle des règles d'usage, obligation légale, retours envoyés ([Anthropic](https://privacy.claude.com/en/articles/7996866), consulté le 24/12/2026).
- **Photo du produit** : réduite et débarrassée de ses données de localisation avant l'enregistrement. Elle est servie seulement après connexion, jamais par une adresse publique, et fait partie de la sauvegarde. Elle n'est envoyée à aucun service externe.
- Clés d'API, jeton du robot et accès au stockage S3 dans les variables d'environnement Coolify, jamais dans le dépôt (dépôt public). Tests uniquement avec des tickets et des photos fictifs.

## Points de vigilance à trancher
1. **Prix du stockage S3** : à confirmer avant la mise en ligne, avec le stockage déjà configuré dans Coolify s'il existe, sinon avec le fournisseur que vous choisirez. Il doit tenir dans le budget de 10 € par mois. **Recommandation : je vérifie ce prix au début du plan, avant tout code.**

## Hors du périmètre
Reprend l'intention : linge, plusieurs appartements, factures par e-mail ou PDF, usage par l'équipe de ménage, achat en ligne, suivi des dépenses et des prix, lien avec un calendrier de réservations. En plus : WhatsApp, nombre de voyageurs, consommation selon la durée du séjour, partage de la liste de courses, notifications à l'autre gestionnaire, mode hors ligne.
