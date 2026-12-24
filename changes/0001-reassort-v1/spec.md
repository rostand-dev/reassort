# Spécification : application de réassort v1

Intention : [intent.md](intent.md) — résultats R1 (ajout d'un achat), R2 (baisse automatique), R3 (liste « à monter »), R4 (liste de courses et alerte), R5 (produits modifiables).
Faits et décisions : réponses et décisions des gestionnaires du 24/12/2026 (tâche RAS-4). Maquette jetable jointe à la tâche, hors dépôt.

## Comportement attendu
Chaque exigence a un numéro, un critère vérifiable et le résultat qu'elle sert.

| N° | Exigence | Critère vérifiable | Sert |
|---|---|---|---|
| E1 | Seuls les deux comptes gestionnaires accèdent à l'application. | Sans session valide, toute page renvoie vers la connexion ; aucun écran d'inscription n'existe. | Tous |
| E2 | Comptage par lieu (cave ou appartement) : la quantité saisie remplace la quantité calculée et retire la marque « à recompter ». | Après un comptage de 12, le stock du lieu vaut 12 ; le comptage est daté et signé du compte. | R2 |
| E3 | Photo d'un ticket papier lue par Claude Haiku 5.5 : lignes des produits suivis (produit + quantité en unités de stock) marquées « reconnu » ou « douteux », autres lignes « ignoré ». L'écran demande de cadrer le ticket sans numéro de carte bancaire ni de carte de fidélité. | Sur 10 tickets fictifs, au moins 9 lignes de produits suivis sur 10 sont correctes, et une ligne incertaine est toujours marquée « douteux ». | R1 |
| E4 | Rien n'entre en stock avant « Valider » ; chaque ligne est modifiable, supprimable, et une ligne peut être ajoutée à la main. | Abandonner l'écran ne change aucun stock ; valider ajoute exactement les quantités affichées à la cave. | R1 |
| E5 | Achat entièrement à la main, sans photo. | Un achat saisi sans photo ajoute ses quantités à la cave. | R1 |
| E6 | Un séjour = date d'arrivée, date de départ, nombre de voyageurs. Rien d'autre. | Le formulaire n'a aucun champ nom, téléphone, adresse ou code. | R2, R3 |
| E7 | Baisse automatique le jour du départ, selon F1, sur l'appartement seulement. | Le jour du départ après 8 h, `appart` a baissé de la consommation F1 ; `cave` est inchangée. | R2 |
| E8 | Liste « à monter » pour chaque séjour, selon F3 ; « Marquer comme monté » déplace les quantités de la cave vers l'appartement. | Les deux exemples ci-dessous donnent les quantités indiquées. | R3 |
| E9 | Liste de courses selon F2, avec une quantité à acheter couvrant 4 semaines. | Un produit dont le manque prévu est à 14 jours ou moins y figure ; il en sort après un achat validé ou un comptage suffisant. | R4 |
| E10 | Alerte par robot Telegram à 8 h, heure de Paris (Europe/Paris, été comme hiver), au seul gestionnaire désigné, si un produit est entré dans la liste depuis la veille ; rappel le lundi si la liste n'est pas vide. | Au plus un message par jour, envoyé à 8 h heure de Paris le 1er janvier comme le 1er juillet ; l'autre gestionnaire ne reçoit rien. | R4 |
| E11 | Les gestionnaires ajoutent, modifient ou archivent un produit : nom, unité, taille du paquet, `q`, règle F1, quantité en place. | Une modification change les calculs dès le calcul suivant, sans toucher au stock compté. | R5 |
| E12 | Historique des mouvements par produit (comptage, achat, baisse, monté, écart, correction). | Chaque changement de stock a une ligne datée avec son origine et son compte. | R2 |
| E13 | Sauvegarde quotidienne : copie cohérente de la base envoyée vers un stockage S3 hors du serveur. | Une copie datée du jour existe sur le stockage S3 ; une restauration complète a été essayée et réussie avant la mise en ligne. | Tous |

## Formules
Notation pour un produit p : `q(p)` consommation d'un séjour type, `en_place(p)`, `cave(p)`, `appart(p)`, `total(p) = cave(p) + appart(p)`. Séjour type décidé : `N_ref = 3` nuits, `V_ref = 4` voyageurs.

**F1 — consommation d'un séjour s** selon la règle du produit :
- « fixe » : `conso = q(p)` ;
- « nuits » : `conso = q(p) × nuits(s) / 3` ;
- « nuits et voyageurs » : `conso = q(p) × nuits(s) / 3 × voyageurs(s) / 4`.
Un produit « 1 tous les k séjours » a `q = 1/k`. Le stock garde les décimales ; l'écran arrondit à l'unité supérieure.
**Baisse** : le jour du départ, `appart(p) ← appart(p) − conso`. La cave n'est jamais touchée. Si le résultat est négatif : `appart(p) ← 0`, l'écart est noté dans l'historique et le produit est marqué « à recompter ».

**F2 — alerte à 2 semaines.** Chaque jour, `besoin14(p)` = somme des `conso` des séjours pas encore déduits dont l'arrivée est dans les 14 prochains jours (séjour en cours compris). Si moins de `S = ⌈3 × 14 / 30⌉ = 2` séjours sont saisis dans cette fenêtre, on ajoute des séjours types (`conso = q`) jusqu'à 2. Le produit entre dans la liste si `total(p) < besoin14(p)`. Quantité à acheter : `⌈2 × besoin14(p) − total(p)⌉`, arrondie au paquet supérieur (4 semaines).

**F3 — à monter pour un séjour s.**
- `appart_prévu(p) = max(0, appart(p) − somme des conso des séjours pas encore déduits dont le départ est au plus tard le jour d'arrivée de s)` ;
- `cible(p, s) = max(en_place(p), ⌈conso(p, s)⌉)` ;
- `à_monter(p, s) = max(0, cible − ⌈appart_prévu(p)⌉)`, plafonné par `cave(p)`.
Un flacon entamé compte comme présent. Si la cave ne suffit pas, la ligne affiche « manque n » en rouge et le produit entre aussitôt dans la liste de courses (et dans l'alerte du lendemain).

**Exemple 1 — cible arrondie** (pastilles lave-vaisselle : q = 9, règle « nuits », en place 9). Séjour de 7 nuits : `conso = 9 × 7/3 = 21`, cible `max(9, 21) = 21`. (Avec un séjour type de 6 nuits, on aurait 10,5 et une cible de 11 : voir vigilance 1.)

**Exemple 2 — deux séjours enchaînés le même jour**, mêmes pastilles. Le 1er janvier : cave 20, appartement 4. Séjour A du 5 au 9 janvier (4 nuits, `conso = 12`), séjour B du 9 au 16 janvier (7 nuits, `conso = 21`).
- F2 le 1er janvier : `besoin14 = 12 + 21 = 33` ; `total = 24 < 33` : liste de courses, à acheter `⌈66 − 24⌉ = 42`, soit 2 boîtes de 40.
- F3 pour A : `appart_prévu = 4`, cible `max(9, 12) = 12`, à monter `8`. Après « monté » : cave 12, appartement 12.
- F3 pour B (A part le jour où B arrive, donc A compte) : `appart_prévu = max(0, 12 − 12) = 0`, cible 21, à monter 21 plafonné à 12 : « manque 9 ». Après « monté » : cave 0, appartement 24 (12 + 12, A n'étant pas encore déduit).
- Le 9 janvier : baisse de A, appartement `24 − 12 = 12`. Le 16 janvier : baisse de B, `12 − 21 = −9`, donc appartement 0, écart 9 noté, produit « à recompter ». La cave reste à 0.

## Cas d'erreur
- **Ticket mal lu** : les lignes incertaines sont « douteuses » (fond orange) et doivent être confirmées ; toute ligne se corrige, s'ajoute ou se retire. Si la lecture échoue ou dépasse 30 s, l'écran passe en saisie à la main avec un message clair. Aucune quantité n'est ajoutée sans validation (E4).
- **Alerte non partie** : 3 essais espacés de 10 minutes. En cas d'échec, un bandeau rouge « Alerte non envoyée le … » reste en haut de l'application jusqu'au prochain envoi réussi. La liste de courses reste la référence dans l'application.
- **Séjour annulé ou modifié** : avant son départ, il sort des calculs (F2, F3) sans toucher au stock. Après la baisse, l'annulation crée un mouvement inverse sur l'appartement, visible dans l'historique.
- **Stock calculé négatif** : seul l'appartement peut le devenir (la cave ne baisse que par comptage ou « monté », plafonné). Il est ramené à 0, l'écart est noté et le produit passe « à recompter » en haut de l'écran de comptage, comme dans l'exemple 2.

## Écrans et parcours
Quatre écrans, une barre en bas (voir la maquette) : **Compter** (cave ou appartement, boutons − et +, quantité calculée en rappel, produits « à recompter » en tête) ; **Achat** (consigne de cadrage, photo → vérification → valider, ou saisie à la main) ; **À monter** (prochain séjour, cases à cocher, « Marquer comme monté ») ; **Courses** (produits, date de manque prévue, quantité à acheter, état de la dernière alerte). Plus **Séjours** (E6) et **Produits** (E11), depuis un menu.

## Données
- **Produit** : nom, catégorie, unité de stock, taille du paquet, `q`, règle F1, quantité en place, « à recompter », archivé. **Stock** par produit et lieu ; **Mouvement** (date, produit, lieu, quantité, origine, compte) ; **Séjour** (arrivée, départ, voyageurs, état) ; **Achat** (date, lignes validées) ; **Compte** (2, dont un « reçoit les alertes »).
- Valeurs de départ, toutes ajustables (E11). Format : `q` / en place.
  - **Nuits et voyageurs** : eau 4/4 ; essuie-tout 1/1 si le précédent est fini ; mini-confitures 4/4 ; mini-pâte à tartiner 4/4 ; mini-miel 2/2 ; thé-infusions 10/10 ; capsules de café 10/10 ; bâtonnets de sucre 10/10 ; mini-biscuits 8/8 ; papier toilette 4/4 (2 WC × 2) ; gel douche 2 ; shampoing 2 ; sacs poubelle 0,33 rouleau/1 rouleau.
  - **Fixe** : cadeau voyageur 4/4 (1 sachet de 3 mini-produits par chambre, emporté par le voyageur) ; mini-sacs poubelle chambre 4/4 ; éponges 2/2 ; savon sol 0,1 ; nettoyant vitres 0,25 ; vinaigre 0,25 ; spray salle de bain détartrant 0,25 ; spray multisurface 0,25 ; gel WC 0,25.
  - **Nuits** : pastilles lave-vaisselle 9 ; pastilles lave-linge 6 ; liquide vaisselle 0,5/1 si le précédent est fini ; liquide de rinçage 0,2 ; sel régénérant 0,2.
  - Pour une fourchette donnée (« 1 tous les 5 à 10 séjours »), la valeur de départ est la plus prudente : liquide de rinçage 1/5, gel WC 1/4, sacs poubelle 1 rouleau/3 séjours.
- Aucune donnée de voyageur, aucune photo conservée par l'application.

## Choix techniques et raisons
Prix vérifiés sur les sites officiels le 24/12/2026. Volumes supposés : environ 10 tickets et 30 alertes par mois au plus.

| Besoin | Choix | Raison | Option écartée |
|---|---|---|---|
| Application | Une seule application web Python/Django, pages rendues par le serveur, ajoutable à l'écran d'accueil | Comptes, sessions et écrans d'administration (E11) fournis d'office ; un seul déploiement Coolify | Interface séparée (React) + API : deux projets pour deux utilisateurs |
| Données | SQLite dans un volume persistant Coolify | Un fichier, aucun serveur de base à gérer | PostgreSQL : un service de plus pour un volume minime |
| Sauvegarde (E13) | Chaque jour, copie cohérente par la commande de sauvegarde intégrée de SQLite, envoyée vers un stockage S3 hors du serveur ; essai de restauration avant la mise en ligne | Le serveur efface chaque nuit les volumes des applications arrêtées : une copie hors serveur est indispensable | Copie dans le même volume : perdue avec lui |
| Tâche de 8 h | Tâche planifiée Coolify lancée chaque heure ; l'application n'agit qu'à 8 h, fuseau Europe/Paris | L'heure de Paris est respectée été comme hiver, quel que soit le fuseau du serveur | Planificateur dans l'application : se perd au redémarrage |
| Lecture du ticket | API Claude, modèle Claude Haiku 5.5, sortie structurée avec la liste des produits suivis | Lit l'image et fait la correspondance « PQ DBL 12R → papier toilette » en un appel. 0,10 $ par million de jetons en entrée, 0,50 $ en sortie ; estimation : moins de 0,001 $ par ticket. Pas d'offre gratuite : achat minimum de 5 $ de crédit ([tarifs](https://platform.claude.com/docs/en/about-claude/pricing), 24/12/2026). Validité du crédit non vérifiée. | Google Cloud Vision : 1 000 lectures gratuites par mois, puis 1,50 $ les 1 000 ([tarifs](https://cloud.google.com/vision/pricing), 24/12/2026), mais texte brut, correspondance à coder. Mistral OCR : 2 à 4 $ les 1 000 pages ([tarifs](https://docs.mistral.ai/inference/pricing), 24/12/2026). |
| Alerte | Robot Telegram | API gratuite pour écrire à ses utilisateurs ([FAQ](https://core.telegram.org/bots/faq), 24/12/2026) ; aucune démarche d'entreprise | WhatsApp, ci-dessous |

**WhatsApp, écarté pour la v1** ([Meta, tarifs](https://developers.facebook.com/docs/whatsapp/pricing) et [Meta, démarrage](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started), 24/12/2026) :
- **Ce qu'il exige** : un compte d'entreprise Meta, une application Meta, un numéro d'envoi vérifié et distinct du numéro qui reçoit, un modèle de message approuvé, l'accord du destinataire et un moyen de paiement.
- **Ce qu'il coûte** : chaque message délivré est payant. Le tarif France « utilitaire » n'a pas pu être vérifié, car la grille officielle ne s'affiche que de façon interactive. Un site tiers cite 0,0712 € par message, sans préciser la catégorie.

**Total des services externes** : environ 0,01 $ par mois pour les tickets, 0 € pour Telegram, plus 5 $ de crédit Claude payés une fois. Il faut y ajouter le stockage S3, dont le prix n'est pas vérifié (fournisseur non choisi, voir vigilance 4). Le serveur Coolify n'est pas compté.

## Sécurité et confidentialité
- Deux comptes créés par une commande d'administration, sans inscription publique ; mot de passe d'au moins 12 caractères, stocké haché ; session de 30 jours ; HTTPS fourni par Coolify.
- Un seul compte a la case « reçoit les alertes » ; l'identifiant Telegram du destinataire est enregistré dans l'application, jamais dans le dépôt.
- **Photo du ticket** : l'écran demande de cadrer sans numéro de carte bancaire ni de fidélité. La photo est gardée en fichier temporaire et supprimée dès la validation ou l'abandon, au plus tard 24 h après l'envoi (nettoyage par la tâche planifiée). Seules les lignes validées sont conservées. Chez le fournisseur de lecture, les données de l'API sont effacées sous 30 jours, sauf exceptions : conservation choisie par le client, contrôle des règles d'usage, obligation légale, retours envoyés ([Anthropic](https://privacy.claude.com/en/articles/7996866), consulté le 24/12/2026).
- Clés d'API, jeton du robot et accès au stockage S3 dans les variables d'environnement Coolify, jamais dans le dépôt (dépôt public). Tests uniquement avec des tickets fictifs.

## Points de vigilance à trancher
Points encore ouverts ; ma recommandation est en gras.
1. **Séjour type de 3 nuits** : vous avez décidé 3 nuits et 4 voyageurs. Mais l'intention parle de séjours de 5 à 7 nuits, et vos quantités ont été données « pour un séjour typique ». Avec 3 nuits, un séjour de 6 nuits compte le double (18 pastilles au lieu de 9). Votre exemple « 7 nuits, 10,5 pastilles » supposait 6 nuits. **Confirmer 6 nuits et 4 voyageurs, ou garder 3 nuits si vos quantités valent bien pour 3 nuits.**
2. **Valeurs prudentes dans les fourchettes** : liquide de rinçage 1 flacon pour 5 séjours, gel WC 1 pour 4, sacs poubelle 1 rouleau pour 3. **Garder ces valeurs**, puis les ajuster dans l'application.
3. **Gel douche et shampoing (2 par séjour)** : s'agit-il de flacons distincts des mini-flacons du cadeau ? **Les suivre comme produits distincts.**
4. **Stockage S3 pour la sauvegarde** : le fournisseur et son prix ne sont pas choisis ni vérifiés ; il doit tenir dans le budget de 10 € par mois. **Choisir un fournisseur européen facturé à l'usage** ; je vérifierai son prix avant le plan.
5. **Pile technique dans `CLAUDE.md`** : ce fichier ne change que par une PR humaine. **À faire par vous après la fusion.**

## Hors du périmètre
Reprend l'intention : linge, plusieurs appartements, factures par e-mail ou PDF, usage par l'équipe de ménage, achat en ligne, suivi des dépenses et des prix, lien avec un calendrier de réservations. En plus : WhatsApp, partage de la liste de courses, notifications à l'autre gestionnaire, mode hors ligne.
