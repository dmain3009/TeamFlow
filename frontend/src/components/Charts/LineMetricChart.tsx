import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

interface LineMetricChartProps {
  data: Array<{ date: string; value: number }>
  valueLabel: string
  color?: string
  emptyMessage: string
}

export default function LineMetricChart({
  data,
  valueLabel,
  color = '#8B5CF6',
  emptyMessage,
}: LineMetricChartProps) {
  if (data.length === 0) {
    return <p className="chart-empty">{emptyMessage}</p>
  }

  return (
    <ResponsiveContainer width="100%" height={240}>
      <LineChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
        <XAxis dataKey="date" tick={{ fontSize: 11 }} />
        <YAxis tick={{ fontSize: 12 }} />
        <Tooltip />
        <Line
          type="monotone"
          dataKey="value"
          name={valueLabel}
          stroke={color}
          strokeWidth={2}
          dot={{ r: 3 }}
        />
      </LineChart>
    </ResponsiveContainer>
  )
}
