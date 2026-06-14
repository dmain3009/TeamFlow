import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { DashboardMetrics } from '../../api/client'
import { TASK_STATUS_LABELS, type TaskStatus } from '../../api/types'
import { STATUS_COLORS } from '../../constants/statusColors'
import LineMetricChart from './LineMetricChart'

type TaskOverview = DashboardMetrics['task_overview']

interface TaskOverviewSectionProps {
  overview: TaskOverview
}

function IncompleteByTeamChart({ items }: { items: TaskOverview['incomplete_by_team'] }) {
  if (items.length === 0) {
    return <p className="chart-empty">Нет незавершённых задач</p>
  }

  const data = items.map((item) => ({
    name: item.team_name,
    count: item.count,
  }))

  return (
    <ResponsiveContainer width="100%" height={240}>
      <BarChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
        <XAxis dataKey="name" tick={{ fontSize: 11 }} />
        <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
        <Tooltip />
        <Bar dataKey="count" name="Задачи" fill="#EC4899" radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  )
}

function TaskStatusDonutChart({ items }: { items: TaskOverview['by_status'] }) {
  if (items.length === 0) {
    return <p className="chart-empty">Нет задач</p>
  }

  const data = items.map((item) => ({
    name: TASK_STATUS_LABELS[item.status as TaskStatus],
    value: item.count,
    status: item.status,
  }))
  const total = data.reduce((sum, item) => sum + item.value, 0)

  return (
    <ResponsiveContainer width="100%" height={240}>
      <PieChart>
        <Pie
          data={data}
          dataKey="value"
          nameKey="name"
          innerRadius={55}
          outerRadius={85}
          paddingAngle={2}
        >
          {data.map((entry) => (
            <Cell key={entry.status} fill={STATUS_COLORS[entry.status as TaskStatus]} />
          ))}
        </Pie>
        <Tooltip />
        <Legend />
        <text
          x="50%"
          y="50%"
          textAnchor="middle"
          dominantBaseline="middle"
          className="donut-center-label"
          fill="var(--text-h)"
          fontSize={20}
          fontWeight={600}
        >
          {total}
        </text>
      </PieChart>
    </ResponsiveContainer>
  )
}

function OpenByAssigneeChart({ items }: { items: TaskOverview['open_by_assignee'] }) {
  if (items.length === 0) {
    return <p className="chart-empty">Нет активных задач у исполнителей</p>
  }

  const data = items.map((item) => ({
    name: item.assignee_name,
    count: item.count,
  }))

  return (
    <ResponsiveContainer width="100%" height={240}>
      <BarChart data={data} layout="vertical" margin={{ top: 8, right: 8, left: 8, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
        <XAxis type="number" allowDecimals={false} tick={{ fontSize: 12 }} />
        <YAxis type="category" dataKey="name" width={100} tick={{ fontSize: 11 }} />
        <Tooltip />
        <Bar dataKey="count" name="Задачи" fill="#6366F1" radius={[0, 4, 4, 0]} />
      </BarChart>
    </ResponsiveContainer>
  )
}

export default function TaskOverviewSection({ overview }: TaskOverviewSectionProps) {
  const trendData = overview.completion_trend.map((item) => ({
    date: item.date,
    value: item.count,
  }))

  return (
    <section className="task-overview">
      <h2 className="dashboard-section-title">Обзор задач</h2>

      <div className="kpi-grid kpi-grid--task-summary">
        <div className="kpi-card">
          <div className="kpi-card__label">Завершено</div>
          <div className="kpi-card__value kpi-card__value--success">{overview.summary.completed}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-card__label">Незавершено</div>
          <div className="kpi-card__value">{overview.summary.incomplete}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-card__label">Заблокировано</div>
          <div className="kpi-card__value kpi-card__value--danger">{overview.summary.blocked}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-card__label">Всего задач</div>
          <div className="kpi-card__value">{overview.summary.total}</div>
        </div>
      </div>

      <div className="charts-grid">
        <div className="chart-card">
          <h3>Незавершённые по команде</h3>
          <IncompleteByTeamChart items={overview.incomplete_by_team} />
        </div>
        <div className="chart-card">
          <h3>Задачи по статусу</h3>
          <TaskStatusDonutChart items={overview.by_status} />
        </div>
        <div className="chart-card">
          <h3>Активные задачи по исполнителю</h3>
          <OpenByAssigneeChart items={overview.open_by_assignee} />
        </div>
        <div className="chart-card">
          <h3>Завершение задач по неделям</h3>
          <LineMetricChart
            data={trendData}
            valueLabel="Завершено"
            color="#10B981"
            emptyMessage="Нет завершённых задач за период"
          />
        </div>
      </div>
    </section>
  )
}
