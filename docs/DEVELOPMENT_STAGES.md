# TeamFlow — Этапы разработки MVP

**Версия:** 1.0  
**Дата:** 14.06.2026  
**Статус:** Актуально для текущего состояния репозитория

---

## Содержание

1. [Введение](#1-введение)
2. [Обзор этапов](#2-обзор-этапов)
3. [Этап 1 — База данных](#этап-1--база-данных)
4. [Этап 2 — Авторизация и RBAC](#этап-2--авторизация-и-rbac)
5. [Этап 3 — CRUD сущностей](#этап-3--crud-сущностей)
6. [Этап 4 — Seed-данные](#этап-4--seed-данные)
7. [Этап 5 — Metrics Engine](#этап-5--metrics-engine)
8. [Этап 6 — Dashboard UI](#этап-6--dashboard-ui)
9. [Этап 7 — Финализация](#этап-7--финализация)
10. [Рабочий цикл на каждый этап](#10-рабочий-цикл-на-каждый-этап)
11. [Что не входит в MVP](#11-что-не-входит-в-mvp)
12. [Критерии успеха MVP](#12-критерии-успеха-mvp)
13. [Post-MVP roadmap](#13-post-mvp-roadmap)

---

## 1. Введение

**TeamFlow** — веб-приложение для Scrum-команд: управление проектами, командами, спринтами и задачами плюс аналитический дашборд из 7 Agile-метрик с экспортом CSV/JSON.

### Текущий статус проекта

| Компонент | Состояние |
|-----------|-----------|
| Документация (PRD, Backlog) | Готова |
| Backend-каркас (FastAPI, роутеры) | Поднимается, endpoints — заглушки |
| Frontend-каркас (React, маршруты, Layout) | Открывается, страницы — заглушки |
| Бизнес-логика MVP | **Не реализована** |

**Оценка готовности:** ~5–10%. Каркас и структура каталогов готовы; все файлы с `# TODO` ждут реализации.

### Принцип разработки

Этапы выполняются **строго по порядку**. Каждый следующий опирается на предыдущий — как строительство дома: сначала фундамент, потом стены, потом крыша. Пропускать этапы нельзя.

### Связанные документы

| Документ | Назначение |
|----------|------------|
| [PRD.md](PRD.md) | Полное техническое задание |
| [BACKLOG.md](BACKLOG.md) | Краткий чеклист задач |
| [README.md](../README.md) | Инструкция по запуску |

---

## 2. Обзор этапов

```mermaid
flowchart LR
    E1[Этап1 БД] --> E2[Этап2 Auth]
    E2 --> E3[Этап3 CRUD]
    E3 --> E4[Этап4 Seed]
    E4 --> E5[Этап5 Metrics]
    E5 --> E6[Этап6 Dashboard]
    E6 --> E7[Этап7 Финал]
```

| # | Этап | Цель | Backend | Frontend | Результат для пользователя |
|---|------|------|---------|----------|----------------------------|
| 1 | База данных | Хранение данных | SQLite + модели | — | Данные сохраняются между перезапусками |
| 2 | Auth / RBAC | Вход и роли | JWT, login, users API | LoginPage, защита маршрутов | Можно войти под своей ролью |
| 3 | CRUD | Управление сущностями | 5 REST-роутеров + workflow | Страницы проектов, задач и т.д. | Можно создавать проекты и задачи |
| 4 | Seed | Демо-данные | seed.py | — | Готовые данные для демо |
| 5 | Metrics | Расчёт метрик | 7 модулей + API | Методы API-клиента | API отдаёт velocity, WIP и др. |
| 6 | Dashboard | Визуализация | Export endpoints | Recharts, фильтры | Дашборд с графиками и экспортом |
| 7 | Финализация | Приёмка MVP | Тесты, polish | RBAC на UI, loading states | Полностью рабочий MVP |

**Следующий шаг:** [Этап 1 — База данных](#этап-1--база-данных).

---

## Этап 1 — База данных

### Зачем нужен

Без базы данных приложение не может запоминать пользователей, проекты, задачи и историю изменений. Это фундамент всего MVP.

### Зависимости

Нет — это старт реализации.

### Backend: что реализовать

#### 1.1 Подключение к SQLite

**Файл:** `backend/app/database.py`

- SQLAlchemy engine с `DATABASE_URL` из `config.py`
- `SessionLocal` — фабрика сессий
- `get_db()` — FastAPI dependency (yield session, close в finally)
- `Base` — DeclarativeBase для моделей
- `init_db()` — создание таблиц через `Base.metadata.create_all()`
- Для SQLite: `connect_args={"check_same_thread": False}`

#### 1.2 Перечисления (Enums)

**Файл:** `backend/app/schemas/enums.py`

| Enum | Значения |
|------|----------|
| `UserRole` | admin, manager, member |
| `ProjectStatus` | active, archived |
| `ProjectMemberRole` | manager, member |
| `SprintStatus` | planned, active, completed |
| `TaskStatus` | backlog, todo, in_progress, in_review, blocked, done |
| `TaskPriority` | low, medium, high, critical |
| `DefectSeverity` | low, medium, high, critical |
| `DefectStatus` | open, resolved, closed |

Дополнительно: константа Fibonacci story points `{1, 2, 3, 5, 8, 13}` и словарь допустимых переходов статусов (PRD §5.3).

#### 1.3 SQLAlchemy-модели

**Файл:** `backend/app/models/models.py`

| Модель | Ключевые поля | Связи |
|--------|---------------|-------|
| `User` | email, password_hash, full_name, role, is_active | → ProjectMember, TeamMember, Task |
| `Project` | name, description, status | → teams, sprints, members |
| `ProjectMember` | project_id, user_id, role | unique (project_id, user_id) |
| `Team` | project_id, name, wip_limit | → members, tasks |
| `TeamMember` | team_id, user_id | unique (team_id, user_id) |
| `Sprint` | project_id, name, start_date, end_date, status | → tasks |
| `Task` | team_id, sprint_id, title, story_points, status, assignee_id, completed_at | → status_history, defects |
| `TaskStatusHistory` | task_id, from_status, to_status, changed_by, changed_at | |
| `Defect` | task_id, title, severity, status, resolved_at | |

Подробные типы полей — PRD §4.2.

#### 1.4 Инициализация при старте

**Файл:** `backend/app/main.py`

- Вызвать `init_db()` при старте приложения (lifespan или startup event)
- После первого запуска в папке `backend/` появится файл `teamflow.db`

### Frontend

Без изменений — API ещё не нужен.

### Тесты

- Опционально: smoke-тест подключения к БД и создания таблиц

### Критерии готовности

- [ ] Backend стартует без ошибок: `uvicorn app.main:app --reload --port 8000`
- [ ] Файл `backend/teamflow.db` создан
- [ ] Все 9 таблиц существуют в SQLite
- [ ] `GET /api/health` по-прежнему возвращает `{"status": "ok"}`

### Команды для проверки

```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
# Проверить: http://localhost:8000/api/health
# Проверить наличие backend/teamflow.db
```

### Ссылки на PRD

- §4 — Доменная модель данных
- §9.2 — Структура репозитория (`database.py`, `models/`)

---

## Этап 2 — Авторизация и RBAC

### Зачем нужен

Чтобы каждый пользователь видел только то, что ему положено: админ управляет всем, менеджер — своими проектами, участник — своими задачами.

### Зависимости

Этап 1 (модели User и таблицы БД).

### Backend: что реализовать

#### 2.1 JWT и пароли

**Файл:** `backend/app/auth.py`

| Функция | Описание |
|---------|----------|
| `hash_password(password)` | Bcrypt, cost factor ≥ 12 |
| `verify_password(plain, hashed)` | Проверка пароля |
| `create_access_token(user_id, email, role)` | JWT с TTL 24h, payload: sub, email, role, exp |
| `decode_access_token(token)` | Декодирование или None при ошибке |

#### 2.2 Зависимости FastAPI

**Файл:** `backend/app/dependencies.py`

| Dependency | Описание |
|------------|----------|
| `get_current_user` | Извлекает Bearer token, загружает User из БД |
| `require_roles(*roles)` | Проверяет роль, иначе 403 |

Публичные endpoints (без auth): `POST /api/auth/login`, `GET /api/health`.

#### 2.3 Сервис доступа

**Файл:** `backend/app/services/access_service.py`

- `user_has_project_access(user, project_id)` — admin: всё; остальные: через ProjectMember
- `user_can_manage_project(user, project_id)` — admin или manager проекта
- `user_can_view_task(user, task)` — по правилам FR-RBAC-003
- `user_can_change_task_status(user, task)` — FR-WF-005, FR-WF-006

#### 2.4 Pydantic-схемы

**Файл:** `backend/app/schemas/schemas.py`

- `LoginRequest`, `LoginResponse`, `UserBrief`, `UserCreate`, `UserUpdate`, `UserResponse`
- `PaginatedResponse` — items, total, page, page_size, pages

#### 2.5 Auth API

**Файл:** `backend/app/routers/auth.py`

| Method | Path | Описание |
|--------|------|----------|
| POST | `/auth/login` | Email + password → JWT + user info |
| GET | `/auth/me` | Текущий пользователь по token |

Ошибки: неверные credentials → 401; деактивированный user → 401.

#### 2.6 Users API (Admin only)

**Файл:** `backend/app/routers/users.py`

| Method | Path | Описание |
|--------|------|----------|
| GET | `/users` | Список с пагинацией |
| POST | `/users` | Создать (email, full_name, role, password) |
| GET | `/users/{id}` | Получить |
| PATCH | `/users/{id}` | Обновить full_name, role, is_active |
| DELETE | `/users/{id}` | Soft delete (is_active = false) |

Дубликат email → 409 Conflict.

### Frontend: что реализовать

| Файл | Задача |
|------|--------|
| `frontend/src/api/client.ts` | Fetch wrapper: base URL `/api`, заголовок `Authorization: Bearer`, обработка 401 |
| `frontend/src/context/AuthContext.tsx` | login(), logout(), user, token; хранение token в localStorage |
| `frontend/src/pages/LoginPage.tsx` | Форма email + password, кнопка «Войти», ошибка «Неверный email или пароль» |
| `frontend/src/App.tsx` | ProtectedRoute: неавторизован → redirect `/login`; авторизован на `/login` → `/dashboard` |

### Тесты

**Файл:** `backend/tests/test_auth.py`

- Успешный login (200, access_token, role)
- Неверный пароль (401)
- GET /auth/me с валидным token
- GET /users без admin-роли (403)

### Критерии готовности

- [ ] Можно войти под пользователем, созданным вручную в БД или через API
- [ ] Без token страницы `/dashboard`, `/projects` и др. недоступны
- [ ] Logout очищает token и перенаправляет на `/login`
- [ ] Admin видит `/users`, member — нет (на этапе 3 добавить guard)

### Команды для проверки

```powershell
# Backend
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
# Swagger: http://localhost:8000/docs — протестировать POST /api/auth/login

# Frontend (отдельный терминал)
cd frontend
npm run dev
# http://localhost:5173/login
```

### Ссылки на PRD

- §3 — Персоны и роли (RBAC)
- FR-001…FR-014, FR-RBAC-001…006
- §10.2 — Auth, Users endpoints

---

## Этап 3 — CRUD сущностей

### Зачем нужен

Это основная функциональность приложения: создание проектов, команд, спринтов, задач и дефектов, а также смена статусов задач по Scrum-workflow.

### Зависимости

Этап 2 (auth и RBAC).

### Backend: что реализовать

#### 3.1 Projects API

**Файл:** `backend/app/routers/projects.py`

| Method | Path | Роль |
|--------|------|------|
| GET | `/projects` | All* (фильтр по доступу) |
| POST | `/projects` | Admin, Manager |
| GET | `/projects/{id}` | All* |
| PATCH | `/projects/{id}` | Admin, Manager |
| GET | `/projects/{id}/members` | All* |
| POST | `/projects/{id}/members` | Admin, Manager |
| DELETE | `/projects/{id}/members/{user_id}` | Admin, Manager |

#### 3.2 Teams API

**Файл:** `backend/app/routers/teams.py`

CRUD команд + members. `wip_limit` — опционально, целое ≥ 1. Удаление запрещено, если есть активные задачи (status ≠ done).

#### 3.3 Sprints API

**Файл:** `backend/app/routers/sprints.py`

| Method | Path | Описание |
|--------|------|----------|
| POST | `/sprints/{id}/activate` | planned → active; предыдущий active → completed |
| POST | `/sprints/{id}/complete` | active → completed |

Правила: длительность 1–4 недели; редактирование только в статусе `planned`; один active спринт на проект.

#### 3.4 Tasks API

**Файл:** `backend/app/routers/tasks.py`

| Method | Path | Описание |
|--------|------|----------|
| GET | `/tasks` | Фильтры: project_id, team_id, sprint_id, assignee_id, status; пагинация |
| POST | `/tasks` | status = backlog (без sprint) или todo (со sprint) |
| PATCH | `/tasks/{id}` | Редактирование полей кроме status |
| PATCH | `/tasks/{id}/status` | Смена статуса с валидацией workflow |
| GET | `/tasks/{id}/history` | TaskStatusHistory |
| DELETE | `/tasks/{id}` | Только backlog, Admin/Manager |

**Файл:** `backend/app/services/task_service.py`

- Таблица допустимых переходов (PRD §5.3)
- Запись в TaskStatusHistory при каждом переходе
- `completed_at = now()` при переходе в done
- Переход из done запрещён
- Member может менять статус только своих задач (assignee)

#### 3.5 Defects API

**Файл:** `backend/app/routers/defects.py`

CRUD дефектов. При status → resolved/closed устанавливается `resolved_at`.

#### 3.6 Pydantic-схемы

Дополнить `schemas/schemas.py`: ProjectCreate/Update/Response, Team*, Sprint*, Task*, Defect*, TaskStatusChangeResponse.

### Frontend: что реализовать

| Файл / папка | Задача |
|--------------|--------|
| `pages/ProjectsPage.tsx` | Таблица проектов, создание/редактирование (modal) |
| `pages/TeamsPage.tsx` | **Новая страница** — список команд, фильтр по проекту |
| `pages/TasksPage.tsx` | Kanban-колонки по статусам, кнопки смены статуса (без DnD) |
| `pages/SprintsPage.tsx` | Список спринтов, Activate / Complete |
| `pages/UsersPage.tsx` | CRUD пользователей (только admin) |
| `components/common/` | Table, Modal, Button, ConfirmDialog, Toast |
| `api/types.ts` | TypeScript-типы всех сущностей |
| `App.tsx` | Добавить маршрут `/teams` |
| `Layout.tsx` | Пункт меню «Команды»; скрыть «Пользователи» для non-admin |

### Тесты

**Файл:** `backend/tests/test_tasks.py`

- Создание задачи в active sprint → status = todo
- PATCH status: todo → in_progress (assignee) → 200
- Member меняет чужую задачу → 403
- Недопустимый переход backlog → done → 422

### Критерии готовности

- [ ] Manager создаёт проект, команду, спринт, задачу
- [ ] Member видит задачи своего проекта, меняет статус своей задачи
- [ ] Member не может менять чужую задачу (403)
- [ ] Недопустимый переход статуса возвращает 422
- [ ] Пагинация и фильтры работают на `/tasks`
- [ ] Страница `/teams` доступна в навигации

### Команды для проверки

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest tests/test_tasks.py -v
# Swagger: протестировать CRUD вручную

cd frontend
npm run dev
```

### Ссылки на PRD

- §5 — Workflow статусов задач
- FR-020…FR-074
- §7.3 — UI экраны
- §10.2 — Projects, Teams, Sprints, Tasks, Defects endpoints

---

## Этап 4 — Seed-данные

### Зачем нужен

Чтобы не вводить 35+ задач вручную: один скрипт заполняет БД демо-данными для тестирования, демонстрации и защиты работы.

### Зависимости

Этап 3 (все CRUD endpoints и модели работают).

### Backend: что реализовать

**Файл:** `backend/seed.py`

#### 4.1 Пользователи (8)

| Email | Password | Role | Full Name |
|-------|----------|------|-----------|
| admin@teamflow.local | admin123 | admin | Алексей Админов |
| marina@teamflow.local | manager123 | manager | Марина Петрова |
| ivan@teamflow.local | manager123 | manager | Иван Сидоров |
| dmitry@teamflow.local | member123 | member | Дмитрий Козлов |
| anna@teamflow.local | member123 | member | Анна Смирнова |
| sergey@teamflow.local | member123 | member | Сергей Волков |
| elena@teamflow.local | member123 | member | Елена Новикова |
| pavel@teamflow.local | member123 | member | Павел Морозов |

#### 4.2 Проекты и команды

| Project | Teams | WIP Limit |
|---------|-------|-----------|
| TeamFlow Platform | Backend Team | 5 |
| TeamFlow Platform | Frontend Team | 4 |
| Mobile App | iOS Team | 3 |

**ProjectMembers:**
- TeamFlow Platform: marina (manager), dmitry, anna, sergey (members)
- Mobile App: ivan (manager), elena, pavel (members)

#### 4.3 Спринты (5)

| Project | Sprint | Dates | Status |
|---------|--------|-------|--------|
| TeamFlow Platform | Sprint 10 | 2026-04-01 — 2026-04-14 | completed |
| TeamFlow Platform | Sprint 11 | 2026-04-15 — 2026-04-28 | completed |
| TeamFlow Platform | Sprint 12 | 2026-05-29 — 2026-06-11 | active |
| Mobile App | Sprint 3 | 2026-05-15 — 2026-05-28 | completed |
| Mobile App | Sprint 4 | 2026-06-01 — 2026-06-14 | active |

#### 4.4 Задачи (35+)

**TeamFlow Platform, Sprint 12:**

| Status | Count | Story Points |
|--------|-------|--------------|
| backlog | 5 | 21 |
| todo | 6 | 18 |
| in_progress | 4 | 13 |
| in_review | 3 | 8 |
| blocked | 1 | 3 |
| done | 8 | 34 |

Плюс задачи в Sprint 10, 11 и Mobile App. На каждую задачу не в backlog — минимум 3–5 записей TaskStatusHistory.

#### 4.5 Дефекты (7)

| Task (тема) | Severity | Status |
|-------------|----------|--------|
| Auth module | high | resolved |
| Dashboard chart | medium | open |
| API pagination | low | resolved |
| Task workflow | critical | open |
| Export CSV | medium | closed |
| WIP indicator | low | open |
| Sprint activation | high | resolved |

#### 4.6 Требования к скрипту

- Идемпотентность: очистка БД перед seed или проверка «уже заполнено»
- Запуск: `python seed.py` из папки `backend/`
- Пароли хешируются через `auth.hash_password()`

### Frontend

Без изменений.

### Тесты

- После `python seed.py` в БД: 8 users, 2 projects, 35+ tasks, 7 defects
- Login marina@teamflow.local / manager123 → 200

### Критерии готовности

- [ ] `python seed.py` выполняется без ошибок
- [ ] Вход как `marina@teamflow.local` показывает проект TeamFlow Platform
- [ ] Sprint 12 active, 27 задач в нём (по таблице выше)
- [ ] Velocity-ready: 8 done tasks, 34 SP total в Sprint 12

### Команды для проверки

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python seed.py
uvicorn app.main:app --reload --port 8000
# POST /api/auth/login { "email": "marina@teamflow.local", "password": "manager123" }
```

### Ссылки на PRD

- §11 — Seed-данные и демо-сценарий
- FR-007

---

## Этап 5 — Metrics Engine

### Зачем нужен

Главная ценность TeamFlow — автоматический расчёт Agile-метрик вместо ручного сбора в Excel.

### Зависимости

Этап 4 (seed-данные для валидации формул).

### Backend: что реализовать

#### 5.1 Модули метрик

**Папка:** `backend/app/metrics/`

| Файл | Метрика | Формула (кратко) |
|------|---------|------------------|
| `velocity.py` | Velocity | SUM(story_points) done tasks за спринт |
| `backlog_health.py` | Backlog Health | % задач backlog/todo с assignee + SP + sprint |
| `throughput.py` | Throughput | COUNT(done tasks) за период |
| `cycle_time.py` | Cycle Time | AVG(completed_at - first_in_progress_at) |
| `cfd.py` | CFD | Накопительный count по статусам по дням |
| `wip.py` | WIP | COUNT(in_progress) vs team.wip_limit |
| `defect_density.py` | Defect Density | defects / done story points |

Подробные формулы — PRD §6.9.

#### 5.2 Metrics API

**Файл:** `backend/app/routers/metrics.py`

| Method | Path | Роль | Описание |
|--------|------|------|----------|
| GET | `/metrics/dashboard` | All* | Все 7 метрик |
| GET | `/metrics/export` | Admin, Manager | CSV или JSON |

**Фильтры dashboard:**
- `project_id` (required)
- `team_id` (optional)
- `sprint_id` (optional) — при указании from/to игнорируются
- `from`, `to` (optional) — default: последние 30 дней

**Export:**
- `format=csv|json`
- `include_tasks=true` — добавить raw task list
- Content-Disposition: `attachment; filename="teamflow_metrics_{date}.{format}"`
- CSV columns: metric_name, value, unit, period, generated_at

Member при export → 403.

#### 5.3 Ожидаемые значения на seed-данных

При фильтре Project = TeamFlow Platform, Sprint = Sprint 12:

| Метрика | Ожидание |
|---------|----------|
| Velocity | 34 SP |
| Backlog Health | ≈ 70% |
| WIP (Backend Team) | 4 / 5 |

### Frontend

**Файл:** `frontend/src/api/client.ts` — методы `getDashboard(filters)`, `exportMetrics(format, filters)`.

### Тесты

**Файл:** `backend/tests/test_metrics.py`

- Velocity = 34 для Sprint 12
- Backlog health percentage корректен
- Member export → 403
- CSV содержит header `metric_name,value,unit`

### Критерии готовности

- [ ] GET `/metrics/dashboard?project_id=1&sprint_id=3` возвращает все 7 метрик
- [ ] Velocity.current = 34 на seed-данных
- [ ] Export CSV и JSON работают для manager
- [ ] Member получает 403 на export

### Команды для проверки

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest tests/test_metrics.py -v
# Swagger: GET /api/metrics/dashboard?project_id=1&sprint_id=3
```

### Ссылки на PRD

- FR-080…FR-095
- §6.9 — Определения метрик
- §10.2 — Metrics endpoints

---

## Этап 6 — Dashboard UI

### Зачем нужен

Менеджер должен видеть метрики за 3 клика на графиках, а не разбирать JSON в Swagger.

### Зависимости

Этап 5 (Metrics API работает).

### Backend

Доработка export endpoints при необходимости (CORS headers для download).

### Frontend: что реализовать

#### 6.1 Dashboard Page

**Файл:** `frontend/src/pages/DashboardPage.tsx`

**Компоненты:**
1. Filter bar — Project (required), Team, Sprint или Date range
2. KPI cards — Velocity, Backlog Health %, Throughput, Cycle Time avg, Defect Density
3. Charts grid (Recharts):
   - Velocity — BarChart
   - CFD — Stacked AreaChart
   - Cycle Time — LineChart
   - Throughput — LineChart
   - WIP — Gauge / progress bar
4. Export button — modal (Admin/Manager only)

**States:** loading (skeleton), empty («Нет данных»), error (toast).

Фильтры сохраняются в URL query params (UX-002).

#### 6.2 Charts

**Папка:** `frontend/src/components/Charts/`

- `VelocityChart.tsx`, `CFDChart.tsx`, `CycleTimeChart.tsx`, `ThroughputChart.tsx`, `WIPIndicator.tsx`

#### 6.3 Filters

**Папка:** `frontend/src/components/Filters/`

- `DashboardFilters.tsx` — dropdowns для project, team, sprint, date range

#### 6.4 Hooks

**Папка:** `frontend/src/hooks/`

- `useDashboardMetrics.ts` — загрузка метрик при смене фильтров

#### 6.5 Export Modal

- Radio: CSV / JSON
- Checkbox: Include raw tasks
- Download с progress indicator

### Тесты

- Опционально: E2E или интеграционные проверки дашборда

### Критерии готовности

- [ ] Дашборд показывает 7 метрик при выборе проекта и спринта
- [ ] Фильтры работают и сохраняются в URL
- [ ] Manager может скачать CSV/JSON
- [ ] Member не видит кнопку Export
- [ ] Loading skeleton при загрузке данных

### Команды для проверки

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python seed.py
uvicorn app.main:app --reload --port 8000

cd frontend
npm run dev
# http://localhost:5173/dashboard
# Login: marina@teamflow.local / manager123
# Filter: TeamFlow Platform, Sprint 12
```

### Ссылки на PRD

- §7.3.2 — Dashboard UI
- §7.3.8 — Export Modal
- §11.6 — Демо-сценарий

---

## Этап 7 — Финализация

### Зачем нужен

Убедиться, что MVP полностью соответствует критериям приёмки PRD и готов к демонстрации.

### Зависимости

Этап 6 (дашборд работает).

### Backend + Frontend: что сделать

#### 7.1 Gherkin-сценарии

Пройти все AC-001…AC-008 (PRD §12.1):

| ID | Сценарий |
|----|----------|
| AC-001 | Manager login → 200, access_token, role |
| AC-002 | Manager создаёт задачу в active sprint → status todo |
| AC-003 | Member меняет статус своей задачи → 200 + history |
| AC-004 | Member не может менять чужую задачу → 403 |
| AC-005 | Dashboard filter by project + sprint → velocity корректен |
| AC-006 | Manager export CSV → attachment, headers |
| AC-007 | Member export → 403 |
| AC-008 | Invalid transition backlog → done → 422 |

#### 7.2 Тесты

- Убрать `@pytest.mark.skip` во всех файлах `backend/tests/`
- `pytest` — все тесты green
- Coverage metrics/ и auth/ ≥ 80% (NFR-010)

#### 7.3 RBAC на UI

- `/users` — только admin (скрыть в меню + redirect)
- Export — только admin/manager
- Member видит только свои задачи и аналитику своих проектов

#### 7.4 UX polish

- Loading states на всех async-страницах
- Toast-уведомления для success/error
- Confirm dialog для destructive actions (удаление)
- Inline validation в формах
- Empty states с подсказками

#### 7.5 Документация

- Обновить README.md — убрать все TODO, актуализировать seed и тесты
- Проверить OpenAPI docs на `/docs`

### Критерии готовности

- [ ] Все FR-* требования реализованы
- [ ] Все AC-* сценарии проходят
- [ ] `pytest` без skip — green
- [ ] Demo-сценарий PRD §11.6 end-to-end
- [ ] README позволяет запустить с нуля за ≤ 15 минут
- [ ] Нет critical/high bugs

### Демо-сценарий (финальная проверка)

1. Login as `admin@teamflow.local` → Dashboard всех проектов
2. Filter: Project = TeamFlow Platform, Sprint = Sprint 12
3. Verify: Velocity = 34 SP, Backlog Health ≈ 70%, WIP = 4/5
4. Login as `dmitry@teamflow.local` → Tasks (свои + проектные)
5. Change status: Todo → In Progress на своей задаче
6. Login as `marina@teamflow.local` → Export CSV
7. Verify: CSV содержит все метрики

### Команды для проверки

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python seed.py
pytest -v
uvicorn app.main:app --reload --port 8000

cd frontend
npm run dev
npm run build
```

### Ссылки на PRD

- §12 — Критерии приёмки
- §16 — Требования к README
- NFR-* — Нефункциональные требования

---

## 10. Рабочий цикл на каждый этап

Для каждого из 7 этапов повторяйте один и тот же цикл:

```mermaid
flowchart TD
    Read[1 Прочитать этап в BACKLOG и PRD]
    Backend[2 Реализовать backend]
    Test[3 Проверить Swagger и pytest]
    Frontend[4 Реализовать frontend]
    Manual[5 Проверить в браузере]
    Done[6 Этап завершён]
    Read --> Backend --> Test --> Frontend --> Manual --> Done
```

### Запуск окружения (два терминала)

```powershell
# Терминал 1 — Backend
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000

# Терминал 2 — Frontend
cd frontend
npm run dev
```

| Сервис | URL |
|--------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| Health check | http://localhost:8000/api/health |

---

## 11. Что не входит в MVP

Следующие функции **явно исключены** (PRD §13):

| ID | Функция | Причина |
|----|---------|---------|
| OOS-001 | OAuth / SSO | Сложность интеграции |
| OOS-002 | Refresh tokens | 24h access token достаточен |
| OOS-003 | Email-уведомления | Нужен SMTP |
| OOS-004 | WebSocket | Polling достаточен |
| OOS-005 | Multi-tenant | Single org для MVP |
| OOS-006 | Мобильное приложение | Desktop-first |
| OOS-007 | Jira / GitHub sync | Post-MVP |
| OOS-008 | Кастомные workflow | Фиксированный workflow |
| OOS-009 | Drag-and-drop Kanban | Кнопки смены статуса |
| OOS-010 | PDF export | CSV/JSON достаточно |
| OOS-011 | PostgreSQL | SQLite для MVP |
| OOS-012 | Docker | venv + npm |
| OOS-013 | i18n | Только русский UI |
| OOS-014 | Audit log | Только TaskStatusHistory |
| OOS-015 | File attachments | Post-MVP |

---

## 12. Критерии успеха MVP

MVP считается завершённым, когда выполнены все пункты:

### Функциональные

- [ ] Все три роли (admin, manager, member) работают по RBAC
- [ ] 35 REST endpoints реализованы и задокументированы в Swagger
- [ ] Workflow задач: 6 статусов, валидация переходов, история
- [ ] Дашборд показывает все 7 метрик на seed-данных
- [ ] Export CSV/JSON содержит те же данные, что и дашборд
- [ ] Seed-скрипт создаёт demo-данные одной командой

### Технические

- [ ] `pytest` — все тесты green, без skip
- [ ] Coverage auth/ и metrics/ ≥ 80%
- [ ] README позволяет запустить с нуля за ≤ 15 минут
- [ ] OpenAPI docs актуальны на `/docs`

### Демо

- [ ] Demo-сценарий PRD §11.6 проходит end-to-end
- [ ] Velocity = 34 SP, Backlog Health ≈ 70%, WIP = 4/5 на Sprint 12
- [ ] Нет critical/high bugs

---

## 13. Post-MVP roadmap

После завершения MVP возможное развитие (PRD §15):

| Фаза | Версия | Основные функции |
|------|--------|------------------|
| Phase 2 | v1.1 | PostgreSQL, refresh tokens, DnD Kanban, email alerts |
| Phase 3 | v1.2 | Jira/GitHub sync, PDF export, custom workflow, burndown |
| Phase 4 | v2.0 | Multi-tenant, SSO, PWA, WebSocket |

---

## Итог

**Сейчас:** каркас и документация готовы, бизнес-логика не реализована.  
**Дальше:** 7 последовательных этапов от SQLite до полного MVP.  
**Начать с:** [Этап 1 — База данных](#этап-1--база-данных), файлы `backend/app/database.py` и `backend/app/models/models.py`.

Краткий чеклист задач — [BACKLOG.md](BACKLOG.md).  
Полное ТЗ — [PRD.md](PRD.md).
