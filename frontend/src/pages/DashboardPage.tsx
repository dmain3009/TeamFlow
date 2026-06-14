import { useCallback, useEffect, useMemo, useState } from 'react'
import { apiRequest, exportMetrics } from '../api/client'
import type { PaginatedResponse, Project, Sprint, Team } from '../api/types'
import Button from '../components/common/Button'
import Modal from '../components/common/Modal'
import Toast from '../components/common/Toast'
import CfdChart from '../components/Charts/CfdChart'
import TaskOverviewSection from '../components/Charts/TaskOverviewSection'
import ThroughputCycleTimeChart from '../components/Charts/ThroughputCycleTimeChart'
import VelocityChart from '../components/Charts/VelocityChart'
import WipGauge from '../components/Charts/WipGauge'
import DashboardFilters, {
  toApiFilters,
  type DashboardFilterState,
} from '../components/Filters/DashboardFilters'
import { useAuth } from '../context/AuthContext'
import { isDashboardEmpty, useDashboardMetrics } from '../hooks/useDashboardMetrics'
import {
  describeFilterScope,
  filterStateFromSearch,
  filterStateToSearch,
  hasCfdChart,
  hasSprintTrendCharts,
  hasTaskOverview,
} from '../utils/dashboardFilters'
import './DashboardPage.css'
import '../components/common/common.css'

function DashboardSkeleton() {
  return (
    <>
      <div className="kpi-grid">
        {Array.from({ length: 5 }).map((_, i) => (
          <div key={i} className="skeleton skeleton--kpi" />
        ))}
      </div>
      <div className="charts-grid">
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="chart-card">
            <div className="skeleton skeleton--chart" />
          </div>
        ))}
      </div>
    </>
  )
}

interface ExportModalProps {
  open: boolean
  onClose: () => void
  filters: ReturnType<typeof toApiFilters>
  onError: (message: string) => void
}

function ExportMetricsModal({ open, onClose, filters, onError }: ExportModalProps) {
  const [format, setFormat] = useState<'csv' | 'json'>('csv')
  const [includeTasks, setIncludeTasks] = useState(false)
  const [downloading, setDownloading] = useState(false)

  async function handleDownload() {
    if (!filters) return
    setDownloading(true)
    try {
      const blob = await exportMetrics(format, filters, includeTasks)
      const date = new Date().toISOString().slice(0, 10)
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `teamflow_metrics_${date}.${format}`
      link.click()
      URL.revokeObjectURL(url)
      onClose()
    } catch (err) {
      onError(err instanceof Error ? err.message : 'Ошибка экспорта')
    } finally {
      setDownloading(false)
    }
  }

  return (
    <Modal
      title="Экспорт метрик"
      open={open}
      onClose={onClose}
      footer={
        <>
          <Button onClick={onClose} disabled={downloading}>
            Отмена
          </Button>
          <Button variant="primary" onClick={handleDownload} disabled={downloading || !filters}>
            {downloading ? 'Скачивание…' : 'Скачать'}
          </Button>
        </>
      }
    >
      <div className="export-form">
        <label>
          <input
            type="radio"
            name="format"
            checked={format === 'csv'}
            onChange={() => setFormat('csv')}
          />
          CSV
        </label>
        <label>
          <input
            type="radio"
            name="format"
            checked={format === 'json'}
            onChange={() => setFormat('json')}
          />
          JSON
        </label>
        <label>
          <input
            type="checkbox"
            checked={includeTasks}
            onChange={(e) => setIncludeTasks(e.target.checked)}
          />
          Включить список задач
        </label>
        {downloading && <p className="export-progress">Подготовка файла…</p>}
      </div>
    </Modal>
  )
}

