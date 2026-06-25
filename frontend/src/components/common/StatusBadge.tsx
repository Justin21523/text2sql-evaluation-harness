export function StatusBadge({ status }: { status: string }) {
  const tone = status === 'completed' || status === 'valid' || status === 'success' ? 'bg-emerald-400/15 text-emerald-200 ring-1 ring-emerald-300/30' : 'bg-amber-400/15 text-amber-200 ring-1 ring-amber-300/30';
  return <span className={`rounded px-2 py-1 text-xs font-medium ${tone}`}>{status}</span>;
}
