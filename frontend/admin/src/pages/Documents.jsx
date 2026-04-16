import { buildApiUrl } from "../api";

function formatBytes(value) {
  if (!value) return "0 Ko";
  if (value >= 1024 * 1024) return `${(value / (1024 * 1024)).toFixed(1)} Mo`;
  return `${Math.max(1, Math.round(value / 1024))} Ko`;
}

export default function Documents({ data, onUpdateDocument }) {
  const entries = data?.documents || [];
  const secureDocuments = data?.secureDocuments || [];

  return (
    <div>
      <div className="card">
        <div className="card-header">
          <span className="card-title">Demandes de documents et avantages</span>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Employe</th>
                <th>Type</th>
                <th>Categorie</th>
                <th>Details</th>
                <th>Docs</th>
                <th>Statut</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {entries.map((item) => (
                <tr key={item.id}>
                  <td style={{ fontWeight: 500 }}>{item.employee}</td>
                  <td>{item.type}</td>
                  <td>{item.category === "benefit" ? "Avantage" : "Document"}</td>
                  <td>{item.details || item.policyNote || "-"}</td>
                  <td>{item.documents || 0}</td>
                  <td>
                    <span className={`pill ${item.status}`}>
                      {item.status === "new" ? "Nouveau" : "Envoye"}
                    </span>
                  </td>
                  <td>
                    <div className="btn-group">
                      {item.status === "new" ? (
                        <button className="btn approve" onClick={() => onUpdateDocument(item.id, "sent")}>Envoyer</button>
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

      <div className="card">
        <div className="card-header">
          <span className="card-title">Justificatifs securises</span>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Employe</th>
                <th>Fichier</th>
                <th>Lien RH</th>
                <th>Taille</th>
                <th>Acces</th>
              </tr>
            </thead>
            <tbody>
              {secureDocuments.map((item) => (
                <tr key={item.id}>
                  <td style={{ fontWeight: 500 }}>{item.employee}</td>
                  <td>{item.fileName}</td>
                  <td>{item.relatedIntent}</td>
                  <td>{formatBytes(item.sizeBytes)}</td>
                  <td>
                    <a className="btn" href={buildApiUrl(item.downloadUrl)}>
                      Telecharger
                    </a>
                  </td>
                </tr>
              ))}
              {secureDocuments.length === 0 && (
                <tr>
                  <td colSpan={5} style={{ textAlign: "center", color: "var(--text-faint)", padding: 24 }}>
                    Aucun justificatif securise disponible
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