export default function DashboardPage() {
  const { user } = useAuth()
  const [projects, setProjects] = useState<Project[]>([])
  const [teams, setTeams] = useState<Team[]>([])
  const [sprints, setSprints] = useState<Sprint[]>([])
  const [filterState, setFilterState] = useState<DashboardFilterState>({
    project_id: null,
    team_id: null,
    sprint_id: null,
    from: '',
    to: '',
    mode: 'sprint',
  })
  const [optionsLoading, setOptionsLoading] = useState(true)
  const [toastError, setToastError] = useState<string | null>(null)
  const [exportOpen, setExportOpen] = useState(false)

  const apiFilters = useMemo(() => toApiFilters(filterState), [filterState])
  const { data, loading, error } = useDashboardMetrics(apiFilters)

  const canExport = user?.role === 'admin' || user?.role === 'manager'

  const loadOptions = useCallback(async () => {
    setOptionsLoading(true)
    try {
      const [projectsData, teamsData, sprintsData] = await Promise.all([
        apiRequest<PaginatedResponse<Project>>('/projects'),
        apiRequest<PaginatedResponse<Team>>('/teams'),
        apiRequest<PaginatedResponse<Sprint>>('/sprints'),
      ])
      setProjects(projectsData.items)
      setTeams(teamsData.items)
      setSprints(sprintsData.items)

      const defaultProject = projectsData.items.find((p) => p.id === 1) ?? projectsData.items[0]
      const defaultSprint = sprintsData.items.find((s) => s.id === 3 && s.project_id === defaultProject?.id)

      if (defaultProject) {
        const urlPatch = filterStateFromSearch(new URLSearchParams(window.location.search))
        setFilterState((prev) => ({
          ...prev,
          ...urlPatch,
          project_id: urlPatch.project_id ?? defaultProject.id,
          sprint_id: urlPatch.sprint_id ?? (urlPatch.mode === 'date_range' ? null : defaultSprint?.id ?? null),
          mode: urlPatch.mode ?? 'sprint',
        }))
      }
    } catch (err) {
      setToastError(err instanceof Error ? err.message : 'Ошибка загрузки фильтров')
    } finally {
      setOptionsLoading(false)
    }
  }, [])

  useEffect(() => {
    loadOptions()
  }, [loadOptions])

  useEffect(() => {
    if (error) setToastError(error)
  }, [error])

  useEffect(() => {
    if (!filterState.project_id || optionsLoading) return
    const query = filterStateToSearch(filterState)
    const next = `${window.location.pathname}?${query}`
    if (`${window.location.pathname}${window.location.search}` !== next) {
      window.history.replaceState(null, '', next)
    }
  }, [filterState, optionsLoading])

  const filterScope = useMemo(
    () => describeFilterScope(filterState, projects, teams, sprints),
    [filterState, projects, teams, sprints],
  )

  return (
    <div className="dashboard">
      <div className="page-header">
        <h1>Дашборд</h1>
        {canExport && (
          <Button
            variant="primary"
            onClick={() => setExportOpen(true)}
            disabled={!apiFilters || loading}
          >
            Экспорт
          </Button>
        )}
      </div>

      {optionsLoading ? (
        <p>Загрузка фильтров…</p>
      ) : (
        <DashboardFilters
          state={filterState}
          projects={projects}
          teams={teams}
          sprints={sprints}
          onChange={setFilterState}
        />
      )}

      {filterState.project_id && !optionsLoading && (
        <p className="dashboard-filter-scope">{filterScope}</p>
      )}

      {!filterState.project_id && !optionsLoading && (
        <div className="dashboard-empty">Выберите проект для просмотра метрик</div>
      )}

      {filterState.project_id && loading && <DashboardSkeleton />}

      {filterState.project_id && !loading && data && isDashboardEmpty(data) && (
        <div className="dashboard-empty">Нет данных для выбранных фильтров</div>
      )}

      {filterState.project_id && !loading && data && !isDashboardEmpty(data) && (
        <>
          {hasTaskOverview(data) && <TaskOverviewSection overview={data.task_overview} />}

          <h2 className="dashboard-section-title">Agile-метрики</h2>

          <div className="kpi-grid">
            <div className="kpi-card">
              <div className="kpi-card__label">Velocity (SP)</div>
              <div className="kpi-card__value">{data.velocity.current}</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-card__label">Backlog Health</div>
              <div className="kpi-card__value">
                {data.backlog_health.percentage != null
                  ? `${data.backlog_health.percentage.toFixed(0)}%`
                  : '—'}
              </div>
              {data.backlog_health.total_tasks === 0 ? (
                <div className="kpi-card__hint">Нет задач в Backlog / To Do в выбранном scope</div>
              ) : (
                <div className="kpi-card__hint">
                  Готовы к работе: {data.backlog_health.ready_tasks} из {data.backlog_health.total_tasks}
                </div>
              )}
            </div>
            <div className="kpi-card">
              <div className="kpi-card__label">Throughput</div>
              <div className="kpi-card__value">{data.throughput.total}</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-card__label">Cycle Time (ср.)</div>
              <div className="kpi-card__value">{data.cycle_time.average_hours.toFixed(1)} ч</div>
              <div className="kpi-card__hint">In Progress → Done, период фильтра</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-card__label">Defect Density</div>
              <div className="kpi-card__value">
                {data.defect_density.value != null
                  ? data.defect_density.value.toFixed(2)
                  : '—'}
              </div>
            </div>
          </div>

          <div className="charts-grid">
            {hasSprintTrendCharts(data) ? (
              <>
                <div className="chart-card chart-card--wide">
                  <h3>Скорость команды</h3>
                  <VelocityChart velocity={data.velocity} />
                </div>
                <div className="chart-card chart-card--wide">
                  <h3>Throughput &amp; Cycletime</h3>
                  <p className="chart-card__hint">P75 cycle time в днях; ось X — спринты по датам начала</p>
                  <ThroughputCycleTimeChart data={data.throughput_cycle_time} />
                </div>
              </>
            ) : (
              <div className="chart-card chart-card--wide dashboard-chart-skip">
                <p className="chart-empty">
                  Sprint-графики скрыты: в выбранном периоде нет спринтов. Выберите «Все спринты»,
                  конкретный спринт или расширьте диапазон дат.
                </p>
              </div>
            )}
            {hasCfdChart(data) ? (
              <div className="chart-card">
                <h3>Cumulative Flow</h3>
                {filterState.mode === 'sprint' && filterState.sprint_id == null ? (
                  <p className="chart-card__hint">
                    Все задачи проекта; scope растёт по мере появления задач (created_at)
                  </p>
                ) : null}
                <CfdChart cfd={data.cfd} />
              </div>
            ) : (
              <div className="chart-card">
                <h3>Cumulative Flow</h3>
                <p className="chart-empty">Нет данных CFD за выбранный период</p>
              </div>
            )}
            <div className="chart-card">
              <h3>WIP</h3>
              <WipGauge wip={data.wip} />
            </div>
          </div>
        </>
      )}

      <ExportMetricsModal
        open={exportOpen}
        onClose={() => setExportOpen(false)}
        filters={apiFilters}
        onError={setToastError}
      />

      <Toast message={toastError} />
    </div>
  )
}
