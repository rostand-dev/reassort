# Spécification : application de réassort v1

Intention : [intent.md](intent.md) — résultats R1 (ajout d'un achat), R2 (baisse automatique), R3 (liste « à monter »), R4 (liste de courses et alerte), R5 (produits modifiables).
Faits de départ : réponses des gestionnaires du 24/12/2026 (tâche RAS-4). Maquette jetable jointe à la tâche, hors dépôt.

## Comportement attendu
Chaque exigence a un numéro, un critère vérifiable et le résultat qu'elle sert.

| N° | Exigence | Critère vérifiable | Sert |
|---|---|---|---|
| E1 | Seuls les deux comptes gestionnaires accèdent à l'application. | Sans session valide, toute page renvoie vers la connexion ; aucun écran d'inscription n'existe. | Tous |
| E2 | Comptage par lieu (cave ou appartement) : la quantité saisie remplace la quantité calculée. | Après un comptage de 12, le stock du lieu vaut 12, quel que soit le calcul précédent ; le comptage est daté et signé du compte. | R2 |
| E3 | Photo d'un ticket papier : l'application propose les lignes reconnues (produit suivi + quantité en unités de stock) et marque « ignoré » les autres. | Sur un ticket de test fictif, chaque ligne apparaît avec l'état « reconnu », « douteux » ou « ignoré ». | R1 |
| E4 | Rien n'entre en stock avant « Valider » ; chaque ligne est modifiable, supprimable, et une ligne peut être ajoutée à la main. | Abandonner l'écran ne change aucun stock ; valider ajoute exactement les quantités affichées à la cave. | R1 |
| E5 | Achat entièrement à la main, sans photo. | Un achat saisi sans photo ajoute ses quantités à la cave. | R1 |
| E6 | Un séjour = date d'arrivée, date de départ, nombre de voyageurs. Rien d'autre. | Le formulaire n'a aucun champ nom, téléphone, adresse ou code. | R2, R3 |
| E7 | Baisse automatique au départ, selon la formule F1. | Le lendemain du départ, chaque stock a baissé de la consommation calculée par F1. | R2 |
| E8 | Liste « à monter » pour le prochain séjour, selon F3 ; « Marquer comme monté » déplace les quantités de la cave vers l'appartement. | Pour l'exemple chiffré ci-dessous, la liste affiche les quantités de F3 ; après « monté », cave et appartement sont mis à jour. | R3 |
| E9 | Liste de courses selon F2, avec la quantité à acheter. | Un produit dont le manque prévu est à 14 jours ou moins y figure ; il en sort après un achat validé ou un comptage suffisant. | R4 |
| E10 | Alerte chaque jour à 8 h au seul gestionnaire désigné, si un produit est entré dans la liste depuis la veille ; rappel le lundi si la liste n'est pas vide. | Au plus un message par jour ; l'autre gestionnaire ne reçoit rien. | R4 |
| E11 | Les gestionnaires ajoutent, modifient ou archivent un produit : nom, unité, taille du paquet, consommation par séjour type, règle (F1), quantité en place. | Une modification change les calculs dès le calcul suivant, sans toucher au stock compté. | R5 |
| E12 | Historique des mouvements par produit (comptage, achat, baisse, monté, correction). | Chaque changement de stock a une ligne datée avec son origine et son compte. | R2 |

## Formules
Notation pour un produit p : `q(p)` consommation d'un séjour type, `cave(p)`, `appart(p)`, `total(p) = cave(p) + appart(p)`. Séjour type : `N_ref = 6` nuits (milieu de 5 à 7) et `V_ref` voyageurs (à fournir, voir vigilance).

**F1 — consommation d'un séjour s** selon la règle du produit :
- « fixe » : `conso = q(p)` ;
- « nuits » : `conso = q(p) × nuits(s) / N_ref` ;
- « nuits et voyageurs » : `conso = q(p) × nuits(s) / N_ref × voyageurs(s) / V_ref`.
Les produits « 1 tous les k séjours » ont `q = 1/k` (ex. liquide vaisselle : 0,5). Le stock garde les décimales ; l'écran arrondit à l'unité supérieure.
La baisse se fait sur `appart(p)` ; si elle le rendrait négatif, `appart = 0` et le reste est retiré de la cave.

**F2 — alerte à 2 semaines.** Chaque jour, `besoin14(p)` = somme des `conso` des séjours pas encore déduits dont l'arrivée est dans les 14 prochains jours (y compris le séjour en cours). Si moins de `S = ⌈R × 14 / 30⌉` séjours sont saisis dans cette fenêtre, on ajoute des séjours types jusqu'à `S` (`R = 3` séjours par mois, haut de la fourchette). Le produit entre dans la liste si `total(p) < besoin14(p)`. Quantité à acheter : `⌈2 × besoin14(p) − total(p)⌉`, arrondie au paquet supérieur (couvre 4 semaines).

**F3 — à monter** pour le prochain séjour : `à_monter(p) = max(0, en_place(p) − ⌈appart(p)⌉)`, plafonné par `cave(p)`. Un flacon entamé compte comme présent (règle « on remplace seulement s'il est fini »). Si la cave ne suffit pas, la ligne affiche « manque n » en rouge et le produit entre aussitôt dans la liste de courses.

**Exemple chiffré** (pastilles lave-vaisselle : q = 9, règle « nuits », en place 9). Le 1er janvier : cave 12, appartement 2, total 14. Un séjour saisi le 9 janvier, 7 nuits : `conso = 9 × 7/6 = 10,5`. S = ⌈3 × 14/30⌉ = 2, donc un séjour type est ajouté : 9. `besoin14 = 19,5`. 14 < 19,5 : le produit entre dans la liste ; à acheter `⌈39 − 14⌉ = 25`, soit 1 boîte de 40. Le 9 janvier, à monter : `max(0, 9 − 2) = 7` (cave 12 → 5, appartement 9). Au départ le 16 : appartement `9 − 10,5` → 0 et cave `5 − 1,5 = 3,5`.

## Cas d'erreur
- **Ticket mal lu** : les lignes à faible confiance sont « douteuses » (fond orange) et doivent être confirmées ; toute ligne se corrige, s'ajoute ou se retire. Si la lecture échoue ou dépasse 30 s, l'écran passe en saisie à la main avec un message clair. Aucune quantité n'est ajoutée sans validation (E4).
- **Alerte non partie** : 3 essais espacés de 10 minutes. En cas d'échec, un bandeau rouge « Alerte non envoyée le … » s'affiche en haut de l'application jusqu'au prochain envoi réussi. La liste de courses reste la référence et se consulte toujours dans l'application.
- **Séjour annulé ou modifié** : avant le départ, il sort des calculs (F2, F3) sans toucher au stock. Après la baisse, l'annulation crée un mouvement inverse visible dans l'historique.
- **Stock calculé négatif** : il est ramené à 0, la quantité manquante est notée dans l'historique et le produit passe « à recompter » en haut de l'écran de comptage, avec le lieu concerné.

## Écrans et parcours
Quatre écrans, une barre en bas (voir la maquette) : **Compter** (choix cave/appartement, boutons − et +, quantité calculée en rappel) ; **Achat** (photo → vérification → valider, ou saisie à la main) ; **À monter** (prochain séjour, cases à cocher, « Marquer comme monté ») ; **Courses** (produits, date de manque prévue, quantité à acheter, état de la dernière alerte). Plus : **Séjours** (liste et formulaire E6) et **Produits** (E11), accessibles depuis un menu.

## Données
- **Produit** : nom, catégorie, unité de stock, taille du paquet acheté, q, règle F1, quantité en place, archivé ou non. L'unité dépend du produit (réponse « ça dépend du produit »).
- **Stock** par produit et par lieu ; **Mouvement** (date, produit, lieu, quantité, origine, compte) ; **Séjour** (arrivée, départ, voyageurs, état) ; **Achat** (date, lignes validées) ; **Compte** (2, dont un « reçoit les alertes »).
- Valeurs de départ (consommation par séjour type / quantité en place), données par les gestionnaires : eau 4/4 ; essuie-tout 1/1 si le précédent est fini ; mini-confitures 4/4 ; mini-pâte à tartiner 4/4 ; mini-miel 2/2 ; thé-infusions 10/10 ; capsules de café 10/10 ; bâtonnets de sucre 10/10 ; mini-biscuits 6/8 ; mini-sacs poubelle chambre 4/4 (4 chambres) ; papier toilette 4/4 (2 WC × 2) ; gel douche 2 ; shampoing 2 ; cadeau voyageur ?/4 (1 par chambre, acheté tout fait) ; pastilles lave-vaisselle 9 ; liquide vaisselle 0,5/1 si fini ; éponges 2/2 ; sel régénérant 0,2 ; savon sol 0,1 ; vinaigre 0,25 ; spray salle de bain détartrant 0,25 ; spray multisurface 0,25 ; pastilles lave-linge 6. Les écarts et manques sont listés dans les points de vigilance.
- Aucune donnée de voyageur, aucune photo conservée.

## Choix techniques et raisons
Vérifié sur les sites officiels le 24/12/2026. Volumes supposés : environ 10 tickets et 30 alertes par mois au plus.

| Besoin | Choix | Raison | Option écartée |
|---|---|---|---|
| Application | Une seule application web Python/Django, pages rendues par le serveur, ajoutable à l'écran d'accueil du téléphone | Comptes, mots de passe, sessions et écrans d'administration (E11) fournis d'office ; un seul déploiement | Interface séparée (React) + API : deux projets pour deux utilisateurs |
| Données | SQLite dans un volume persistant Coolify, copie quotidienne | Un fichier, aucun serveur de base à gérer | PostgreSQL : un service de plus pour un volume minime |
| Tâche de 8 h | Tâche planifiée Coolify qui lance une commande de l'application | Rien à ajouter au code pour l'horloge | Planificateur dans l'application : se perd au redémarrage |
| Lecture du ticket | API Claude, modèle Claude Haiku 5.5, sortie structurée avec la liste des produits suivis | Lit l'image et fait la correspondance « PQ DBL 12R → papier toilette » en un appel. Prix officiel : 0,10 $ par million de jetons en entrée, 0,50 $ en sortie. Estimation : environ 2 000 jetons d'image et 500 en sortie, soit moins de 0,001 $ par ticket. Pas d'offre gratuite : achat minimum de 5 $ de crédit ([tarifs](https://platform.claude.com/docs/en/about-claude/pricing), 24/12/2026). Durée de validité du crédit non vérifiée. | Google Cloud Vision : 1 000 lectures gratuites par mois puis 1,50 $ les 1 000 ([tarifs](https://cloud.google.com/vision/pricing), 24/12/2026), mais rend du texte brut : la correspondance avec les produits serait à coder. Mistral OCR : 2 à 4 $ les 1 000 pages ([tarifs](https://docs.mistral.ai/inference/pricing), 24/12/2026), même limite. |
| Alerte | Robot Telegram | API gratuite pour écrire à ses utilisateurs ([FAQ](https://core.telegram.org/bots/faq), 24/12/2026) ; aucune démarche d'entreprise | WhatsApp, voir ci-dessous |

**WhatsApp (préférence de l'intention)** — exigences d'après [Meta, tarifs](https://developers.facebook.com/docs/whatsapp/pricing) et [Meta, démarrage](https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started), consultés le 24/12/2026 : compte d'entreprise Meta, application Meta, numéro d'envoi vérifié par SMS ou appel, distinct du numéro qui reçoit ; modèle de message approuvé par Meta ; accord écrit (opt-in) du destinataire ; moyen de paiement enregistré. Facturation par message délivré, selon la catégorie (« utilitaire » ici) et le pays. **Le tarif France « utilitaire » n'a pas pu être vérifié** : la grille officielle s'affiche seulement de façon interactive ([page Meta](https://whatsappbusiness.com/fr/products/platform-pricing/)). Un site tiers cite 0,0712 € par message (oct. 2026) sans préciser la catégorie ; non confirmé. Même à ce prix, 30 alertes coûteraient environ 2 € par mois. Le coût d'un second numéro de téléphone n'est pas vérifié.

**Total des services externes** : environ 0,01 $ par mois pour les tickets et 0 € pour Telegram, plus 5 $ de crédit Claude payés une fois. C'est sous 10 € par mois. Le serveur Coolify n'est pas compté (coût non communiqué).

## Sécurité et confidentialité
- Deux comptes créés par une commande d'administration, sans inscription publique ; mot de passe d'au moins 12 caractères, stocké haché ; session de 30 jours ; HTTPS fourni par Coolify.
- Un seul compte a la case « reçoit les alertes » ; l'identifiant Telegram du destinataire est enregistré dans l'application, jamais dans le dépôt.
- La photo du ticket est envoyée pour lecture, gardée seulement en fichier temporaire, et supprimée dès la validation ou l'abandon, et au plus tard 24 h après l'envoi (nettoyage par la tâche de 8 h). Seules les lignes validées sont conservées. Les conditions de conservation des images chez le fournisseur de lecture n'ont pas été vérifiées.
- Clés d'API et jeton du robot dans les variables d'environnement Coolify, jamais dans le dépôt (dépôt public). Tests uniquement avec des tickets fictifs.

## Points de vigilance à trancher
Chaque point vous appartient ; ma recommandation est en gras.
1. **Canal d'alerte** : Telegram (gratuit, simple) ou WhatsApp (préféré dans l'intention, démarches Meta, numéro dédié, prix France non vérifié). **Telegram en v1, WhatsApp plus tard si besoin.**
2. **Lecture du ticket** : Claude Haiku 5.5 (5 $ à avancer une fois) ou Google Vision (gratuit, mais correspondance à coder, moins fiable sur les abréviations). **Claude Haiku 5.5.**
3. **Voyageurs de référence `V_ref`** et règle par produit : vous avez répondu que la consommation dépend des nuits et des voyageurs. **Me donner `V_ref`. Règle « fixe » pour cadeau, mini-sacs et éponges ; « nuits et voyageurs » pour le reste.**
4. **Rythme supposé `R`** quand les séjours ne sont pas saisis 14 jours à l'avance : **3 séjours par mois** (prudent) ou 2,5 (moyenne).
5. **Quantité à acheter** : **couvrir 4 semaines** ou seulement 2.
6. **Produits d'entretien** : vous avez coché liquide de rinçage, nettoyant vitres et gel WC sans donner leur consommation, et donné une consommation pour pastilles lave-linge, spray détartrant et spray multisurface sans les cocher. **Suivre l'ensemble ; me donner la consommation des trois premiers.** Les pastilles lave-linge restent-elles dans la v1, le linge étant hors v1 ?
7. **Mini-biscuits** : 6 consommés mais 8 mis en place. **Garder 6 en consommation et 8 en place.**
8. **Cadeau voyageur** : consommation par séjour non donnée (4 en place). **4 par séjour.** Les mini-flacons du cadeau sont-ils distincts du gel douche et du shampoing comptés à 2 ?
9. **Sacs poubelle** : unité de stock. **Compter en rouleaux**, consommation à fournir.
10. **Sauvegarde hors serveur** de la base : **oui, une copie chiffrée par semaine**, destination à choisir.
11. **Ajout de la pile technique dans `CLAUDE.md`** : ce fichier ne change que par une PR humaine. **À faire par vous après fusion.**

## Hors du périmètre
Reprend l'intention : linge, plusieurs appartements, factures par e-mail ou PDF, usage par l'équipe de ménage, achat en ligne, suivi des dépenses et des prix, lien avec un calendrier de réservations. En plus : partage de la liste de courses, notifications à l'autre gestionnaire, mode hors ligne.
