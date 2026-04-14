import { useState } from "react";
// Import des données mockées — à remplacer plus tard avec la vraie DB
import { rendezVous as initialRdv } from "../data/mockData";

export default function RendezVous() {
  // data : liste des rendez-vous RH demandés via le chatbot WhatsApp
  const [data, setData] = useState(initialRdv);

  // update : change le statut d'un RDV (confirmed ou cancelled)
  const update = (id, status) =>
    setData(prev => prev.map(r => r.id === id ? { ...r, status } : r));

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Rendez-vous RH planifiés</span>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employé</th>
              <th>Date & heure</th>
              <th>Motif</th>
              <th>Statut</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {data.map(r => (
              <tr key={r.id}>
                <td style={{ fontWeight: 500 }}>{r.employee}</td>
                <td>{r.date} à {r.heure}</td>
                <td>{r.motif}</td>
                <td>
                  {/* Pill de statut : vert = confirmé, amber = en attente */}
                  <span className={`pill ${r.status}`}>
                    {r.status === "confirmed" ? "Confirmé" : "En attente"}
                  </span>
                </td>
                <td>
                  <div className="btn-group">
                    {/* Boutons Confirmer/Annuler uniquement si le RDV est en attente */}
                    {r.status === "pending" ? (
                      <>
                        <button className="btn approve" onClick={() => update(r.id, "confirmed")}>Confirmer</button>
                        <button className="btn refuse" onClick={() => update(r.id, "cancelled")}>Annuler</button>
                      </>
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