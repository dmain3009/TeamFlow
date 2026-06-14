import { NavLink, Outlet } from 'react-router-dom'
import './Layout.css'

const navItems = [
  { to: '/dashboard', label: 'Дашборд' },
  { to: '/projects', label: 'Проекты' },
  { to: '/tasks', label: 'Задачи' },
  { to: '/sprints', label: 'Спринты' },
  { to: '/users', label: 'Пользователи' },
]

export default function Layout() {
  return (
    <div className="layout">
      <header className="layout__header">
        <strong className="layout__brand">TeamFlow</strong>
        <nav className="layout__nav">
          {navItems.map(({ to, label }) => (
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
      </header>
      <main className="layout__main">
        <Outlet />
      </main>
    </div>
  )
}
