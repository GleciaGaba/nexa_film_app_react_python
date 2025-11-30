import { useState, useEffect } from "react";
import { moviesAPI } from "../services/api";

function ListeFilms() {
  const [films, setFilms] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({
    limit: 20,
    annee: "",
    annee_min: "",
    annee_max: "",
    genre: "",
    rating_min: "",
    rating_max: "",
    votes_min: "",
  });

  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    setFilters((prev) => ({
      ...prev,
      [name]: value === "" ? "" : value,
    }));
  };

  const handleSearch = async () => {
    setLoading(true);
    setError(null);

    try {
      // Nettoyer les filtres vides
      const cleanFilters = {};
      Object.keys(filters).forEach((key) => {
        if (filters[key] !== "") {
          cleanFilters[key] = filters[key];
        }
      });

      const data = await moviesAPI.getAll(cleanFilters);
      setFilms(data.films || []);
    } catch (err) {
      setError(err.message);
      setFilms([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleSearch();
  }, []);

  return (
    <div className="container mt-4">
      <h2 className="mb-4">Liste des Films</h2>

      {/* Filtres */}
      <div className="card mb-4">
        <div className="card-body">
          <h5 className="card-title">Filtres de recherche</h5>
          <div className="row g-3">
            <div className="col-md-3">
              <label className="form-label">Limite</label>
              <input
                type="number"
                className="form-control"
                name="limit"
                value={filters.limit}
                onChange={handleFilterChange}
                min="1"
              />
            </div>
            <div className="col-md-3">
              <label className="form-label">Année</label>
              <input
                type="number"
                className="form-control"
                name="annee"
                value={filters.annee}
                onChange={handleFilterChange}
                placeholder="Ex: 2020"
              />
            </div>
            <div className="col-md-3">
              <label className="form-label">Année min</label>
              <input
                type="number"
                className="form-control"
                name="annee_min"
                value={filters.annee_min}
                onChange={handleFilterChange}
              />
            </div>
            <div className="col-md-3">
              <label className="form-label">Année max</label>
              <input
                type="number"
                className="form-control"
                name="annee_max"
                value={filters.annee_max}
                onChange={handleFilterChange}
              />
            </div>
            <div className="col-md-3">
              <label className="form-label">Genre</label>
              <input
                type="text"
                className="form-control"
                name="genre"
                value={filters.genre}
                onChange={handleFilterChange}
                placeholder="Ex: Action"
              />
            </div>
            <div className="col-md-3">
              <label className="form-label">Rating min</label>
              <input
                type="number"
                step="0.1"
                className="form-control"
                name="rating_min"
                value={filters.rating_min}
                onChange={handleFilterChange}
                min="0"
                max="10"
              />
            </div>
            <div className="col-md-3">
              <label className="form-label">Rating max</label>
              <input
                type="number"
                step="0.1"
                className="form-control"
                name="rating_max"
                value={filters.rating_max}
                onChange={handleFilterChange}
                min="0"
                max="10"
              />
            </div>
            <div className="col-md-3">
              <label className="form-label">Votes min</label>
              <input
                type="number"
                className="form-control"
                name="votes_min"
                value={filters.votes_min}
                onChange={handleFilterChange}
                min="0"
              />
            </div>
            <div className="col-12">
              <button
                className="btn btn-primary"
                onClick={handleSearch}
                disabled={loading}
              >
                {loading ? "Recherche..." : "Rechercher"}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Erreur */}
      {error && (
        <div className="alert alert-danger" role="alert">
          {error}
        </div>
      )}

      {/* Liste des films */}
      {loading ? (
        <div className="text-center">
          <div className="spinner-border" role="status">
            <span className="visually-hidden">Chargement...</span>
          </div>
        </div>
      ) : (
        <div>
          <p className="text-muted">Nombre de films trouvés: {films.length}</p>
          <div className="row">
            {films.map((film, index) => (
              <div key={index} className="col-md-6 col-lg-4 mb-3">
                <div className="card h-100">
                  <div className="card-body">
                    <h5 className="card-title">
                      {film.primaryTitle || "Sans titre"}
                    </h5>
                    <p className="card-text">
                      <small className="text-muted">
                        Année: {film.startYear || "N/A"} | Rating:{" "}
                        {film.averageRating
                          ? film.averageRating.toFixed(1)
                          : "N/A"}{" "}
                        | Votes: {film.numVotes || 0}
                      </small>
                    </p>
                    {film.genres && (
                      <div>
                        <span className="badge bg-secondary me-1">
                          {film.genres}
                        </span>
                      </div>
                    )}
                    {film.runtimeMinutes && (
                      <p className="card-text mt-2">
                        <small>Durée: {film.runtimeMinutes} min</small>
                      </p>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default ListeFilms;
