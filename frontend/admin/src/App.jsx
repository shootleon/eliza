import { useEffect, useState } from "react";
import "./styles/global.css";
import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import Conges from "./pages/Conges";
import Teletravail from "./pages/Teletravail";
import Absences from "./pages/Absences";
import Accidents from "./pages/Accidents";
import Documents from "./pages/Documents";
import RendezVous from "./pages/RendezVous";
import Plaintes from "./pages/Plaintes";
import Employes from "./pages/Employes";
import Logs from "./pages/Logs";
import Politiques from "./pages/Politiques";
import { fetchAdminBootstrap, updateAdminSettings, updateAdminStatus } from "./api";
import {
  employees as fallbackEmployees,
  conges as fallbackConges,
  absences as fallbackAbsences,
  documents as fallbackDocuments,
  rendezVous as fallbackRendezVous,
  plaintes as fallbackPlaintes,
  logs as fallbackLogs,
} from "./data/mockData";

const PAGE_TITLES = {
  dashboard: "Dashboard",
  conges: "Demandes de conge",
  teletravail: "Demandes de teletravail",
  absences: "Absences & retards",
  accidents: "Accidents du travail",
  documents: "Documents RH",
  rdv: "Rendez-vous",
  plaintes: "Plaintes anonymes",
  politiques: "Politiques RH",
  employes: "Gestion des employes",
  logs: "Historique des actions",
};

const PAGES = {
  dashboard: Dashboard,
  conges: Conges,
  teletravail: Teletravail,
  absences: Absences,
  accidents: Accidents,
  documents: Documents,
  rdv: RendezVous,
  plaintes: Plaintes,
  politiques: Politiques,
  employes: Employes,
  logs: Logs,
};

const FALLBACK_DATA = {
  employees: fallbackEmployees,
  conges: fallbackConges,
  absences: fallbackAbsences,
  accidents: [],
  documents: fallbackDocuments,
  secureDocuments: [],
  teletravail: [],
  rendezVous: fallbackRendezVous,
  plaintes: fallbackPlaintes,
  settings: {
    telework_max_days_per_week: 2,
    pass_navigo_enabled: true,
    pass_navigo_coverage_percent: 50,
  },
  logs: fallbackLogs,
};

export default function App() {
  const [page, setPage] = useState("dashboard");
  const [adminData, setAdminData] = useState(FALLBACK_DATA);
  const [mode, setMode] = useState("mock");
  const [error, setError] = useState("");

  const Page = PAGES[page];

  async function loadAdminData() {
    try {
      const payload = await fetchAdminBootstrap();
      setAdminData(payload);
      setMode("live");
      setError("");
    } catch {
      setMode("mock");
      setError("API indisponible, affichage des donnees mockees.");
    }
  }

  useEffect(() => {
    loadAdminData();
  }, []);

  async function syncStatus(resource, id, status, collectionKey) {
    try {
      if (mode === "live") {
        await updateAdminStatus(resource, id, status);
        await loadAdminData();
        return;
      }
    } catch {
      setError("La mise a jour distante a echoue. Retour au dernier etat connu.");
      await loadAdminData();
      return;
    }

    setAdminData((previous) => ({
      ...previous,
      [collectionKey]: previous[collectionKey].map((item) =>
        item.id === id ? { ...item, status } : item
      ),
    }));
  }

  async function syncSettings(settingsPatch) {
    try {
      if (mode === "live") {
        await updateAdminSettings(settingsPatch);
        await loadAdminData();
        return;
      }
    } catch {
      setError("La mise a jour des politiques a echoue. Retour au dernier etat connu.");
      await loadAdminData();
      return;
    }

    setAdminData((previous) => ({
      ...previous,
      settings: {
        ...previous.settings,
        ...settingsPatch,
      },
    }));
  }

  const pageProps = {
    data: adminData,
    mode,
    onUpdateConge: (id, status) => syncStatus("conges", id, status, "conges"),
    onUpdateTeletravail: (id, status) => syncStatus("teletravail", id, status, "teletravail"),
    onUpdateAbsence: (id, status) => syncStatus("absences", id, status, "absences"),
    onUpdateAccident: (id, status) => syncStatus("accidents", id, status, "accidents"),
    onUpdateDocument: (id, status) => syncStatus("documents", id, status, "documents"),
    onUpdateRendezVous: (id, status) => syncStatus("appointments", id, status, "rendezVous"),
    onUpdatePlainte: (id, status) => syncStatus("plaintes", id, status, "plaintes"),
    onUpdateSettings: syncSettings,
  };

  return (
    <div className="app">
      <Sidebar active={page} onChange={setPage} />
      <div className="main">
        <div className="topbar">
          <span className="topbar-title">{PAGE_TITLES[page]}</span>
          <div className="topbar-right">
            <span className={`pill ${mode === "live" ? "approved" : "pending"}`}>
              {mode === "live" ? "SQL live" : "Mode demo"}
            </span>
            <span className="topbar-user">Sophie Duporto - RH</span>
            <div className="avatar" style={{ background: "#E6F1FB", color: "#3e5e7e" }}>SD</div>
          </div>
        </div>
        <div className="content">
          {error && (
            <div className="card" style={{ marginBottom: 16, borderColor: "#f0d6bf" }}>
              <div style={{ color: "#87552b", fontSize: 13 }}>{error}</div>
            </div>
          )}
          <Page {...pageProps} />
        </div>
      </div>
    </div>
  );
}
