import type { BadCase } from '../../api/types';

export function BadCaseTable({ cases, onSelect }: { cases: BadCase[]; onSelect: (item: BadCase) => void }) {
  return (
    <table className="app-table">
      <tbody>{cases.map((item) => <tr key={item.case_id} className="cursor-pointer hover:bg-slate-900" onClick={() => onSelect(item)}><td className="p-2 font-medium">{item.case_id}</td><td>{item.case_type}</td><td>{item.question_id}</td><td>{item.replay_status}</td></tr>)}</tbody>
    </table>
  );
}
