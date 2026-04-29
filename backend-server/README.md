# playto_backend (Payout Engine Backend)

Production-grade Django backend for a fintech payout engine.

## Stack

- Python 3.12
- Django + Django REST Framework
- PostgreSQL
- Redis
- Celery (worker + beat)
- django-cors-headers

## Features

- Merchant, BankAccount, LedgerEntry, Payout, IdempotencyKey models
- Atomic payout creation with merchant row-lock (`select_for_update`) for race-safe balance checks
- Idempotency-Key replay for 24h (same merchant + same key returns exact stored response)
- Ledger-driven balances in paise integers only
- Payout lifecycle processing in Celery (`pending -> processing -> completed/failed`)
- Retry with exponential backoff for stuck processing payouts
- Dashboard and payout history APIs
- Seed command for local data bootstrap

## API Endpoints

- `POST /api/v1/payouts/`
- `GET /api/v1/dashboard/<merchant_id>/`
- `GET /api/v1/payouts/history/<merchant_id>/`

## 1) Local Development Setup (without Docker)

### Prerequisites

- Python 3.12
- PostgreSQL (running)
- Redis (running)

### Steps

1. Create and activate virtual environment:

```bash
python3.12 -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create env file:

```bash
cp .env.example .env
```

4. Update DB creds in `.env` for your local Postgres.

5. Run migrations:

```bash
python manage.py migrate
```

6. Seed sample data:

```bash
python manage.py seed_data
```

7. Run Django API:

```bash
python manage.py runserver 0.0.0.0:8000
```

8. Run Celery worker in a second terminal:

```bash
celery -A playto_backend worker --loglevel=INFO
```

9. Run Celery beat in a third terminal:

```bash
celery -A playto_backend beat --loglevel=INFO --schedule /tmp/celerybeat-schedule
```

## 2) Docker Setup (recommended)

### Prerequisites

- Docker Engine
- Docker Compose v2 (`docker compose`)

### Steps

1. Copy env file:

```bash
cp .env.example .env
```

2. Start full stack:

```bash
docker compose up --build
```

3. Seed data (once containers are up):

```bash
docker compose exec backend python manage.py seed_data
```

4. API base URL:

- `http://localhost:8000/api/v1/`

### Stop stack

```bash
docker compose down
```

### Stop stack and remove volumes

```bash
docker compose down -v
```

## Run Tests

```bash
python manage.py test payouts -v 2
```

Note: The DB-lock concurrency test is skipped on SQLite because `select_for_update` lock semantics are Postgres-specific.

## Important Environment Variables

See `.env.example` for complete list.

Critical variables:

- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`
- `REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`
- `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`
- `PAYOUT_POLL_INTERVAL_SECONDS`

## Celery Processing

`process_pending_payouts` is auto-scheduled by Celery beat and handles:

- `pending -> processing`
- 70% simulated `completed` (creates `debit` ledger entry)
- 20% simulated `failed` (creates `release` ledger entry)
- 10% simulated stuck `processing` then retry/timeout logic

## Data Integrity Notes

- Monetary fields are paise integers (`BigIntegerField`) only.
- Payout creation and hold entry are in a single DB transaction.
- Merchant row lock prevents double-spend under concurrent payout requests.
- Illegal payout status transitions are rejected by state machine logic.
