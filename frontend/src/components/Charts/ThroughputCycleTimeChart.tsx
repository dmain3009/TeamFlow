import {
  Bar,
  CartesianGrid,
  ComposedChart,
  LabelList,
  Legend,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { DashboardMetrics } from '../../api/client'
import { formatSprintChartLabel } from '../../utils/sprintChartLabels'
import './ThroughputCycleTimeChart.css'

interface ThroughputCycleTimeChartProps {
  data: DashboardMetrics['throughput_cycle_time']
}

const THROUGHPUT_COLOR = '#ED7D31'
const P75_COLOR = '#4472C4'
const P75_ROLLING_COLOR = '#A5A5A5'

const LEGEND_LABELS: Record<string, string> = {
  throughput: 'Sprint Throughput',
  p75CycleTime: 'Sprint P75 Cycletime',
  p75Rolling: 'P75 Cycletime (last 4 sprints)',
}

function BarValueLabel({ x, y, width, value }: { x?: number; y?: number; width?: number; value?: number }) {
  if (value == null || x == null || y == null || width == null || value === 0) {
    return null
  }
  return (
    <text x={x + width / 2} y={y - 6} fill="var(--text-h)" fontSize={11} textAnchor="middle">
      {value}
    </text>
  )
}

function chartMax(value: number): number {
  return Math.max(Math.ceil(value * 1.15), 1)
}

export default function ThroughputCycleTimeChart({ data }: ThroughputCycleTimeChartProps) {
  const chartData = data.history.map((item) => ({
    name: formatSprintChartLabel(item),
    throughput: item.throughput,
    p75CycleTime: item.p75_cycle_time_days,
    p75Rolling: item.p75_cycle_time_rolling_4_days,
  }))

  if (chartData.length === 0) {
    return <p className="chart-empty">Нет данных по throughput и cycle time</p>
  }

  const maxThroughput = Math.max(...chartData.map((d) => d.throughput), 1)
  const cycleValues = chartData.flatMap((d) => [d.p75CycleTime, d.p75Rolling].filter((v): v is number => v != null))
  const maxCycle = cycleValues.length > 0 ? Math.max(...cycleValues) : 1

  const leftMax = chartMax(maxThroughput)
  const rightMax = chartMax(maxCycle)

  return (
    <div className="throughput-cycle-chart">
      <ResponsiveContainer width="100%" height={360}>
        <ComposedChart data={chartData} margin={{ top: 28, right: 48, left: 8, bottom: 8 }} barCategoryGap="22%">
          <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
          <XAxis dataKey="name" tick={{ fontSize: 11 }} interval={0} height={48} />
          <YAxis
            yAxisId="left"
            domain={[0, leftMax]}
            allowDecimals={false}
            tick={{ fontSize: 12 }}
            label={{
              value: 'Sprint Throughput',
              angle: -90,
              position: 'insideLeft',
              style: { fontSize: 12, fill: 'var(--text)' },
              dx: -4,
            }}
          />
          <YAxis
            yAxisId="right"
            orientation="right"
            domain={[0, rightMax]}
            tick={{ fontSize: 12 }}
            label={{
              value: 'Sprint P75 Cycletime (days)',
              angle: 90,
              position: 'insideRight',
              style: { fontSize: 11, fill: 'var(--text-muted)' },
              dx: 12,
            }}
          />
          <Tooltip
            formatter={(value, name) => {
              const label = LEGEND_LABELS[String(name)] ?? String(name)
              if (name === 'p75CycleTime' || name === 'p75Rolling') {
                return [`${value ?? '—'} days`, label]
              }
              return [value ?? 0, label]
            }}
          />
          <Legend verticalAlign="bottom" formatter={(value) => LEGEND_LABELS[value] ?? value} />
          <Bar
            yAxisId="left"
            dataKey="throughput"
            name="throughput"
            fill={THROUGHPUT_COLOR}
            radius={[3, 3, 0, 0]}
          >
            <LabelList dataKey="throughput" content={<BarValueLabel />} />
          </Bar>
          <Line
            yAxisId="right"
            type="monotone"
            dataKey="p75CycleTime"
            name="p75CycleTime"
            stroke={P75_COLOR}
            strokeWidth={2}
            dot={{ r: 3, fill: P75_COLOR }}
            connectNulls={false}
            legendType="line"
          />
          <Line
            yAxisId="right"
            type="monotone"
            dataKey="p75Rolling"
            name="p75Rolling"
            stroke={P75_ROLLING_COLOR}
            strokeWidth={2}
            strokeDasharray="6 4"
            dot={false}
            connectNulls={false}
            legendType="line"
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  )
}
