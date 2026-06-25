import { SqlDiffViewer } from '../sql/SqlDiffViewer';

export function PromptReplayDiff({ prompt, generated, gold }: { prompt: string; generated: string; gold: string }) {
  return <div className="grid gap-3"><pre className="code-panel max-h-56">{prompt}</pre><SqlDiffViewer generated={generated} gold={gold} /></div>;
}
