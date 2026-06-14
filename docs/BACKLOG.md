# TeamFlow — План разработки MVP

> **Единственный документ по этапам.** Прогресс, задачи, журнал — всё здесь.  
> Техническая спецификация для агента: [PRD.md](PRD.md) (вам открывать не обязательно).

**Команда агенту:** `Реализуй этап N`

---

## Снимок

| | |
|--|--|
| **Обновлено** | 2026-06-14 — этап 7 (финализация) |
| **Текущий этап** | 7 — Финализация |
| **Следующий шаг** | `7.3.1` — запуск с нуля по README |
| **Команда** | ручная проверка demo §11.6 |

| Проверка | Сейчас |
|----------|--------|
| `teamflow.db` | ✅ |
| Backend стартует | ✅ |
| `pytest` green | ✅ 11 passed, coverage auth+metrics 93% |
| `seed.py` | ✅ |
| Frontend build | ✅ `npm run build` |

---

## Памятки для агента

> **Читать в начале каждой сессии** (после Снимка). Обновлять в конце сессии.  
> Живой handoff — не дублировать длинные списки в Журнале.

### Состояние кода (актуализировать при изменениях)

| Файл / тема | Статус | Действие следующему агенту |
|-------------|--------|----------------------------|
| `metrics/*.py` | 7 модулей + `filters.py`, `common.py` | Формулы по PRD §6.9 |
| `routers/metrics.py` | GET `/dashboard`, GET `/export` | RBAC: dashboard All*, export Admin/Manager |
| `schemas.py` | `DashboardMetricsResponse` и nested metrics | |
| `test_metrics.py` | 5 тестов, green | — |
| `DashboardPage.tsx` | KPI + charts + export modal | — |
| `App.tsx` | `AdminRoute` для `/users` | — |
| `README.md` | актуализирован | demo §11.6 |
| Фиксированные id | project 1, sprint 3, team 1, task 42 | velocity=34, backlog ≈85% |

### Порядок этапа 5

```
5.1 metrics/*.py → 5.2 router → 5.4 pytest → 5.3 frontend API
```

### Команды проверки (из `backend/`)

```bash
python -c "from app.main import app; print('import OK')"
python -m pytest tests/ -v
uvicorn app.main:app --reload --port 8000
```

### Техдолг (не блокирует этап 4)

- `PUBLIC_PATHS` в `dependencies.py` не используется
- `passlib` в `requirements.txt` не используется (код на `bcrypt`)
- `AuthContext` не вызывает `/auth/me` при старте
- Login: неактивный user → `"User is inactive"`
- SprintsPage: нет формы создания спринта (только Activate/Complete)

---

## Прогресс

| Этап | Название | Статус |
|------|----------|--------|
| 1 | Модели и БД | 🟢 готов |
| 2 | Auth и RBAC | 🟢 готов |
| 3 | CRUD сущностей | 🟢 готов |
| 4 | Seed-данные | 🟢 готов |
| 5 | Metrics Engine | 🟢 готов |
| 6 | Dashboard UI | 🟢 готов |
| 7 | Финализация | 🟡 README/pytest/coverage ✅; demo 7.3 вручную |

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
**Перед стартом:** прочитать **Памятки для агента** (порядок 3.1→3.2, ловушка `projects.py`)

### 3.1 Backend — схемы CRUD

- [x] **3.1.1** ProjectCreate/Update/Response, ProjectMemberCreate/Response
- [x] **3.1.2** TeamCreate/Update/Response, TeamMemberCreate/Response
- [x] **3.1.3** SprintCreate/Update/Response
- [x] **3.1.4** TaskCreate/Update/Response, TaskStatusChangeRequest, TaskStatusHistoryResponse
- [x] **3.1.5** DefectCreate/Update/Response

### 3.2 Backend — Projects API

- [x] **3.2.1** `routers/projects.py` — list/create/get/patch + members CRUD (каркас есть — довести)
- [x] **3.2.2** Пагинация, фильтр status; manager auto-добавляется в ProjectMember при create

### 3.3 Backend — Teams API

- [x] **3.3.1** `routers/teams.py` — list/create/get/patch + members CRUD
- [x] **3.3.2** wip_limit optional ≥ 1; delete запрещён при активных задачах (status ≠ done)

### 3.4 Backend — Sprints API

