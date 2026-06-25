export function MetricCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="app-card">
      <div className="text-sm text-slate-400">{label}</div>
      <div className="mt-2 text-2xl font-semibold text-cyan-50">{value}</div>
    </div>
  );
}
