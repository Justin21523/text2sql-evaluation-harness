import ReactEChartsCore from 'echarts-for-react/lib/core';
import { BarChart, HeatmapChart, PieChart, RadarChart, ScatterChart, TreemapChart } from 'echarts/charts';
import {
  GridComponent,
  LegendComponent,
  RadarComponent,
  TooltipComponent,
  TransformComponent,
  VisualMapComponent
} from 'echarts/components';
import * as echarts from 'echarts/core';
import type { EChartsOption } from 'echarts';
import { CanvasRenderer } from 'echarts/renderers';

echarts.use([
  BarChart,
  HeatmapChart,
  PieChart,
  RadarChart,
  ScatterChart,
  TreemapChart,
  GridComponent,
  LegendComponent,
  RadarComponent,
  TooltipComponent,
  TransformComponent,
  VisualMapComponent,
  CanvasRenderer
]);

const textColor = '#cbd5e1';

export function EChart({ option, height = 280, onChartClick }: { option: EChartsOption; height?: number; onChartClick?: (event: unknown) => void }) {
  const merged: EChartsOption = {
    backgroundColor: 'transparent',
    color: ['#34d399', '#22d3ee', '#f59e0b', '#fb7185', '#a78bfa', '#60a5fa'],
    textStyle: { color: textColor },
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(2, 6, 23, 0.94)',
      borderColor: 'rgba(34, 211, 238, 0.28)',
      textStyle: { color: '#e2e8f0' }
    },
    legend: { textStyle: { color: textColor } },
    grid: { left: 36, right: 18, top: 36, bottom: 36, containLabel: true },
    xAxis: { axisLabel: { color: textColor }, axisLine: { lineStyle: { color: '#334155' } }, splitLine: { lineStyle: { color: '#1e293b' } } },
    yAxis: { axisLabel: { color: textColor }, axisLine: { lineStyle: { color: '#334155' } }, splitLine: { lineStyle: { color: '#1e293b' } } },
    ...option
  };
  return <ReactEChartsCore echarts={echarts} option={merged} style={{ height, width: '100%' }} notMerge lazyUpdate onEvents={onChartClick ? { click: onChartClick } : undefined} />;
}
