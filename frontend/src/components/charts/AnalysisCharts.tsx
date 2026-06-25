import { useTranslation } from 'react-i18next';
import type { RunAnalysis, CompareAnalysis } from '../../api/types';
import { EChart } from './EChart';

function entries(map: Record<string, number> = {}) {
  return Object.entries(map).map(([name, value]) => ({ name, value }));
}

export function ErrorTreemap({ analysis, onSelect }: { analysis?: RunAnalysis; onSelect?: (name: string) => void }) {
  const { t } = useTranslation();
  return (
    <div className="chart-panel">
      <h3 className="mb-2 font-semibold">{t('analytics.errorTreemap')}</h3>
      <EChart
        option={{
          series: [{
            type: 'treemap',
            roam: false,
            breadcrumb: { show: false },
            label: { color: '#e2e8f0' },
            data: (analysis?.distribution_details?.error_type || entries(analysis?.distributions.error_type)).map((item) => ({ ...item, tooltip: { formatter: `${item.name}<br/>${item.value}<br/>${(item as { sample_question_ids?: string[] }).sample_question_ids?.join(', ') || ''}` } }))
          }]
        }}
        onChartClick={(event) => onSelect?.(String((event as { name?: string }).name || ''))}
      />
    </div>
  );
}

export function LatencyHistogram({ analysis }: { analysis?: RunAnalysis }) {
  const { t } = useTranslation();
  const data = analysis?.latency.histogram || [];
  return (
    <div className="chart-panel">
      <h3 className="mb-2 font-semibold">{t('analytics.latencyHistogram')}</h3>
      <EChart option={{
        xAxis: { type: 'category', data: data.map((item) => item.bucket) },
        yAxis: { type: 'value' },
        series: [{ type: 'bar', data: data.map((item) => item.count), barMaxWidth: 32 }]
      }} />
    </div>
  );
}

export function PredictionScatter({ analysis, onSelect }: { analysis?: RunAnalysis; onSelect?: (questionId: string) => void }) {
  const { t } = useTranslation();
  const data = analysis?.scatter || [];
  return (
    <div className="chart-panel">
      <h3 className="mb-2 font-semibold">{t('analytics.predictionScatter')}</h3>
      <EChart option={{
        xAxis: { type: 'category', data: data.map((item) => item.question_id) },
        yAxis: { type: 'value', name: 'ms' },
        series: [{
          type: 'scatter',
          symbolSize: (value: unknown) => {
            const tuple = value as [string, number, number];
            return tuple[2] ? 14 : 10;
          },
          data: data.map((item) => [item.question_id, item.latency_ms, item.correct ? 1 : 0, item.error_type]),
          itemStyle: { color: (params) => ((params.data as unknown[])[2] ? '#34d399' : '#fb7185') }
        }]
      }} onChartClick={(event) => {
        const data = (event as { data?: unknown[] }).data;
        if (Array.isArray(data)) onSelect?.(String(data[0]));
      }} />
    </div>
  );
}

export function AccuracyByGroup({ analysis, groupKey, onSelect }: { analysis?: RunAnalysis; groupKey: 'difficulty' | 'tags' | 'retrieved_tables'; onSelect?: (name: string) => void }) {
  const { t } = useTranslation();
  const data = analysis?.groups[groupKey] || [];
  return (
    <div className="chart-panel">
      <h3 className="mb-2 font-semibold">{t(`analytics.${groupKey}`)}</h3>
      <EChart option={{
        xAxis: { type: 'category', data: data.map((item) => item.name) },
        yAxis: { type: 'value', min: 0, max: 1 },
        tooltip: { formatter: (params: unknown) => {
          const index = Number((params as { dataIndex?: number }).dataIndex || 0);
          const item = data[index];
          return `${item?.name || ''}<br/>${Number(item?.accuracy || 0).toFixed(3)}<br/>${item?.sample_question_ids?.join(', ') || ''}`;
        } },
        series: [{ type: 'bar', data: data.map((item) => Number(item.accuracy.toFixed(3))), barMaxWidth: 32 }]
      }} onChartClick={(event) => onSelect?.(String((event as { name?: string }).name || ''))} />
    </div>
  );
}

export function MatrixHeatmap({ title, matrix }: { title: string; matrix?: { x: string[]; y: string[]; data: number[][] } }) {
  return (
    <div className="chart-panel">
      <h3 className="mb-2 font-semibold">{title}</h3>
      <EChart option={{
        xAxis: { type: 'category', data: matrix?.x || [] },
        yAxis: { type: 'category', data: matrix?.y || [] },
        visualMap: { min: 0, max: Math.max(...(matrix?.data || [[0, 0, 0]]).map((item) => item[2]), 1), calculable: true, orient: 'horizontal', bottom: 0, textStyle: { color: '#cbd5e1' } },
        series: [{ type: 'heatmap', data: matrix?.data || [], label: { show: true, color: '#e2e8f0' } }]
      }} height={340} />
    </div>
  );
}