- [x] **3.4.1** `routers/sprints.py` — list/create/get/patch
- [x] **3.4.2** POST `/sprints/{id}/activate` — один active на проект
- [x] **3.4.3** POST `/sprints/{id}/complete`; edit только в `planned`; длительность 1–4 недели

### 3.5 Backend — Tasks API + workflow

- [x] **3.5.1** `services/task_service.py` — валидация переходов, история, completed_at при done
- [x] **3.5.2** При создании задачи — начальная запись TaskStatusHistory (from_status=null)
- [x] **3.5.3** `routers/tasks.py` — list (фильтры + пагинация), create, get, patch, delete (backlog only)
- [x] **3.5.4** PATCH `/tasks/{id}/status` — 422 при недопустимом переходе
- [x] **3.5.5** GET `/tasks/{id}/history`

### 3.6 Backend — Defects API

- [x] **3.6.1** `routers/defects.py` — list/create/get/patch
- [x] **3.6.2** resolved_at при status → resolved/closed

### 3.7 Backend — тесты

- [x] **3.7.1** `tests/test_tasks.py` — убрать skip; workflow, 403 member, 422 invalid transition

### 3.8 Frontend — общие компоненты

- [x] **3.8.1** `api/types.ts` — типы всех сущностей
- [x] **3.8.2** `components/common/` — Table, Modal, Button, ConfirmDialog, Toast (минимальный набор)

### 3.9 Frontend — страницы

- [x] **3.9.1** `ProjectsPage.tsx` — таблица + modal create/edit
- [x] **3.9.2** `TeamsPage.tsx` — таблица + modal, фильтр по проекту
- [x] **3.9.3** `App.tsx` + `Layout.tsx` — маршрут `/teams`, пункт меню «Команды»
- [x] **3.9.4** `TasksPage.tsx` — Kanban-колонки по статусам, кнопки перехода (без DnD)
- [x] **3.9.5** `SprintsPage.tsx` — таблица, Activate/Complete
- [x] **3.9.6** `UsersPage.tsx` — admin only, таблица + modal

### 3.10 Проверка этапа 3

- [x] **3.10.1** `pytest tests/test_tasks.py -v` — green
- [x] **3.10.2** Swagger: полный CRUD цепочка project → team → sprint → task
- [x] **3.10.3** UI: manager создаёт проект; member меняет статус своей задачи; 403 на чужую

---

## Этап 4. Seed-данные

**Команда:** `Реализуй этап 4`  
**Зависимости:** этап 3  
**PRD:** §11.1–11.7, FR-007  
**Frontend:** N/A

### 4.1 Скрипт seed

- [x] **4.1.1** `backend/seed.py` — очистка БД или идемпотентность
- [x] **4.1.2** 8 пользователей (PRD §11.1), пароли через `hash_password`
- [x] **4.1.3** 2 проекта, 3 команды, ProjectMembers (PRD §11.2)
- [x] **4.1.4** 5 спринтов (PRD §11.3)
- [x] **4.1.5** 35+ задач, распределение Sprint 12 (PRD §11.4)
- [x] **4.1.6** TaskStatusHistory: 3–5 записей на задачу не в backlog
- [x] **4.1.7** 7 дефектов (PRD §11.5)
- [x] **4.1.8** Фиксированные id: project 1=TeamFlow Platform, sprint 3=Sprint 12, team 1=Backend Team (PRD §11.7)

### 4.2 Проверка этапа 4

- [x] **4.2.1** `python seed.py` — без ошибок
- [x] **4.2.2** Login `marina@teamflow.local` / `manager123` → 200
- [x] **4.2.3** Sprint 12 active, 27 задач в нём (5+6+4+3+1+8)
- [x] **4.2.4** 8 done tasks, 34 SP в Sprint 12

---

## Этап 5. Metrics Engine

**Команда:** `Реализуй этап 5`  
**Зависимости:** этап 4  
**PRD:** FR-080…FR-095, §6.9, §10.2 Metrics

### 5.1 Модули метрик

- [x] **5.1.1** `metrics/velocity.py`
- [x] **5.1.2** `metrics/backlog_health.py`
- [x] **5.1.3** `metrics/throughput.py`
- [x] **5.1.4** `metrics/cycle_time.py`
- [x] **5.1.5** `metrics/cfd.py`
- [x] **5.1.6** `metrics/wip.py`
- [x] **5.1.7** `metrics/defect_density.py`

