export interface SprintChartHistoryItem {
  sprint_name: string
  start_date?: string
  is_active?: boolean
}

/** X-axis label: full sprint name, start date, active marker. Sorted by start_date in API. */
export function formatSprintChartLabel(item: SprintChartHistoryItem): string {
  const marker = item.is_active ? ' ★' : ''
  const monthDay = item.start_date?.slice(5)
  if (monthDay) {
    return `${item.sprint_name}${marker}\n${monthDay}`
  }
  return `${item.sprint_name}${marker}`
}

export const SPRINT_CHART_AXIS_HINT = 'Ось X — спринты по дате начала; ★ — активный спринт'
