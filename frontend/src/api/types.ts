export type UserRole = 'admin' | 'manager' | 'member'
export type ProjectStatus = 'active' | 'archived'
export type ProjectMemberRole = 'manager' | 'member'
export type SprintStatus = 'planned' | 'active' | 'completed'
export type TaskStatus = 'backlog' | 'todo' | 'in_progress' | 'in_review' | 'blocked' | 'done'
export type TaskPriority = 'low' | 'medium' | 'high' | 'critical'
export type DefectSeverity = 'low' | 'medium' | 'high' | 'critical'
export type DefectStatus = 'open' | 'resolved' | 'closed'

export interface UserBrief {
  id: number
  email: string
  full_name: string
  role: UserRole
}

export interface User extends UserBrief {
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user: UserBrief
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  pages: number
}

export interface Project {
  id: number
  name: string
  description: string | null
  status: ProjectStatus
  created_at: string
  updated_at: string
}

export interface Team {
  id: number
  project_id: number
  name: string
  description: string | null
  wip_limit: number | null
  created_at: string
}

export interface Sprint {
  id: number
  project_id: number
  name: string
  goal: string | null
  start_date: string
  end_date: string
  status: SprintStatus
  created_at: string
}

export interface Task {
  id: number
  team_id: number
  sprint_id: number | null
  title: string
  description: string | null
  story_points: number | null
  priority: TaskPriority
  assignee_id: number | null
  status: TaskStatus
  created_at: string
  updated_at: string
  completed_at: string | null
}

export const TASK_TRANSITIONS: Record<TaskStatus, TaskStatus[]> = {
  backlog: ['todo'],
  todo: ['in_progress', 'blocked'],
  in_progress: ['in_review', 'blocked'],
  in_review: ['done', 'in_progress'],
  blocked: ['in_progress', 'todo'],
  done: [],
}

export const TASK_STATUS_LABELS: Record<TaskStatus, string> = {
  backlog: 'Backlog',
  todo: 'To Do',
  in_progress: 'In Progress',
  in_review: 'In Review',
  blocked: 'Blocked',
  done: 'Done',
}
