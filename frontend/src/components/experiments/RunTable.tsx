import type { Run } from '../../api/types';
import { StatusBadge } from '../common/StatusBadge';

export function RunTable({ runs }: { runs: Run[] }) {
  return (
    <table className="app-table">
      <tbody>{runs.map((run) => <tr key={run.run_id}><td className="p-2 font-medium">{run.run_id}</td><td>{run.template_id}</td><td>{run.schema_retrieval_strategy}</td><td><StatusBadge status={run.status} /></td></tr>)}</tbody>
    </table>
  );
}
