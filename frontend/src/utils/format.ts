export function titleize(value: string): string {
  return value
    .replace(/_/g, " ")
    .replace(/\b\w/g, (match) => match.toUpperCase());
}

export function formatScore(value: number): string {
  return `${Math.round(value * 100)}%`;
}

export function toTagString(values: string[]): string {
  return values.filter(Boolean).join(" • ");
}
