import "./profile.css";

interface Props {
  label: string;
  value: number; // 0-100
}

export function MasteryBar({ label, value }: Props) {
  const pct = Number.isFinite(value) ? Math.round(Math.min(100, Math.max(0, value))) : 0;

  return (
    <div className="mastery">
      <div className="mastery-head">
        <span>{label}</span>
        <span>{pct}%</span>
      </div>
      <div
        className="mastery-track"
        role="progressbar"
        aria-label={`Dominio de ${label}`}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={pct}
      >
        <div className="mastery-fill" style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
