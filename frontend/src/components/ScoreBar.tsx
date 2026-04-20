import { formatScore } from "../utils/format";

type ScoreBarProps = {
  label: string;
  value: number;
};

export function ScoreBar({ label, value }: ScoreBarProps) {
  return (
    <div className="score-row">
      <div className="score-label">
        <span>{label}</span>
        <strong>{formatScore(value)}</strong>
      </div>
      <div className="score-track">
        <div className="score-fill" style={{ width: `${Math.max(8, value * 100)}%` }} />
      </div>
    </div>
  );
}
