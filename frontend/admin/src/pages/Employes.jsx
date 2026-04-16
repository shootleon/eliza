import { useState } from "react";

export default function Employes({ data }) {
  const [search, setSearch] = useState("");
  const employees = data?.employees || [];

  const filtered = employees.filter(e =>
    e.name.toLowerCase().includes(search.toLowerCase()) ||
    e.department.toLowerCase().includes(search.toLowerCase()) ||
    e.role.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Employes ({employees.length})</span>
        <div className="search-wrap">
          <span className="search-icon">Q</span>
          <input
            type="text"
            placeholder="Rechercher..."
            value={search}
            onChange={e => setSearch(e.target.value)}
          />
        </div>
      </div>
      <div className="emp-grid">
        {filtered.map(e => (
          <div key={e.id} className="emp-card">
            <div
              className="avatar"
              style={{ background: e.color, color: e.textColor }}
            >
              {e.initials}
            </div>
            <div>
              <div className="emp-name">{e.name}</div>
              <div className="emp-role">{e.role} - {e.department}</div>
              <div style={{ fontSize: 11, color: "var(--text-faint)", marginTop: 2 }}>Solde: {e.solde}j</div>
            </div>
          </div>
        ))}
        {filtered.length === 0 && (
          <div style={{ gridColumn: "1/-1", textAlign: "center", padding: 24, color: "var(--text-faint)" }}>
            Aucun employe trouve
          </div>
        )}
      </div>
    </div>
  );
}
