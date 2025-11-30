import { useState, useEffect } from "react";
import { moviesAPI } from "../services/api";

function TopFilms() {
  const [films, setFilms] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [n, setN] = useState(10);
  const [votesMin, setVotesMin] = useState("");

  const handleSearch = async () => {
    setLoading(true);
    setError(null);

    try {
      const votesMinValue = votesMin ? parseInt(votesMin) : null;
      const data = await moviesAPI.getTopRating(n, votesMinValue);
      setFilms(data.top_films || []);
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
      <h2 className="mb-4">Top Films par Rating</h2>

      <div className="card mb-4">
        <div className="card-body">
          <div className="row g-3">
            <div className="col-md-4">
              <label className="form-label">Nombre de films</label>
              <input
                type="number"
                className="form-control"
                value={n}
                onChange={(e) => setN(parseInt(e.target.value) || 10)}
                min="1"
                max="100"
              />
            </div>
            <div className="col-md-4">
              <label className="form-label">Votes minimum (optionnel)</label>
              <input
                type="number"
                className="form-control"
                value={votesMin}
                onChange={(e) => setVotesMin(e.target.value)}
                placeholder="Ex: 1000"
                min="0"
              />
            </div>
            <div className="col-md-4 d-flex align-items-end">
              <button
                className="btn btn-primary w-100"
                onClick={handleSearch}
                disabled={loading}
              >
                {loading ? "Chargement..." : "Rechercher"}
              </button>
            </div>
          </div>
        </div>
      </div>

      {error && (
        <div className="alert alert-danger" role="alert">
          {error}
        </div>
      )}

      {loading ? (
        <div className="text-center">
          <div className="spinner-border" role="status">
            <span className="visually-hidden">Chargement...</span>
          </div>
        </div>
      ) : (
        <div>
          <p className="text-muted">Top {films.length} film(s)</p>
          <div className="table-responsive">
            <table className="table table-striped">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Titre</th>
                  <th>Année</th>
                  <th>Rating</th>
                  <th>Votes</th>
                  <th>Genre</th>
                  <th>Durée</th>
                </tr>
              </thead>
              <tbody>
                {films.map((film, index) => (
                  <tr key={index}>
                    <td>{index + 1}</td>
                    <td>
                      <strong>{film.primaryTitle || "Sans titre"}</strong>
                    </td>
                    <td>{film.startYear || "N/A"}</td>
                    <td>
                      <span className="badge bg-success">
                        {film.averageRating
                          ? film.averageRating.toFixed(1)
                          : "N/A"}
                      </span>
                    </td>
                    <td>
                      {film.numVotes ? film.numVotes.toLocaleString() : 0}
                    </td>
                    <td>{film.genres || "N/A"}</td>
                    <td>
                      {film.runtimeMinutes
                        ? `${film.runtimeMinutes} min`
                        : "N/A"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

export default TopFilms;
