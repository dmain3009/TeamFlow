import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { DashboardMetrics } from '../../api/client'

interface VelocityChartProps {
  velocity: DashboardMetrics['velocity']
}

export default function VelocityChart({ velocity }: VelocityChartProps) {
  const data = velocity.history.map((item) => ({
    name: item.sprint_name,
    value: item.value,
  }))

  if (data.length === 0) {
    return <p className="chart-empty">Нет данных по velocity</p>
  }

  return (
    <ResponsiveContainer width="100%" height={260}>
      <BarChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
        <XAxis dataKey="name" tick={{ fontSize: 12 }} />
        <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
        <Tooltip />
        <Bar dataKey="value" name="Story Points" fill="#3B82F6" radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  )
}
