export default function RendezVous({ data, onUpdateRendezVous }) {
  const entries = data?.rendezVous || [];

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Rendez-vous RH planifies</span>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Employe</th>
              <th>Date & heure</th>
              <th>Motif</th>
              <th>Statut</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {entries.map((item) => (
              <tr key={item.id}>
                <td style={{ fontWeight: 500 }}>{item.employee}</td>
                <td>{item.date} a {item.heure}</td>
                <td>{item.motif}</td>
                <td>
                  <span className={`pill ${item.status}`}>
                    {item.status === "confirmed" ? "Confirme" : "En attente"}
                  </span>
                </td>
                <td>
                  <div className="btn-group">
                    {item.status === "pending" ? (
                      <>
                        <button className="btn approve" onClick={() => onUpdateRendezVous(item.id, "confirmed")}>Confirmer</button>
                        <button className="btn refuse" onClick={() => onUpdateRendezVous(item.id, "cancelled")}>Annuler</button>
                      </>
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
