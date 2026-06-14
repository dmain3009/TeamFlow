import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import './Layout.css'

const navItems = [
  { to: '/dashboard', label: 'Дашборд' },
  { to: '/projects', label: 'Проекты' },
  { to: '/teams', label: 'Команды' },
  { to: '/tasks', label: 'Задачи' },
  { to: '/sprints', label: 'Спринты' },
  { to: '/users', label: 'Пользователи', adminOnly: true },
]

export default function Layout() {
  const { user, logout } = useAuth()

  return (
    <div className="layout">
      <header className="layout__header">
        <strong className="layout__brand">TeamFlow</strong>
        <nav className="layout__nav">
          {navItems
            .filter((item) => !item.adminOnly || user?.role === 'admin')
            .map(({ to, label }) => (
              <NavLink
                key={to}
                to={to}
                className={({ isActive }) =>
                  isActive ? 'layout__link layout__link--active' : 'layout__link'
                }
              >
                {label}
              </NavLink>
            ))}
        </nav>
        <div className="layout__user">
          <span>{user?.full_name}</span>
          <button type="button" className="layout__logout" onClick={logout}>
            Выйти
          </button>
        </div>
      </header>
      <main className="layout__main">
        <Outlet />
      </main>
    </div>
  )
}
