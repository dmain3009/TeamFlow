const API_BASE = '/api'

const TOKEN_KEY = 'teamflow_token'
const USER_KEY = 'teamflow_user'

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function getStoredUser() {
  const raw = localStorage.getItem(USER_KEY)
  if (!raw) return null
  try {
    return JSON.parse(raw)
  } catch {
    return null
  }
}

export function setStoredAuth(token: string, user: unknown) {
  localStorage.setItem(TOKEN_KEY, token)
  localStorage.setItem(USER_KEY, JSON.stringify(user))
}

export function clearStoredAuth() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_KEY)
}

export class ApiError extends Error {
  status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

type RequestOptions = Omit<RequestInit, 'body'> & {
  body?: unknown
  skipAuth?: boolean
}

export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { body, skipAuth, headers, ...rest } = options
  const token = getStoredToken()

  const response = await fetch(`${API_BASE}${path}`, {
    ...rest,
    headers: {
      'Content-Type': 'application/json',
      ...(token && !skipAuth ? { Authorization: `Bearer ${token}` } : {}),
      ...headers,
    },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })

  if (response.status === 401 && !skipAuth) {
    clearStoredAuth()
    if (!window.location.pathname.startsWith('/login')) {
      window.location.href = '/login'
    }
    throw new ApiError(401, 'Unauthorized')
  }

  if (!response.ok) {
    let detail = response.statusText
    try {
      const data = await response.json()
      if (typeof data.detail === 'string') {
        detail = data.detail
      }
    } catch {
      // ignore parse errors
    }
    throw new ApiError(response.status, detail)
  }

  if (response.status === 204) {
    return undefined as T
  }

  return response.json() as Promise<T>
}

export { API_BASE }

export interface DashboardFilters {
  project_id: number
  team_id?: number
  sprint_id?: number
  from?: string
  to?: string
}

export interface DashboardMetrics {
  filters: {
    project_id: number
    team_id: number | null
    sprint_id: number | null
    from: string | null
    to: string | null
  }
  velocity: {
    current: number
    history: Array<{
      sprint_id: number
      sprint_name: string
      start_date: string
      is_active: boolean
      planned: number
      actual: number
      carry_over: number
      completed_pct: number | null
      avg_velocity: number
    }>
  }
  backlog_health: {
    percentage: number | null
    ready_tasks: number
    total_tasks: number
  }
  throughput: {
    total: number
    by_period: Array<{ date: string; count: number }>
  }
  cycle_time: {
    average_hours: number
    by_period: Array<{ date: string; hours: number }>
  }
  throughput_cycle_time: {
    history: Array<{
      sprint_id: number
      sprint_name: string
      start_date: string
      is_active: boolean
      throughput: number
      p75_cycle_time_days: number | null
      p75_cycle_time_rolling_4_days: number | null
    }>
  }
  cfd: {
    dates: string[]
    series: Record<string, number[]>
  }
  wip: {
    current: number
    limit: number | null
    utilization_percent: number
    is_breached: boolean
  }
  defect_density: {
    value: number | null
    defects_count: number
    story_points_done: number
  }
  task_overview: {
    summary: {
      completed: number
      incomplete: number
      blocked: number
      total: number
    }
    incomplete_by_team: Array<{ team_id: number; team_name: string; count: number }>
    by_status: Array<{ status: string; count: number }>
    open_by_assignee: Array<{ assignee_id: number | null; assignee_name: string; count: number }>
    completion_trend: Array<{ date: string; count: number }>
  }
  generated_at: string
}

function buildMetricsQuery(filters: DashboardFilters): string {
  const params = new URLSearchParams()
  params.set('project_id', String(filters.project_id))
  if (filters.team_id != null) params.set('team_id', String(filters.team_id))
  if (filters.sprint_id != null) params.set('sprint_id', String(filters.sprint_id))
  if (filters.from) params.set('from', filters.from)
  if (filters.to) params.set('to', filters.to)
  return params.toString()
}

export function getDashboard(filters: DashboardFilters): Promise<DashboardMetrics> {
  return apiRequest<DashboardMetrics>(`/metrics/dashboard?${buildMetricsQuery(filters)}`)
}

export async function exportMetrics(
  format: 'csv' | 'json',
  filters: DashboardFilters,
  includeTasks = false,
): Promise<Blob> {
  const params = new URLSearchParams(buildMetricsQuery(filters))
  params.set('format', format)
  if (includeTasks) params.set('include_tasks', 'true')

  const token = getStoredToken()
  const response = await fetch(`${API_BASE}/metrics/export?${params.toString()}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  })

  if (!response.ok) {
    let detail = response.statusText
    try {
      const data = await response.json()
      if (typeof data.detail === 'string') detail = data.detail
    } catch {
      // ignore
    }
    throw new ApiError(response.status, detail)
  }

  return response.blob()
}
