# HRflow — Admin Panel

## Lancer le projet

npm install

npm run dev

# http://localhost:5173

## Structure du projet

```
src/
├── components/
│   └── Sidebar.jsx          # Navigation latérale
├── pages/
│   ├── Dashboard.jsx        # Vue d'ensemble + KPIs
│   ├── Conges.jsx           # Demandes de congé (approbation/refus)
│   ├── Absences.jsx         # Absences & retards
│   ├── Documents.jsx        # Demandes de fiches de paie / contrats
│   ├── RendezVous.jsx       # Prise de rendez-vous RH
│   ├── Plaintes.jsx         # Plaintes anonymes
│   ├── Employes.jsx         # Gestion des employés
│   └── Logs.jsx             # Historique des actions
├── data/
│   └── mockData.js          # ⚠️ Données mockées — à remplacer par des appels API
├── styles/
│   └── global.css           # Styles globaux
├── App.jsx                  # Routing principal
└── main.jsx                 # Point d'entrée
```

## Sections disponibles

| Section | Description |
|---------|-------------|
| Dashboard | KPIs globaux + aperçu des demandes récentes |
| Congés | Liste des demandes avec filtres, approbation/refus |
| Absences | Absences et retards avec suivi des justificatifs |
| Documents | Fiches de paie et copies de contrat à envoyer |
| Rendez-vous | Planning des RDV RH |
| Plaintes anonymes | Gestion confidentielle des signalements |
| Employés | Annuaire avec recherche |
| Historique | Log de toutes les actions RH |
