import { useState } from 'react';
import ListeFilms from './components/ListeFilms';
import RechercheFilm from './components/RechercheFilm';
import TopFilms from './components/TopFilms';
import Statistiques from './components/Statistiques';
import AjouterFilm from './components/AjouterFilm';
import './App.css';

function App() {
  const [activeTab, setActiveTab] = useState('liste');

  const tabs = [
    { id: 'liste', label: 'Liste des Films', component: ListeFilms },
    { id: 'recherche', label: 'Recherche', component: RechercheFilm },
    { id: 'top', label: 'Top Films', component: TopFilms },
    { id: 'stats', label: 'Statistiques', component: Statistiques },
    { id: 'ajouter', label: 'Ajouter Film', component: AjouterFilm },
  ];

  const ActiveComponent = tabs.find(tab => tab.id === activeTab)?.component || ListeFilms;

  return (
    <div className="App">
      {/* Navigation */}
      <nav className="navbar navbar-expand-lg navbar-dark bg-dark">
        <div className="container">
          <a className="navbar-brand" href="#">
            🎬 Films IMDB API
          </a>
          <button
            className="navbar-toggler"
            type="button"
            data-bs-toggle="collapse"
            data-bs-target="#navbarNav"
            aria-controls="navbarNav"
            aria-expanded="false"
            aria-label="Toggle navigation"
          >
            <span className="navbar-toggler-icon"></span>
          </button>
          <div className="collapse navbar-collapse" id="navbarNav">
            <ul className="navbar-nav ms-auto">
              {tabs.map((tab) => (
                <li key={tab.id} className="nav-item">
                  <button
                    className={`nav-link ${activeTab === tab.id ? 'active' : ''}`}
                    onClick={() => setActiveTab(tab.id)}
                    style={{
                      background: 'none',
                      border: 'none',
                      color: activeTab === tab.id ? '#fff' : 'rgba(255,255,255,.55)',
                      cursor: 'pointer',
                    }}
                  >
                    {tab.label}
                  </button>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </nav>

      {/* Contenu */}
      <main>
        <ActiveComponent />
      </main>

      {/* Footer */}
      <footer className="bg-light text-center text-muted py-3 mt-5">
        <div className="container">
          <p className="mb-0">API Flask - Films IMDB | Frontend React + Bootstrap</p>
        </div>
      </footer>
    </div>
  );
}

export default App;
