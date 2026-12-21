import "./profile.css";

/** value: dominio en 0..1. Fuera de rango se recorta; no numérico cuenta como 0. */
export function MasteryBar({ value, label }: { value: number; label: string }) {
  const pct = Number.isFinite(value) ? Math.round(Math.min(1, Math.max(0, value)) * 100) : 0;
  return (
    <div className="mastery">
      <div className="mastery-track" role="progressbar" aria-label={`Dominio de ${label}`}
        aria-valuemin={0} aria-valuemax={100} aria-valuenow={pct}>
        <div className="mastery-fill" style={{ width: `${pct}%` }} />
      </div>
      <span className="mastery-value">{pct}%</span>
    </div>
  );
}
