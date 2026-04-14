import { useState } from "react";
// Import de la liste complète des employés depuis les données mockées
import { employees } from "../data/mockData";

export default function Employes() {
  // search : valeur saisie dans la barre de recherche
  const [search, setSearch] = useState("");

  // filtered : liste filtrée en temps réel selon la recherche
  // Cherche dans le nom, le département ET le rôle simultanément
  // toLowerCase() : rend la recherche insensible à la casse
  const filtered = employees.filter(e =>
    e.name.toLowerCase().includes(search.toLowerCase()) ||
    e.department.toLowerCase().includes(search.toLowerCase()) ||
    e.role.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="card">
      <div className="card-header">
        {/* Affiche le nombre total d'employés entre parenthèses */}
        <span className="card-title">Employés ({employees.length})</span>
        {/* Barre de recherche : met à jour le state "search" à chaque frappe */}
        <div className="search-wrap">
          <span className="search-icon">⌕</span>
          <input
            type="text"
            placeholder="Rechercher..."
            value={search}
            onChange={e => setSearch(e.target.value)}
          />
        </div>
      </div>
      {/* Grille responsive d'employés */}
      <div className="emp-grid">
        {filtered.map(e => (
          <div key={e.id} className="emp-card">
            {/* Avatar avec initiales, couleur personnalisée par employé */}
            <div
              className="avatar"
              style={{ background: e.color, color: e.textColor }}
            >
              {e.initials}
            </div>
            <div>
              <div className="emp-name">{e.name}</div>
              <div className="emp-role">{e.role} — {e.department}</div>
              {/* Solde de congés restant pour cet employé */}
              <div style={{ fontSize: 11, color: "var(--text-faint)", marginTop: 2 }}>Solde: {e.solde}j</div>
            </div>
          </div>
        ))}
        {/* Message affiché si la recherche ne retourne aucun résultat */}
        {filtered.length === 0 && (
          <div style={{ gridColumn: "1/-1", textAlign: "center", padding: 24, color: "var(--text-faint)" }}>
            Aucun employé trouvé 
          </div>
        )}
      </div>
    </div>
  );
}