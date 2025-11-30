# 📊 Projet : Analyse et API des Données de Films IMDB

Projet d'analyse de données avec Pandas et création d'une API Flask + Interface React.

**Auteur :** Étudiant Master Data & IA

---

## 🎯 Objectif

Analyser les données de films IMDB, créer une API REST pour exposer les données, et développer une interface web interactive avec React.

---

## 📁 Structure du Projet

```
Film Python APP/
│
├── 📁 app/                          # Application Flask (Architecture MVP)
│   ├── __init__.py                 # Factory function Flask
│   ├── config.py                   # Configuration
│   ├── data/                       # Traitement des données
│   │   ├── explorer_les_donnees.py
│   │   ├── nettoyer_dataset.py
│   │   ├── creer_nouvelles_colonnes.py
│   │   ├── filtrer_trier_grouper.py
│   │   └── imdb_datasets/          # Données CSV IMDB
│   ├── models/                     # Modèles de données
│   │   └── film_database.py       # Gestion de la base de données
│   ├── routes/                     # Routes API (Blueprints)
│   │   ├── home.py                # Page d'accueil
│   │   ├── movies.py              # Routes des films
│   │   └── stats.py               # Routes des statistiques
│   ├── services/                   # Logique métier
│   │   ├── movie_service.py       # Service pour les films
│   │   └── stats_service.py       # Service pour les statistiques
│   └── utils/                      # Utilitaires
│       └── helpers.py             # Fonctions utilitaires
│
├── 🚀 run.py                       # Point d'entrée API Flask
├── 📁 frontend/                    # Application React (Vite + Bootstrap)
└── 📋 requirements.txt             # Dépendances Python
```

---

## 🚀 Démarrage Rapide

### 1. Installation

```bash
# Créer l'environnement virtuel
python -m venv .venv

# Activer (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Installer les dépendances
pip install -r requirements.txt
```

### 2. Démarrer l'API Flask

```bash
.venv\Scripts\Activate.ps1
python run.py
```

✅ API disponible sur : **http://localhost:5000**

### 3. Démarrer le Frontend React

```bash
cd frontend
npm install
npm run dev
```

✅ Interface disponible sur : **http://localhost:5173**

---

## 🔌 API Flask - Routes

| Route                     | Méthode | Description                                           |
| ------------------------- | ------- | ----------------------------------------------------- |
| `/`                       | GET     | Page d'accueil                                        |
| `/movies`                 | GET     | Liste des films (filtres: annee, genre, rating, etc.) |
| `/movies/top_rating`      | GET     | Top N films par rating                                |
| `/movies/<titre>`         | GET     | Recherche par titre                                   |
| `/movies/genre/<genre>`   | GET     | Films par genre                                       |
| `/movies/stats`           | GET     | Statistiques générales                                |
| `/movies/stats/<colonne>` | GET     | Statistiques d'une colonne (moyenne, médiane, etc.)   |
| `/movies`                 | POST    | Ajouter un film fictif                                |

### Exemples de requêtes

```bash
# Liste de films
GET http://localhost:5000/movies?limit=10

# Films d'une année
GET http://localhost:5000/movies?annee=2020

# Top 20 films par rating
GET http://localhost:5000/movies/top_rating?n=20

# Films d'horreur
GET http://localhost:5000/movies/genre/Horror

# Statistiques du rating
GET http://localhost:5000/movies/stats/averageRating
```

---

## 🎨 Interface React

Interface web moderne avec React, Vite et Bootstrap :

- 📊 **Statistiques générales** : Vue d'ensemble de la base de données
- 🔍 **Recherche** : Filtrage avancé (année, genre, rating, votes, durée)
- 🏆 **Top Films** : Meilleurs films par rating
- 🎭 **Par Genre** : Exploration des films par genre
- 📈 **Statistiques** : Analyses détaillées par colonne
- 🔎 **Recherche Titre** : Recherche par titre exact
- ➕ **Ajouter Film** : Ajouter un film fictif à la base

---

## 📦 Dépendances

- **Flask** : Framework web pour l'API
- **flask-cors** : Gestion CORS
- **pandas** : Manipulation de données
- **numpy** : Calculs numériques
- **React** : Framework frontend
- **Vite** : Build tool moderne
- **Bootstrap** : Framework CSS

---

## ✅ Vérification

Pour vérifier que tout fonctionne :

1. **API Flask** : http://localhost:5000/ → Devrait afficher du JSON
2. **Frontend React** : http://localhost:5173 → Devrait afficher l'interface

---

## 🔧 Architecture

L'application utilise une architecture **MVP (Model-View-Presenter)** :

- **Models** (`app/models/`) : Gestion des données (FilmDatabase)
- **Routes** (`app/routes/`) : Endpoints API (Blueprints Flask)
- **Services** (`app/services/`) : Logique métier
- **Utils** (`app/utils/`) : Fonctions utilitaires

---

## 👨‍💻 Auteur

Étudiant Master Data & IA
