# PRD: TeamFlow

**Версия:** 1.1  
**Дата:** 14.06.2026  
**Статус:** Утверждён для реализации MVP  
**Методология:** Scrum  
**Язык интерфейса MVP:** русский

---

## Содержание

1. [Обзор продукта](#1-обзор-продукта)
2. [Цели и KPI успеха](#2-цели-и-kpi-успеха)
3. [Персоны и роли (RBAC)](#3-персоны-и-роли-rbac)
4. [Доменная модель данных](#4-доменная-модель-данных)
5. [Workflow статусов задач](#5-workflow-статусов-задач)
6. [Функциональные требования](#6-функциональные-требования)
7. [UI/UX требования](#7-uiux-требования)
8. [Нефункциональные требования](#8-нефункциональные-требования)
9. [Техническая архитектура](#9-техническая-архитектура)
10. [API контракт](#10-api-контракт)
11. [Seed-данные и демо-сценарий](#11-seed-данные-и-демо-сценарий)
12. [Критерии приёмки](#12-критерии-приёмки)
13. [Out of Scope](#13-out-of-scope)
14. [Риски и допущения](#14-риски-и-допущения)
15. [Roadmap (post-MVP)](#15-roadmap-post-mvp)
16. [Требования к README](#16-требования-к-readme)

---

## 1. Обзор продукта

### 1.1 Название и описание

**TeamFlow** — веб-приложение для оценки эффективности проектных команд на основе Scrum-практик. Система объединяет управление проектами, командами и задачами с аналитическим дашбордом Agile-метрик.

### 1.2 Проблема

Менеджеры проектов и Scrum Master'ы тратят значительное время на сбор данных из разрозненных инструментов (таблицы, мессенджеры, трекеры) для подготовки отчётов по спринту. Отсутствует единый источник правды для:

- отслеживания потока задач и WIP;
- расчёта velocity, cycle time, throughput;
- оценки здоровья backlog;
- контроля плотности дефектов.

### 1.3 Решение

TeamFlow предоставляет:

- **Единую систему управления** — проекты, команды, спринты, задачи, назначения исполнителей;
- **Стандартизированный workflow** — фиксированные статусы задач с историей переходов;
- **Аналитический дашборд** — обзор задач (операционные KPI и графики) и 7 Agile-метрик с фильтрами по проекту, команде и периоду/спринту;
- **Экспорт данных** — CSV и JSON для отчётности;
- **Ролевую модель доступа** — Admin, Manager, Member.

### 1.4 Целевая аудитория

| Сегмент | Описание |
|---------|----------|
| Project Manager / Scrum Master | Управление спринтами, анализ метрик, экспорт отчётов |
| Team Lead / Manager | CRUD проектов и задач, назначение исполнителей, мониторинг WIP |
| Developer / Member | Выполнение задач, смена статусов, просмотр аналитики своих проектов |
| System Admin | Управление пользователями, полный доступ |

**Размер команд:** 5–50 человек в одной организации.

### 1.5 Границы MVP

| Включено | Не включено |
|----------|-------------|
| Одна организация (single tenant) | Multi-tenant, SSO/OAuth |
| JWT-авторизация | Refresh tokens |
| SQLite | PostgreSQL, репликация |
| Scrum со спринтами | Kanban-only режим |
| Desktop-first UI | Мобильное приложение |
| REST API | WebSocket, real-time |
| CSV/JSON export | PDF, Excel |

### 1.6 Технологический стек

| Слой | Технологии |
|------|------------|
| База данных | SQLite 3 |
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2.x, Pydantic v2 |
| Авторизация | JWT (`python-jose`), bcrypt (`passlib`) |
| Frontend | React 18, TypeScript, Vite |
| Графики | Recharts |
| Тестирование | pytest (backend) |

---

## 2. Цели и KPI успеха

### 2.1 Бизнес-цели

| ID | Цель | Метрика успеха |
|----|------|----------------|
| BG-001 | Сократить время подготовки отчёта по спринту | < 5 минут (vs. 30+ мин в Excel) |
| BG-002 | Повысить прозрачность потока работ | 100% задач имеют статус и исполнителя |
| BG-003 | Ускорить доступ к ключевым метрикам | Velocity и backlog health за ≤ 3 клика |
| BG-004 | Обеспечить переносимость данных | Экспорт метрик за период ≤ 10 сек |

### 2.2 Продуктовые KPI (первые 3 месяца после запуска)

- **Adoption:** ≥ 80% активных пользователей обновляют статус задач минимум 3 раза в неделю
- **Data quality:** ≥ 90% задач в backlog имеют story points и assignee
- **Dashboard usage:** ≥ 60% Manager-ов заходят на дашборд минимум 1 раз в неделю
- **Export usage:** ≥ 40% Manager-ов используют экспорт минимум 1 раз в спринт

### 2.3 Критерии успеха MVP

MVP считается успешным, если:

1. Все три роли могут выполнять описанные в RBAC действия
2. Дашборд корректно отображает обзор задач и все 7 Agile-метрик на seed-данных
3. Экспорт CSV/JSON содержит те же данные, что и дашборд
4. README позволяет запустить приложение с нуля за ≤ 15 минут

---

## 3. Персоны и роли (RBAC)

### 3.1 Персоны

#### Персона 1: Алексей — System Admin

- **Роль:** Admin
- **Цель:** Поддерживать пользователей и обеспечивать работоспособность системы
- **Боль:** Ручное создание учётных записей, отсутствие централизованного управления доступом
- **Сценарий:** Создаёт нового Manager, деактивирует уволенного сотрудника, просматривает аналитику по всем проектам

#### Персона 2: Марина — Project Manager

- **Роль:** Manager
- **Цель:** Успешно проводить спринты, контролировать velocity и качество backlog
- **Боль:** Сбор метрик вручную, непонятное состояние WIP
- **Сценарий:** Планирует спринт, назначает задачи, отслеживает CFD на дашборде, экспортирует отчёт в CSV

#### Персона 3: Дмитрий — Developer

- **Роль:** Member
- **Цель:** Выполнять назначенные задачи, видеть свой прогресс
- **Боль:** Неясные приоритеты, сложный доступ к своим задачам
- **Сценарий:** Меняет статус задачи с Todo → InProgress → InReview, просматривает cycle time своей команды

### 3.2 Роли системы

| Роль | Код | Описание |
|------|-----|----------|
| Administrator | `admin` | Полный доступ ко всем функциям, управление пользователями |
| Manager | `manager` | Управление проектами, командами, задачами, спринтами, аналитика и экспорт в своих проектах |
| Member | `member` | Смена статуса своих задач, просмотр аналитики проектов, где участвует |

### 3.3 Матрица прав доступа

| Действие | Admin | Manager | Member |
|----------|:-----:|:-------:|:------:|
| Создание/редактирование/удаление пользователей | ✓ | — | — |
| CRUD проектов | ✓ | ✓ | — |
| CRUD команд | ✓ | ✓ | — |
| CRUD спринтов | ✓ | ✓ | — |
| CRUD задач | ✓ | ✓ | — |
| Назначение исполнителей | ✓ | ✓ | — |
| Смена статуса любой задачи | ✓ | ✓ | — |
| Смена статуса своей задачи | ✓ | ✓ | ✓ |
| CRUD дефектов | ✓ | ✓ | — |
| Просмотр аналитики (все проекты) | ✓ | — | — |
| Просмотр аналитики (свои проекты) | ✓ | ✓ | ✓ |
| Экспорт CSV/JSON | ✓ | ✓ | — |
| Управление участниками проекта | ✓ | ✓ | — |
| Управление участниками команды | ✓ | ✓ | — |

### 3.4 Правила доступа к данным

**FR-RBAC-001.** Admin имеет глобальный доступ ко всем сущностям без ограничений.

**FR-RBAC-002.** Manager привязывается к проектам через таблицу `ProjectMember` с `role = manager`. Manager видит и управляет только проектами, где он является участником с ролью manager.

**FR-RBAC-003.** Member видит:
- задачи, где он является `assignee`;
- все задачи проектов, где он является участником (`ProjectMember` с любой ролью);
- аналитику только по доступным проектам/командам.

**FR-RBAC-004.** Member может изменять статус **только** задач, где он является `assignee`.

**FR-RBAC-005.** Попытка доступа к ресурсу без прав возвращает HTTP `403 Forbidden`.

**FR-RBAC-006.** Попытка доступа к несуществующему ресурсу возвращает HTTP `404 Not Found` (без раскрытия факта существования).

---

## 4. Доменная модель данных

### 4.1 ER-диаграмма

```mermaid
erDiagram
    User ||--o{ ProjectMember : participates
    User ||--o{ TeamMember : belongs
    User ||--o{ Task : assigned
    User ||--o{ TaskStatusHistory : changed
    Project ||--o{ Team : contains
    Project ||--o{ Sprint : has
    Project ||--o{ ProjectMember : has
    Team ||--o{ TeamMember : has
    Team ||--o{ Task : owns
    Sprint ||--o{ Task : planned_in
    Task ||--o{ TaskStatusHistory : tracks
    Task ||--o{ Defect : linked
```

### 4.2 Описание сущностей

#### User (Пользователь)

| Поле | Тип | Обязательное | Описание |
|------|-----|:------------:|----------|
| id | INTEGER PK | ✓ | Автоинкремент |
| email | VARCHAR(255) UNIQUE | ✓ | Логин, формат email |
| password_hash | VARCHAR(255) | ✓ | Bcrypt hash |
| full_name | VARCHAR(255) | ✓ | Отображаемое имя |
| role | ENUM | ✓ | `admin`, `manager`, `member` |
| is_active | BOOLEAN | ✓ | Default: true |
| created_at | DATETIME | ✓ | UTC |
| updated_at | DATETIME | ✓ | UTC |

#### Project (Проект)

| Поле | Тип | Обязательное | Описание |
|------|-----|:------------:|----------|
| id | INTEGER PK | ✓ | |
| name | VARCHAR(255) | ✓ | Уникальное в рамках org |
| description | TEXT | — | |
| status | ENUM | ✓ | `active`, `archived` |
| created_at | DATETIME | ✓ | |
| updated_at | DATETIME | ✓ | |

#### ProjectMember (Участник проекта)

| Поле | Тип | Обязательное | Описание |
|------|-----|:------------:|----------|
| id | INTEGER PK | ✓ | |
| project_id | FK → Project | ✓ | |
| user_id | FK → User | ✓ | |
| role | ENUM | ✓ | `manager`, `member` |
| joined_at | DATETIME | ✓ | |

**Уникальность:** `(project_id, user_id)`

#### Team (Команда)

| Поле | Тип | Обязательное | Описание |
|------|-----|:------------:|----------|
| id | INTEGER PK | ✓ | |
| project_id | FK → Project | ✓ | |
| name | VARCHAR(255) | ✓ | Уникальное в рамках проекта |
| description | TEXT | — | |
| wip_limit | INTEGER | — | Nullable; null = без лимита |
| created_at | DATETIME | ✓ | |

#### TeamMember (Участник команды)

| Поле | Тип | Обязательное | Описание |
|------|-----|:------------:|----------|
| id | INTEGER PK | ✓ | |
| team_id | FK → Team | ✓ | |
| user_id | FK → User | ✓ | |
| joined_at | DATETIME | ✓ | |

**Уникальность:** `(team_id, user_id)`

#### Sprint (Спринт)

| Поле | Тип | Обязательное | Описание |
|------|-----|:------------:|----------|
| id | INTEGER PK | ✓ | |
| project_id | FK → Project | ✓ | |
| name | VARCHAR(255) | ✓ | Например, «Sprint 12» |
| goal | TEXT | — | Цель спринта |
| start_date | DATE | ✓ | |
| end_date | DATE | ✓ | 1–4 недели от start_date |
| status | ENUM | ✓ | `planned`, `active`, `completed` |
| created_at | DATETIME | ✓ | |

**Бизнес-правило:** В одном проекте одновременно может быть только один спринт со статусом `active`.

#### Task (Задача)

| Поле | Тип | Обязательное | Описание |
|------|-----|:------------:|----------|
| id | INTEGER PK | ✓ | |
| team_id | FK → Team | ✓ | |
| sprint_id | FK → Sprint | — | Nullable для backlog |
| title | VARCHAR(500) | ✓ | |
| description | TEXT | — | |
| story_points | INTEGER | — | 1, 2, 3, 5, 8, 13 (Fibonacci) |
| priority | ENUM | ✓ | `low`, `medium`, `high`, `critical` |
| assignee_id | FK → User | — | Nullable |
| status | ENUM | ✓ | См. раздел 5 |
| created_at | DATETIME | ✓ | |
| updated_at | DATETIME | ✓ | |
| completed_at | DATETIME | — | Заполняется при переходе в Done |

#### TaskStatusHistory (История статусов)

| Поле | Тип | Обязательное | Описание |
|------|-----|:------------:|----------|
| id | INTEGER PK | ✓ | |
| task_id | FK → Task | ✓ | |
| from_status | ENUM | — | Null для первого статуса |
| to_status | ENUM | ✓ | |
| changed_by | FK → User | ✓ | |
| changed_at | DATETIME | ✓ | UTC |

#### Defect (Дефект)

| Поле | Тип | Обязательное | Описание |
|------|-----|:------------:|----------|
| id | INTEGER PK | ✓ | |
| task_id | FK → Task | ✓ | Связанная задача |
| title | VARCHAR(500) | ✓ | |
| description | TEXT | — | |
| severity | ENUM | ✓ | `low`, `medium`, `high`, `critical` |
| status | ENUM | ✓ | `open`, `resolved`, `closed` |
| created_at | DATETIME | ✓ | |
| resolved_at | DATETIME | — | |

### 4.3 Перечисления (Enums)

```python
UserRole = admin | manager | member
ProjectStatus = active | archived
ProjectMemberRole = manager | member
SprintStatus = planned | active | completed
TaskStatus = backlog | todo | in_progress | in_review | blocked | done
TaskPriority = low | medium | high | critical
DefectSeverity = low | medium | high | critical
DefectStatus = open | resolved | closed
```

---

## 5. Workflow статусов задач

### 5.1 Диаграмма состояний

```mermaid
stateDiagram-v2
    [*] --> Backlog
    Backlog --> Todo : plan
    Todo --> InProgress : start
    InProgress --> InReview : submit
    InReview --> Done : approve
    InReview --> InProgress : rework
    InProgress --> Blocked : block
    Blocked --> InProgress : unblock
    Todo --> Blocked : block
    Blocked --> Todo : unblock
    Done --> [*]
```

### 5.2 Описание статусов

| Статус | Код | Описание |
|--------|-----|----------|
| Backlog | `backlog` | Задача создана, не запланирована в спринт |
| To Do | `todo` | Запланирована в спринт, ожидает начала |
| In Progress | `in_progress` | В работе |
| In Review | `in_review` | На проверке (code review, QA) |
| Blocked | `blocked` | Заблокирована внешними факторами |
| Done | `done` | Завершена |

### 5.3 Допустимые переходы

| Из | В | Действие |
|----|---|----------|
| backlog | todo | plan |
| todo | in_progress | start |
| todo | blocked | block |
| in_progress | in_review | submit |
| in_progress | blocked | block |
| in_review | done | approve |
| in_review | in_progress | rework |
| blocked | in_progress | unblock |
| blocked | todo | unblock |

**FR-WF-001.** Переходы, не указанные в таблице, запрещены. API возвращает `422 Unprocessable Entity`.

**FR-WF-002.** Каждый переход записывается в `TaskStatusHistory` с указанием `changed_by` и `changed_at`.

**FR-WF-002a.** При создании задачи создаётся начальная запись `TaskStatusHistory` с `from_status = null` и `to_status` = начальный статус (`backlog` или `todo`).

**FR-WF-003.** При переходе в `done` автоматически устанавливается `completed_at = now()`.

**FR-WF-004.** Переход из `done` в любой другой статус запрещён в MVP.

**FR-WF-005.** Member может инициировать переход только для задач, где он `assignee`.

**FR-WF-006.** Manager и Admin могут инициировать переход для любой задачи в доступных проектах.

---

## 6. Функциональные требования

### 6.1 Авторизация и аутентификация

| ID | Требование |
|----|------------|
| FR-001 | Система должна аутентифицировать пользователей по email и паролю |
| FR-002 | При успешном входе система возвращает JWT access token с TTL 24 часа |
| FR-003 | JWT payload содержит: `sub` (user_id), `email`, `role`, `exp` |
| FR-004 | Все endpoints кроме `/api/auth/login` и `/api/health` требуют заголовок `Authorization: Bearer <token>` |
| FR-005 | Пароли хранятся как bcrypt hash, минимальная длина пароля — 8 символов |
| FR-006 | Публичная регистрация отсутствует; пользователей создаёт только Admin |
| FR-007 | Admin создаёт первого пользователя через seed-скрипт при первом запуске |
| FR-008 | Невалидный или просроченный token возвращает HTTP `401 Unauthorized` |
| FR-009 | Деактивированный пользователь (`is_active = false`) не может войти в систему |

#### POST /api/auth/login

**Request:**
```json
{
  "email": "manager@teamflow.local",
  "password": "password123"
}
```

**Response 200:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "manager@teamflow.local",
    "full_name": "Марина Петрова",
    "role": "manager"
  }
}
```

### 6.2 Управление пользователями (Admin)

| ID | Требование |
|----|------------|
| FR-010 | Admin может создавать пользователей с указанием email, full_name, role, password |
| FR-011 | Admin может редактировать full_name, role, is_active |
| FR-012 | Admin может деактивировать пользователя (soft delete через is_active) |
| FR-013 | Admin может просматривать список всех пользователей с пагинацией |
| FR-014 | Email должен быть уникальным; дубликат возвращает `409 Conflict` |

### 6.3 CRUD проектов

| ID | Требование |
|----|------------|
| FR-020 | Admin и Manager могут создавать проекты (name, description) |
| FR-021 | Admin и Manager могут редактировать и архивировать проекты |
| FR-022 | Admin и Manager могут просматривать список проектов с фильтром по status |
| FR-023 | Manager видит только проекты, где он ProjectMember |
| FR-024 | Member видит только проекты, где он ProjectMember |
| FR-025 | Admin/Manager могут добавлять/удалять участников проекта (ProjectMember) |

### 6.4 CRUD команд

| ID | Требование |
|----|------------|
| FR-030 | Admin и Manager могут создавать команды в рамках проекта |
| FR-031 | Команда имеет опциональный wip_limit (целое число ≥ 1) |
| FR-032 | Admin и Manager могут добавлять/удалять участников команды |
| FR-033 | Admin и Manager могут редактировать name, description, wip_limit |
| FR-034 | Удаление команды запрещено, если есть активные задачи (status ≠ done) |

### 6.5 CRUD спринтов

| ID | Требование |
|----|------------|
| FR-040 | Admin и Manager могут создавать спринты с name, goal, start_date, end_date |
| FR-041 | Длительность спринта: 1–4 недели (end_date - start_date) |
| FR-042 | При активации спринта (`status = active`) предыдущий active спринт проекта автоматически переводится в `completed` |
| FR-043 | Admin и Manager могут редактировать спринт только в статусе `planned` |
| FR-044 | Admin и Manager могут завершить спринт (`status = completed`) |
| FR-045 | Member может просматривать спринты своих проектов |

### 6.6 CRUD задач

| ID | Требование |
|----|------------|
| FR-050 | Admin и Manager могут создавать задачи с title, description, story_points, priority, team_id, sprint_id, assignee_id |
| FR-051 | Новая задача создаётся со статусом `backlog` (если sprint_id = null) или `todo` (если sprint_id указан) |
| FR-052 | Admin и Manager могут редактировать все поля задачи кроме status (status меняется через отдельный endpoint) |
| FR-053 | Admin и Manager могут назначать/переназначать assignee |
| FR-054 | story_points принимают значения Fibonacci: 1, 2, 3, 5, 8, 13 или null |
| FR-055 | Список задач поддерживает фильтры: project_id, team_id, sprint_id, assignee_id, status |
| FR-056 | Список задач поддерживает пагинацию: page (default 1), page_size (default 20, max 100) |
| FR-057 | Member видит задачи по правилам FR-RBAC-003 |
| FR-058 | Удаление задачи разрешено только Admin/Manager и только если status = backlog |

### 6.7 Смена статуса задачи

| ID | Требование |
|----|------------|
| FR-060 | PATCH /api/tasks/{id}/status принимает `{ "status": "in_progress" }` |
| FR-061 | API валидирует допустимость перехода согласно разделу 5.3 |
| FR-062 | API проверяет права согласно FR-WF-005 и FR-WF-006 |
| FR-063 | При успешном переходе создаётся запись в TaskStatusHistory |
| FR-064 | Response содержит обновлённую задачу и последнюю запись истории |

### 6.8 CRUD дефектов

| ID | Требование |
|----|------------|
| FR-070 | Admin и Manager могут создавать дефекты, привязанные к task_id |
| FR-071 | Дефект имеет title, description, severity, status |
| FR-072 | При переводе дефекта в `resolved`/`closed` устанавливается resolved_at |
| FR-073 | Member может просматривать дефекты задач, к которым имеет доступ |

### 6.9 Дашборд и метрики

| ID | Требование |
|----|------------|
| FR-080 | GET /api/metrics/dashboard возвращает все метрики для заданных фильтров |
| FR-081 | Фильтры: project_id, team_id (optional), sprint_id (optional), from/to (optional, ISO date) |
| FR-082 | При указании sprint_id фильтр from/to игнорируется; используются даты спринта; trend-графики (velocity, throughput/cycle time) показывают только выбранный спринт |
| FR-083 | Без sprint_id используется диапазон from/to; default: все спринты проекта |
| FR-084 | Метрики рассчитываются на backend; frontend только визуализирует |
| FR-085 | Member получает метрики только по доступным проектам/командам |
| FR-086 | Блок `task_overview` — операционный снимок задач (см. ниже); дополняет Agile-метрики, не заменяет их |

#### Определения метрик

##### Task Overview (Обзор задач)

**Назначение:** операционный снимок задач в духе project task dashboard (Asana-style), адаптированный под Scrum-домен TeamFlow. Дополняет Agile-метрики, не дублирует velocity/CFD.

**Область:** задачи в рамках фильтров project/team/sprint (текущее состояние для summary и breakdown; тренд завершения — по `completed_at` в периоде). Без `sprint_id` — **все задачи проекта** (снимок на «сейчас»), не сумма по спринтам; KPI «Завершено 32» = задачи в `done` во всём проекте.

**Summary KPI:**
```
completed = COUNT(tasks WHERE status = 'done')
incomplete = total - completed
blocked = COUNT(tasks WHERE status = 'blocked')
total = COUNT(tasks in scope)
```

**Incomplete by team:** bar chart — незавершённые задачи по `team.name` (аналог «Incomplete by section» в Asana; в TeamFlow секции = команды).

**By status:** donut chart — распределение всех задач по статусам workflow.

**Open by assignee:** bar chart — активные задачи (`todo`, `in_progress`, `in_review`, `blocked`) по исполнителю; без assignee → «Не назначен».

**Completion trend:** line chart — число задач, завершённых (`done`) по неделям в периоде фильтра.

> **Не включено (out of scope):** просроченные задачи (`due_date` отсутствует в модели), настраиваемые виджеты «+ Add Chart», секции проекта вместо команд.

##### Velocity (Скорость команды)

**Определение:** Сравнение плановых (committed) и фактических (completed) story points по спринтам.

**Committed (planned):** сумма SP задач, назначенных на спринт (все статусы кроме `backlog`).

**Completed (actual):** сумма SP задач в `done`, завершённых в окне спринта.

**Carry Over:** `planned − actual` — положительное = недовыполнение (перенос в следующий спринт), отрицательное = перевыполнение.

**Avg Velocity:** кумулятивное среднее `actual` по спринтам слева направо (для линии тренда).

**Completed %:** `(actual / planned) × 100` при `planned > 0`, иначе `null`.

**Формулы:**
```
planned = SUM(task.story_points)
  WHERE task.sprint_id = sprint.id AND task.status != 'backlog'
    AND task.team_id IN (filtered_teams)

actual = SUM(task.story_points)
  WHERE task.status = 'done'
    AND task.completed_at BETWEEN sprint.start_date AND sprint.end_date
    AND task.team_id IN (filtered_teams)

carry_over = planned - actual
completed_pct = (actual / planned) * 100  (if planned > 0)
avg_velocity = AVG(actual) over sprints [1..N] in chart order
```

**Единица:** story points (ось слева); completed % — ось справа (0–140%)  
**Визуализация:** ComposedChart (Recharts) — grouped bars (Committed, Completed, Carry Over) + линии Planned, Avg Velocity, Completed %; без `sprint_id` — до N=7 спринтов, пересекающих период фильтра; с `sprint_id` — только выбранный спринт. `actual` считается по задачам, назначенным на спринт (`task.sprint_id`) и завершённым в его окне.

**Порядок на оси X:** `start_date ASC` (хронология), **не** `sprint.id`. В seed id=3 («Спринт 3») — активный спринт с самой поздней датой начала; на графике «все спринты» он **последний** с меткой ★. Подпись тика: `{sprint_name} + дата начала (MM-DD)`; в API history — поля `start_date`, `is_active`.

**KPI Velocity (card):** `current` = actual активного спринта проекта (без фильтра sprint_id), не среднее по графику.

##### Backlog Health (Здоровье backlog)

**Определение:** Доля задач в backlog/todo, готовых к взятию в работу, в рамках тех же фильтров project/team/sprint, что и остальные метрики.

**Критерий «готовности»:** задача имеет assignee AND story_points AND sprint_id.

**Формула:**
```
backlog_health = (ready_tasks / total_backlog_tasks) * 100

ready_tasks = COUNT(tasks WHERE status IN ('backlog', 'todo')
  AND assignee_id IS NOT NULL
  AND story_points IS NOT NULL
  AND sprint_id IS NOT NULL)

total_backlog_tasks = COUNT(tasks WHERE status IN ('backlog', 'todo'))
```

Если `total_backlog_tasks = 0`, `percentage = null` (на UI — «—», не 0%).

**Единица:** процент (0–100) или null  
**Визуализация:** KPI card + progress bar

##### Throughput (Пропускная способность)

**Определение:** Количество задач, завершённых (Done) за период.

**Формула:**
```
throughput = COUNT(tasks)
  WHERE status = 'done'
    AND completed_at BETWEEN period_start AND period_end
```

**Единица:** количество задач  
**Визуализация:** Line chart — throughput по дням/неделям периода

##### Cycle Time (Время цикла)

**Определение:** Среднее время от первого перехода в In Progress до Done.

**Формула:**
```
cycle_time = AVG(completed_at - first_in_progress_at)

first_in_progress_at = MIN(task_status_history.changed_at)
  WHERE to_status = 'in_progress'
  FOR each completed task
```

**Единица:** часы (отображение: дни при > 24h)  
**Визуализация:** Line chart — средний cycle time по неделям

##### Cumulative Flow Diagram (CFD)

**Определение:** Накопительный график количества задач в каждом статусе по дням.

**Алгоритм:**
1. Для каждого дня D в периоде:
2. Для каждого статуса S:
3. `count(D, S) = COUNT(tasks)` где последний переход до конца дня D имеет to_status = S или задача в S на конец дня

**Визуализация:** Stacked area chart (Recharts AreaChart), `type="stepAfter"` (снимок на конец дня, без сглаживания между днями). Порядок слоёв снизу вверх: Done → Blocked → In Review → In Progress → To Do → Backlog (классический CFD: «лесенка» Done от оси). В легенде и tooltip — только статусы с ненулевыми значениями в периоде.

**Scope без sprint_id:** все задачи проекта; верхняя граница графика растёт при появлении задач (`created_at`). Скачок при старте активного спринта — нормально (planning); в seed задачи Спринта 3 распределены по `created_at` равномерно внутри 14 дней, чтобы избежать одного вертикального «столба».

##### WIP Limit (Лимит незавершённой работы)

**Определение:** Текущее количество задач In Progress vs установленный лимит команды.

**Формула:**
```
current_wip = COUNT(tasks WHERE status = 'in_progress' AND team_id = X)
wip_limit = team.wip_limit (nullable)
wip_utilization = current_wip / wip_limit * 100 (если wip_limit задан)
```

**Визуализация:** Gauge/progress bar; красный цвет при превышении лимита

##### Defect Density (Плотность дефектов)

**Определение:** Количество дефектов на завершённый story point.

**Формула:**
```
defect_density = COUNT(defects WHERE created_at IN period) /
                 SUM(story_points WHERE status = 'done' AND completed_at IN period)

Если SUM(story_points) = 0, defect_density = null
```

**Единица:** defects / SP  
**Визуализация:** KPI card + trend line

#### Response /api/metrics/dashboard

```json
{
  "filters": {
    "project_id": 1,
    "team_id": 2,
    "sprint_id": 5,
    "from": "2026-05-01",
    "to": "2026-06-14"
  },
  "task_overview": {
    "summary": {
      "completed": 8,
      "incomplete": 19,
      "blocked": 1,
      "total": 27
    },
    "incomplete_by_team": [
      { "team_id": 1, "team_name": "Backend Team", "count": 11 },
      { "team_id": 2, "team_name": "Frontend Team", "count": 8 }
    ],
    "by_status": [
      { "status": "done", "count": 8 },
      { "status": "todo", "count": 6 },
      { "status": "in_progress", "count": 4 }
    ],
    "open_by_assignee": [
      { "assignee_id": 3, "assignee_name": "Dmitry Volkov", "count": 5 },
      { "assignee_id": null, "assignee_name": "Не назначен", "count": 1 }
    ],
    "completion_trend": [
      { "date": "2026-05-26", "count": 2 },
      { "date": "2026-06-02", "count": 4 }
    ]
  },
  "velocity": {
    "current": 34,
    "history": [
      {
        "sprint_id": 1,
        "sprint_name": "Спринт 1",
        "planned": 27,
        "actual": 25,
        "carry_over": 2,
        "completed_pct": 92.6,
        "avg_velocity": 25.0
      },
      {
        "sprint_id": 3,
        "sprint_name": "Спринт 3",
        "planned": 54,
        "actual": 34,
        "carry_over": 20,
        "completed_pct": 63.0,
        "avg_velocity": 28.5
      }
    ]
  },
  "backlog_health": {
    "percentage": 72.5,
    "ready_tasks": 29,
    "total_tasks": 40
  },
  "throughput": {
    "total": 18,
    "by_period": [
      { "date": "2026-06-01", "count": 3 },
      { "date": "2026-06-02", "count": 2 }
    ]
  },
  "cycle_time": {
    "average_hours": 48.5,
    "by_period": [
      { "date": "2026-06-01", "hours": 52.0 }
    ]
  },
  "cfd": {
    "dates": ["2026-06-01", "2026-06-02"],
    "series": {
      "backlog": [12, 11],
      "todo": [8, 7],
      "in_progress": [5, 6],
      "in_review": [3, 4],
      "blocked": [1, 0],
      "done": [20, 22]
    }
  },
  "wip": {
    "current": 6,
    "limit": 8,
    "utilization_percent": 75.0,
    "is_breached": false
  },
  "defect_density": {
    "value": 0.12,
    "defects_count": 5,
    "story_points_done": 42
  },
  "generated_at": "2026-06-14T10:30:00Z"
}
```

### 6.10 Экспорт метрик

| ID | Требование |
|----|------------|
| FR-090 | GET /api/metrics/export?format=csv\|json с теми же фильтрами, что и dashboard |
| FR-091 | Доступ: Admin и Manager; Member получает `403` |
| FR-092 | CSV: flat-таблица с колонками metric_name, value, unit, period, generated_at |
| FR-093 | JSON: полный объект dashboard response + metadata |
| FR-094 | Response Content-Disposition: attachment; filename="teamflow_metrics_{date}.{format}" |
| FR-095 | Опциональный параметр include_tasks=true добавляет raw task list в экспорт |

---

## 7. UI/UX требования

### 7.1 Общий layout

```
┌─────────────────────────────────────────────────────────────┐
│  Top Bar: Logo | Filters (Project, Team, Sprint/Period) | User │
├──────────┬──────────────────────────────────────────────────┤
│          │                                                  │
│ Sidebar  │              Main Content Area                   │
│          │                                                  │
│ - Dash   │                                                  │
│ - Proj   │                                                  │
│ - Teams  │                                                  │
│ - Tasks  │                                                  │
│ - Sprint │                                                  │
│ - Users* │                                                  │
│          │                                                  │
└──────────┴──────────────────────────────────────────────────┘
* Users — только для Admin
```

### 7.2 Навигация

| Пункт меню | Доступ | Route |
|------------|--------|-------|
| Dashboard | All | `/dashboard` |
| Projects | All | `/projects` |
| Teams | All | `/teams` |
| Tasks | All | `/tasks` |
| Sprints | All | `/sprints` |
| Users | Admin | `/users` |
| Login | Public | `/login` |

### 7.3 Экраны MVP

#### 7.3.1 Login (`/login`)

- Поля: email, password
- Кнопка «Войти»
- Ошибки: неверные credentials → toast «Неверный email или пароль»
- Redirect на `/dashboard` после успешного входа

#### 7.3.2 Dashboard (`/dashboard`)

**Структура:** две секции — «Обзор задач» (операционный) и «Agile-метрики» (Scrum).

**Компоненты:**

1. **Filter bar** — dropdown Project (required), Team (optional), Sprint или Date range
2. **Секция «Обзор задач»:**
   - KPI cards — Завершено, Незавершено, Заблокировано, Всего задач
   - Bar chart — незавершённые по команде
   - Donut chart — задачи по статусу
   - Bar chart — активные задачи по исполнителю
   - Line chart — завершение задач по неделям
3. **Секция «Agile-метрики»:**
   - KPI cards row — Velocity, Backlog Health %, Throughput, Cycle Time avg, Defect Density
   - Charts grid:
     - Velocity — ComposedChart: bars Committed / Completed / Carry Over + lines Planned, Avg Velocity, Completed % (dual Y-axis)
     - Throughput & Cycletime — combined chart (bars + P75 lines)
     - CFD — Stacked AreaChart
     - WIP — Gauge/progress indicator
4. **Export button** — открывает modal (Admin/Manager only)

**States:**
- Loading: skeleton placeholders для cards и charts
- Empty: «Нет данных для выбранных фильтров»
- Error: toast с сообщением API

**Видимость графиков по фильтру:**

| Блок | Всегда | Условие скрытия / empty |
|------|--------|-------------------------|
| Обзор задач (KPI + 4 chart) | нет | скрыт, если `task_overview.summary.total = 0` |
| Agile KPI (5 cards) | да | значения могут быть 0 |
| Velocity + Throughput/Cycle time | нет | empty, если в периоде нет спринтов (например, узкий date range вне спринтов) |
| CFD | да | empty state, если нет дней в периоде |
| WIP | да | показывается всегда (0/limit — валидное значение) |

Строка **контекста фильтра** под filter bar: «Проект · Команда · Период». Фильтры синхронизируются с URL query params (UX-002).

#### 7.3.3 Projects (`/projects`, `/projects/:id`)

- **List:** таблица name, status, teams count, active sprint, actions
- **Detail:** tabs — Overview, Teams, Sprints, Members
- **Create/Edit:** modal form

#### 7.3.4 Teams (`/teams`, `/teams/:id`)

- **List:** фильтр по project, таблица name, project, wip_limit, members count
- **Detail:** members list, tasks summary, WIP indicator

#### 7.3.5 Tasks (`/tasks`)

- **Kanban view** (default): колонки по статусам, drag-and-drop **не** в MVP (кнопки смены статуса)
- **Table view:** toggle — **не** в MVP (только Kanban)
- **Filters:** project, team, sprint, assignee, status
- **Create/Edit:** modal form

> **Дефекты:** отдельной страницы `/defects` в MVP нет. CRUD дефектов — только через API (Swagger) и seed.

#### 7.3.6 Sprints (`/sprints`)

- **List:** фильтр по project, таблица name, dates, status, velocity
- **Actions:** Activate (planned→active), Complete (active→completed)

#### 7.3.7 Users (`/users`) — Admin only

- **List:** email, full_name, role, is_active, actions
- **Create/Edit:** modal form

#### 7.3.8 Export Modal

- Radio: CSV / JSON
- Checkbox: Include raw tasks
- Button: Download
- Progress indicator during download

### 7.4 Дизайн-система

#### Цвета статусов

| Статус | Цвет | Hex |
|--------|------|-----|
| Backlog | Gray | `#6B7280` |
| To Do | Blue | `#3B82F6` |
| In Progress | Amber | `#F59E0B` |
| In Review | Purple | `#8B5CF6` |
| Blocked | Red | `#EF4444` |
| Done | Green | `#10B981` |

#### Typography

- Font family: system-ui, -apple-system, sans-serif
- Headings: 600 weight
- Body: 400 weight, 14px base

#### Spacing

- Base unit: 4px
- Card padding: 16px
- Section gap: 24px

### 7.5 UX принципы

| ID | Принцип |
|----|---------|
| UX-001 | Desktop-first; минимальная ширина 768px |
| UX-002 | Все фильтры дашборда сохраняются в URL query params |
| UX-003 | Toast-уведомления для success/error операций |
| UX-004 | Подтверждение (confirm dialog) для destructive actions |
| UX-005 | Loading skeletons для async content |
| UX-006 | Empty states с подсказкой следующего действия |
| UX-007 | Формы с inline validation |

---

## 8. Нефункциональные требования

| ID | Категория | Требование |
|----|-----------|------------|
| NFR-001 | Performance | API p95 latency < 500ms для /metrics/dashboard при ≤ 10 000 задач |
| NFR-002 | Performance | Frontend First Contentful Paint < 2s на localhost |
| NFR-003 | Security | JWT передаётся только в Authorization header |
| NFR-004 | Security | CORS: разрешены только `http://localhost:5173` (dev) |
| NFR-005 | Security | Passwords: bcrypt, cost factor ≥ 12 |
| NFR-006 | Security | SQL injection prevention через ORM parameterized queries |
| NFR-007 | Data | SQLite файл `backend/teamflow.db`, путь конфигурируется через env |
| NFR-008 | Data | Seed-скрипт создаёт demo-данные одной командой |
| NFR-009 | Reliability | API возвращает structured error: `{ "detail": "message" }` |
| NFR-010 | Testing | pytest coverage ≥ 80% для metrics/ и auth/ модулей |
| NFR-011 | Testing | Smoke-тесты для всех CRUD endpoints |
| NFR-012 | Maintainability | OpenAPI docs доступны на `/docs` (Swagger UI) |
| NFR-013 | DevOps | Запуск без Docker: venv + uvicorn + npm run dev |
| NFR-014 | Logging | Structured logging для auth failures и 5xx errors |
| NFR-015 | Accessibility | Конtrast ratio ≥ 4.5:1 для текста (WCAG AA) |

---

## 9. Техническая архитектура

### 9.1 Диаграмма компонентов

```mermaid
flowchart LR
    subgraph frontend [Frontend React TS]
        Pages[Pages]
        Components[Components]
        Charts[Recharts]
        APIClient[API Client]
        AuthContext[Auth Context]
    end
    subgraph backend [Backend FastAPI]
        Routers[Routers]
        Dependencies[Dependencies]
        Services[Services]
        MetricsEngine[Metrics Engine]
        AuthModule[Auth Module]
        ORM[SQLAlchemy ORM]
    end
    DB[(SQLite teamflow.db)]
    Pages --> Components
    Components --> Charts
    Pages --> APIClient
    APIClient --> AuthContext
    APIClient -->|REST JSON JWT| Routers
    Routers --> Dependencies
    Dependencies --> AuthModule
    Routers --> Services
    Services --> MetricsEngine
    Services --> ORM
    MetricsEngine --> ORM
    ORM --> DB
```

### 9.2 Структура репозитория

```
TeamFlow/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI app, CORS, routers
│   │   ├── config.py               # Settings from env
│   │   ├── database.py             # SQLAlchemy engine, session
│   │   ├── auth.py                 # JWT create/verify, password hash
│   │   ├── dependencies.py         # get_current_user, require_role
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── models.py           # SQLAlchemy models
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── enums.py            # Pydantic enums
│   │   │   └── schemas.py          # Request/Response schemas
│   │   ├── routers/
│   │   │   ├── auth.py
│   │   │   ├── users.py
│   │   │   ├── projects.py
│   │   │   ├── teams.py
│   │   │   ├── sprints.py
│   │   │   ├── tasks.py
│   │   │   ├── defects.py
│   │   │   └── metrics.py
│   │   ├── services/
│   │   │   ├── task_service.py     # Workflow validation
│   │   │   └── access_service.py   # RBAC checks
│   │   └── metrics/
│   │       ├── __init__.py
│   │       ├── velocity.py
│   │       ├── backlog_health.py
│   │       ├── throughput.py
│   │       ├── cycle_time.py
│   │       ├── cfd.py
│   │       ├── wip.py
│   │       └── defect_density.py
│   ├── tests/
│   │   ├── test_auth.py
│   │   ├── test_metrics.py
│   │   └── test_tasks.py
│   ├── requirements.txt
│   └── seed.py
├── frontend/
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── api/
│   │   │   ├── client.ts
│   │   │   └── types.ts
│   │   ├── context/
│   │   │   └── AuthContext.tsx
│   │   ├── pages/
│   │   │   ├── LoginPage.tsx
│   │   │   ├── DashboardPage.tsx
│   │   │   ├── ProjectsPage.tsx
│   │   │   ├── TasksPage.tsx
│   │   │   ├── SprintsPage.tsx
│   │   │   └── UsersPage.tsx
│   │   ├── components/
│   │   │   ├── Layout/
│   │   │   ├── Charts/
│   │   │   ├── Filters/
│   │   │   └── common/
│   │   └── hooks/
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── docs/
│   └── PRD.md
└── README.md
```

### 9.3 Поток запроса (пример: смена статуса задачи)

```mermaid
sequenceDiagram
    participant U as User Browser
    participant F as Frontend
    participant A as API Router
    participant D as Dependencies
    participant S as TaskService
    participant DB as SQLite

    U->>F: Click "Start" on task
    F->>A: PATCH /api/tasks/42/status
    A->>D: get_current_user(token)
    D->>DB: Load user
    D-->>A: User
    A->>S: change_status(task_id, new_status, user)
    S->>S: validate_transition()
    S->>S: check_permissions()
    S->>DB: Update task, insert history
    DB-->>S: OK
    S-->>A: Updated task
    A-->>F: 200 JSON
    F-->>U: Update UI
```

### 9.4 Конфигурация (environment variables)

| Variable | Default | Description |
|----------|---------|-------------|
| DATABASE_URL | sqlite:///./teamflow.db | SQLite connection string |
| SECRET_KEY | (required in prod) | JWT signing key |
| ACCESS_TOKEN_EXPIRE_HOURS | 24 | JWT TTL |
| CORS_ORIGINS | http://localhost:5173 | Allowed origins |
| DEBUG | true | Enable debug mode |

---

## 10. API контракт

### 10.1 Общие соглашения

- Base URL: `http://localhost:8000/api`
- Content-Type: `application/json`
- Auth: `Authorization: Bearer <token>`
- Pagination response:
```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "page_size": 20,
  "pages": 5
}
```
- Error response:
```json
{
  "detail": "Error message"
}
```

### 10.2 Endpoints

#### Auth

| Method | Path | Role | Description |
|--------|------|------|-------------|
| POST | /auth/login | Public | Аутентификация |
| GET | /auth/me | All | Текущий пользователь |

#### Users

| Method | Path | Role | Description |
|--------|------|------|-------------|
| GET | /users | Admin | Список пользователей |
| POST | /users | Admin | Создать пользователя |
| GET | /users/{id} | Admin | Получить пользователя |
| PATCH | /users/{id} | Admin | Обновить пользователя |
| DELETE | /users/{id} | Admin | Деактивировать пользователя |

#### Projects

| Method | Path | Role | Description |
|--------|------|------|-------------|
| GET | /projects | All* | Список проектов |
| POST | /projects | Admin, Manager | Создать проект |
| GET | /projects/{id} | All* | Получить проект |
| PATCH | /projects/{id} | Admin, Manager | Обновить проект |
| GET | /projects/{id}/members | All* | Участники проекта |
| POST | /projects/{id}/members | Admin, Manager | Добавить участника |
| DELETE | /projects/{id}/members/{user_id} | Admin, Manager | Удалить участника |

*Filtered by access

#### Teams

| Method | Path | Role | Description |
|--------|------|------|-------------|
| GET | /teams | All* | Список команд |
| POST | /teams | Admin, Manager | Создать команду |
| GET | /teams/{id} | All* | Получить команду |
| PATCH | /teams/{id} | Admin, Manager | Обновить команду |
| GET | /teams/{id}/members | All* | Участники команды |
| POST | /teams/{id}/members | Admin, Manager | Добавить участника |
| DELETE | /teams/{id}/members/{user_id} | Admin, Manager | Удалить участника |

#### Sprints

| Method | Path | Role | Description |
|--------|------|------|-------------|
| GET | /sprints | All* | Список спринтов |
| POST | /sprints | Admin, Manager | Создать спринт |
| GET | /sprints/{id} | All* | Получить спринт |
| PATCH | /sprints/{id} | Admin, Manager | Обновить спринт |
| POST | /sprints/{id}/activate | Admin, Manager | Активировать спринт |
| POST | /sprints/{id}/complete | Admin, Manager | Завершить спринт |

#### Tasks

| Method | Path | Role | Description |
|--------|------|------|-------------|
| GET | /tasks | All* | Список задач |
| POST | /tasks | Admin, Manager | Создать задачу |
| GET | /tasks/{id} | All* | Получить задачу |
| PATCH | /tasks/{id} | Admin, Manager | Обновить задачу |
| DELETE | /tasks/{id} | Admin, Manager | Удалить задачу |
| PATCH | /tasks/{id}/status | All* | Сменить статус |
| GET | /tasks/{id}/history | All* | История статусов |

#### Defects

| Method | Path | Role | Description |
|--------|------|------|-------------|
| GET | /defects | All* | Список дефектов |
| POST | /defects | Admin, Manager | Создать дефект |
| GET | /defects/{id} | All* | Получить дефект |
| PATCH | /defects/{id} | Admin, Manager | Обновить дефект |

#### Metrics

| Method | Path | Role | Description |
|--------|------|------|-------------|
| GET | /metrics/dashboard | All* | Метрики дашборда |
| GET | /metrics/export | Admin, Manager | Экспорт метрик |

#### Health

| Method | Path | Role | Description |
|--------|------|------|-------------|
| GET | /api/health | Public | Health check |

**Итого:** 35 endpoints

---

## 11. Seed-данные и демо-сценарий

### 11.1 Пользователи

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

### 11.2 Проекты и команды

| Project | Teams | WIP Limit |
|---------|-------|-----------|
| TeamFlow Platform | Backend Team (wip=5), Frontend Team (wip=4) | |
| Mobile App | iOS Team (wip=3) | |

**ProjectMembers:**
- TeamFlow Platform: marina (manager), dmitry, anna, sergey (members)
- Mobile App: ivan (manager), elena, pavel (members)

### 11.3 Спринты

| Project | Sprint | Dates | Status |
|---------|--------|-------|--------|
| TeamFlow Platform | Sprint 10 | 2026-04-01 — 2026-04-14 | completed |
| TeamFlow Platform | Sprint 11 | 2026-04-15 — 2026-04-28 | completed |
| TeamFlow Platform | Sprint 12 | 2026-05-29 — 2026-06-11 | active |
| Mobile App | Sprint 3 | 2026-05-15 — 2026-05-28 | completed |
| Mobile App | Sprint 4 | 2026-06-01 — 2026-06-14 | active |

### 11.4 Задачи (35+)

**Распределение по статусам (TeamFlow Platform, Sprint 12):**

| Status | Count | Story Points |
|--------|-------|--------------|
| backlog | 5 | 21 |
| todo | 6 | 18 |
| in_progress | 4 | 13 |
| in_review | 3 | 8 |
| blocked | 1 | 3 |
| done | 8 | 34 |

**TaskStatusHistory:** минимум 3–5 записей на каждую задачу не в backlog.

### 11.5 Дефекты (7)

| Task | Severity | Status |
|------|----------|--------|
| Auth module | high | resolved |
| Dashboard chart | medium | open |
| API pagination | low | resolved |
| Task workflow | critical | open |
| Export CSV | medium | closed |
| WIP indicator | low | open |
| Sprint activation | high | resolved |

### 11.6 Демо-сценарий

1. **Login as admin@teamflow.local** → Dashboard всех проектов
2. **Filter:** Project = TeamFlow Platform, Sprint = Sprint 12
3. **Verify:** Velocity = 34 SP, Backlog Health ≈ 70%, WIP = 4/5
4. **Login as dmitry@teamflow.local** → Tasks (только свои + проектные)
5. **Change status:** Todo → In Progress на своей задаче
6. **Login as marina@teamflow.local** → Export CSV
7. **Verify:** CSV содержит все метрики

### 11.7 Фиксированные ID после seed

Скрипт `seed.py` **обязан** создавать сущности с предсказуемыми id (явная вставка или фиксированный порядок) для тестов и демо:

| id | Тип | Имя / описание |
|----|-----|----------------|
| 1 | Project | TeamFlow Platform |
| 2 | Project | Mobile App |
| 1 | Team | Backend Team (project 1, wip=5) |
| 2 | Team | Frontend Team (project 1, wip=4) |
| 3 | Team | iOS Team (project 2, wip=3) |
| 1 | Sprint | Sprint 10 (TeamFlow Platform, completed) |
| 2 | Sprint | Sprint 11 (TeamFlow Platform, completed) |
| 3 | Sprint | Sprint 12 (TeamFlow Platform, **active**) |
| 4 | Sprint | Sprint 3 (Mobile App, completed) |
| 5 | Sprint | Sprint 4 (Mobile App, active) |

**Проверка метрик:** `GET /api/metrics/dashboard?project_id=1&sprint_id=3` → Velocity = 34 SP, Backlog Health ≈ 70%, WIP Backend Team = 4/5.

**Admin:** не обязан быть в `ProjectMember` — доступ глобальный (FR-RBAC-001).

---

## 12. Критерии приёмки

### 12.1 Сценарии (Gherkin)

#### AC-001: Успешный вход

```gherkin
Feature: Authentication
  Scenario: Manager logs in successfully
    Given a user "marina@teamflow.local" with role "manager" exists
    When I POST /api/auth/login with valid credentials
    Then response status is 200
    And response contains access_token
    And response user.role is "manager"
```

#### AC-002: Создание задачи

```gherkin
Feature: Task Management
  Scenario: Manager creates a task in active sprint
    Given I am authenticated as manager of project "TeamFlow Platform"
    And sprint "Sprint 12" is active
    When I POST /api/tasks with team_id, sprint_id, title, story_points=5
    Then response status is 201
    And task.status is "todo"
    And task.story_points is 5
```

#### AC-003: Member меняет статус своей задачи

```gherkin
Feature: Task Status Workflow
  Scenario: Member starts their assigned task
    Given I am authenticated as "dmitry@teamflow.local"
    And task 42 is assigned to me with status "todo"
    When I PATCH /api/tasks/42/status with status "in_progress"
    Then response status is 200
    And task.status is "in_progress"
    And TaskStatusHistory contains new entry
```

#### AC-004: Member не может менять чужую задачу

```gherkin
Feature: Task Status Workflow
  Scenario: Member cannot change others task
    Given I am authenticated as "dmitry@teamflow.local"
    And task 99 is assigned to "anna@teamflow.local"
    When I PATCH /api/tasks/99/status with status "in_progress"
    Then response status is 403
```

#### AC-005: Фильтрация дашборда

```gherkin
Feature: Dashboard Metrics
  Scenario: Filter metrics by project and sprint
    Given I am authenticated as manager
    And seed data is loaded with Sprint 12 as sprint id 3
    When I GET /api/metrics/dashboard?project_id=1&sprint_id=3
    Then response status is 200
    And response.velocity.current equals 34
    And response.filters.sprint_id is 3
```

#### AC-006: Экспорт CSV

```gherkin
Feature: Metrics Export
  Scenario: Manager exports metrics as CSV
    Given I am authenticated as manager
    When I GET /api/metrics/export?format=csv&project_id=1
    Then response status is 200
    And Content-Type is "text/csv"
    And Content-Disposition contains "attachment"
    And CSV contains header "metric_name,value,unit"
```

#### AC-007: Member не может экспортировать

```gherkin
Feature: Metrics Export
  Scenario: Member denied export
    Given I am authenticated as member
    When I GET /api/metrics/export?format=csv
    Then response status is 403
```

#### AC-008: Недопустимый переход статуса

```gherkin
Feature: Task Status Workflow
  Scenario: Invalid transition rejected
    Given task 42 has status "backlog"
    When I PATCH /api/tasks/42/status with status "done"
    Then response status is 422
    And detail contains "Invalid status transition"
```

### 12.2 Definition of Done (MVP)

- [ ] Все FR-* требования реализованы
- [ ] Все AC-* сценарии проходят
- [ ] pytest: все тесты green, coverage metrics/auth ≥ 80%
- [ ] OpenAPI docs актуальны
- [ ] Seed-скрипт создаёт demo-данные
- [ ] README содержит инструкцию запуска
- [ ] Dashboard отображает обзор задач и все 7 Agile-метрик на seed-данных
- [ ] Нет critical/high bugs

---

## 13. Out of Scope

Следующие функции **явно исключены** из MVP:

| ID | Функция | Причина |
|----|---------|---------|
| OOS-001 | OAuth / SSO (Google, GitHub) | Сложность интеграции |
| OOS-002 | Refresh tokens | Достаточно 24h access token для MVP |
| OOS-003 | Email-уведомления | Требует SMTP инфраструктуры |
| OOS-004 | WebSocket / real-time updates | Polling достаточен для MVP |
| OOS-005 | Multi-tenant | Single org для MVP |
| OOS-006 | Мобильное приложение | Desktop-first |
| OOS-007 | Jira / GitHub интеграции | Post-MVP |
| OOS-008 | Кастомные workflow | Фиксированный workflow |
| OOS-009 | Drag-and-drop Kanban | Кнопки смены статуса |
| OOS-010 | PDF export | CSV/JSON достаточно |
| OOS-011 | PostgreSQL | SQLite для MVP |
| OOS-012 | Docker / docker-compose | venv + npm для простоты |
| OOS-013 | i18n (мультиязычность) | Только русский UI |
| OOS-014 | Audit log (кроме TaskStatusHistory) | Post-MVP |
| OOS-015 | File attachments | Post-MVP |

---

## 14. Риски и допущения

### 14.1 Допущения

| ID | Допущение |
|----|-----------|
| A-001 | SQLite достаточен для MVP (< 100 пользователей, < 50 000 задач) |
| A-002 | Story points вводятся вручную при создании/редактировании задачи |
| A-003 | Один active спринт на проект одновременно |
| A-004 | Все пользователи работают в одной timezone (UTC хранение, local display) |
| A-005 | Браузеры: Chrome, Firefox, Edge последних версий |
| A-006 | Demo-данные достаточны для валидации метрик |

### 14.2 Риски

| ID | Риск | Вероятность | Impact | Митигация |
|----|------|-------------|--------|-----------|
| R-001 | CFD calculation slow на больших данных | Medium | High | Индексы на TaskStatusHistory; limit period |
| R-002 | SQLite write contention | Low | Medium | WAL mode; single-user dev |
| R-003 | Inconsistent story points | Medium | Medium | Validation Fibonacci; backlog health metric |
| R-004 | JWT theft | Low | High | HTTPS in prod; short TTL |
| R-005 | Scope creep | High | Medium | Strict MVP boundaries (раздел 13) |

---

## 15. Roadmap (post-MVP)

### Phase 2 (v1.1)

- PostgreSQL support
- Refresh tokens
- Drag-and-drop Kanban
- Email alerts при WIP breach

### Phase 3 (v1.2)

- Jira/GitHub sync (import tasks)
- PDF export
- Custom workflow builder
- Burndown chart

### Phase 4 (v2.0)

- Multi-tenant
- SSO (OAuth)
- Mobile-responsive PWA
- Real-time collaboration (WebSocket)

---

## 16. Требования к README

Файл `README.md` в корне репозитория должен содержать:

### 16.1 Обязательные секции

1. **Название и описание** — TeamFlow, краткое описание назначения
2. **Tech Stack** — таблица технологий
3. **Prerequisites** — Python 3.11+, Node.js 18+, npm
4. **Quick Start**
   - Clone repo
   - Backend setup (venv, pip install, seed, uvicorn)
   - Frontend setup (npm install, npm run dev)
   - Open http://localhost:5173
5. **Demo Credentials** — таблица email/password из seed
6. **Project Structure** — дерево директорий
7. **API Documentation** — ссылка на http://localhost:8000/docs
8. **Running Tests** — pytest команда
9. **Environment Variables** — таблица из раздела 9.4
10. **License** — MIT (или указать)

### 16.2 Пример команд запуска

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python seed.py
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev
```

### 16.3 Формат

- Язык: русский
- Markdown с code blocks
- Badges опционально (Python version, FastAPI)

---

## Приложение A: Глоссарий

| Термин | Определение |
|--------|-------------|
| Task Overview | Операционный снимок задач: summary KPI, breakdown по команде/статусу/исполнителю, тренд завершения |
| Velocity | Скорость команды — committed vs completed SP по спринтам; carry over, avg velocity, completed % |
| Backlog Health | Процент задач в backlog, готовых к работе |
| Throughput | Количество завершённых задач за период |
| Cycle Time | Время от начала работы до завершения |
| CFD | Cumulative Flow Diagram — накопительная диаграмма потока |
| WIP | Work In Progress — незавершённая работа |
| Defect Density | Количество дефектов на story point |
| Story Points | Относительная оценка сложности (Fibonacci) |
| Sprint | Итерация фиксированной длины (1–4 недели) |

---

## Приложение B: История изменений

| Версия | Дата | Автор | Изменения |
|--------|------|-------|-----------|
| 1.0 | 14.06.2026 | — | Initial PRD |
| 1.1 | 14.06.2026 | — | Task Overview на дашборде (FR-086); секции «Обзор задач» + «Agile-метрики» |

---

*Конец документа*
