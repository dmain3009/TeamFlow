# TeamFlow — План разработки MVP

> **Единственный документ по этапам.** Прогресс, задачи, журнал — всё здесь.  
> Техническая спецификация для агента: [PRD.md](PRD.md) (вам открывать не обязательно).

**Команда агенту:** `Реализуй этап N`

---

## Снимок

| | |
|--|--|
| **Обновлено** | 2026-06-14 — этап 2 завершён |
| **Текущий этап** | 3 — CRUD сущностей |
| **Следующий шаг** | `3.1.1` |
| **Команда** | `Реализуй этап 3` |

| Проверка | Сейчас |
|----------|--------|
| `teamflow.db` | ✅ |
| Backend стартует | ✅ |
| `pytest` green | ✅ (test_auth) |
| `seed.py` | ❌ |

---

## Прогресс

| Этап | Название | Статус |
|------|----------|--------|
| 1 | Модели и БД | 🟢 готов |
| 2 | Auth и RBAC | 🟢 готов |
| 3 | CRUD сущностей | 🔴 не начат |
| 4 | Seed-данные | ⚪ ожидает этап 3 |
| 5 | Metrics Engine | ⚪ ожидает этап 4 |
| 6 | Dashboard UI | ⚪ ожидает этап 5 |
| 7 | Финализация | ⚪ ожидает этап 6 |

```
1 БД → 2 Auth → 3 CRUD → 4 Seed → 5 Metrics → 6 Dashboard → 7 Финал
```

**Легенда:** `[x]` готово · `[ ]` не сделано

---

## Этап 1. Модели и база данных

**Команда:** `Реализуй этап 1`  
**Цель:** SQLite + SQLAlchemy-модели; backend стартует, `teamflow.db` создаётся.  
**PRD:** §4, §9.2  
**Frontend:** N/A

### 1.1 Перечисления

- [x] **1.1.1** `backend/app/schemas/enums.py` — `UserRole`, `ProjectStatus`, `ProjectMemberRole`, `SprintStatus`, `TaskStatus`, `TaskPriority`, `DefectSeverity`, `DefectStatus`
- [x] **1.1.2** Константа Fibonacci SP: `{1, 2, 3, 5, 8, 13}`
- [x] **1.1.3** Словарь `ALLOWED_STATUS_TRANSITIONS` по PRD §5.3

### 1.2 Подключение к БД

- [x] **1.2.1** `backend/app/database.py` — `Base` (DeclarativeBase)
- [x] **1.2.2** Engine из `settings.database_url`, `check_same_thread=False` для SQLite
- [x] **1.2.3** `SessionLocal`, `get_db()` dependency (yield + close)
- [x] **1.2.4** `init_db()` — `Base.metadata.create_all()`

### 1.3 Модели SQLAlchemy

- [x] **1.3.1** `User` — email, password_hash, full_name, role, is_active, timestamps
- [x] **1.3.2** `Project` — name, description, status, timestamps
- [x] **1.3.3** `ProjectMember` — project_id, user_id, role; unique (project_id, user_id)
- [x] **1.3.4** `Team` — project_id, name, description, wip_limit, created_at
- [x] **1.3.5** `TeamMember` — team_id, user_id; unique (team_id, user_id)
- [x] **1.3.6** `Sprint` — project_id, name, goal, start_date, end_date, status, created_at
- [x] **1.3.7** `Task` — team_id, sprint_id, title, description, story_points, priority, assignee_id, status, timestamps, completed_at
- [x] **1.3.8** `TaskStatusHistory` — task_id, from_status, to_status, changed_by, changed_at
- [x] **1.3.9** `Defect` — task_id, title, description, severity, status, created_at, resolved_at
- [x] **1.3.10** Relationships и `__tablename__` по PRD §4.2

### 1.4 Старт приложения

- [x] **1.4.1** `backend/app/main.py` — вызов `init_db()` в lifespan/startup
- [x] **1.4.2** `GET /api/health` → `{"status":"ok"}` (уже есть — проверить после init_db)

### 1.5 Проверка этапа 1

- [x] **1.5.1** `uvicorn app.main:app --reload --port 8000` — без ошибок
- [x] **1.5.2** Файл `backend/teamflow.db` создан
- [x] **1.5.3** 9 таблиц в SQLite (users, projects, project_members, teams, team_members, sprints, tasks, task_status_history, defects)

---

## Этап 2. Auth и RBAC

**Команда:** `Реализуй этап 2`  
**Зависимости:** все пункты этапа 1 `[x]`  
**PRD:** §3, FR-001…FR-014, FR-RBAC-001…006, §10.2 Auth/Users

