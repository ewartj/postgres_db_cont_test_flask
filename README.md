# Flask + Postgres 17 Connection Test

A minimal Flask app for testing connectivity to a Postgres 17 database running in Docker/Podman.

## Endpoints

- `GET /health` — returns `{"status": "ok"}`
- `GET /db` — attempts a connection and returns the Postgres version

## Environment Variables

| Variable | Description |
|---|---|
| `PGHOST` | Postgres hostname (use service name in compose, e.g. `db`) |
| `PGPORT` | Postgres port (default `5432`) |
| `PGDATABASE` | Database name |
| `PGUSER` | Postgres user |
| `PGPASSWORD` | Postgres password |

---

## Option 1: Docker Compose

```bash
docker compose up --build
# or
podman compose up --build
```

---

## Option 2: Manual docker run

### 1. Create the network

```bash
docker network create backend
```

### 2. Start Postgres

```bash
docker run -d \
  --name db \
  --network backend \
  -e POSTGRES_USER=flaskuser \
  -e POSTGRES_PASSWORD=flaskpass \
  -e POSTGRES_DB=flaskdb \
  postgres:17
```

### 3. Wait until Postgres is ready

```bash
until docker exec db pg_isready -U flaskuser; do sleep 2; done
```

### 4. Run Flask

```bash
docker run -d \
  --name flask \
  --network backend \
  -p 5000:5000 \
  -e PGHOST=db \
  -e PGPORT=5432 \
  -e PGUSER=flaskuser \
  -e PGPASSWORD=flaskpass \
  -e PGDATABASE=flaskdb \
  -v $(pwd):/app \
  -w /app \
  python:3.12-slim \
  sh -c "pip install -q flask psycopg2-binary && python app.py"
```

### 5. Test

```bash
curl http://localhost:5000/health
curl http://localhost:5000/db
```

### 6. Clean up

```bash
docker stop flask db && docker rm flask db && docker network rm backend
```
