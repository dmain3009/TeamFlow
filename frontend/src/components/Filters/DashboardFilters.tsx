import type { DashboardFilters } from '../../api/client'
import type { Project, Sprint, Team } from '../../api/types'
import '../common/common.css'

export type FilterMode = 'sprint' | 'date_range'

export interface DashboardFilterState {
  project_id: number | null
  team_id: number | null
  sprint_id: number | null
  from: string
  to: string
  mode: FilterMode
}

interface DashboardFiltersProps {
  state: DashboardFilterState
  projects: Project[]
  teams: Team[]
  sprints: Sprint[]
  onChange: (state: DashboardFilterState) => void
}

export function toApiFilters(state: DashboardFilterState): DashboardFilters | null {
  if (state.project_id == null) return null

  const filters: DashboardFilters = { project_id: state.project_id }
  if (state.team_id != null) filters.team_id = state.team_id

  if (state.mode === 'sprint' && state.sprint_id != null) {
    filters.sprint_id = state.sprint_id
  } else if (state.mode === 'date_range') {
    if (state.from) filters.from = state.from
    if (state.to) filters.to = state.to
  }

  return filters
}

export default function DashboardFilters({
  state,
  projects,
  teams,
  sprints,
  onChange,
}: DashboardFiltersProps) {
  const projectTeams = teams.filter((t) => t.project_id === state.project_id)
  const projectSprints = sprints.filter((s) => s.project_id === state.project_id)

  function update(patch: Partial<DashboardFilterState>) {
    onChange({ ...state, ...patch })
  }

  return (
    <div className="dashboard-filters">
      <label className="form-field dashboard-filters__field">
        <span>Проект *</span>
        <select
          value={state.project_id ?? ''}
          onChange={(e) => {
            const project_id = e.target.value ? Number(e.target.value) : null
            update({
              project_id,
              team_id: null,
              sprint_id: null,
            })
          }}
        >
          <option value="">Выберите проект</option>
          {projects.map((p) => (
            <option key={p.id} value={p.id}>
              {p.name}
            </option>
          ))}
        </select>
      </label>

      <label className="form-field dashboard-filters__field">
        <span>Команда</span>
        <select
          value={state.team_id ?? ''}
          disabled={state.project_id == null}
          onChange={(e) =>
            update({ team_id: e.target.value ? Number(e.target.value) : null })
          }
        >
          <option value="">Все команды</option>
          {projectTeams.map((t) => (
            <option key={t.id} value={t.id}>
              {t.name}
            </option>
          ))}
        </select>
      </label>

      <label className="form-field dashboard-filters__field">
        <span>Период</span>
        <select
          value={state.mode}
          disabled={state.project_id == null}
          onChange={(e) => {
            const mode = e.target.value as FilterMode
            update(
              mode === 'sprint'
                ? { mode, from: '', to: '' }
                : { mode, sprint_id: null },
            )
          }}
        >
          <option value="sprint">Спринт</option>
          <option value="date_range">Диапазон дат</option>
        </select>
      </label>

      {state.mode === 'sprint' ? (
        <label className="form-field dashboard-filters__field">
          <span>Спринт</span>
          <select
            value={state.sprint_id ?? ''}
            disabled={state.project_id == null}
            onChange={(e) =>
              update({ sprint_id: e.target.value ? Number(e.target.value) : null })
            }
          >
            <option value="">Все спринты</option>
            {projectSprints.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>
        </label>
      ) : (
        <>
          <label className="form-field dashboard-filters__field">
            <span>С</span>
            <input
              type="date"
              value={state.from}
              disabled={state.project_id == null}
              onChange={(e) => update({ from: e.target.value })}
            />
          </label>
          <label className="form-field dashboard-filters__field">
            <span>По</span>
            <input
              type="date"
              value={state.to}
              disabled={state.project_id == null}
              onChange={(e) => update({ to: e.target.value })}
            />
          </label>
        </>
      )}
    </div>
  )
}