### 2.1 Backend — ядро auth

- [x] **2.1.1** `backend/app/auth.py` — `hash_password`, `verify_password` (bcrypt, cost ≥ 12)
- [x] **2.1.2** `create_access_token(user_id, email, role)` — JWT, TTL 24h, payload: sub, email, role, exp
- [x] **2.1.3** `decode_access_token(token)` → payload или None

### 2.2 Backend — dependencies

- [x] **2.2.1** `backend/app/dependencies.py` — `get_current_user` (Bearer → User из БД)
- [x] **2.2.2** `require_roles(*roles)` — 403 при несовпадении роли
- [x] **2.2.3** Публичные пути без auth: `POST /api/auth/login`, `GET /api/health`

### 2.3 Backend — access service

- [x] **2.3.1** `user_has_project_access` — admin: всё; иначе через ProjectMember
- [x] **2.3.2** `user_can_manage_project` — admin или manager проекта
- [x] **2.3.3** `user_can_view_task` — по FR-RBAC-003
- [x] **2.3.4** `user_can_change_task_status` — по FR-WF-005/006
- [x] **2.3.5** `filter_projects_query` — фильтрация списков по доступу

### 2.4 Backend — Pydantic-схемы (auth/users)

- [x] **2.4.1** `LoginRequest`, `LoginResponse`, `UserBrief`, `UserResponse`
- [x] **2.4.2** `UserCreate`, `UserUpdate`
- [x] **2.4.3** `PaginatedResponse` — items, total, page, page_size, pages

### 2.5 Backend — роутеры auth/users

- [x] **2.5.1** `routers/auth.py` — POST `/auth/login`, GET `/auth/me` (каркас есть — довести до working)
- [x] **2.5.2** `routers/users.py` — CRUD admin, soft delete (is_active=false), дубликат email → 409 (каркас есть — довести)

### 2.6 Backend — тестовая инфраструктура

- [x] **2.6.1** `backend/tests/conftest.py` — test DB (temp SQLite), `TestClient`, фикстуры db/client
- [x] **2.6.2** `tests/test_auth.py` — убрать skip; login 200, bad password 401, role check 403

### 2.7 Frontend — авторизация

- [x] **2.7.1** `api/client.ts` — base `/api`, Bearer header, redirect/logout на 401
- [x] **2.7.2** `context/AuthContext.tsx` — login/logout, user, token в localStorage
- [x] **2.7.3** `pages/LoginPage.tsx` — форма, ошибка «Неверный email или пароль»
- [x] **2.7.4** `App.tsx` — ProtectedRoute: неавторизован → `/login`; на `/login` при auth → `/dashboard`

### 2.8 Проверка этапа 2

- [x] **2.8.1** `pytest tests/test_auth.py -v` — green
- [x] **2.8.2** Swagger: POST `/api/auth/login` (после seed — marina; до seed — создать user вручную или пропустить UI)
- [x] **2.8.3** Frontend: `/login` → редирект на `/dashboard` при успехе

---

## Этап 3. CRUD сущностей

**Команда:** `Реализуй этап 3` (или `Реализуй этап 3, шаг 3.1`)  
**Зависимости:** этап 2  
**PRD:** FR-020…FR-074, §5, §10.2  
**UI MVP:** таблицы + modal; дефекты только API (без страницы `/defects`); без DnD и detail-страниц

### 3.1 Backend — схемы CRUD

- [ ] **3.1.1** ProjectCreate/Update/Response, ProjectMemberCreate/Response
- [ ] **3.1.2** TeamCreate/Update/Response, TeamMemberCreate/Response
- [ ] **3.1.3** SprintCreate/Update/Response
- [ ] **3.1.4** TaskCreate/Update/Response, TaskStatusChangeRequest, TaskStatusHistoryResponse
- [ ] **3.1.5** DefectCreate/Update/Response

### 3.2 Backend — Projects API

- [ ] **3.2.1** `routers/projects.py` — list/create/get/patch + members CRUD (каркас есть — довести)
- [ ] **3.2.2** Пагинация, фильтр status; manager auto-добавляется в ProjectMember при create

### 3.3 Backend — Teams API

- [ ] **3.3.1** `routers/teams.py` — list/create/get/patch + members CRUD
- [ ] **3.3.2** wip_limit optional ≥ 1; delete запрещён при активных задачах (status ≠ done)

### 3.4 Backend — Sprints API

