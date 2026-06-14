import { useCallback, useEffect, useState } from 'react'
import { apiRequest } from '../api/client'
import type { PaginatedResponse, Project, Sprint } from '../api/types'
import Button from '../components/common/Button'
import Table from '../components/common/Table'
import Toast from '../components/common/Toast'
import '../components/common/common.css'

export default function SprintsPage() {
  const [sprints, setSprints] = useState<Sprint[]>([])
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const [sprintsData, projectsData] = await Promise.all([
        apiRequest<PaginatedResponse<Sprint>>('/sprints'),
        apiRequest<PaginatedResponse<Project>>('/projects'),
      ])
      setSprints(sprintsData.items)
      setProjects(projectsData.items)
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

  async function activateSprint(id: number) {
    try {
      await apiRequest(`/sprints/${id}/activate`, { method: 'POST' })
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка активации')
    }
  }

  async function completeSprint(id: number) {
    try {
      await apiRequest(`/sprints/${id}/complete`, { method: 'POST' })
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка завершения')
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1>Спринты</h1>
      </div>
      {loading && <p>Загрузка…</p>}
      {!loading && (
        <Table
          columns={[
            { key: 'name', label: 'Название' },
            { key: 'project', label: 'Проект' },
            { key: 'dates', label: 'Даты' },
            { key: 'status', label: 'Статус' },
            { key: 'actions', label: '' },
          ]}
        >
          {sprints.map((s) => (
            <tr key={s.id}>
              <td>{s.name}</td>
              <td>{projects.find((p) => p.id === s.project_id)?.name ?? s.project_id}</td>
              <td>
                {s.start_date} — {s.end_date}
              </td>
              <td>{s.status}</td>
              <td>
                {s.status === 'planned' && (
                  <Button onClick={() => activateSprint(s.id)}>Activate</Button>
                )}
                {s.status === 'active' && (
                  <Button onClick={() => completeSprint(s.id)}>Complete</Button>
                )}
              </td>
            </tr>
          ))}
        </Table>
      )}
      <Toast message={error} />
    </div>
  )
}
