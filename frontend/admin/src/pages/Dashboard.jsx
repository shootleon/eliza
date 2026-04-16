export default function Dashboard({ data, onUpdatePlainte }) {
  const conges = data?.conges || [];
  const teletravail = data?.teletravail || [];
  const absences = data?.absences || [];
  const accidents = data?.accidents || [];
  const documents = data?.documents || [];
  const secureDocuments = data?.secureDocuments || [];
  const plaintes = data?.plaintes || [];
  const employees = data?.employees || [];
  const settings = data?.settings || {};

  const pending = [
    ...conges.filter((item) => item.status === "pending"),
    ...teletravail.filter((item) => item.status === "pending"),
    ...absences.filter((item) => item.status === "pending"),
    ...accidents.filter((item) => item.status !== "closed"),
    ...documents.filter((item) => item.status === "new"),
  ].length;

  const recent = [
    ...conges.slice(0, 1).map((item) => ({ name: item.employee, type: item.type === "parental" ? "Conge parental" : "Conge", status: item.status })),
    ...teletravail.slice(0, 1).map((item) => ({ name: item.employee, type: "Teletravail", status: item.status })),
    ...accidents.slice(0, 1).map((item) => ({ name: item.employee, type: "Accident", status: item.status === "closed" ? "approved" : "pending" })),
    ...documents.slice(0, 1).map((item) => ({ name: item.employee, type: item.type, status: item.status === "new" ? "new" : "approved" })),
  ];

  return (
    <div>
      <div className="kpi-grid">
        <div className="kpi">
          <div className="kpi-label">Demandes en attente</div>
          <div className="kpi-value">{pending}</div>
          <div className="kpi-sub down">Confirmation bot obligatoire</div>
        </div>
        <div className="kpi">
          <div className="kpi-label">Teletravail max / semaine</div>
          <div className="kpi-value">{settings.telework_max_days_per_week || 2}j</div>
          <div className="kpi-sub up">Politique active</div>
        </div>
        <div className="kpi">
          <div className="kpi-label">Docs securises recus</div>
          <div className="kpi-value">{secureDocuments.length}</div>
          <div className="kpi-sub">Justificatifs cote serveur</div>
        </div>
        <div className="kpi">
          <div className="kpi-label">Employes actifs</div>
          <div className="kpi-value">{employees.length}</div>
          <div className="kpi-sub up">Annuaire RH</div>
        </div>
      </div>

      <div className="two-col">
        <div className="card">
          <div className="card-header">
            <span className="card-title">Dernieres demandes</span>
          </div>
          <table>
            <thead>
              <tr>
                <th>Employe</th>
                <th>Type</th>
                <th>Statut</th>
              </tr>
            </thead>
            <tbody>
              {recent.map((item, index) => (
                <tr key={index}>
                  <td>{item.name}</td>
                  <td>{item.type}</td>
                  <td><span className={`pill ${item.status}`}>{item.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card">
          <div className="card-header">
            <span className="card-title">Plaintes et politiques</span>
          </div>
          <div className="plainte-card">
            <div className="plainte-meta">Pass Navigo</div>
            <div className="plainte-body">
              {settings.pass_navigo_enabled ? "Prise en charge active a 50%." : "Prise en charge actuellement desactivee."}
            </div>
          </div>
          {plaintes.filter((item) => item.status === "new").slice(0, 1).map((item) => (
            <div key={item.id} className="plainte-card">
              <div className="plainte-meta">
                {item.date} a {item.heure} - <span className="pill anon">Anonyme</span>
              </div>
              <div className="plainte-body">{item.message}</div>
              <button className="btn" onClick={() => onUpdatePlainte(item.id, "done")}>Marquer comme traite</button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
