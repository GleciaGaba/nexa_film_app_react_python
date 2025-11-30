# Films IMDB - Frontend React

Interface frontend React + Vite + Bootstrap pour l'API Flask des films IMDB.

## 🚀 Démarrage rapide

### Prérequis
- Node.js 20.10+ (ou version compatible)
- Backend Flask en cours d'exécution sur `http://localhost:5000`

### Installation

```bash
npm install
```

### Démarrage du serveur de développement

```bash
npm run dev
```

L'application sera accessible sur `http://localhost:5173` (ou le port indiqué par Vite).

## 📋 Fonctionnalités

- **Liste des Films** : Affiche tous les films avec filtres avancés (année, genre, rating, votes, etc.)
- **Recherche** : Recherche de films par titre
- **Top Films** : Affichage des meilleurs films par rating
- **Statistiques** : Statistiques générales et par colonne
- **Ajouter Film** : Ajout de films fictifs via formulaire

## 🛠️ Technologies utilisées

- **React 19** : Bibliothèque UI
- **Vite 5** : Build tool et serveur de développement
- **Bootstrap 5** : Framework CSS
- **Fetch API** : Communication avec le backend Flask

## 📁 Structure du projet

```
src/
├── components/          # Composants React
│   ├── ListeFilms.jsx
│   ├── RechercheFilm.jsx
│   ├── TopFilms.jsx
│   ├── Statistiques.jsx
│   └── AjouterFilm.jsx
├── services/           # Services API
│   └── api.js          # Service de communication avec Flask
├── App.jsx             # Composant principal avec navigation
├── main.jsx            # Point d'entrée
└── index.css           # Styles globaux
```

## 🔌 Configuration API

L'URL de l'API backend est configurée dans `src/services/api.js` :
```javascript
const API_BASE_URL = 'http://localhost:5000';
```

Assurez-vous que le backend Flask est en cours d'exécution avant d'utiliser l'application.

## 📝 Scripts disponibles

- `npm run dev` : Démarre le serveur de développement
- `npm run build` : Construit l'application pour la production
- `npm run preview` : Prévisualise la build de production
- `npm run lint` : Vérifie le code avec ESLint
