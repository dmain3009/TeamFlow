# TeamFlow — План разработки MVP

> **Единственный документ по этапам.** Прогресс, задачи, журнал — всё здесь.  
> Техническая спецификация для агента: [PRD.md](PRD.md) (вам открывать не обязательно).

**Команда агенту:** `Реализуй этап N`

---

## Снимок

| | |
|--|--|
| **Обновлено** | 2026-06-14 — аудит дашборда: подписи спринтов, плавный CFD seed, PRD |
| **Текущий этап** | 7 — Финализация |
| **Следующий шаг** | **7.2.2** — demo §11.6 в браузере (`setup.cmd shortcut` → ярлык TeamFlow) |
| **Команда** | `setup.cmd shortcut` → двойной клик по ярлыку (или `start.cmd`) |

| Проверка | Сейчас |
|----------|--------|
| `teamflow.db` | ✅ (пересоздать: `python seed.py`) |
| Backend стартует | ✅ |
| `pytest` green | ✅ 33 passed |
| `seed.py` | ✅ 65 tasks; спринты 14d без перекрытий; cycle 2–5 дн; графики по start_date |
| Frontend build | ✅ `npm run build` |

---

## Памятки для агента

> **Читать в начале каждой сессии** (после Снимка). Обновлять в конце сессии.  
> Живой handoff — не дублировать длинные списки в Журнале.

### Состояние кода (актуализировать при изменениях)

| Файл / тема | Статус | Действие следующему агенту |
|-------------|--------|----------------------------|
| `metrics/velocity.py` | planned/actual/carry_over/avg/completed_pct | carry_over = planned − actual; cumulative avg |
| `VelocityChart.tsx` | ComposedChart: Committed/Completed/Carry Over + 3 lines | dual Y-axis; цвета как Azure DevOps |
| `metrics/throughput_cycle_time.py` | throughput + P75 days + rolling P75 (4 sprints) | по completed_at в датах спринта |
| `ThroughputCycleTimeChart.tsx` | bars (throughput) + 2 lines (P75, rolling) | цвета #ED7D31/#4472C4/#A5A5A5; wide card |
| `seed.py` | S3 created_at равномерно 0–13 дн | `sprint_day_offset`; после pull — `python seed.py` |
| `VelocityChart.tsx` / `ThroughputCycleTimeChart.tsx` | ось X: имя + MM-DD + ★ active | `utils/sprintChartLabels.ts`; не strip до «1,2,4…» |
| `metrics/velocity.py` | history + start_date, is_active | KPI current = active sprint |
| `metrics/common.py` | CFD + `sprints_for_charts` | sprint filter → 1 sprint в trend charts |
| `velocity.py` / `throughput_cycle_time.py` | через `sprints_for_charts` | без sprint_id — 7 спринтов; с sprint_id — один |
| `metrics/cfd.py` | не считать задачи до created_at | CFD с накоплением |
| `CfdChart.tsx` | Done снизу, stepAfter, tooltip, легенда без нулей | `CFD_STATUS_ORDER` в statusColors.ts |
| `metrics/velocity.py` | current = active sprint без фильтра | KPI 34 SP |
| `seed.py` | created_at, iOS defects (9), ASCII print | `python seed.py` |
| `test_metrics.py` | 21 тест (+ task_overview) | `test_task_overview_sprint12` |
| `metrics/task_overview.py` | summary + by_team/status/assignee + weekly trend | FR-086; blocked вместо overdue |
| `TaskOverviewSection.tsx` | KPI + 4 charts (bar/donut/bar/line) | секция «Обзор задач» над Agile-метриками |
| `DashboardPage.tsx` | KPI + charts + export modal | velocity + throughput/cycletime wide; CFD + WIP; task overview |
| `TasksPage.tsx` | kanban; кнопки статуса только если RBAC (member → свои) | — |
| `App.tsx` | `AdminRoute` для `/users` | — |
| `README.md` | актуализирован | `setup.cmd`, `start.cmd`, `dev.cmd`, `test.cmd` |
| `*.cmd` в корне | 5 файлов | `_env.cmd`, `setup.cmd`, `start.cmd`, `dev.cmd`, `test.cmd` |
| `main.py` | SPA из `frontend/dist` | mount `StaticFiles(html=True)` на `/` если dist есть |
| Фиксированные id | project 1, sprint 3 (Спринт 3 active), team 1, task 42 | velocity=34 (proj); BE=21 / FE=13 при team filter |