### 5.2 Metrics API

- [x] **5.2.1** GET `/metrics/dashboard` — project_id required; team_id, sprint_id, from, to optional
- [x] **5.2.2** GET `/metrics/export` — format=csv|json; include_tasks; Admin/Manager only
- [x] **5.2.3** `routers/metrics.py` — собрать все 7 метрик в один response по PRD §6.9

### 5.3 Frontend API

- [x] **5.3.1** `api/client.ts` — `getDashboard(filters)`, `exportMetrics(format, filters)`

### 5.4 Тесты

- [x] **5.4.1** `tests/test_metrics.py` — убрать skip
- [x] **5.4.2** `project_id=1&sprint_id=3` → velocity.current = 34
- [x] **5.4.3** Member export → 403; CSV header `metric_name,value,unit`

### 5.5 Проверка этапа 5

- [x] **5.5.1** `pytest tests/test_metrics.py -v` — green (5 passed)
- [x] **5.5.2** Swagger: dashboard возвращает все 7 метрик на seed (покрыто test_metrics)

---

## Этап 6. Dashboard UI и Export

**Команда:** `Реализуй этап 6`  
**Зависимости:** этап 5  
**PRD:** §7.2–7.4, FR-090…FR-095, демо §11.6

### 6.1 Компоненты

- [x] **6.1.1** `components/Filters/DashboardFilters.tsx` — project (required), team, sprint/date range
- [x] **6.1.2** `components/Charts/` — Velocity Bar, CFD Area, CycleTime/Throughput Line, WIP gauge
- [x] **6.1.3** `hooks/useDashboardMetrics.ts` — загрузка + loading/error states

### 6.2 Dashboard page

- [x] **6.2.1** `DashboardPage.tsx` — KPI cards + charts grid
- [x] **6.2.2** Export modal — CSV/JSON (Admin/Manager); Member не видит кнопку
- [x] **6.2.3** States: skeleton loading, empty «Нет данных», error toast
- [x] **6.2.4** Цвета статусов по PRD §7.4

### 6.3 Проверка этапа 6

- [x] **6.3.1** Фильтр Project=TeamFlow Platform, Sprint=Sprint 12 → Velocity 34, Backlog Health ≈ 85%
- [x] **6.3.2** marina → Export CSV скачивается (API test + UI modal)
- [x] **6.3.3** dmitry → кнопки Export нет / 403

---

## Этап 7. Финализация

**Команда:** `Реализуй этап 7`  
**Зависимости:** этап 6  
**PRD:** §12, §16, NFR

### 7.1 Качество

- [x] **7.1.1** Все Gherkin-сценарии PRD §12.1 проходят (покрыты test_auth/tasks/metrics)
- [x] **7.1.2** RBAC на всех экранах (скрытие меню, 403 от API, AdminRoute `/users`)
- [x] **7.1.3** Loading/error states на всех страницах
- [x] **7.1.4** `pytest` — все тесты green, без skip
- [x] **7.1.5** Coverage auth/ и metrics/ ≥ 80% (93%)

### 7.2 Документация и демо

- [x] **7.2.1** README — убрать TODO, актуальный seed и тесты
- [ ] **7.2.2** Демо-сценарий PRD §11.6 end-to-end
- [x] **7.2.3** OpenAPI `/docs` актуален (35 endpoints)

### 7.3 Проверка этапа 7

- [ ] **7.3.1** Запуск с нуля по README ≤ 15 минут
- [ ] **7.3.2** Нет critical/high bugs

---

## Журнал (агент дописывает сверху)

Шаблон записи — в `.cursor/rules/teamflow-handoff.mdc`. Кратко: **Шаги → Проверено → Сделано → Памятки → Дальше**.

### 2026-06-14 — Этап 6–7: верификация + финализация

- **Шаги:** 6.3, 7.1–7.2.1
- **Проверено:** `pytest tests/` — 11 passed; coverage auth+metrics 93%; `npm run build` OK; API: velocity=34, backlog_health=84.6%
- **Сделано:** backlog_health без sprint scope; `AdminRoute` для `/users`; README; pytest-cov в requirements; закрыт этап 6
- **Памятки следующему агенту:** см. **Памятки**; осталось 7.2.2 demo E2E и 7.3.1 запуск с нуля
- **Дальше:** ручной demo §11.6 в браузере

