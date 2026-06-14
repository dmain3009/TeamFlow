import { useCallback, useEffect, useState } from 'react'
import { apiRequest } from '../api/client'
import type { PaginatedResponse, Project, ProjectStatus } from '../api/types'
import Button from '../components/common/Button'
import Modal from '../components/common/Modal'
import Table from '../components/common/Table'
import Toast from '../components/common/Toast'
import '../components/common/common.css'

export default function ProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState<Project | null>(null)
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [status, setStatus] = useState<ProjectStatus>('active')

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const data = await apiRequest<PaginatedResponse<Project>>('/projects')
      setProjects(data.items)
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

  function openCreate() {
    setEditing(null)
    setName('')
    setDescription('')
    setStatus('active')
    setModalOpen(true)
  }

  function openEdit(project: Project) {
    setEditing(project)
    setName(project.name)
    setDescription(project.description ?? '')
    setStatus(project.status)
    setModalOpen(true)
  }

  async function handleSave() {
    try {
      if (editing) {
        await apiRequest(`/projects/${editing.id}`, {
          method: 'PATCH',
          body: { name, description, status },
        })
      } else {
        await apiRequest('/projects', {
          method: 'POST',
          body: { name, description },
        })
      }
      setModalOpen(false)
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка сохранения')
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1>Проекты</h1>
        <Button variant="primary" onClick={openCreate}>
          Создать
        </Button>
      </div>
      {loading && <p>Загрузка…</p>}
      {!loading && (
        <Table
          columns={[
            { key: 'name', label: 'Название' },
            { key: 'status', label: 'Статус' },
            { key: 'actions', label: '' },
          ]}
        >
          {projects.map((p) => (
            <tr key={p.id}>
              <td>{p.name}</td>
              <td>{p.status}</td>
              <td>
                <Button onClick={() => openEdit(p)}>Изменить</Button>
              </td>
            </tr>
          ))}
        </Table>
      )}
      <Modal
        title={editing ? 'Редактировать проект' : 'Новый проект'}
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        footer={
          <>
            <Button onClick={() => setModalOpen(false)}>Отмена</Button>
            <Button variant="primary" onClick={handleSave}>
              Сохранить
            </Button>
          </>
        }
      >
        <label className="form-field">
          <span>Название</span>
          <input value={name} onChange={(e) => setName(e.target.value)} required />
        </label>
        <label className="form-field">
          <span>Описание</span>
          <textarea value={description} onChange={(e) => setDescription(e.target.value)} rows={3} />
        </label>
        {editing && (
          <label className="form-field">
            <span>Статус</span>
            <select value={status} onChange={(e) => setStatus(e.target.value as ProjectStatus)}>
              <option value="active">active</option>
              <option value="archived">archived</option>
            </select>
          </label>
        )}
      </Modal>
      <Toast message={error} />
    </div>
  )
}
