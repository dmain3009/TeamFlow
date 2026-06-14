import type { Project, Sprint, Team } from '../api/types'
import type { DashboardFilterState } from '../components/Filters/DashboardFilters'

export function filterStateFromSearch(params: URLSearchParams): Partial<DashboardFilterState> {
  const patch: Partial<DashboardFilterState> = {}
  const projectId = params.get('project_id')
  const teamId = params.get('team_id')
  const sprintId = params.get('sprint_id')
  const from = params.get('from')
  const to = params.get('to')
  const mode = params.get('mode')

  if (projectId) patch.project_id = Number(projectId)
  if (teamId) patch.team_id = Number(teamId)
  if (mode === 'date_range' || from || to) {
    patch.mode = 'date_range'
    if (from) patch.from = from
    if (to) patch.to = to
  } else if (sprintId) {
    patch.mode = 'sprint'
    patch.sprint_id = Number(sprintId)
  } else if (mode === 'sprint') {
    patch.mode = 'sprint'
  }
  return patch
}

export function filterStateToSearch(state: DashboardFilterState): string {
  const params = new URLSearchParams()
  if (state.project_id != null) params.set('project_id', String(state.project_id))
  if (state.team_id != null) params.set('team_id', String(state.team_id))
  params.set('mode', state.mode)
  if (state.mode === 'sprint' && state.sprint_id != null) {
    params.set('sprint_id', String(state.sprint_id))
  }
  if (state.mode === 'date_range') {
    if (state.from) params.set('from', state.from)
    if (state.to) params.set('to', state.to)
  }
  return params.toString()
}

export function describeFilterScope(
  state: DashboardFilterState,
  projects: Project[],
  teams: Team[],
  sprints: Sprint[],
): string {
  const project = projects.find((p) => p.id === state.project_id)
  const team = teams.find((t) => t.id === state.team_id)
  const parts: string[] = []

  if (project) parts.push(`Проект: ${project.name}`)
  parts.push(team ? `Команда: ${team.name}` : 'Команда: все')

  if (state.mode === 'sprint') {
    if (state.sprint_id != null) {
      const sprint = sprints.find((s) => s.id === state.sprint_id)
      parts.push(sprint ? `Спринт: ${sprint.name}` : 'Спринт: выбранный')
    } else {
      parts.push('Период: все спринты проекта')
    }
  } else if (state.from && state.to) {
    parts.push(`Период: ${state.from} — ${state.to}`)
  } else if (state.from || state.to) {
    parts.push(`Период: ${state.from || '…'} — ${state.to || '…'}`)
  } else {
    parts.push('Период: все спринты проекта')
  }

  return parts.join(' · ')
}

export function hasSprintTrendCharts(data: { velocity: { history: unknown[] } }): boolean {
  return data.velocity.history.length > 0
}

export function hasCfdChart(data: { cfd: { dates: unknown[] } }): boolean {
  return data.cfd.dates.length > 0
}

export function hasTaskOverview(data: {
  task_overview: { summary: { total: number } }
}): boolean {
  return data.task_overview.summary.total > 0
}