### Профили команд в seed (демо)

| Команда | Velocity (Спринт 3) | Cycle time | Defects | Backlog health |
|---------|---------------------|------------|---------|----------------|
| Backend (1) | 21 SP | длиннее | больше (4) | выше |
| Frontend (2) | 13 SP | короче | меньше (3) | ниже (незаполненные todo) |
| iOS (3) | 5 SP (Sprint 4) | средний | — | отдельный project 2 |

### Порядок этапа 5

```
5.1 metrics/*.py → 5.2 router → 5.4 pytest → 5.3 frontend API
```

### Команды проверки (из корня `TeamFlow/`)

```cmd
test.cmd
test.cmd verify
start.cmd
setup.cmd shortcut
dev.cmd backend
dev.cmd frontend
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

### 2026-06-14 — Аудит дашборда «все спринты»: правдоподобность

- **Шаги:** сверка скриншотов Task Overview + Agile + CFD с API/seed
- **Проверено:** `python seed.py`; `test.cmd` — 33 passed; `npm run build` OK; KPI 32/26/58, velocity S4 25/18, CFD max jump 7/день (было ~24)
- **Сделано:** history `start_date`/`is_active`; подписи графиков спринтов; seed S3 stagger; hint CFD; PRD §6.9 Task Overview/Velocity/CFD
- **Памятки следующему агенту:** ось X по `start_date`, не id; «Спринт 3» последний с ★; task_overview без sprint = все 58 задач проекта
- **Дальше:** demo §11.6 в браузере (7.2.2)

### 2026-06-14 — CFD: классический порядок слоёв и step-график

- **Шаги:** аудит CFD backend S4 BE → UX fix
- **Проверено:** `npm run build` OK; данные API без изменений (4 задачи, 2 done + 2 todo)
- **Сделано:** `CFD_STATUS_ORDER` — Done снизу; `CfdChart` — `stepAfter`, tooltip с total, легенда без нулевых статусов; PRD §6.9 CFD
- **Памятки следующему агенту:** CFD «лесенка» растёт от оси; второй done — 25.03, не 24.03
- **Дальше:** demo §11.6 в браузере (7.2.2)

### 2026-06-14 — Backlog Health: «—» вместо 0% при пустом backlog

- **Проверено:** `test.cmd` — 33 passed
- **Сделано:** `percentage = null` если нет backlog/todo; KPI «—» + подсказка; PRD §6.9
- **Дальше:** demo §11.6 в браузере (7.2.2)

### 2026-06-14 — Натуралистичный seed и хронология графиков

- **Шаги:** audit cycle time + sprint dates + chart order
- **Проверено:** `python seed.py`; `test.cmd` — 32 passed
- **Сделано:** seed — 14-дн спринты без перекрытий, cycle 2–5 дн, cap 55% спринта; `sprints_for_charts` по `start_date`; KPI/chart hints; test `test_cycle_time_realistic_for_sprint1_teams`
- **Памятки следующему агенту:** после pull — `python seed.py`; velocity chart: S1→S2→S4→…→S7→S3; S1 BE cycle ~4d, S3 ~2d
- **Дальше:** demo §11.6 в браузере (7.2.2)

### 2026-06-14 — Аудит фильтрации дашборда

- **Шаги:** проверка всех комбинаций project/team/sprint/date range
- **Проверено:** `test.cmd` — 31 passed
- **Сделано:** `sprints_for_charts` — пересечение с периодом; backlog_health уважает sprint; velocity actual по `task.sprint_id`; UI — scope hint, URL sync, условная видимость графиков; PRD §7.3.2 таблица видимости
- **Памятки следующему агенту:** «Все спринты» = 7 баров; конкретный спринт = 1 бар; date range без спринтов → sprint-графики скрыты
- **Дальше:** demo §11.6 в браузере (7.2.2)

### 2026-06-14 — Fix: фильтр спринта на trend-графиках

- **Шаги:** UX bug — velocity/throughput charts игнорировали sprint_id
- **Проверено:** `test.cmd` — 29 passed
- **Сделано:** `sprints_for_charts()` в `common.py`; velocity + throughput_cycle_time; PRD FR-082; 2 новых теста
- **Памятки следующему агенту:** «Все спринты» → 7 баров; конкретный спринт → 1 бар
- **Дальше:** demo §11.6 в браузере (7.2.2)

### 2026-06-14 — Task Overview: обзор задач на дашборде (Asana-style)

- **Шаги:** сравнение с Asana Dashboard → PRD FR-086 → backend + UI
- **Проверено:** `test.cmd` — 27 passed; import app.main OK
- **Сделано:** `metrics/task_overview.py`; `task_overview` в dashboard response; `TaskOverviewSection.tsx` (KPI + 4 графика); PRD v1.1 §6.9, §7.3.2
- **Памятки следующему агенту:** дашборд — две секции; overdue не реализован (нет due_date); «+ Add Chart» out of scope
- **Дальше:** demo §11.6 в браузере (7.2.2)

### 2026-06-14 — Throughput & Cycletime chart (combined)

- **Шаги:** post-MVP — combined chart по референсу Softteco
- **Проверено:** `python seed.py` OK; `pytest tests/` — 26 passed; import app.main OK
- **Сделано:** `metrics/throughput_cycle_time.py` — throughput по спринту, P75 cycle time (days), rolling P75 (4 sprints); `ThroughputCycleTimeChart.tsx`; seed `SPRINT_CYCLE_FACTOR`; два line chart заменены одним wide chart; KPI throughput/cycle time сохранены
- **Памятки следующему агенту:** после pull — `python seed.py`; график «Throughput & Cycletime» — throughput растёт, P75 падает к Спринту 3; BE P75 > FE при team filter
- **Дальше:** demo §11.6 в браузере (7.2.2); `npm run build` для prod UI

### 2026-06-14 — Velocity chart: enterprise-style (carry over + trends)

- **Шаги:** post-MVP — приближение к референсному Velocity Chart
- **Проверено:** `test.cmd` — 24 passed; import app.main OK; `npm run build` OK
- **Сделано:** `velocity.py` — `carry_over`, `completed_pct`, `avg_velocity`; `VelocityChart` — ComposedChart (bars + 3 lines, dual axis); PRD §6.9 velocity; MDC упрощены под post-MVP
- **Памятки следующему агенту:** carry over > 0 = недовыполнение; легенда на англ. как в enterprise-референсе; `python seed.py` после pull
- **Дальше:** demo §11.6 в браузере (7.2.2)

### 2026-06-14 — Аудит графиков: CFD + created_at + iOS defects

- **Шаги:** перепроверка всех 7 метрик × 8 сценариев фильтров
- **Проверено:** `pytest tests/` — 24 passed; `python seed.py` OK (9 defects); `import app.main` OK
- **Сделано:** fix `task_status_at` (CFD не flat); `created_at` в seed; velocity KPI = active sprint; 2 iOS defects; `test_dashboard_charts_have_data` (8 параметров)
- **Памятки следующему агенту:** после pull — `python seed.py`; все графики должны иметь данные при любых фильтрах
- **Дальше:** demo §11.6 в браузере (7.2.2)

### 2026-06-14 — Дашборд «Все спринты»: правдоподобные метрики

- **Шаги:** анализ скриншота + fix seed/metrics
- **Проверено:** `python seed.py` OK; `pytest tests/` — 16 passed; `import app.main` OK
- **Сделано:** `filters.py` — период = span спринтов проекта (не 30 дней); `velocity.py` — planned без backlog; `seed.py` — даты мар–июн 2026, Спринт 3 planned 54, history по дням для CFD; тест `test_dashboard_all_sprints_period_metrics`
- **Памятки следующему агенту:** пересоздать БД `python seed.py`; на дашборде «Все спринты» — throughput/cycle/defects ненулевые; Спринт 3 на графике 54/34
- **Дальше:** demo §11.6 в браузере (7.2.2)

### 2026-06-14 — Seed: правдоподобные профили команд

- **Шаги:** post-MVP enhancement (seed + metrics tests)
- **Проверено:** `python seed.py` OK (65 tasks); `pytest tests/` — 15 passed; `import app.main` OK
- **Сделано:** `seed.py` — velocity по BE/FE/iOS в Спринтах 1–7; разный cycle time; осмысленные названия задач; defects с `created_at` в периоде спринта; `test_metrics.py` — 3 теста team personas
- **Памятки следующему агенту:** см. **Памятки** и таблицу профилей; на дашборде переключать Team для сравнения; backlog health проекта ≈78%
- **Дальше:** `python seed.py` → demo §11.6 в браузере (7.2.2)

### 2026-06-14 — Сокращение .cmd скриптов (9 → 5)

- **Проверено:** `test.cmd` — 12 passed; import app.main OK
- **Сделано:** удалены `build`, `verify-demo`, `dev-backend`, `dev-frontend`, `create-shortcut`; build в `start.cmd`; `dev.cmd backend|frontend`; `test.cmd verify`; `setup.cmd shortcut`
- **Дальше:** demo §11.6 в браузере

### 2026-06-14 — Velocity chart: порядок спринтов 1→7

- **Проверено:** `pytest tests/` — 12 passed; `python seed.py` OK
- **Сделано:** `velocity.py` — сортировка по `Sprint.id`; seed — даты Спринт 1–7 подряд, Спринт 3 active; уменьшен planned Спринта 3 (~77 vs 95 SP)
- **Дальше:** `python seed.py` и обновить дашборд в браузере

### 2026-06-14 — Velocity chart: planned vs actual + 7 спринтов

- **Шаги:** post-MVP enhancement (metrics + seed + Dashboard UI)
- **Проверено:** `python seed.py` OK; `pytest tests/` — 12 passed; `import app.main` OK; `npm run build` OK
- **Сделано:** `velocity.py` — `planned`/`actual` в history (7 спринтов); seed — Спринт 1–7 с данными как на макете; `VelocityChart` — grouped bar, подписи, legend; sprint 3 active demo (27 tasks, 34 SP)
- **Памятки следующему агенту:** после pull — `python seed.py`; фильтр Sprint = «Спринт 3»; график «Скорость команды» на всю ширину
- **Дальше:** demo §11.6 в браузере (7.2.2)

### 2026-06-14 — One-click launch: start.cmd + ярлык

- **Шаги:** prod UI на :8000, `build.cmd`, `start.cmd`, `create-shortcut.cmd`
- **Проверено:** `build.cmd` OK; import app.main OK; pytest 11 passed; `/` отдаёт `index.html`; ярлык `TeamFlow.lnk` на Desktop
- **Сделано:** `main.py` — `StaticFiles(html=True)` из `frontend/dist`; `start.cmd` — build → uvicorn → browser; README + BACKLOG
- **Памятки следующему агенту:** перед ярлыком один раз `setup.cmd`; порт 8000 должен быть свободен; dev-режим — `dev-backend` + `dev-frontend`
- **Дальше:** demo §11.6 через ярлык; `Реализуй этап 7` шаг 7.2.2

### 2026-06-14 — Этап 7: верификация + фикс verify-demo / TasksPage

- **Шаги:** полная проверка `test.cmd`, `verify-demo.cmd`, `npm run build`
- **Проверено:** pytest 11 passed; import OK; verify-demo OK; frontend build OK
- **Сделано:** `verify_demo.py` — patch todo только на задачах assignee=dmitry; `TasksPage` — кнопки перехода статуса по RBAC
- **Памятки следующему агенту:** см. **Памятки**; `verify-demo` меняет статус задачи dmitry — повторный прогон может не найти todo; осталось 7.2.2 browser E2E
- **Дальше:** пользователь проходит demo §11.6 в браузере

### 2026-06-14 — Этап 7: Windows launchers + verify demo API

- **Шаги:** DX `.cmd` скрипты, `verify-demo.cmd`
- **Проверено:** `test.cmd` — 11 passed; `verify-demo.cmd` — OK (velocity=34, export RBAC); backend :8000, frontend :5175
- **Сделано:** `setup/dev-backend/dev-frontend/test/verify-demo.cmd`, `_env.cmd` (Node PATH); README без Activate.ps1
- **Памятки следующему агенту:** см. **Памятки**; осталось 7.2.2 browser E2E и 7.3.1 setup.cmd с нуля
- **Дальше:** пользователь проходит demo §11.6 в браузере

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
