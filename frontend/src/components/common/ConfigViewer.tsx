export function ConfigViewer({ value }: { value: unknown }) {
  return <pre className="code-panel">{JSON.stringify(value, null, 2)}</pre>;
}
