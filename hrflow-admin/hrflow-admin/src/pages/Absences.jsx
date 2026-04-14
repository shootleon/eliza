import { useState } from "react";
// Import des données mockées — à remplacer plus tard avec la vraie DB
import { absences as initialAbsences } from "../data/mockData";

export default function Absences() {
  // data : liste des absences/retards, basée sur les données mockées
  const [data, setData] = useState(initialAbsences);

  // update : passe le statut d'une absence à "approved" (traité)
  // Utilise map() pour ne modifier que l'entrée concernée sans muter le state
  const update = (id, status) =>
    setData(prev => prev.map(a => a.id === id ? { ...a, status } : a));

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Absences & retards signalés</span>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employé</th>
              <th>Date</th>
              <th>Type</th>
              <th>Motif</th>
              <th>Justificatif</th>
              <th>Statut</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {data.map(a => (
              <tr key={a.id}>
                <td style={{ fontWeight: 500 }}>{a.employee}</td>
                <td>{a.date}</td>
                <td>{a.type}</td>
                <td>{a.motif}</td>
                <td>
                  {/* Affichage conditionnel : vert si justificatif fourni, rouge sinon */}
                  {a.justificatif
                    ? <span className="ok">✓ Fourni</span>
                    : <span className="ko">✗ Manquant</span>}
                </td>
                <td>
                  {/* Pill de statut : "Traité" ou "En attente" */}
                  <span className={`pill ${a.status === "approved" ? "approved" : "pending"}`}>
                    {a.status === "approved" ? "Traité" : "En attente"}
                  </span>
                </td>
                <td>
                  <div className="btn-group">
                    {/* Bouton "Traiter" visible uniquement si l'absence est en attente */}
                    {a.status === "pending" ? (
                      <button className="btn approve" onClick={() => update(a.id, "approved")}>Traiter</button>
                    ) : (
                      <button className="btn">Détails</button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}