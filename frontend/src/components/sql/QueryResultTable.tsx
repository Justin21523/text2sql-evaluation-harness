export function QueryResultTable({ rows = [] }: { rows?: unknown[] }) {
  return <pre className="code-panel">{JSON.stringify(rows, null, 2)}</pre>;
}
