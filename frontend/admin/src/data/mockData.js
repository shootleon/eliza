export const employees = [
  { id: 1, name: "Théo Mourvillier", initials: "KB", department: "IT", role: "Développeur", color: "#E6F1FB", textColor: "#185FA5", solde: 12 },
  { id: 2, name: "Lucie Martin", initials: "LM", department: "Finance", role: "Comptable", color: "#EAF3DE", textColor: "#3B6D11", solde: 8 },
  { id: 3, name: "Ahmed Ouali", initials: "AO", department: "Ops", role: "Manager", color: "#EEEDFE", textColor: "#3C3489", solde: 5 },
  { id: 4, name: "Nadia Sow", initials: "NS", department: "Product", role: "Designer", color: "#FAEEDA", textColor: "#854F0B", solde: 18 },
  { id: 5, name: "Marc Lebrun", initials: "ML", department: "Sales", role: "Commercial", color: "#FAECE7", textColor: "#993C1D", solde: 14 },
  { id: 6, name: "Sofia Torres", initials: "ST", department: "Data", role: "Analyste", color: "#FBEAF0", textColor: "#993556", solde: 0 },
  { id: 7, name: "Farid Amrani", initials: "FA", department: "IT", role: "DevOps", color: "#E1F5EE", textColor: "#0F6E56", solde: 10 },
  { id: 8, name: "Yasmine Kaci", initials: "YK", department: "HR", role: "Assistante RH", color: "#E6F1FB", textColor: "#185FA5", solde: 6 },
];

export const conges = [
  { id: 1, employeeId: 1, employee: "Karim Benali", debut: "10 avr.", fin: "14 avr.", duree: 5, solde: 12, status: "pending", date: "02 avr." },
  { id: 2, employeeId: 2, employee: "Lucie Martin", debut: "2 mai", fin: "3 mai", duree: 2, solde: 8, status: "pending", date: "01 avr." },
  { id: 3, employeeId: 3, employee: "Ahmed Ouali", debut: "15 avr.", fin: "19 avr.", duree: 5, solde: 5, status: "approved", date: "30 mars" },
  { id: 4, employeeId: 4, employee: "Nadia Sow", debut: "28 avr.", fin: "2 mai", duree: 5, solde: 18, status: "pending", date: "02 avr." },
  { id: 5, employeeId: 5, employee: "Marc Lebrun", debut: "7 avr.", fin: "8 avr.", duree: 2, solde: 14, status: "approved", date: "29 mars" },
  { id: 6, employeeId: 6, employee: "Sofia Torres", debut: "1 avr.", fin: "5 avr.", duree: 5, solde: 0, status: "refused", date: "28 mars" },
];

export const absences = [
  { id: 1, employee: "Farid Amrani", date: "01 avr.", type: "Absence", motif: "Maladie", justificatif: true, status: "approved" },
  { id: 2, employee: "Yasmine Kaci", date: "02 avr.", type: "Retard", motif: "Transport", justificatif: false, status: "pending" },
  { id: 3, employee: "Thomas Girard", date: "02 avr.", type: "Retard", motif: "Personnel", justificatif: false, status: "pending" },
  { id: 4, employee: "Amina Chekir", date: "31 mars", type: "Absence", motif: "Urgence famille", justificatif: true, status: "approved" },
];

export const documents = [
  { id: 1, employee: "Lucie Martin", type: "Fiche de paie — mars 2025", date: "02 avr.", status: "new" },
  { id: 2, employee: "Karim Benali", type: "Copie contrat de travail", date: "01 avr.", status: "new" },
  { id: 3, employee: "Marc Lebrun", type: "Fiche de paie — fév. 2025", date: "30 mars", status: "sent" },
  { id: 4, employee: "Nadia Sow", type: "Attestation de travail", date: "28 mars", status: "sent" },
];

export const rendezVous = [
  { id: 1, employee: "Nadia Sow", date: "04 avr.", heure: "10h00", motif: "Entretien annuel", status: "confirmed" },
  { id: 2, employee: "Sofia Torres", date: "05 avr.", heure: "14h30", motif: "Suivi congé refusé", status: "pending" },
  { id: 3, employee: "Farid Amrani", date: "07 avr.", heure: "09h00", motif: "Bilan de santé", status: "confirmed" },
];

export const plaintes = [
  { id: 1, date: "02 avr.", heure: "08h42", message: "Problème de communication répété entre les équipes sur les plannings d'horaires. Les informations ne sont pas transmises à temps.", status: "new" },
  { id: 2, date: "01 avr.", heure: "16h15", message: "L'environnement de travail dans le département B est devenu difficile suite à des tensions entre membres. Une médiation serait utile.", status: "new" },
  { id: 3, date: "29 mars", heure: "11h30", message: "Certains avantages promis lors du recrutement ne sont pas respectés. Je souhaite que ce point soit abordé de suite!!.", status: "done" },
];

export const logs = [
  { id: 1, timestamp: "02 avr. 09:14", action: "Congé approuvé", detail: "Ahmed Ouali", par: "Sophie Dupont" },
  { id: 2, timestamp: "01 avr. 16:02", action: "Document envoyé", detail: "Marc Lebrun — Fiche de paie", par: "Sophie Dupont" },
  { id: 3, timestamp: "01 avr. 14:30", action: "Congé refusé", detail: "Sofia Torres", par: "Sophie Dupont" },
  { id: 4, timestamp: "31 mars 11:00", action: "RDV confirmé", detail: "Farid Amrani", par: "Sophie Dupont" },
  { id: 5, timestamp: "30 mars 10:45", action: "Absence traitée", detail: "Amina Chekir", par: "Sophie Dupont" },
  { id: 6, timestamp: "29 mars 15:20", action: "Plainte reçue", detail: "Anonyme #3", par: "Système" },
];
