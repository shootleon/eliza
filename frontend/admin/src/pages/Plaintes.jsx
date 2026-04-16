export default function Plaintes({ data, onUpdatePlainte }) {
  const entries = data?.plaintes || [];

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Plaintes anonymes</span>
        <span className="pill anon">Alerte confidentielle</span>
      </div>
      {entries.map((item) => (
        <div key={item.id} className="plainte-card" style={{ borderLeftColor: item.status === "done" ? "var(--border)" : "#037c78" }}>
          <div className="plainte-meta">
            {item.date} a {item.heure}
            <span className="pill anon">Anonyme</span>
            <span className={`pill ${item.status === "done" ? "done" : "new"}`}>
              {item.status === "done" ? "Traite" : "Non traite"}
            </span>
          </div>
          <div className="plainte-body">"{item.message}"</div>
          {item.status !== "done" && (
            <div className="btn-group">
              <button className="btn" onClick={() => onUpdatePlainte(item.id, "done")}>Marquer comme traite</button>
              <button className="btn refuse" onClick={() => onUpdatePlainte(item.id, "done")}>Escalader</button>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
