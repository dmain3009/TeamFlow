# TeamFlow

Веб-приложение для оценки эффективности проектных команд на основе Scrum-практик: управление проектами, командами, задачами и аналитический дашборд Agile-метрик.

**Статус:** MVP (этапы 1–6 реализованы, этап 7 — финализация).  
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

## Quick Start (Windows / PowerShell)

### 1. Клонирование

```powershell
git clone https://github.com/dmain3009/TeamFlow.git
cd TeamFlow
```

### 2. Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python seed.py
uvicorn app.main:app --reload --port 8000
```

- API: http://localhost:8000  
- Swagger UI: http://localhost:8000/docs  
- Health: http://localhost:8000/api/health → `{"status":"ok"}`

### 3. Frontend (отдельный терминал)

```powershell
cd frontend
npm install
npm.cmd run dev
```

Приложение: http://localhost:5173 (Vite proxy `/api` → backend :8000)

> Если PowerShell блокирует `npm`, используйте `npm.cmd run dev`.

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

1. Login **admin@teamflow.local** → Dashboard всех проектов  
2. Фильтр: Project = **TeamFlow Platform**, Sprint = **Sprint 12**  
3. Проверка: Velocity = **34 SP**, Backlog Health ≈ **85%**  
4. Login **dmitry@teamflow.local** → Tasks (свои задачи)  
5. Смена статуса Todo → In Progress на своей задаче  
6. Login **marina@teamflow.local** → Export CSV на Dashboard  
7. Login **dmitry@teamflow.local** → кнопки Export нет  

Фиксированные id после seed: project **1**, sprint **3** (Sprint 12), team **1** (Backend Team).

---

## Running Tests

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python -c "from app.main import app; print('import OK')"
pytest tests/ -v
pytest tests/ --cov=app.auth --cov=app.metrics --cov-report=term-missing
```

Ожидаемый результат: **11 passed**, coverage auth + metrics ≥ 80%.

---

## Seed-данные

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python seed.py
```

Создаёт: 8 пользователей, 2 проекта, 3 команды, 5 спринтов, 37 задач, 7 дефектов.  
Sprint 12 (id=3): active, 27 задач, 8 done, **34 SP**.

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
