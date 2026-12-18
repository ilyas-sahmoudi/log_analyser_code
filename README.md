# Log Analyser

## Description du projet

Ce projet permet d’analyser les fichiers de logs SSH pour repérer les tentatives de connexion sur un serveur. Il lit les fichiers `auth.log`, extrait les informations importantes et affiche un petit tableau de bord avec les résultats clés.

L’objectif est de savoir :
- combien de connexions ont échoué,
- d’où viennent les attaques,
- quels utilisateurs ont été ciblés,
- et dans quel pays les tentatives viennent le plus souvent.

## Architecture du projet

Le projet est divisé en 3 étapes (pipeline) :
1. **Ingestion** (`ingestion/raw.py`) : lit les fichiers de logs (y compris les `.gz`).
2. **Process** (`process/`) : extrait les événements (échecs, succès), géolocalise les IP et calcule les statistiques.
3. **Serving** (`serving/dashboard.py`) : affiche le tableau de bord dans le terminal et le sauvegarde.

## Ce que fait le programme

Le programme :
- lit les fichiers de logs,
- détecte les échecs et les succès de connexion,
- repère les identifiants invalides,
- récupère le pays à partir de l’adresse IP,
- compte les résultats par pays et par utilisateur,
- affiche les statistiques dans le terminal.

## Exemple de résultat

Le tableau de bord montre par exemple :
- le nombre de tentatives échouées par pays,
- le nombre de connexions réussies par utilisateur,
- le nombre d’échecs avec `invalid user`.

## Technologies utilisées

Le projet est développé en Python avec des modules simples de la bibliothèque standard, notamment :
- `re` pour analyser les lignes de logs,
- `logging` pour afficher les messages d’information et d’erreur,
- `gzip` pour lire les fichiers compressés,
- `pathlib` pour gérer les fichiers et les dossiers,
- `urllib` pour la géolocalisation (sans package externe).

## Données

Les fichiers de logs du dossier `data/` sont un jeu de données fourni par notre professeur dans le cadre d'un cours à l'ESISA. Ils sont publiés ici avec son accord, pour pouvoir tester le projet.

## Lancement

1. Assurez-vous d'avoir un dossier `data` à la racine du projet contenant un fichier `auth.log`.
2. Pour lancer le projet :

```bash
python main.py