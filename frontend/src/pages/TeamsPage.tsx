import { useCallback, useEffect, useState } from 'react'
import { apiRequest } from '../api/client'
import type { PaginatedResponse, Project, Team } from '../api/types'
import Button from '../components/common/Button'
import Modal from '../components/common/Modal'
import Table from '../components/common/Table'
import Toast from '../components/common/Toast'
import '../components/common/common.css'

export default function TeamsPage() {
  const [teams, setTeams] = useState<Team[]>([])
  const [projects, setProjects] = useState<Project[]>([])
  const [projectFilter, setProjectFilter] = useState<number | ''>('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [modalOpen, setModalOpen] = useState(false)
  const [projectId, setProjectId] = useState<number | ''>('')
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [wipLimit, setWipLimit] = useState('')

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const query = projectFilter ? `?project_id=${projectFilter}` : ''
      const [teamsData, projectsData] = await Promise.all([
        apiRequest<PaginatedResponse<Team>>(`/teams${query}`),
        apiRequest<PaginatedResponse<Project>>('/projects'),
      ])
      setTeams(teamsData.items)
      setProjects(projectsData.items)
      setError(null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка загрузки')
    } finally {
      setLoading(false)
    }
  }, [projectFilter])

  useEffect(() => {
    load()
  }, [load])

  async function handleCreate() {
    if (!projectId) return
    try {
      await apiRequest('/teams', {
        method: 'POST',
        body: {
          project_id: Number(projectId),
          name,
          description: description || null,
          wip_limit: wipLimit ? Number(wipLimit) : null,
        },
      })
      setModalOpen(false)
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка создания')
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1>Команды</h1>
        <Button variant="primary" onClick={() => setModalOpen(true)}>
          Создать
        </Button>
      </div>
      <label className="form-field" style={{ maxWidth: 280 }}>
        <span>Фильтр по проекту</span>
        <select
          value={projectFilter}
          onChange={(e) => setProjectFilter(e.target.value ? Number(e.target.value) : '')}
        >
          <option value="">Все проекты</option>
          {projects.map((p) => (
            <option key={p.id} value={p.id}>
              {p.name}
            </option>
          ))}
        </select>
      </label>
      {loading && <p>Загрузка…</p>}
      {!loading && (
        <Table
          columns={[
            { key: 'name', label: 'Название' },
            { key: 'project', label: 'Проект' },
            { key: 'wip', label: 'WIP' },
          ]}
        >
          {teams.map((t) => (
            <tr key={t.id}>
              <td>{t.name}</td>
              <td>{projects.find((p) => p.id === t.project_id)?.name ?? t.project_id}</td>
              <td>{t.wip_limit ?? '—'}</td>
            </tr>
          ))}
        </Table>
      )}
      <Modal
        title="Новая команда"
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        footer={
          <>
            <Button onClick={() => setModalOpen(false)}>Отмена</Button>
            <Button variant="primary" onClick={handleCreate}>
              Создать
            </Button>
          </>
        }
      >
        <label className="form-field">
          <span>Проект</span>
          <select value={projectId} onChange={(e) => setProjectId(Number(e.target.value))}>
            <option value="">Выберите проект</option>
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
        </label>
        <label className="form-field">
          <span>Название</span>
          <input value={name} onChange={(e) => setName(e.target.value)} />
        </label>
        <label className="form-field">
          <span>Описание</span>
          <textarea value={description} onChange={(e) => setDescription(e.target.value)} rows={2} />
        </label>
        <label className="form-field">
          <span>WIP limit</span>
          <input type="number" min={1} value={wipLimit} onChange={(e) => setWipLimit(e.target.value)} />
        </label>
      </Modal>
      <Toast message={error} />
    </div>
  )
}
