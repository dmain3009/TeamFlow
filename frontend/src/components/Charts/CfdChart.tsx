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
import { CFD_STATUS_ORDER, STATUS_COLORS } from '../../constants/statusColors'
import { TASK_STATUS_LABELS } from '../../api/types'

interface CfdChartProps {
  cfd: DashboardMetrics['cfd']
}

export default function CfdChart({ cfd }: CfdChartProps) {
  if (cfd.dates.length === 0) {
    return <p className="chart-empty">Нет данных CFD</p>
  }

  const data = cfd.dates.map((date, index) => {
    const point: Record<string, string | number> = { date }
    for (const status of CFD_STATUS_ORDER) {
      point[status] = cfd.series[status]?.[index] ?? 0
    }
    return point
  })

  return (
    <ResponsiveContainer width="100%" height={280}>
      <AreaChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
        <XAxis dataKey="date" tick={{ fontSize: 11 }} />
        <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
        <Tooltip />
        <Legend />
        {CFD_STATUS_ORDER.map((status) => (
          <Area
            key={status}
            type="monotone"
            dataKey={status}
            name={TASK_STATUS_LABELS[status]}
            stackId="cfd"
            stroke={STATUS_COLORS[status]}
            fill={STATUS_COLORS[status]}
            fillOpacity={0.75}
          />
        ))}
      </AreaChart>
    </ResponsiveContainer>
  )
}
