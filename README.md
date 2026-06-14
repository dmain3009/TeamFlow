# TeamFlow

Веб-приложение для оценки эффективности проектных команд на основе Scrum-практик: управление проектами, командами, задачами и аналитический дашборд Agile-метрик.

**Статус:** этап 1 не начат.  
**План разработки:** [docs/BACKLOG.md](docs/BACKLOG.md) — единственный документ по этапам  
**Спецификация:** [docs/PRD.md](docs/PRD.md)

---

## Tech Stack

| Слой | Технологии |
|------|------------|
| База данных | SQLite 3 |
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2.x, Pydantic v2 |
| Авторизация | JWT (`python-jose`), bcrypt (`passlib`) |
| Frontend | React, TypeScript, Vite |
| Графики | Recharts |
| Тестирование | pytest (backend) |

---

## Prerequisites

- **Python 3.11+**
- **Node.js 18+** (вместе с npm)
- **Git** (опционально)

SQLite устанавливается отдельно не требуется — входит в состав Python.

Проверка:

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
# TODO (этап 4 backlog): python seed.py
uvicorn app.main:app --reload --port 8000
```

API: http://localhost:8000  
Swagger UI: http://localhost:8000/docs

### 3. Frontend (отдельный терминал)

```powershell
cd frontend
npm install
npm run dev
```

Приложение: http://localhost:5173

---

## Demo Credentials

> Данные будут доступны после реализации `seed.py` (этап 4 backlog).  
> Источник: PRD раздел 11.1.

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

---

## Структура проекта

```
TeamFlow/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── auth.py
│   │   ├── dependencies.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routers/
│   │   ├── services/
│   │   └── metrics/
│   ├── tests/
│   ├── requirements.txt
│   ├── seed.py          # TODO: этап 4
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── components/
│   │   └── hooks/
│   ├── package.json
│   └── vite.config.ts
├── docs/
│   ├── BACKLOG.md       # план разработки (этапы, прогресс, журнал)
│   └── PRD.md           # техническая спецификация
├── .cursor/rules/       # протокол для AI-агента
└── README.md
```

Полная структура — PRD раздел 9.2.

---

## API Documentation

После запуска backend:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Health-check:** http://localhost:8000/api/health → `{"status":"ok"}`

---

## Running Tests

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest
```

> Тесты пока помечены `@pytest.mark.skip` — будут реализованы по этапам backlog.

---

## Environment Variables

Скопируйте `backend/.env.example` в `backend/.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./teamflow.db` | Строка подключения SQLite |
| `SECRET_KEY` | *(dev default в config.py)* | Ключ подписи JWT (обязателен в prod) |
| `ACCESS_TOKEN_EXPIRE_HOURS` | `24` | TTL JWT в часах |
| `CORS_ORIGINS` | `http://localhost:5173` | Разрешённые origins (через запятую) |
| `DEBUG` | `true` | Режим отладки FastAPI |

---

## Seed-данные

> **TODO (этап 4 backlog):** скрипт `backend/seed.py` создаст пользователей, проекты, спринты, задачи и дефекты по PRD раздел 11.

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python seed.py
```

---

## License

MIT
