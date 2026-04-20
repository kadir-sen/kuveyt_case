type StatCardProps = {
  label: string;
  value: number | string;
  helper: string;
};

export function StatCard({ label, value, helper }: StatCardProps) {
  return (
    <article className="stat-card">
      <p className="eyebrow">{label}</p>
      <strong>{value}</strong>
      <span>{helper}</span>
    </article>
  );
}
