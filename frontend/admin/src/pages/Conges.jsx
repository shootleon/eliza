import { useState } from "react";

const STATUS_LABELS = { pending: "En attente", approved: "Approuve", refused: "Refuse" };
const TYPE_LABELS = { annual: "Conge", parental: "Conge parental" };

export default function Conges({ data, onUpdateConge }) {
  const [filter, setFilter] = useState("all");
  const entries = data?.conges || [];
  const visible = filter === "all" ? entries : entries.filter((item) => item.status === filter);

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Demandes de conge</span>
        <div className="filter-tabs">
          {["all", "pending", "approved", "refused"].map((value) => (
            <button
              key={value}
              className={`filter-tab${filter === value ? " active" : ""}`}
              onClick={() => setFilter(value)}
            >
              {value === "all" ? "Tous" : STATUS_LABELS[value]}
            </button>
          ))}
        </div>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employe</th>
              <th>Type</th>
              <th>Dates</th>
              <th>Duree</th>
              <th>Docs</th>
              <th>Statut</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {visible.map((item) => (
              <tr key={item.id}>
                <td style={{ fontWeight: 500 }}>{item.employee}</td>
                <td>{TYPE_LABELS[item.type] || "Conge"}</td>
                <td>{item.debut} - {item.fin}</td>
                <td>{item.duree}j</td>
                <td>{item.documents || 0}</td>
                <td><span className={`pill ${item.status}`}>{STATUS_LABELS[item.status] || item.status}</span></td>
                <td>
                  <div className="btn-group">
                    {item.status === "pending" ? (
                      <>
                        <button className="btn approve" onClick={() => onUpdateConge(item.id, "approved")}>Approuver</button>
                        <button className="btn refuse" onClick={() => onUpdateConge(item.id, "refused")}>Refuser</button>
                      </>
                    ) : (
                      <button className="btn">Details</button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
            {visible.length === 0 && (
              <tr><td colSpan={7} style={{ textAlign: "center", color: "var(--text-faint)", padding: 24 }}>Aucune demande pour ce filtre</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
