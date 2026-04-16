import { useEffect, useState } from "react";

export default function Politiques({ data, onUpdateSettings }) {
  const settings = data?.settings || {};
  const [teleworkMax, setTeleworkMax] = useState(settings.telework_max_days_per_week || 2);
  const [navigoEnabled, setNavigoEnabled] = useState(Boolean(settings.pass_navigo_enabled));

  useEffect(() => {
    setTeleworkMax(settings.telework_max_days_per_week || 2);
    setNavigoEnabled(Boolean(settings.pass_navigo_enabled));
  }, [settings.telework_max_days_per_week, settings.pass_navigo_enabled]);

  return (
    <div className="policy-grid">
      <div className="card">
        <div className="card-header">
          <span className="card-title">Politique teletravail</span>
        </div>
        <div className="policy-copy">
          Limite hebdomadaire actuellement appliquee par le bot et visible dans l'admin panel.
        </div>
        <div className="policy-row">
          <label className="policy-label" htmlFor="telework-max">
            Jours max / semaine
          </label>
          <input
            id="telework-max"
            className="policy-input"
            type="number"
            min="0"
            max="7"
            value={teleworkMax}
            onChange={(event) => setTeleworkMax(Number(event.target.value))}
          />
        </div>
        <button
          className="btn primary"
          onClick={() => onUpdateSettings({ telework_max_days_per_week: teleworkMax })}
        >
          Enregistrer
        </button>
      </div>

      <div className="card">
        <div className="card-header">
          <span className="card-title">Pass Navigo</span>
        </div>
        <div className="policy-copy">
          Active ou desactive la prise en charge a {settings.pass_navigo_coverage_percent || 50}% dans les reponses du bot.
        </div>
        <div className="policy-toggle">
          <button
            className={`btn ${navigoEnabled ? "approve" : ""}`}
            onClick={() => {
              const nextValue = !navigoEnabled;
              setNavigoEnabled(nextValue);
              onUpdateSettings({ pass_navigo_enabled: nextValue });
            }}
          >
            {navigoEnabled ? "Option active" : "Option inactive"}
          </button>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <span className="card-title">Transmission securisee</span>
        </div>
        <div className="policy-copy">
          Le bot demande confirmation avant envoi et les justificatifs recus sont stockes cote serveur pour consultation depuis l'admin panel.
        </div>
      </div>
    </div>
  );
}
