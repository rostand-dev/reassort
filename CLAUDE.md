# Réassort : consignes pour les agents

Application de gestion de stock pour un appartement en location courte. Documents et interface en français, code en anglais.

## Avant de commencer
- Lis le dossier du changement dans `changes/` : `intent.md`, puis `spec.md`, puis `plan.md` s'ils existent.
- Pas de `spec.md` sans `intent.md` accepté. Pas de code sans `plan.md` accepté. « Accepté » veut dire fusionné sur `main`, ou approuvé par un humain dans la tâche.
- Si une information manque, demande. N'invente ni besoin, ni chiffre, ni résultat de test.

## Commande de vérification
- `python3 scripts/verifier.py` doit réussir avant chaque PR. Copie son résultat dans la PR.

## Git
- Une branche par tâche : `agent/<numéro-de-tâche>-<sujet>`. Une PR par branche, avec le modèle fourni.
- Ne pousse jamais sur `main`. Ne fusionne jamais une PR. Pas de `--force` ni de `--no-verify`.
- Un blocage est une réponse, pas un obstacle : ne le contourne pas, signale-le dans la tâche.

## Accès GitHub
Les agents agissent avec l'App GitHub du projet, jamais avec un compte personnel. Une fois par copie du dépôt :

```sh
git config credential.https://github.com.helper '!node scripts/jeton-github.mjs'
git config user.name 'reassort-agents[bot]'
git config user.email 'reassort-agents[bot]@users.noreply.github.com'
```

Pour `gh`, préfixe la commande : `GH_TOKEN="$(node scripts/jeton-github.mjs)" gh pr create`. N'affiche jamais le jeton ni la clé de l'App, et ne les écris dans aucun fichier.

## Interdits
- Ce dépôt est public. Aucun secret, code d'accès, adresse, nom de voyageur ni ticket de caisse réel, même dans un test.
- Ne modifie pas `.claude/`, `.github/`, `CLAUDE.md`, `scripts/verifier.py`, `scripts/jeton-github.mjs` ni `tests/test_garde.py` : ces fichiers changent seulement par une PR humaine.
- Ne modifie pas un test pour le faire passer.

## Technique
Choix et raisons : `changes/0001-reassort-v1/spec.md`.
- Python 3.13, Django 5.2 LTS, SQLite, pages rendues par le serveur. Pas de React ni d'autre cadre JavaScript.
- Dépendances : `python3 scripts/installer_uv.py` une fois, puis `~/.local/bin/uv add <paquet>` et `~/.local/bin/uv run python manage.py …`. `pyproject.toml` et `uv.lock` sont dans le dépôt. Pas de `pip`, il n'existe pas dans Paperclip.
- `manage.py` est à la racine : c'est lui qui active les contrôles de l'application dans `scripts/verifier.py`.
- Tests de l'application : dans chaque application Django. Le dossier `tests/` est réservé aux garde-fous.
- Les tests tournent sans secret et sans réseau : l'API Claude, Telegram et S3 y sont simulés.
- Une dépendance absente de `spec.md` ou de `plan.md` se demande avant de s'ajouter.

## Erreurs déjà commises
Ajouter ici, en une ligne, toute erreur faite deux fois.
