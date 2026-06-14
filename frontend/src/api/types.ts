export type UserRole = 'admin' | 'manager' | 'member'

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
