import { useState, useEffect } from "react";
import { statsAPI } from "../services/api";

function Statistiques() {
  const [generalStats, setGeneralStats] = useState(null);
  const [columnStats, setColumnStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedColumn, setSelectedColumn] = useState("averageRating");

  const columns = [
    { value: "averageRating", label: "Rating" },
    { value: "numVotes", label: "Nombre de votes" },
    { value: "runtimeMinutes", label: "Durée (minutes)" },
    { value: "startYear", label: "Année" },
  ];

  useEffect(() => {
    loadGeneralStats();
  }, []);

  const loadGeneralStats = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await statsAPI.getGeneral();
      setGeneralStats(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const loadColumnStats = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await statsAPI.getColumn(selectedColumn);
      setColumnStats(data);
    } catch (err) {
      setError(err.message);
      setColumnStats(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedColumn) {
      loadColumnStats();
    }
  }, [selectedColumn]);

  return (
    <div className="container mt-4">
      <h2 className="mb-4">Statistiques</h2>

      {error && (
        <div className="alert alert-danger" role="alert">
          {error}
        </div>
      )}

      {loading && !generalStats && (
        <div className="text-center">
          <div className="spinner-border" role="status">
            <span className="visually-hidden">Chargement...</span>
          </div>
        </div>
      )}

      {/* Statistiques générales */}
      {generalStats && (
        <div className="card mb-4">
          <div className="card-header">
            <h5 className="mb-0">Statistiques Générales</h5>
          </div>
          <div className="card-body">
            <div className="row">
              <div className="col-md-3">
                <div className="text-center p-3 bg-light rounded">
                  <h3 className="text-primary">
                    {generalStats.total_films?.toLocaleString() || 0}
                  </h3>
                  <p className="mb-0">Total Films</p>
                </div>
              </div>
              <div className="col-md-3">
                <div className="text-center p-3 bg-light rounded">
                  <h3 className="text-success">
                    {generalStats.films_reels?.toLocaleString() || 0}
                  </h3>
                  <p className="mb-0">Films Réels</p>
                </div>
              </div>
              <div className="col-md-3">
                <div className="text-center p-3 bg-light rounded">
                  <h3 className="text-info">
                    {generalStats.films_fictifs?.toLocaleString() || 0}
                  </h3>
                  <p className="mb-0">Films Fictifs</p>
                </div>
              </div>
              <div className="col-md-3">
                <div className="text-center p-3 bg-light rounded">
                  <h3 className="text-warning">
                    {generalStats.annees?.min || "N/A"} -{" "}
                    {generalStats.annees?.max || "N/A"}
                  </h3>
                  <p className="mb-0">Plage d'Années</p>
                </div>
              </div>
            </div>
            {generalStats.genres && generalStats.genres.length > 0 && (
              <div className="mt-3">
                <strong>Genres disponibles:</strong>
                <div className="mt-2">
                  {generalStats.genres.slice(0, 10).map((genre, index) => (
                    <span key={index} className="badge bg-secondary me-1">
                      {genre}
                    </span>
                  ))}
                  {generalStats.genres.length > 10 && (
                    <span className="text-muted">
                      ... et {generalStats.genres.length - 10} autres
                    </span>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Statistiques par colonne */}
      <div className="card">
        <div className="card-header">
          <h5 className="mb-0">Statistiques par Colonne</h5>
        </div>
        <div className="card-body">
          <div className="mb-3">
            <label className="form-label">Sélectionner une colonne:</label>
            <select
              className="form-select"
              value={selectedColumn}
              onChange={(e) => setSelectedColumn(e.target.value)}
            >
              {columns.map((col) => (
                <option key={col.value} value={col.value}>
                  {col.label}
                </option>
              ))}
            </select>
          </div>

          {columnStats && !columnStats.erreur && (
            <div className="table-responsive">
              <table className="table table-bordered">
                <tbody>
                  <tr>
                    <th>Moyenne</th>
                    <td>{columnStats.moyenne?.toFixed(2) || "N/A"}</td>
                  </tr>
                  <tr>
                    <th>Médiane</th>
                    <td>{columnStats.mediane?.toFixed(2) || "N/A"}</td>
                  </tr>
                  <tr>
                    <th>Écart-type</th>
                    <td>{columnStats.ecart_type?.toFixed(2) || "N/A"}</td>
                  </tr>
                  <tr>
                    <th>Minimum</th>
                    <td>{columnStats.min || "N/A"}</td>
                  </tr>
                  <tr>
                    <th>Maximum</th>
                    <td>{columnStats.max || "N/A"}</td>
                  </tr>
                  <tr>
                    <th>Nombre de valeurs</th>
                    <td>
                      {columnStats.nombre_valeurs?.toLocaleString() || "N/A"}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          )}

          {columnStats?.erreur && (
            <div className="alert alert-warning" role="alert">
              {columnStats.erreur}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Statistiques;