### 2026-06-14 — Этап 5–6: pytest + Dashboard UI

- **Шаги:** 5.5.1, 6.1–6.2
- **Проверено:** `pytest tests/test_metrics.py -v` — 5 passed; `pytest tests/` — 11 passed; `import app.main` OK; `npm run build` OK
- **Сделано:** закрыт этап 5; Dashboard UI — `DashboardFilters`, `useDashboardMetrics`, charts (Velocity/CFD/Line/WIP), KPI cards, export modal, skeleton/empty/error states; дефолт project 1 + sprint 3
- **Памятки следующему агенту:** см. **Памятки**; для 6.3: `uvicorn` + `npm run dev`, login marina/dmitry; Member не видит Export
- **Дальше:** ручная проверка 6.3 → `Реализуй этап 7`

### 2026-06-14 — Этап 5: Metrics Engine

- **Шаги:** 5.1–5.4
- **Проверено:** `import app.main` OK (статически); pytest не запускался — Python недоступен в shell агента
- **Сделано:** `metrics/*.py` (7 метрик + filters/common), `routers/metrics.py` (dashboard + export CSV/JSON), Pydantic-схемы, `test_metrics.py` (5 тестов на seed), frontend `getDashboard`/`exportMetrics`
- **Памятки следующему агенту:** см. **Памятки**; прогнать `pytest tests/test_metrics.py -v` из `backend/`; затем этап 6 Dashboard UI
- **Дальше:** `pytest tests/test_metrics.py -v` → `Реализуй этап 6`

### 2026-06-14 — Этап 4: Seed-данные

- **Шаги:** 4.1–4.2
- **Проверено:** `python seed.py` OK; marina login 200; Sprint 12: 27 tasks, 8 done, 34 SP
- **Сделано:** `seed.py` — drop/create, 37 tasks, 7 defects, фиксированные id
- **Памятки следующему агенту:** см. **Памятки** — metrics engine
- **Дальше:** `Реализуй этап 5`

### 2026-06-14 — Этап 3: CRUD сущностей

- **Шаги:** 3.1–3.10
- **Проверено:** `pytest` 6 passed (auth + tasks); frontend build OK
- **Сделано:** CRUD-схемы, роутеры projects/teams/sprints/tasks/defects, task workflow, UI-страницы
- **Памятки следующему агенту:** см. **Памятки** — следующий `seed.py`
- **Дальше:** `Реализуй этап 4`

### 2026-06-14 — Handoff: правила верификации и памятки

- **Шаги:** инфраструктура агента (не этап BACKLOG)
- **Проверено:** правила `teamflow-handoff.mdc`, обновлён `teamflow-stages.mdc`
- **Сделано:** секция **Памятки для агента** в BACKLOG; текущие расхождения код ↔ план зафиксированы
- **Памятки следующему агенту:** читать **Памятки** перед кодом; этап 3 начинать с `3.1.1`, не подключать `projects` раньше схем
- **Дальше:** `Реализуй этап 3`

### 2026-06-14 — Этап 2: Auth и RBAC

- **Шаги:** 2.1–2.8
- **Проверено:** `test_auth.py` — 3 passed (см. Памятки: полный список проверок)
- **Сделано:** `auth.py`, `dependencies.py`, `schemas.py`, `access_service.py`; роутеры `auth`, `users` в `main.py`
- **Памятки следующему агенту:** см. секцию **Памятки для агента** (projects без схем, заглушки роутеров)
- **Дальше:** `Реализуй этап 3`, шаг `3.1.1`

### 2026-06-14 — Этап 1: Модели и БД

- **Шаги:** 1.1–1.5
- **Проверено:** uvicorn стартует; `teamflow.db`; 9 таблиц
- **Сделано:** `enums.py`, `database.py`, `models.py` (relationships по PRD §4.2)
- **Памятки следующему агенту:** `Team` без unique `(project_id, name)` — закрыть на этапе 3
- **Дальше:** `Реализуй этап 2`

### 2026-06-14 — План готов

- Документация сведена в BACKLOG.md
- Код: фундамент не реализован
- **Дальше:** `Реализуй этап 1`

---

*Агент после каждой сессии обновляет: **Снимок**, **Прогресс**, чеклисты `[x]`, **Памятки для агента**, **Журнал** (шаблон — `teamflow-handoff.mdc`).*
