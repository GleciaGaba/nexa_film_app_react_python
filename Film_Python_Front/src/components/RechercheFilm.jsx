import { useState } from "react";
import { moviesAPI } from "../services/api";

function RechercheFilm() {
  const [titre, setTitre] = useState("");
  const [films, setFilms] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!titre.trim()) return;

    setLoading(true);
    setError(null);
    setFilms([]);

    try {
      const data = await moviesAPI.searchByTitle(titre);
      setFilms(data.films || []);
      if (data.films && data.films.length === 0) {
        setError(data.message || "Aucun film trouvé");
      }
    } catch (err) {
      setError(err.message);
      setFilms([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container mt-4">
      <h2 className="mb-4">Recherche par Titre</h2>

      <form onSubmit={handleSearch} className="mb-4">
        <div className="input-group">
          <input
            type="text"
            className="form-control"
            placeholder="Entrez le titre du film..."
            value={titre}
            onChange={(e) => setTitre(e.target.value)}
          />
          <button className="btn btn-primary" type="submit" disabled={loading}>
            {loading ? "Recherche..." : "Rechercher"}
          </button>
        </div>
      </form>

      {error && (
        <div className="alert alert-warning" role="alert">
          {error}
        </div>
      )}

      {films.length > 0 && (
        <div>
          <p className="text-muted">
            Résultats: {films.length} film(s) trouvé(s)
          </p>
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

export default RechercheFilm;
