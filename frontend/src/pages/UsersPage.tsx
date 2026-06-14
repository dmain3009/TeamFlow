import { useCallback, useEffect, useState } from 'react'
import { apiRequest } from '../api/client'
import type { PaginatedResponse, User, UserRole } from '../api/types'
import Button from '../components/common/Button'
import Modal from '../components/common/Modal'
import Table from '../components/common/Table'
import Toast from '../components/common/Toast'
import '../components/common/common.css'

export default function UsersPage() {
  const [users, setUsers] = useState<User[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [modalOpen, setModalOpen] = useState(false)
  const [email, setEmail] = useState('')
  const [fullName, setFullName] = useState('')
  const [role, setRole] = useState<UserRole>('member')
  const [password, setPassword] = useState('')

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const data = await apiRequest<PaginatedResponse<User>>('/users')
      setUsers(data.items)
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

  async function handleCreate() {
    try {
      await apiRequest('/users', {
        method: 'POST',
        body: { email, full_name: fullName, role, password },
      })
      setModalOpen(false)
      setEmail('')
      setFullName('')
      setPassword('')
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка создания')
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1>Пользователи</h1>
        <Button variant="primary" onClick={() => setModalOpen(true)}>
          Создать
        </Button>
      </div>
      {loading && <p>Загрузка…</p>}
      {!loading && (
        <Table
          columns={[
            { key: 'email', label: 'Email' },
            { key: 'name', label: 'Имя' },
            { key: 'role', label: 'Роль' },
            { key: 'active', label: 'Активен' },
          ]}
        >
          {users.map((u) => (
            <tr key={u.id}>
              <td>{u.email}</td>
              <td>{u.full_name}</td>
              <td>{u.role}</td>
              <td>{u.is_active ? 'да' : 'нет'}</td>
            </tr>
          ))}
        </Table>
      )}
      <Modal
        title="Новый пользователь"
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
          <span>Email</span>
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        </label>
        <label className="form-field">
          <span>Имя</span>
          <input value={fullName} onChange={(e) => setFullName(e.target.value)} />
        </label>
        <label className="form-field">
          <span>Роль</span>
          <select value={role} onChange={(e) => setRole(e.target.value as UserRole)}>
            <option value="admin">admin</option>
            <option value="manager">manager</option>
            <option value="member">member</option>
          </select>
        </label>
        <label className="form-field">
          <span>Пароль</span>
          <input type="password" minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} />
        </label>
      </Modal>
      <Toast message={error} />
    </div>
  )
}
