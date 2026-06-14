import { useCallback, useEffect, useState } from 'react'
import { getDashboard, type DashboardFilters, type DashboardMetrics } from '../api/client'

interface UseDashboardMetricsResult {
  data: DashboardMetrics | null
  loading: boolean
  error: string | null
  reload: () => void
}

export function useDashboardMetrics(filters: DashboardFilters | null): UseDashboardMetricsResult {
  const [data, setData] = useState<DashboardMetrics | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const load = useCallback(async () => {
    if (!filters?.project_id) {
      setData(null)
      setError(null)
      return
    }

    setLoading(true)
    try {
      const metrics = await getDashboard(filters)
      setData(metrics)
      setError(null)
    } catch (err) {
      setData(null)
      setError(err instanceof Error ? err.message : 'Ошибка загрузки метрик')
    } finally {
      setLoading(false)
    }
  }, [filters])

  useEffect(() => {
    load()
  }, [load])

  return { data, loading, error, reload: load }
}

export function isDashboardEmpty(data: DashboardMetrics): boolean {
  const hasTasks = data.task_overview.summary.total > 0 || data.backlog_health.total_tasks > 0
  const hasVelocity = data.velocity.history.length > 0 || data.velocity.current > 0
  const hasThroughput = data.throughput.total > 0
  const hasThroughputCycleTime = data.throughput_cycle_time.history.some((item) => item.throughput > 0)
  const hasCfd = data.cfd.dates.length > 0
  return !hasVelocity && !hasTasks && !hasThroughput && !hasThroughputCycleTime && !hasCfd
}
