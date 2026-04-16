const STATUS_LABELS = {
  new: "Nouveau",
  in_progress: "En cours",
  closed: "Clos",
};

const SEVERITY_LABELS = {
  high: "Urgent",
  medium: "A suivre",
  low: "Faible",
};

export default function Accidents({ data, onUpdateAccident }) {
  const entries = data?.accidents || [];

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Accidents du travail</span>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employe</th>
              <th>Date</th>
              <th>Gravite</th>
              <th>Description</th>
              <th>Justificatif</th>
              <th>Statut</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {entries.map((item) => (
              <tr key={item.id}>
                <td style={{ fontWeight: 500 }}>{item.employee}</td>
                <td>{item.date} a {item.heure}</td>
                <td>
                  <span className={`pill ${item.severity === "high" ? "refused" : item.severity === "medium" ? "pending" : "approved"}`}>
                    {SEVERITY_LABELS[item.severity] || item.severity}
                  </span>
                </td>
                <td>{item.description}</td>
                <td>
                  {item.justificatif
                    ? <span className="ok">OK {item.documents || 0} doc</span>
                    : <span className="ko">KO Manquant</span>}
                </td>
                <td>
                  <span className={`pill ${item.status === "closed" ? "approved" : item.status === "in_progress" ? "pending" : "new"}`}>
                    {STATUS_LABELS[item.status] || item.status}
                  </span>
                </td>
                <td>
                  <div className="btn-group">
                    {item.status === "new" && (
                      <button className="btn approve" onClick={() => onUpdateAccident(item.id, "in_progress")}>
                        Prendre en charge
                      </button>
                    )}
                    {item.status !== "closed" && (
                      <button className="btn" onClick={() => onUpdateAccident(item.id, "closed")}>
                        Clore
                      </button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
            {entries.length === 0 && (
              <tr>
                <td colSpan={7} style={{ textAlign: "center", color: "var(--text-faint)", padding: 24 }}>
                  Aucun accident du travail remonte
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
