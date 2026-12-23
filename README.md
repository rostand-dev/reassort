# Réassort

Application de gestion de stock pour un appartement en location courte : savoir ce qu'il reste, ce qu'il faut monter de la cave et ce qu'il faut acheter, avant qu'un voyageur ne manque de quelque chose.

Le produit est construit par des agents, étape par étape, selon le [playbook AI-native SDLC d'Anthropic](https://claude.com/fr/resources/articles/the-ai-native-sdlc-playbook). Un humain accepte chaque passage.

## Suivre un changement

Chaque changement a son dossier dans [`changes/`](changes/README.md) :

| Fichier | Question à laquelle il répond | Accepté par |
| --- | --- | --- |
| `intent.md` | Quel problème, et comment savoir qu'il est résolu ? | Fusion de la PR de cadrage |
| `spec.md` | Que fait l'application, précisément ? | Fusion de la PR de cadrage |
| `plan.md` | Dans quel ordre, avec quels risques et quelles preuves ? | Accord avant le premier code |

## Vérifier

```sh
python3 scripts/verifier.py
```

La même commande tourne sur chaque PR.
