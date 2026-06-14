import type { TaskStatus } from '../api/types'

export const STATUS_COLORS: Record<TaskStatus, string> = {
  backlog: '#6B7280',
  todo: '#3B82F6',
  in_progress: '#F59E0B',
  in_review: '#8B5CF6',
  blocked: '#EF4444',
  done: '#10B981',
}

/** Bottom → top in stacked CFD (Done at base — classic Kanban / Azure DevOps). */
export const CFD_STATUS_ORDER: TaskStatus[] = [
  'done',
  'blocked',
  'in_review',
  'in_progress',
  'todo',
  'backlog',
]
