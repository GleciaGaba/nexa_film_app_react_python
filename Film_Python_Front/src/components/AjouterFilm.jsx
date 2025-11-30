import { useState } from 'react';
import { moviesAPI } from '../services/api';

function AjouterFilm() {
  const [formData, setFormData] = useState({
    primaryTitle: '',
    startYear: '',
    genres: '',
    averageRating: '',
    numVotes: '',
    runtimeMinutes: '',
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [filmAjoute, setFilmAjoute] = useState(null);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setSuccess(null);
    setFilmAjoute(null);

    try {
      // Préparer les données (convertir les nombres)
      const dataToSend = {
        primaryTitle: formData.primaryTitle,
      };

      if (formData.startYear) dataToSend.startYear = parseInt(formData.startYear);
      if (formData.genres) dataToSend.genres = formData.genres;
      if (formData.averageRating) dataToSend.averageRating = parseFloat(formData.averageRating);
      if (formData.numVotes) dataToSend.numVotes = parseInt(formData.numVotes);
      if (formData.runtimeMinutes) dataToSend.runtimeMinutes = parseInt(formData.runtimeMinutes);

      const data = await moviesAPI.addMovie(dataToSend);
      setSuccess('Film ajouté avec succès !');
      setFilmAjoute(data.film);
      
      // Réinitialiser le formulaire
      setFormData({
        primaryTitle: '',
        startYear: '',
        genres: '',
        averageRating: '',
        numVotes: '',
        runtimeMinutes: '',
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container mt-4">
      <h2 className="mb-4">Ajouter un Film Fictif</h2>

      {error && (
        <div className="alert alert-danger" role="alert">
          {error}
        </div>
      )}

      {success && (
        <div className="alert alert-success" role="alert">
          {success}
        </div>
      )}

      <div className="row">
        <div className="col-md-8">
          <div className="card">
            <div className="card-body">
              <form onSubmit={handleSubmit}>
                <div className="mb-3">
                  <label className="form-label">
                    Titre du film <span className="text-danger">*</span>
                  </label>
                  <input
                    type="text"
                    className="form-control"
                    name="primaryTitle"
                    value={formData.primaryTitle}
                    onChange={handleChange}
                    required
                    placeholder="Ex: Mon Super Film"
                  />
                </div>

                <div className="row">
                  <div className="col-md-6 mb-3">
                    <label className="form-label">Année</label>
                    <input
                      type="number"
                      className="form-control"
                      name="startYear"
                      value={formData.startYear}
                      onChange={handleChange}
                      placeholder="Ex: 2024"
                      min="1900"
                      max="2100"
                    />
                  </div>

                  <div className="col-md-6 mb-3">
                    <label className="form-label">Durée (minutes)</label>
                    <input
                      type="number"
                      className="form-control"
                      name="runtimeMinutes"
                      value={formData.runtimeMinutes}
                      onChange={handleChange}
                      placeholder="Ex: 120"
                      min="1"
                    />
                  </div>
                </div>

                <div className="mb-3">
                  <label className="form-label">Genres</label>
                  <input
                    type="text"
                    className="form-control"
                    name="genres"
                    value={formData.genres}
                    onChange={handleChange}
                    placeholder="Ex: Action,Comedy,Drama"
                  />
                  <small className="form-text text-muted">
                    Séparez les genres par des virgules
                  </small>
                </div>

                <div className="row">
                  <div className="col-md-6 mb-3">
                    <label className="form-label">Rating</label>
                    <input
                      type="number"
                      step="0.1"
                      className="form-control"
                      name="averageRating"
                      value={formData.averageRating}
                      onChange={handleChange}
                      placeholder="Ex: 8.5"
                      min="0"
                      max="10"
                    />
                  </div>

                  <div className="col-md-6 mb-3">
                    <label className="form-label">Nombre de votes</label>
                    <input
                      type="number"
                      className="form-control"
                      name="numVotes"
                      value={formData.numVotes}
                      onChange={handleChange}
                      placeholder="Ex: 1000"
                      min="0"
                    />
                  </div>
                </div>

                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={loading}
                >
                  {loading ? 'Ajout en cours...' : 'Ajouter le film'}
                </button>
              </form>
            </div>
          </div>
        </div>

        {filmAjoute && (
          <div className="col-md-4">
            <div className="card">
              <div className="card-header">
                <h5 className="mb-0">Film ajouté</h5>
              </div>
              <div className="card-body">
                <h6>{filmAjoute.primaryTitle}</h6>
                <p className="mb-1">
                  <small className="text-muted">
                    Année: {filmAjoute.startYear || 'N/A'}
                  </small>
                </p>
                {filmAjoute.genres && (
                  <p className="mb-1">
                    <span className="badge bg-secondary">{filmAjoute.genres}</span>
                  </p>
                )}
                {filmAjoute.averageRating && (
                  <p className="mb-1">
                    Rating: <strong>{filmAjoute.averageRating}</strong>
                  </p>
                )}
                {filmAjoute.numVotes && (
                  <p className="mb-0">
                    Votes: {filmAjoute.numVotes}
                  </p>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default AjouterFilm;



