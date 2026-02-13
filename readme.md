# Investment Tracker MVP

MVP personal investment tracker with FastAPI + PostgreSQL backend and React + Tailwind frontend.

## Features

- Portfolios
- Assets
- Transactions (`BUY`, `SELL`, `DIVIDEND`, `FEE`)
- Portfolio positions view (quantity, average cost, last price placeholder from `prices` table)
- CSV export for portfolio transactions

---

## Project structure

- `backend/` FastAPI app with SQLAlchemy models and Alembic migrations
- `frontend/` React app (Vite + Tailwind)
- `docker-compose.yml` PostgreSQL service for local/Codespaces development

---

## Codespaces run instructions (exact)

Open a terminal in the repo root and run:

```bash
docker compose up -d db
```

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
export $(cat .env | xargs)
alembic upgrade head
python scripts/seed.py
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend will be available at `http://localhost:8000`.

### Frontend

Open another terminal:

```bash
cd frontend
cp .env.example .env
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

Frontend will be available at `http://localhost:5173`.

---

## Environment variables

### Backend (`backend/.env`)

- `DATABASE_URL` (default in `.env.example`):
  `postgresql+psycopg2://postgres:postgres@localhost:5432/investment_tracker`

### Frontend (`frontend/.env`)

- `VITE_API_URL` (default in `.env.example`):
  `http://localhost:8000`

---

## API endpoints

- `POST /portfolios`
- `GET /portfolios`
- `POST /assets`
- `GET /assets`
- `POST /transactions`
- `GET /transactions?portfolio_id=<id>`
- `GET /portfolios/{id}/positions`
- `GET /portfolios/{id}/export.csv`

---

## Notes

- Auth intentionally skipped for single-user MVP.
- Latest price is sourced from `prices` table; if absent, `last_price` is `null`.
