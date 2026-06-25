export function SqlEditor({ value, onChange }: { value: string; onChange: (value: string) => void }) {
  return <textarea aria-label="sql-editor" className="app-input min-h-52 w-full font-mono text-sm" value={value} onChange={(event) => onChange(event.target.value)} />;
}