- [ ] **3.4.1** `routers/sprints.py` — list/create/get/patch
- [ ] **3.4.2** POST `/sprints/{id}/activate` — один active на проект
- [ ] **3.4.3** POST `/sprints/{id}/complete`; edit только в `planned`; длительность 1–4 недели

### 3.5 Backend — Tasks API + workflow

- [ ] **3.5.1** `services/task_service.py` — валидация переходов, история, completed_at при done
- [ ] **3.5.2** При создании задачи — начальная запись TaskStatusHistory (from_status=null)
- [ ] **3.5.3** `routers/tasks.py` — list (фильтры + пагинация), create, get, patch, delete (backlog only)
- [ ] **3.5.4** PATCH `/tasks/{id}/status` — 422 при недопустимом переходе
- [ ] **3.5.5** GET `/tasks/{id}/history`

### 3.6 Backend — Defects API

- [ ] **3.6.1** `routers/defects.py` — list/create/get/patch
- [ ] **3.6.2** resolved_at при status → resolved/closed

### 3.7 Backend — тесты

- [ ] **3.7.1** `tests/test_tasks.py` — убрать skip; workflow, 403 member, 422 invalid transition

### 3.8 Frontend — общие компоненты

- [ ] **3.8.1** `api/types.ts` — типы всех сущностей
- [ ] **3.8.2** `components/common/` — Table, Modal, Button, ConfirmDialog, Toast (минимальный набор)

### 3.9 Frontend — страницы

- [ ] **3.9.1** `ProjectsPage.tsx` — таблица + modal create/edit
- [ ] **3.9.2** `TeamsPage.tsx` — таблица + modal, фильтр по проекту
- [ ] **3.9.3** `App.tsx` + `Layout.tsx` — маршрут `/teams`, пункт меню «Команды»
- [ ] **3.9.4** `TasksPage.tsx` — Kanban-колонки по статусам, кнопки перехода (без DnD)
- [ ] **3.9.5** `SprintsPage.tsx` — таблица, Activate/Complete
- [ ] **3.9.6** `UsersPage.tsx` — admin only, таблица + modal

### 3.10 Проверка этапа 3

- [ ] **3.10.1** `pytest tests/test_tasks.py -v` — green
- [ ] **3.10.2** Swagger: полный CRUD цепочка project → team → sprint → task
- [ ] **3.10.3** UI: manager создаёт проект; member меняет статус своей задачи; 403 на чужую

---

## Этап 4. Seed-данные

**Команда:** `Реализуй этап 4`  
**Зависимости:** этап 3  
**PRD:** §11.1–11.7, FR-007  
**Frontend:** N/A

### 4.1 Скрипт seed

- [ ] **4.1.1** `backend/seed.py` — очистка БД или идемпотентность
- [ ] **4.1.2** 8 пользователей (PRD §11.1), пароли через `hash_password`
- [ ] **4.1.3** 2 проекта, 3 команды, ProjectMembers (PRD §11.2)
- [ ] **4.1.4** 5 спринтов (PRD §11.3)
- [ ] **4.1.5** 35+ задач, распределение Sprint 12 (PRD §11.4)
- [ ] **4.1.6** TaskStatusHistory: 3–5 записей на задачу не в backlog
- [ ] **4.1.7** 7 дефектов (PRD §11.5)
- [ ] **4.1.8** Фиксированные id: project 1=TeamFlow Platform, sprint 3=Sprint 12, team 1=Backend Team (PRD §11.7)

### 4.2 Проверка этапа 4

- [ ] **4.2.1** `python seed.py` — без ошибок
- [ ] **4.2.2** Login `marina@teamflow.local` / `manager123` → 200
- [ ] **4.2.3** Sprint 12 active, 27 задач в нём (5+6+4+3+1+8)
- [ ] **4.2.4** 8 done tasks, 34 SP в Sprint 12

---

## Этап 5. Metrics Engine

**Команда:** `Реализуй этап 5`  
**Зависимости:** этап 4  
**PRD:** FR-080…FR-095, §6.9, §10.2 Metrics

### 5.1 Модули метрик

- [ ] **5.1.1** `metrics/velocity.py`
- [ ] **5.1.2** `metrics/backlog_health.py`
- [ ] **5.1.3** `metrics/throughput.py`
- [ ] **5.1.4** `metrics/cycle_time.py`
- [ ] **5.1.5** `metrics/cfd.py`
- [ ] **5.1.6** `metrics/wip.py`
- [ ] **5.1.7** `metrics/defect_density.py`

### 5.2 Metrics API

