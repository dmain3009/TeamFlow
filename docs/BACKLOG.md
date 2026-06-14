# TeamFlow — Backlog реализации MVP

План разбит на этапы в порядке зависимостей. Каждый этап ссылается на разделы [PRD.md](PRD.md).

> **Подробное описание этапов:** [DEVELOPMENT_STAGES.md](DEVELOPMENT_STAGES.md) — расширенный путеводитель с задачами, файлами, критериями готовности и командами для проверки.

---

## Этап 1. Модели и база данных

**Цель:** SQLAlchemy-модели, миграция/инициализация SQLite, базовая инфраструктура БД.

**Зависимости:** нет (старт реализации).

**PRD:** раздел 4 (доменная модель), раздел 9.2 (`database.py`, `models/`).

### Backend
- [ ] Реализовать `app/database.py` — engine, `SessionLocal`, `get_db`
- [ ] Реализовать `app/models/models.py` — User, Project, Team, Sprint, Task, Defect, TaskStatusHistory, ProjectMember, TeamMember
- [ ] Реализовать `app/schemas/enums.py` — Role, TaskStatus, SprintStatus, DefectSeverity и др.
- [ ] Создание таблиц при старте или через init-скрипт

### Frontend
- [ ] Без изменений (API ещё не нужен)

### Tests
- [ ] Smoke-тест подключения к БД (опционально)

---

## Этап 2. Auth и RBAC

**Цель:** JWT-авторизация, роли Admin / Manager / Member, защита эндпоинтов.

**Зависимости:** этап 1.

**PRD:** раздел 3 (RBAC), FR-001…FR-014, FR-RBAC-001…006, раздел 10.2 (Auth, Users).

### Backend
- [ ] `app/auth.py` — hash/verify password, create/decode JWT
- [ ] `app/dependencies.py` — `get_current_user`, `require_role`
- [ ] `app/services/access_service.py` — проверки доступа к проектам
- [ ] `app/routers/auth.py` — POST `/auth/login`, GET `/auth/me`
- [ ] `app/routers/users.py` — CRUD пользователей (Admin)
- [ ] Pydantic-схемы в `schemas/schemas.py`

### Frontend
- [ ] `api/client.ts` — fetch wrapper с Bearer token
- [ ] `context/AuthContext.tsx` — login/logout, хранение token
- [ ] `pages/LoginPage.tsx` — форма входа
- [ ] Защита маршрутов (redirect на `/login`)

### Tests
- [ ] `tests/test_auth.py` — login, invalid credentials, role checks

---

## Этап 3. CRUD сущностей

**Цель:** REST API и UI-страницы для проектов, команд, спринтов, задач, дефектов.

**Зависимости:** этап 2.

**PRD:** FR-020…FR-074, раздел 5 (workflow), раздел 10.2, раздел 7 (UI экраны).

### Backend
- [ ] Роутеры: `projects`, `teams`, `sprints`, `tasks`, `defects`
- [ ] `app/services/task_service.py` — валидация переходов статусов, история
- [ ] Пагинация, фильтры по PRD

### Frontend
- [ ] `pages/ProjectsPage.tsx`, `TasksPage.tsx`, `SprintsPage.tsx`, `UsersPage.tsx` — списки и формы
- [ ] `components/common/` — таблицы, кнопки, модалки
- [ ] `api/types.ts` — типы сущностей

### Tests
- [ ] `tests/test_tasks.py` — workflow, RBAC на смену статуса

---

## Этап 4. Seed-данные

**Цель:** демо-данные для тестирования и защиты диссертации.

**Зависимости:** этап 3.

**PRD:** раздел 11 (8 users, 2 projects, 5 sprints, 35+ tasks, 7 defects), FR-007.

### Backend
- [ ] Реализовать `backend/seed.py` по PRD 11.1–11.5
- [ ] Идемпотентность или очистка перед seed

### Frontend
- [ ] Без изменений

### Tests
- [ ] Проверка наличия seed-данных после запуска скрипта

---

## Этап 5. Metrics Engine

**Цель:** расчёт 7 метрик и API экспорта CSV/JSON.

**Зависимости:** этап 4.

**PRD:** FR-080…FR-095, раздел 6.6, раздел 10.2 (Metrics).

### Backend
- [ ] `app/metrics/` — velocity, backlog_health, throughput, cycle_time, cfd, wip, defect_density
- [ ] `app/routers/metrics.py` — GET метрик с фильтрами, export endpoints

### Frontend
- [ ] `api/client.ts` — методы metrics API

### Tests
- [ ] `tests/test_metrics.py` — формулы на seed-данных (Velocity = 34 SP и др. по PRD 11.6)

---

## Этап 6. Dashboard UI и Export

**Цель:** дашборд с Recharts, фильтры, экспорт для Manager/Admin.

**Зависимости:** этап 5.

**PRD:** раздел 7 (UI/UX), FR-090…FR-095, демо-сценарий 11.6.

### Backend
- [ ] Доработка export endpoints при необходимости

### Frontend
- [ ] `pages/DashboardPage.tsx` — 7 метрик, фильтры проект/команда/период
- [ ] `components/Charts/` — Recharts (BarChart, AreaChart и др.)
- [ ] `components/Filters/` — фильтры дашборда
- [ ] `hooks/` — загрузка метрик
- [ ] Кнопки Export CSV/JSON

### Tests
- [ ] E2E или интеграционные проверки дашборда (опционально)

---

## Этап 7. Финализация

**Цель:** полное покрытие критериев приёмки, документация, polish.

**Зависимости:** этап 6.

**PRD:** раздел 12 (критерии приёмки), раздел 16 (README), NFR.

### Backend + Frontend
- [ ] Исправление багов по Gherkin-сценариям (PRD 12.1)
- [ ] Проверка RBAC на всех экранах
- [ ] Обработка ошибок, loading states

### Tests
- [ ] Активировать все skipped-тесты
- [ ] `pytest` без skip — green

### Docs
- [ ] Обновить README — убрать TODO, актуализировать seed и тесты
- [ ] Проверить demo-сценарий PRD 11.6 end-to-end

---

## Сводка порядка

```
1. Модели/БД → 2. Auth/RBAC → 3. CRUD → 4. Seed → 5. Metrics → 6. Dashboard UI → 7. Финализация
```

**Следующий шаг:** [Этап 1 — Модели и база данных](#этап-1-модели-и-база-данных).
