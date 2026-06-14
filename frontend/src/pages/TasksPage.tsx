import { useCallback, useEffect, useState } from 'react'
import { apiRequest } from '../api/client'
import type { PaginatedResponse, Task, TaskStatus, UserBrief } from '../api/types'
import { TASK_STATUS_LABELS, TASK_TRANSITIONS } from '../api/types'
import Button from '../components/common/Button'
import Toast from '../components/common/Toast'
import { useAuth } from '../context/AuthContext'
import '../components/common/common.css'

function canChangeTaskStatus(user: UserBrief | null, task: Task): boolean {
  if (!user) return false
  if (user.role === 'admin' || user.role === 'manager') return true
  return task.assignee_id === user.id
}

const KANBAN_STATUSES: TaskStatus[] = [
  'backlog',
  'todo',
  'in_progress',
  'in_review',
  'blocked',
  'done',
]

export default function TasksPage() {
  const { user } = useAuth()
  const [tasks, setTasks] = useState<Task[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const data = await apiRequest<PaginatedResponse<Task>>('/tasks?page_size=100')
      setTasks(data.items)
      setError(null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка загрузки')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    load()
  }, [load])

  async function changeStatus(taskId: number, status: TaskStatus) {
    try {
      await apiRequest(`/tasks/${taskId}/status`, {
        method: 'PATCH',
        body: { status },
      })
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка смены статуса')
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1>Задачи</h1>
      </div>
      {loading && <p>Загрузка…</p>}
      {!loading && (
        <div className="kanban">
          {KANBAN_STATUSES.map((status) => (
            <div key={status} className="kanban-column">
              <h3>{TASK_STATUS_LABELS[status]}</h3>
              {tasks
                .filter((t) => t.status === status)
                .map((task) => (
                  <div key={task.id} className="kanban-card">
                    <p>{task.title}</p>
                    {canChangeTaskStatus(user, task) && (
                      <div className="kanban-actions">
                        {TASK_TRANSITIONS[status].map((next) => (
                          <Button key={next} onClick={() => changeStatus(task.id, next)}>
                            → {TASK_STATUS_LABELS[next]}
                          </Button>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
            </div>
          ))}
        </div>
      )}
      <Toast message={error} />
    </div>
  )
}
