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
import { formatSprintChartLabel, SPRINT_CHART_AXIS_HINT } from '../../utils/sprintChartLabels'
import './VelocityChart.css'



interface VelocityChartProps {

  velocity: DashboardMetrics['velocity']

}



const COMMITTED_COLOR = '#0078D4'

const COMPLETED_COLOR = '#ED7D31'

const CARRY_OVER_COLOR = '#A6A6A6'

const PLANNED_LINE_COLOR = '#ED7D31'

const AVG_VELOCITY_COLOR = '#FFC000'

const COMPLETED_PCT_COLOR = '#70AD47'



const LEGEND_LABELS: Record<string, string> = {

  committed: 'Committed',

  completed: 'Completed',

  carryOver: 'Carry Over',

  plannedLine: 'Planned',

  avgVelocity: 'Avg Velocity',

  completedPct: 'Completed %',

}



function BarValueLabel({ x, y, width, value }: { x?: number; y?: number; width?: number; value?: number }) {

  if (value == null || x == null || y == null || width == null || value === 0) {

    return null

  }

  const anchorY = value < 0 ? y + 14 : y - 6

  return (

    <text x={x + width / 2} y={anchorY} fill="var(--text-h)" fontSize={11} textAnchor="middle">

      {value}

    </text>

  )

}



export default function VelocityChart({ velocity }: VelocityChartProps) {

  const data = velocity.history.map((item) => ({

    name: formatSprintChartLabel(item),

    committed: item.planned,

    completed: item.actual,

    carryOver: item.carry_over,

    plannedLine: item.planned,

    avgVelocity: item.avg_velocity,

    completedPct: item.completed_pct,

  }))



  if (data.length === 0) {

    return <p className="chart-empty">Нет данных по velocity</p>

  }



  return (

    <div className="velocity-chart">

      <p className="chart-axis-hint">{SPRINT_CHART_AXIS_HINT}</p>

      <ResponsiveContainer width="100%" height={360}>

        <ComposedChart data={data} margin={{ top: 28, right: 48, left: 8, bottom: 8 }} barGap={2} barCategoryGap="18%">

          <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />

          <XAxis dataKey="name" tick={{ fontSize: 11 }} interval={0} height={48} />

          <YAxis

            yAxisId="left"

            allowDecimals={false}

            tick={{ fontSize: 12 }}

            label={{

              value: 'Story Points',

              angle: -90,

              position: 'insideLeft',

              style: { fontSize: 12, fill: 'var(--text)' },

              dx: -4,

            }}

          />

          <YAxis

            yAxisId="right"

            orientation="right"

            domain={[0, 140]}

            tick={{ fontSize: 11 }}

            tickFormatter={(v) => `${v}%`}

            label={{

              value: 'Completed %',

              angle: 90,

              position: 'insideRight',

              style: { fontSize: 11, fill: 'var(--text-muted)' },

              dx: 12,

            }}

          />

          <Tooltip

            formatter={(value, name) => {

              const label = LEGEND_LABELS[String(name)] ?? String(name)

              if (name === 'completedPct') {

                return [`${value ?? 0}%`, label]

              }

              return [value ?? 0, label]

            }}

          />

          <Legend verticalAlign="bottom" formatter={(value) => LEGEND_LABELS[value] ?? value} />

          <Bar yAxisId="left" dataKey="committed" name="committed" fill={COMMITTED_COLOR} radius={[3, 3, 0, 0]}>

            <LabelList dataKey="committed" content={<BarValueLabel />} />

          </Bar>

          <Bar yAxisId="left" dataKey="completed" name="completed" fill={COMPLETED_COLOR} radius={[3, 3, 0, 0]}>

            <LabelList dataKey="completed" content={<BarValueLabel />} />

          </Bar>

          <Bar yAxisId="left" dataKey="carryOver" name="carryOver" fill={CARRY_OVER_COLOR} radius={[2, 2, 0, 0]} />

          <Line

            yAxisId="left"

            type="monotone"

            dataKey="plannedLine"

            name="plannedLine"

            stroke={PLANNED_LINE_COLOR}

            strokeWidth={2}

            dot={{ r: 3, fill: PLANNED_LINE_COLOR }}

            legendType="line"

          />

          <Line

            yAxisId="left"

            type="monotone"

            dataKey="avgVelocity"

            name="avgVelocity"

            stroke={AVG_VELOCITY_COLOR}

            strokeWidth={2}

            strokeDasharray="6 4"

            dot={false}

            legendType="line"

          />

          <Line

            yAxisId="right"

            type="monotone"

            dataKey="completedPct"

            name="completedPct"

            stroke={COMPLETED_PCT_COLOR}

            strokeWidth={1.5}

            strokeDasharray="4 3"

            dot={false}

            connectNulls={false}

            legendType="line"

          />

        </ComposedChart>

      </ResponsiveContainer>

    </div>

  )

}


