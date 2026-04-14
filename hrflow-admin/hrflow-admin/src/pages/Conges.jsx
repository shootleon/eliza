import { useState } from "react";
// Import des données mockées — à remplacer plus tard avec la vraie DB
import { conges as initialConges } from "../data/mockData";

const STATUS_LABELS = { pending: "En attente", approved: "Approuvé", refused: "Refusé" };

export default function Conges() {
  // filter : statut sélectionné pour filtrer la liste ("all" = afficher tout)
  const [filter, setFilter] = useState("all");
  // data : liste des congés, initialisée avec les données mockées
  // Sera mis à jour localement quand le RH approuve ou refuse
  const [data, setData] = useState(initialConges);

  // visible : liste filtrée selon le filtre actif
  const visible = filter === "all" ? data : data.filter(c => c.status === filter);

  // update : change le statut d'un congé dans le state local
  // Utilise map() pour retourner un nouveau tableau (immutabilité React)
  // { ...c, status } : copie tous les champs de c et remplace uniquement status
  const update = (id, status) =>
    setData(prev => prev.map(c => c.id === id ? { ...c, status } : c));

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Demandes de congé</span>
        {/* Boutons de filtre : un par statut possible */}
        <div className="filter-tabs">
          {["all", "pending", "approved", "refused"].map(f => (
            <button
              key={f}
              // Ajoute la classe "active" sur le filtre sélectionné
              className={`filter-tab${filter === f ? " active" : ""}`}
              onClick={() => setFilter(f)}
            >
              {f === "all" ? "Tous" : STATUS_LABELS[f]}
            </button>
          ))}
        </div>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employé</th>
              <th>Dates</th>
              <th>Durée</th>
              <th>Solde restant</th>
              <th>Statut</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {visible.map(c => (
              <tr key={c.id}>
                <td style={{ fontWeight: 500 }}>{c.employee}</td>
                <td>{c.debut} – {c.fin}</td>
                <td>{c.duree}j</td>
                <td>{c.solde}j</td>
                {/* Pill colorée dynamiquement selon le statut */}
                <td><span className={`pill ${c.status}`}>{STATUS_LABELS[c.status]}</span></td>
                <td>
                  <div className="btn-group">
                    {/* Affiche Approuver/Refuser uniquement si la demande est en attente */}
                    {c.status === "pending" ? (
                      <>
                        <button className="btn approve" onClick={() => update(c.id, "approved")}>Approuver</button>
                        <button className="btn refuse" onClick={() => update(c.id, "refused")}>Refuser</button>
                      </>
                    ) : (
                      <button className="btn">Détails</button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
            {/* Si aucune demande ne correspond au filtre actif */}
            {visible.length === 0 && (
              <tr><td colSpan={6} style={{ textAlign: "center", color: "var(--text-faint)", padding: 24 }}>Aucune demande pour ce filtre</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}