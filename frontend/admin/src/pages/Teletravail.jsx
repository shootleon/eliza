const STATUS_LABELS = {
  pending: "En attente",
  approved: "Approuve",
  refused: "Refuse",
};

export default function Teletravail({ data, onUpdateTeletravail }) {
  const entries = data?.teletravail || [];

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Demandes de teletravail</span>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employe</th>
              <th>Jours demandes</th>
              <th>Periode</th>
              <th>Politique</th>
              <th>Conforme</th>
              <th>Statut</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {entries.map((item) => (
              <tr key={item.id}>
                <td style={{ fontWeight: 500 }}>{item.employee}</td>
                <td>{item.requestedDays}j</td>
                <td>{item.requestedDates}</td>
                <td>{item.policyMaxDays}j / semaine</td>
                <td>
                  <span className={`pill ${item.policyCompliant ? "approved" : "refused"}`}>
                    {item.policyCompliant ? "Oui" : "Depassement"}
                  </span>
                </td>
                <td>
                  <span className={`pill ${item.status}`}>
                    {STATUS_LABELS[item.status] || item.status}
                  </span>
                </td>
                <td>
                  <div className="btn-group">
                    {item.status === "pending" ? (
                      <>
                        <button className="btn approve" onClick={() => onUpdateTeletravail(item.id, "approved")}>
                          Approuver
                        </button>
                        <button className="btn refuse" onClick={() => onUpdateTeletravail(item.id, "refused")}>
                          Refuser
                        </button>
                      </>
                    ) : (
                      <button className="btn">Details</button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
            {entries.length === 0 && (
              <tr>
                <td colSpan={7} style={{ textAlign: "center", color: "var(--text-faint)", padding: 24 }}>
                  Aucune demande de teletravail
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
