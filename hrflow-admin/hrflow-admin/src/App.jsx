import { useState } from "react";
import "./styles/global.css";
import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import Conges from "./pages/Conges";
import Absences from "./pages/Absences";
import Documents from "./pages/Documents";
import RendezVous from "./pages/RendezVous";
import Plaintes from "./pages/Plaintes";
import Employes from "./pages/Employes";
import Logs from "./pages/Logs";

// Dictionnaire qui associe chaque id de page à son titre affiché dans la topbar
const PAGE_TITLES = {
  dashboard: "Dashboard",
  conges: "Demandes de congé",
  absences: "Absences & retards",
  documents: "Documents RH",
  rdv: "Rendez-vous",
  plaintes: "Plaintes anonymes",
  employes: "Gestion des employés",
  logs: "Historique des actions",
};

// Dictionnaire qui associe chaque id de page à son composant React correspondant
// Permet de rendre dynamiquement la bonne page sans if/else
const PAGES = {
  dashboard: Dashboard,
  conges: Conges,
  absences: Absences,
  documents: Documents,
  rdv: RendezVous,
  plaintes: Plaintes,
  employes: Employes,
  logs: Logs,
};

export default function App() {
  // page : id de la page actuellement affichée (par défaut "dashboard")
  // setPage : fonction pour changer de page (passée à la Sidebar)
  const [page, setPage] = useState("dashboard");

  // Récupère dynamiquement le composant à afficher selon la page active
  const Page = PAGES[page];

  return (
    <div className="app">
      {/* Sidebar reçoit la page active et la fonction pour en changer */}
      <Sidebar active={page} onChange={setPage} />
      <div className="main">
        {/* Barre du haut : affiche le titre de la page et les infos utilisateur */}
        <div className="topbar">
          <span className="topbar-title">{PAGE_TITLES[page]}</span>
          <div className="topbar-right">
            <span className="topbar-user">Sophie Duporto — RH</span>
            {/* Avatar avec initiales de l'utilisateur connecté */}
            <div className="avatar" style={{ background: "#E6F1FB", color: "#3e5e7e" }}>SD</div>
          </div>
        </div>
        {/* Zone de contenu : rend dynamiquement la page active */}
        <div className="content">
          <Page />
        </div>
      </div>
    </div>
  );
}