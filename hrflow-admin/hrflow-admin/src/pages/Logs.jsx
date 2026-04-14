// Pas de useState ici : les logs sont en lecture seule, aucune action possible
import { logs } from "../data/mockData";

export default function Logs() {
  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Historique des actions</span>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Date / Heure</th>
              <th>Action</th>
              <th>Concernant</th>
              <th>Par</th>
            </tr>
          </thead>
          <tbody>
            {logs.map(l => (
              <tr key={l.id}>
                {/* Horodatage en police monospace pour un bon alignement  */}
                <td><span className="log-ts">{l.timestamp}</span></td>
                <td>{l.action}</td>
                {/* Détail en couleur atténuée pour hiérarchiser visuellement l'info */}
                <td style={{ color: "var(--text-muted)" }}>{l.detail}</td>
                <td>{l.par}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
