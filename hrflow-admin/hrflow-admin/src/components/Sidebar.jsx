import logo from "../assets/logo.png";


const NAV = [
  { section: "Vue générale" },
  { id: "dashboard", label: "Dashboard", icon: "▣" },
  { section: "Demandes" },
  { id: "conges", label: "Congés", icon: "", badge: 4, badgeColor: "" },
  { id: "absences", label: "Absences & retards", icon: "", badge: 2, badgeColor: "amber" },
  { id: "documents", label: "Documents", icon: "", badge: 3, badgeColor: "blue" },
  { id: "rdv", label: "Rendez-vous", icon: "" },
  { section: "Autre" },
  { id: "plaintes", label: "Plaintes anonymes", icon: "", badge: 2, badgeColor: "blue" },
  { section: "Gestion" },
  { id: "employes", label: "Employés", icon: "O" },
  { id: "logs", label: "Historique", icon: "≡" },

];

export default function Sidebar({ active, onChange }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <div className="logo-name">
          <img src={logo} alt="logo" className="logo-img" />
          HRflow
        </div>
        <div className="logo-sub">Votre panel d'admin à disposition</div>
      </div>
      <nav>
        {NAV.map((item, i) =>
          item.section ? (
            <div key={i} className="nav-section">{item.section}</div>
          ) : (
            <div
              key={item.id}
              className={`nav-item${active === item.id ? " active" : ""}`}
              onClick={() => onChange(item.id)}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.label}
              {item.badge && (
                <span className={`nav-badge${item.badgeColor ? " " + item.badgeColor : ""}`}>
                  {item.badge}
                </span>
              )}
            </div>
          )
        )}
      </nav>
    </aside>
  );
}
