export default function Absences({ data, onUpdateAbsence }) {
  const entries = data?.absences || [];

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Absences & retards signales</span>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employe</th>
              <th>Date</th>
              <th>Type</th>
              <th>Motif</th>
              <th>Justificatif</th>
              <th>Docs</th>
              <th>Statut</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {entries.map((item) => (
              <tr key={item.id}>
                <td style={{ fontWeight: 500 }}>{item.employee}</td>
                <td>{item.date}</td>
                <td>{item.type}</td>
                <td>{item.motif}</td>
                <td>
                  {item.justificatif
                    ? <span className="ok">OK Fourni</span>
                    : <span className="ko">KO Manquant</span>}
                </td>
                <td>{item.documents || 0}</td>
                <td>
                  <span className={`pill ${item.status === "approved" ? "approved" : "pending"}`}>
                    {item.status === "approved" ? "Traite" : "En attente"}
                  </span>
                </td>
                <td>
                  <div className="btn-group">
                    {item.status === "pending" ? (
                      <button className="btn approve" onClick={() => onUpdateAbsence(item.id, "approved")}>Traiter</button>
                    ) : (
                      <button className="btn">Details</button>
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
