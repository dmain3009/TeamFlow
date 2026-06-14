import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { DashboardMetrics } from '../../api/client'
import { TASK_STATUS_LABELS, type TaskStatus } from '../../api/types'
import { CFD_STATUS_ORDER, STATUS_COLORS } from '../../constants/statusColors'
import './CfdChart.css'

interface CfdChartProps {
  cfd: DashboardMetrics['cfd']
}

interface CfdTooltipEntry {
  dataKey?: string | number
  name?: string
  value?: number
  color?: string
}

interface CfdTooltipProps {
  active?: boolean
  payload?: CfdTooltipEntry[]
  label?: string
}

function activeStatuses(cfd: DashboardMetrics['cfd']): TaskStatus[] {
  return CFD_STATUS_ORDER.filter((status) =>
    (cfd.series[status] ?? []).some((value) => value > 0),
  )
}

function CfdTooltip({ active, payload, label }: CfdTooltipProps) {
  if (!active || !payload?.length) {
    return null
  }

  const rows = payload
    .filter((entry) => typeof entry.value === 'number' && entry.value > 0)
    .sort(
      (a, b) =>
        CFD_STATUS_ORDER.indexOf(a.dataKey as TaskStatus) -
        CFD_STATUS_ORDER.indexOf(b.dataKey as TaskStatus),
    )
  const total = rows.reduce((sum, entry) => sum + (entry.value as number), 0)

  return (
    <div className="cfd-tooltip">
      <div className="cfd-tooltip__date">{label}</div>
      <div className="cfd-tooltip__total">Всего задач: {total}</div>
      {rows.map((entry) => (
        <div key={String(entry.dataKey)} className="cfd-tooltip__row">
          <span
            className="cfd-tooltip__swatch"
            style={{ backgroundColor: entry.color }}
          />
          {entry.name}: {entry.value}
        </div>
      ))}
    </div>
  )
}

export default function CfdChart({ cfd }: CfdChartProps) {
  if (cfd.dates.length === 0) {
    return <p className="chart-empty">Нет данных CFD</p>
  }

  const statuses = activeStatuses(cfd)

  const data = cfd.dates.map((date, index) => {
    const point: Record<string, string | number> = { date }
    for (const status of statuses) {
      point[status] = cfd.series[status]?.[index] ?? 0
    }
    return point
  })

  return (
    <ResponsiveContainer width="100%" height={280}>
      <AreaChart
        className="cfd-chart"
        data={data}
        margin={{ top: 8, right: 8, left: 0, bottom: 0 }}
      >
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
        <XAxis dataKey="date" tick={{ fontSize: 11 }} />
        <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
        <Tooltip content={<CfdTooltip />} />
        <Legend />
        {statuses.map((status) => (
          <Area
            key={status}
            type="stepAfter"
            dataKey={status}
            name={TASK_STATUS_LABELS[status]}
            stackId="cfd"
            stroke={STATUS_COLORS[status]}
            fill={STATUS_COLORS[status]}
            fillOpacity={0.75}
            isAnimationActive={false}
          />
        ))}
      </AreaChart>
    </ResponsiveContainer>
  )
}
