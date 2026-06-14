# TeamFlow

Веб-приложение для оценки эффективности проектных команд на основе Scrum-практик: управление проектами, командами, задачами и аналитический дашборд Agile-метрик.

**Статус:** MVP (этапы 1–7; остаётся ручная проверка demo §11.6 в браузере).  
**План разработки:** [docs/BACKLOG.md](docs/BACKLOG.md)  
**Спецификация:** [docs/PRD.md](docs/PRD.md)

---

## Tech Stack

| Слой | Технологии |
|------|------------|
| База данных | SQLite 3 |
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2.x, Pydantic v2 |
| Авторизация | JWT (`python-jose`), bcrypt |
| Frontend | React, TypeScript, Vite, Recharts |
| Тестирование | pytest, pytest-cov |

---

## Prerequisites

- **Python 3.11+**
- **Node.js 18+** (npm)
- **Git** (опционально)

```powershell
python --version
node --version
npm --version
```

---

## Quick Start (Windows)

> **Без Activate.ps1:** скрипты `.cmd` работают в PowerShell и cmd и не зависят от политики выполнения PowerShell.

### 1. Клонирование

```powershell
git clone https://github.com/dmain3009/TeamFlow.git
cd TeamFlow
```

### 2. Первичная настройка (один раз)

Из корня проекта:

```cmd
setup.cmd
```

Создаёт venv, ставит зависимости backend и frontend, `.env`, seed-данные.

### 3. Запуск

#### Одним кликом (рекомендуется)

```cmd
setup.cmd shortcut
```

Создаёт ярлык **TeamFlow** на рабочем столе (или в корне проекта, если Desktop недоступен).  
Двойной клик по ярлыку:

1. Собирает frontend (`frontend/dist`)
2. Запускает backend на http://127.0.0.1:8000 (UI + API с одного порта)
3. Открывает приложение в браузере по умолчанию

Или вручную:

```cmd
start.cmd
```

#### Режим разработки (два терминала)

Из корня `TeamFlow`:

```cmd
dev.cmd backend
```

```cmd
dev.cmd frontend
```

- API: http://localhost:8000  
- Swagger UI: http://localhost:8000/docs  
- Health: http://localhost:8000/api/health → `{"status":"ok"}`  
- UI (dev): http://localhost:5173 (Vite proxy `/api` → backend :8000)
- UI (prod / `start.cmd`): http://localhost:8000

---

## Demo Credentials

После `python seed.py` (PRD §11.1):

| Email | Password | Role |
|-------|----------|------|
| admin@teamflow.local | admin123 | admin |
| marina@teamflow.local | manager123 | manager |
| ivan@teamflow.local | manager123 | manager |
| dmitry@teamflow.local | member123 | member |
| anna@teamflow.local | member123 | member |
| sergey@teamflow.local | member123 | member |
| elena@teamflow.local | member123 | member |
| pavel@teamflow.local | member123 | member |

---

## Demo Scenario (PRD §11.6)

1. Login **admin@teamflow.local** → Dashboard  
2. Фильтр: Project = **TeamFlow Platform**, Sprint = **Спринт 3**  
3. Проверка: Velocity = **34 SP**, Backlog Health ≈ **78%**, WIP Backend = **4/5**  
4. Login **dmitry@teamflow.local** → Tasks (свои задачи)  
5. Смена статуса Todo → In Progress на своей задаче  
6. Login **marina@teamflow.local** → Export CSV на Dashboard  
7. Login **dmitry@teamflow.local** → кнопки Export нет  

Фиксированные id после seed: project **1**, sprint **3** (Спринт 3, active), team **1** (Backend Team).  
На дашборде «все спринты»: velocity/CFD по хронологии `start_date`; активный спринт помечен **★** на оси X.

---

## Running Tests

```cmd
test.cmd
```

С coverage:

```cmd
cd backend
venv\Scripts\python.exe -m pytest tests/ --cov=app.auth --cov=app.metrics --cov-report=term-missing
```

Проверка demo-сценария (API, backend должен быть запущен):

```cmd
test.cmd verify
```

Ожидаемый результат: **33 passed** (pytest); `test.cmd verify` — API demo при запущенном backend.

---

## Seed-данные

```cmd
cd backend
venv\Scripts\python.exe seed.py
```

Создаёт: 8 пользователей, 2 проекта, 3 команды, 9 спринтов, **65 задач**, 9 дефектов.  
Спринт 3 (id=3): active, 27 задач, **34 SP** done; дашборд — Task Overview, Velocity, Throughput/Cycle time, CFD, WIP.

---

## Environment Variables

`backend/.env` (из `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./teamflow.db` | SQLite connection |
| `SECRET_KEY` | dev default | JWT signing key |
| `ACCESS_TOKEN_EXPIRE_HOURS` | `24` | JWT TTL |
| `CORS_ORIGINS` | `http://localhost:5173` | CORS (через запятую) |
| `DEBUG` | `true` | FastAPI debug |

---

## Структура проекта

```
TeamFlow/
├── assets/            # иконки приложения (shortcut / брендинг)
├── start.cmd          # build + server + browser (один клик)
├── setup.cmd          # venv + deps + seed; setup.cmd shortcut — ярлык
├── dev.cmd            # dev.cmd backend | frontend
├── test.cmd           # pytest; test.cmd verify — demo API
├── _env.cmd           # Node.js PATH (внутренний)
├── backend/
│   ├── app/           # FastAPI: models, routers, metrics, services
│   ├── tests/         # pytest
│   ├── seed.py        # demo-данные
│   └── requirements.txt
├── frontend/
│   └── src/           # React pages, charts, hooks
├── docs/
│   ├── BACKLOG.md     # план и журнал
│   └── PRD.md         # спецификация
└── README.md
```

---

## License

MIT
