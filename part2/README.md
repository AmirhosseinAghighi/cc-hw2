# Lab queue

Run the supplied tests from this directory with Python 3.12:

```sh
python -m pip install -r requirements-dev.txt
pytest
```

Copy `.env.example` to `.env` and set `APP_PORT` if needed.

```sh
cp -n .env.example .env
docker compose up -d --build --scale app=3
docker compose ps
curl -fsS http://localhost:8000/health
```

Import `postman/lab-queue.postman_collection.json` to try the three routes.
Set the collection's `baseUrl` to match `APP_PORT`.

The single-container layout is in commit `ea3e659`. The unlocked proxy
layout is in `63b58d8`. Run these from a dedicated, initially empty
Compose project because the checks consume the queue.

```sh
python tools/concurrent_join.py --url http://localhost:8000 --drain
python tools/concurrent_join.py --url http://localhost:8000 --parallel-drain
docker compose logs proxy
```

The proxy logs the upstream address for each request. The named volume
survives `docker compose down`. Keep the lock file in that volume while
any replica is running.
