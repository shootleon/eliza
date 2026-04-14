// Import des données mockées depuis le fichier centrlisé— à remplacer plus tard avec la vraie DB
import { conges, absences, documents, plaintes } from "../data/mockData";

// Calculs des compteurs en dehors du composant (calculés une seule fois au chargement)
const pending = conges.filter(c => c.status === "pending").length;
const pendingAbs = absences.filter(a => a.status === "pending").length;
const pendingDocs = documents.filter(d => d.status === "new").length;

export default function Dashboard() {
  // Construit la liste des demandes récentes en combinant les 3 sources de données
  // slice(0, N) : prend uniquement les N premiers éléments
  // map() : transforme chaque objet en format uniforme { name, type, status }
  const recent = [
    ...conges.filter(c => c.status === "pending").slice(0, 2).map(c => ({ name: c.employee, type: "Congé", status: "pending" })),
    ...documents.filter(d => d.status === "new").slice(0, 1).map(d => ({ name: d.employee, type: "Document", status: "new" })),
    ...absences.filter(a => a.status === "pending").slice(0, 1).map(a => ({ name: a.employee, type: a.type, status: "pending" })),
  ];

  return (
    <div>
      {/* Grille des KPIs : 4 métriques clés affichées en haut du dashboard */}
      <div className="kpi-grid">
        <div className="kpi">
          <div className="kpi-label">Demandes en attente</div>
          {/* Total de toutes les demandes en attente toutes catégories confondues */}
          <div className="kpi-value">{pending + pendingAbs + pendingDocs}</div>
          <div className="kpi-sub down">+3 aujourd'hui</div>
        </div>
        <div className="kpi">
          <div className="kpi-label">Congés approuvés / mois</div>
          <div className="kpi-value">24</div>
          <div className="kpi-sub up">+8% vs mois dernier</div>
        </div>
        <div className="kpi">
          <div className="kpi-label">Absences ce mois</div>
          <div className="kpi-value">7</div>
          <div className="kpi-sub">dont 2 non justifiées</div>
        </div>
        <div className="kpi">
          <div className="kpi-label">Employés actifs</div>
          <div className="kpi-value">82</div>
          <div className="kpi-sub up">stable</div>
        </div>
      </div>

      {/* Deux colonnes côte à côte : dernières demandes + plaintes récentes */}
      <div className="two-col">
        <div className="card">
          <div className="card-header">
            <span className="card-title">Dernières demandes</span>
          </div>
          <table>
            <thead>
              <tr>
                <th>Employé</th>
                <th>Type</th>
                <th>Statut</th>
              </tr>
            </thead>
            <tbody>
              {/* Affiche chaque demande récente avec son statut coloré */}
              {recent.map((r, i) => (
                <tr key={i}>
                  <td>{r.name}</td>
                  <td>{r.type}</td>
                  <td><span className={`pill ${r.status}`}>{r.status === "pending" ? "En attente" : "Nouveau"}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card">
          <div className="card-header">
            <span className="card-title">Plaintes anonymes récentes</span>
          </div>
          {/* Affiche uniquement les 2 plaintes les plus récentes non traitées */}
          {plaintes.filter(p => p.status === "new").slice(0, 2).map(p => (
            <div key={p.id} className="plainte-card">
              <div className="plainte-meta">
                {p.date} à {p.heure} · <span className="pill anon">Anonyme</span>
              </div>
              {/* Tronque le texte à 2 lignes via les propriétés CSS WebKit */}
              <div className="plainte-body" style={{ fontSize: 12, WebkitLineClamp: 2, display: "-webkit-box", WebkitBoxOrient: "vertical", overflow: "hidden" }}>
                {p.message}
              </div>
              <button className="btn">Marquer comme traité</button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}