- [ ] **5.2.1** GET `/metrics/dashboard` — project_id required; team_id, sprint_id, from, to optional
- [ ] **5.2.2** GET `/metrics/export` — format=csv|json; include_tasks; Admin/Manager only
- [ ] **5.2.3** `routers/metrics.py` — собрать все 7 метрик в один response по PRD §6.9

### 5.3 Frontend API

- [ ] **5.3.1** `api/client.ts` — `getDashboard(filters)`, `exportMetrics(format, filters)`

### 5.4 Тесты

- [ ] **5.4.1** `tests/test_metrics.py` — убрать skip
- [ ] **5.4.2** `project_id=1&sprint_id=3` → velocity.current = 34
- [ ] **5.4.3** Member export → 403; CSV header `metric_name,value,unit`

### 5.5 Проверка этапа 5

- [ ] **5.5.1** `pytest tests/test_metrics.py -v` — green
- [ ] **5.5.2** Swagger: dashboard возвращает все 7 метрик на seed

---

## Этап 6. Dashboard UI и Export

**Команда:** `Реализуй этап 6`  
**Зависимости:** этап 5  
**PRD:** §7.2–7.4, FR-090…FR-095, демо §11.6

### 6.1 Компоненты

- [ ] **6.1.1** `components/Filters/DashboardFilters.tsx` — project (required), team, sprint/date range
- [ ] **6.1.2** `components/Charts/` — Velocity Bar, CFD Area, CycleTime/Throughput Line, WIP gauge
- [ ] **6.1.3** `hooks/useDashboardMetrics.ts` — загрузка + loading/error states

### 6.2 Dashboard page

- [ ] **6.2.1** `DashboardPage.tsx` — KPI cards + charts grid
- [ ] **6.2.2** Export modal — CSV/JSON (Admin/Manager); Member не видит кнопку
- [ ] **6.2.3** States: skeleton loading, empty «Нет данных», error toast
- [ ] **6.2.4** Цвета статусов по PRD §7.4

### 6.3 Проверка этапа 6

- [ ] **6.3.1** Фильтр Project=TeamFlow Platform, Sprint=Sprint 12 → Velocity 34, Backlog Health ≈ 70%
- [ ] **6.3.2** marina → Export CSV скачивается
- [ ] **6.3.3** dmitry → кнопки Export нет / 403

---

## Этап 7. Финализация

**Команда:** `Реализуй этап 7`  
**Зависимости:** этап 6  
**PRD:** §12, §16, NFR

### 7.1 Качество

- [ ] **7.1.1** Все Gherkin-сценарии PRD §12.1 проходят
- [ ] **7.1.2** RBAC на всех экранах (скрытие меню, 403 от API)
- [ ] **7.1.3** Loading/error states на всех страницах
- [ ] **7.1.4** `pytest` — все тесты green, без skip
- [ ] **7.1.5** Coverage auth/ и metrics/ ≥ 80%

### 7.2 Документация и демо

- [ ] **7.2.1** README — убрать TODO, актуальный seed и тесты
- [ ] **7.2.2** Демо-сценарий PRD §11.6 end-to-end
- [ ] **7.2.3** OpenAPI `/docs` актуален (35 endpoints)

### 7.3 Проверка этапа 7

- [ ] **7.3.1** Запуск с нуля по README ≤ 15 минут
- [ ] **7.3.2** Нет critical/high bugs

---

## Журнал (агент дописывает сверху)

### 2026-06-14 — Этап 2: Auth и RBAC

- Backend: `auth.py` (bcrypt rounds=12, JWT), `dependencies.py`, `schemas.py`, `access_service.py`
- Роутеры `auth`, `users` подключены в `main.py`; `projects` — этап 3
- Тесты: `conftest.py`, `test_auth.py` — 3 passed
- Frontend: `client.ts`, `AuthContext`, `LoginPage`, `ProtectedRoute` в `App.tsx`
- **Дальше:** `Реализуй этап 3`

### 2026-06-14 — Этап 1: Модели и БД

- Реализованы `enums.py`, `database.py`, `models.py` (9 таблиц, relationships по PRD §4.2)
- `main.py`: lifespan + `init_db()`; `GET /api/health` → ok
- Роутеры auth/users/projects отложены до этапа 2 (зависят от auth/schemas/dependencies)
- Проверено: uvicorn стартует, `teamflow.db` создан, 9 таблиц
- **Дальше:** `Реализуй этап 2`

### 2026-06-14 — План готов

- Документация сведена в BACKLOG.md
- Код: фундамент не реализован
- **Дальше:** `Реализуй этап 1`

---

*Агент после каждой сессии обновляет: **Снимок**, **Прогресс**, чеклисты `[x]`, **Журнал**.*
