import { useState } from "react";
// Import des données mockées — à remplacer plus tard avec la vraie DB
import { documents as initialDocs } from "../data/mockData";

export default function Documents() {
  // data : liste des demandes de documents (fiches de paie, contrats...)
  const [data, setData] = useState(initialDocs);

  // send : passe le statut d'un document de "new" à "sent"
  // Simule l'envoi du document à l'employé (a realiser eventuellement plus tard avec un API)
  const send = (id) =>
    setData(prev => prev.map(d => d.id === id ? { ...d, status: "sent" } : d));

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Demandes de documents</span>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employé</th>
              <th>Type de document</th>
              <th>Date demande</th>
              <th>Statut</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {data.map(d => (
              <tr key={d.id}>
                <td style={{ fontWeight: 500 }}>{d.employee}</td>
                <td>{d.type}</td>
                <td>{d.date}</td>
                <td>
                  {/* Pill colorée : bleu = nouveau, gris = déjà envoyé */}
                  <span className={`pill ${d.status}`}>
                    {d.status === "new" ? "Nouveau" : "Envoyé"}
                  </span>
                </td>
                <td>
                  <div className="btn-group">
                    {/* Bouton "Envoyer" uniquement si le document n'a pas encore été transmis */}
                    {d.status === "new" ? (
                      <button className="btn approve" onClick={() => send(d.id)}>Envoyer</button>
                    ) : (
                      <button className="btn">Voir</button>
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