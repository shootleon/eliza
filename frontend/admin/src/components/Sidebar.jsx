import logo from "../assets/logo.png";

const NAV = [
  { section: "Vue generale" },
  { id: "dashboard", label: "Dashboard", icon: "▣" },
  { section: "Demandes" },
  { id: "conges", label: "Conges", icon: "" },
  { id: "teletravail", label: "Teletravail", icon: "" },
  { id: "absences", label: "Absences & retards", icon: "" },
  { id: "accidents", label: "Accidents du travail", icon: "" },
  { id: "documents", label: "Documents", icon: "" },
  { id: "rdv", label: "Rendez-vous", icon: "" },
  { section: "Autre" },
  { id: "plaintes", label: "Plaintes anonymes", icon: "" },
  { id: "politiques", label: "Politiques RH", icon: "" },
  { section: "Gestion" },
  { id: "employes", label: "Employes", icon: "O" },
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
        <div className="logo-sub">Votre panel d'admin a disposition</div>
      </div>
      <nav>
        {NAV.map((item, index) =>
          item.section ? (
            <div key={index} className="nav-section">{item.section}</div>
          ) : (
            <div
              key={item.id}
              className={`nav-item${active === item.id ? " active" : ""}`}
              onClick={() => onChange(item.id)}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.label}
            </div>
          )
        )}
      </nav>
    </aside>
  );
}
