# Intention : application de réassort pour l'appartement en location courte

## Problème
Aujourd'hui, le stock est géré « principalement de mémoire ». Une note sur téléphone, des photos des articles et des vidéos des tickets de caisse ont été essayées, « sans trop de succès ».
Le stock se trouve à deux endroits : la **cave** (réserve) et l'**appartement** (ce qui est à disposition des voyageurs).
L'appartement accueille 2 à 3 séjours par mois, de 5 à 7 nuits en moyenne.
Dernier manque, il y a environ 2 semaines : les **pastilles de lave-vaisselle**. C'est le voyageur qui l'a signalé en arrivant. Conséquence : un achat en urgence et un déplacement imprévu à l'appartement.

## Utilisateurs
- **Les deux gestionnaires** : comptent le stock (cave et appartement) sur leur **téléphone**. L'un des deux fait les achats et reçoit les alertes. La cave est comptée idéalement une fois par semaine.
- **L'équipe de ménage** : met les produits en place entre deux voyageurs (par exemple 2 rouleaux de papier toilette par WC), à partir de ce qui a été monté de la cave. Elle ne compte pas et n'utilise pas l'application.

## Produits concernés
- **Consommables** : eau en bouteille, essuie-tout, mini-confitures, mini-pots de pâte à tartiner, mini-pots de miel, thé et infusions, capsules de café, sucre, mini-biscuits, sacs poubelle, mini-sacs poubelle chambre, papier toilette, cadeau voyageur.
- **Entretien** : liquide vaisselle, éponges, sel et liquide de rinçage lave-vaisselle, pastilles lave-vaisselle, et autres produits d'entretien (nettoyant vitres, vinaigre, gel WC, nettoyant sols…).
- **Accueil** : gel douche, shampoing.
- Le **linge** n'est pas concerné.

## Résultat attendu
1. **Ajout d'un achat** : le gestionnaire qui achète prend en photo le ticket de caisse papier. L'application reconnaît les produits du réassort et ignore les autres. Après vérification, les quantités sont ajoutées au **stock de la cave**. Un achat peut toujours être ajouté à la main si le ticket est mal lu.
2. **Baisse automatique** : après chaque séjour (dates saisies à la main), le stock baisse selon la consommation estimée par séjour pour chaque produit. Un comptage corrige l'écart.
3. **Avant chaque séjour**, l'application montre ce qu'il faut monter de la cave à l'appartement.
4. **Liste de courses**, qui fait référence : elle contient tout produit dont le **stock total (cave + appartement)** va manquer dans moins de 2 semaines. Une alerte prévient le gestionnaire qui achète, et lui seul.
5. Les gestionnaires peuvent modifier la liste des produits suivis et leur consommation par séjour.

## Dans la version 1
- Un seul appartement, deux lieux de stock (cave, appartement).
- La photo du ticket papier, avec vérification avant ajout, et l'ajout à la main.
- Le comptage manuel par les deux gestionnaires.
- La baisse automatique après chaque séjour, la liste « à monter » avant chaque séjour.
- La liste de courses et une alerte à 2 semaines : par WhatsApp de préférence, un autre canal est accepté si WhatsApp est trop lourd à mettre en place.

## Hors de la version 1
- Le linge ; plusieurs appartements.
- Les factures reçues par e-mail ou en PDF.
- L'utilisation par l'équipe de ménage.
- L'achat en ligne automatique ; le suivi des dépenses et des prix.
- Le lien automatique avec un calendrier de réservations.

## Contraintes
- **Budget** : 10 € par mois au maximum pour les services externes.
- **Données** : la photo du ticket est supprimée après validation. Aucune information sur les voyageurs, aucun code d'accès.
- **Appareil** : téléphone.
- **Délai d'alerte** : au moins 2 semaines avant le manque, pour avoir le temps d'aller en magasin.
- **Hébergement et date de livraison** : non précisés.

## Mesure du succès
- **Mesure** : nombre de manques par mois (produit signalé manquant par un voyageur ou acheté en urgence).
- **Valeur actuelle** : relevée à partir du 23 décembre 2026 par les gestionnaires, qui notent chaque manque. Dernier manque connu : les pastilles de lave-vaisselle, début décembre 2026.
- **Cible** : 0 manque par mois après 2 mois d'utilisation.

## Hypothèses et questions ouvertes
À préciser dans la spécification :
- les magasins habituels ;
- les quantités de départ (premier comptage cave et appartement) ;
- le contenu du cadeau voyageur ;
- la liste exacte des produits d'entretien.