export function SimpleBarChart({ title, data, valueKey = 'value' }: { title: string; data?: Array<Record<string, string | number>>; valueKey?: string }) {
  const rows = data || [];
  return (
    <div className="chart-panel">
      <h3 className="mb-2 font-semibold">{title}</h3>
      <EChart option={{
        xAxis: { type: 'category', data: rows.map((item) => String(item.name || item.run_id || '')) },
        yAxis: { type: 'value' },
        series: [{ type: 'bar', data: rows.map((item) => Number(item[valueKey] || 0)), barMaxWidth: 32 }]
      }} />
    </div>
  );
}

export function TrendLineChart({ title, data, keys }: { title: string; data?: Array<Record<string, unknown>>; keys: string[] }) {
  const rows = data || [];
  return (
    <div className="chart-panel">
      <h3 className="mb-2 font-semibold">{title}</h3>
      <EChart option={{
        legend: {},
        xAxis: { type: 'category', data: rows.map((item) => String(item.run_id || '').slice(-6)) },
        yAxis: { type: 'value' },
        series: keys.map((key) => ({ name: key, type: 'line', smooth: true, data: rows.map((item) => Number(item[key] || 0)) }))
      }} />
    </div>
  );
}

export function RunRadar({ analysis }: { analysis?: RunAnalysis }) {
  const { t } = useTranslation();
  const kpis = analysis?.kpis || {};
  return (
    <div className="chart-panel">
      <h3 className="mb-2 font-semibold">{t('analytics.runRadar')}</h3>
      <EChart option={{
        radar: {
          indicator: [
            { name: t('metrics.executionAccuracy'), max: 1 },
            { name: t('metrics.validSqlRate'), max: 1 },
            { name: t('metrics.unsafeRejectionRate'), max: 1 },
            { name: t('analytics.correctionRate'), max: 1 }
          ],
          axisName: { color: '#cbd5e1' },
          splitLine: { lineStyle: { color: '#334155' } },
          splitArea: { areaStyle: { color: ['rgba(15,23,42,0.6)', 'rgba(30,41,59,0.35)'] } }
        },
        series: [{
          type: 'radar',
          data: [{ value: [kpis.execution_accuracy || 0, kpis.valid_sql_rate || 0, kpis.unsafe_rejection_rate || 0, kpis.correction_rate || 0] }]
        }]
      }} />
    </div>
  );
}

export function CompareHeatmap({ analysis }: { analysis?: CompareAnalysis }) {
  const { t } = useTranslation();
  const data = analysis?.heatmap || [];
  const x = [...new Set(data.map((item) => item.retrieval))];
  const y = [...new Set(data.map((item) => `${item.adapter}/${item.template_id}`))];
  const points = data.map((item) => [x.indexOf(item.retrieval), y.indexOf(`${item.adapter}/${item.template_id}`), Number(item.execution_accuracy.toFixed(3))]);
  return (
    <div className="chart-panel">
      <h3 className="mb-2 font-semibold">{t('analytics.matrixHeatmap')}</h3>
      <EChart option={{
        tooltip: { position: 'top' },
        xAxis: { type: 'category', data: x },
        yAxis: { type: 'category', data: y },
        visualMap: { min: 0, max: 1, calculable: true, orient: 'horizontal', left: 'center', bottom: 0, textStyle: { color: '#cbd5e1' } },
        series: [{ type: 'heatmap', data: points, label: { show: true, color: '#e2e8f0' } }]
      }} height={340} />
    </div>
  );
}

export function CompareScatter({ analysis }: { analysis?: CompareAnalysis }) {
  const { t } = useTranslation();
  const data = analysis?.heatmap || [];
  return (
    <div className="chart-panel">
      <h3 className="mb-2 font-semibold">{t('analytics.accuracyLatencyScatter')}</h3>
      <EChart option={{
        xAxis: { type: 'value', name: t('metrics.latency') },
        yAxis: { type: 'value', name: t('metrics.executionAccuracy'), min: 0, max: 1 },
        series: [{ type: 'scatter', symbolSize: 14, data: data.map((item) => [item.avg_latency, item.execution_accuracy, item.run_id]) }]
      }} />
    </div>
  );
}
