export function inr(value: number): string {
  return `INR ${value.toFixed(2)}`;
}

export function pct(value: number): string {
  return `${(value * 100).toFixed(2)}%`;
}

export function signClass(value: number): string {
  if (value > 0) return "pos";
  if (value < 0) return "neg";
  return "neu";
}
