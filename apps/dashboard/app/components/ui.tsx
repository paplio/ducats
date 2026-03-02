import type { ReactNode } from "react";

export function PageHeader({ title, subtitle }: { title: string; subtitle: string }) {
  return (
    <section className="pageHeader">
      <h1>{title}</h1>
      <p>{subtitle}</p>
    </section>
  );
}

export function StatCard({ label, value, className }: { label: string; value: ReactNode; className?: string }) {
  return (
    <section className={`card ${className ?? ""}`}>
      <div className="label">{label}</div>
      <div className="value">{value}</div>
    </section>
  );
}

export function Panel({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="card panel">
      <h2>{title}</h2>
      {children}
    </section>
  );
}

export function EmptyState({ text }: { text: string }) {
  return <p className="empty">{text}</p>;
}
