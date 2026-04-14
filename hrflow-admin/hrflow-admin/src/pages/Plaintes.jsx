import { useState } from "react";
// Import des données mockées — à remplacer plus tard avec la vraie DB
import { plaintes as initialPlaintes } from "../data/mockData";

export default function Plaintes() {
  // data : liste des plaintes anonymes reçues via le chatbot
  const [data, setData] = useState(initialPlaintes);

  // mark : passe une plainte de "new" à "done" (traitée)
  // L'identité de l'auteur n'est jamais stockée = anonymat garanti
  const mark = (id) =>
    setData(prev => prev.map(p => p.id === id ? { ...p, status: "done" } : p));

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Plaintes anonymes</span>
        {/* Rappel de confidentialité affiché en permanence dans le header */}
        <span className="pill anon">⚠️ Contenu strictement confidentiel</span>
      </div>
      {data.map(p => (
        // Bordure gauche bleu = non traité, grise = traité
        <div key={p.id} className="plainte-card" style={{ borderLeftColor: p.status === "done" ? "var(--border)" : "#037c78" }}>
          <div className="plainte-meta">
            {p.date} à {p.heure}
            <span className="pill anon">Anonyme</span>
            {/* Badge de statut : "Non traité" ou "Traité" */}
            <span className={`pill ${p.status === "done" ? "done" : "new"}`}>
              {p.status === "done" ? "Traité" : "Non traité"}
            </span>
          </div>
          <div className="plainte-body">"{p.message}"</div>
          {/* Boutons d'action visibles uniquement si la plainte n'est pas encore traitée */}
          {p.status !== "done" && (
            <div className="btn-group">
              <button className="btn" onClick={() => mark(p.id)}>Marquer comme traité</button>
              {/* Escalader : pour transmettre à un niveau hiérarchique supérieur */}
              <button className="btn refuse">Escalader</button>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
