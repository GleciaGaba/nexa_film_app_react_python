/**
 * Service API pour communiquer avec le backend Flask
 */

const API_BASE_URL = 'http://localhost:5000';

/**
 * Effectue une requête GET vers l'API
 */
async function fetchAPI(endpoint, params = {}) {
  try {
    const queryString = new URLSearchParams(params).toString();
    const url = `${API_BASE_URL}${endpoint}${queryString ? `?${queryString}` : ''}`;
    
    const response = await fetch(url);
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.erreur || data.message || 'Erreur lors de la requête');
    }
    
    return data;
  } catch (error) {
    throw new Error(error.message || 'Erreur de connexion au serveur');
  }
}

/**
 * Effectue une requête POST vers l'API
 */
async function postAPI(endpoint, body) {
  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.erreur || data.message || 'Erreur lors de la requête');
    }
    
    return data;
  } catch (error) {
    throw new Error(error.message || 'Erreur de connexion au serveur');
  }
}

// API des films
export const moviesAPI = {
  // Liste tous les films avec filtres optionnels
  getAll: (filters = {}) => fetchAPI('/movies', filters),
  
  // Top N films par rating
  getTopRating: (n = 10, votesMin = null) => {
    const params = { n };
    if (votesMin !== null) params.votes_min = votesMin;
    return fetchAPI('/movies/top_rating', params);
  },
  
  // Recherche par titre
  searchByTitle: (titre) => fetchAPI(`/movies/${encodeURIComponent(titre)}`),
  
  // Films par genre
  getByGenre: (genre, filters = {}) => fetchAPI(`/movies/genre/${encodeURIComponent(genre)}`, filters),
  
  // Ajouter un film fictif
  addMovie: (movieData) => postAPI('/movies', movieData),
};

// API des statistiques
export const statsAPI = {
  // Statistiques générales
  getGeneral: () => fetchAPI('/movies/stats'),
  
  // Statistiques d'une colonne
  getColumn: (colonne, filters = {}) => fetchAPI(`/movies/stats/${colonne}`, filters),
};

// API d'accueil
export const homeAPI = {
  getInfo: () => fetchAPI('/'),
};

