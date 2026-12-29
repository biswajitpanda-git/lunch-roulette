# Lunch Roulette

A multi-phase distributed voting API built with [FastAPI](https://fastapi.tiangolo.com/), [PostgreSQL](https://www.postgresql.org/), [Redis](https://redis.io/), and [Nginx](https://nginx.org/) in [Docker Compose](https://docs.docker.com/compose/).

## Current Status

- **Phase 1 (Complete & Pushed):** Baseline FastAPI voting service, PostgreSQL schema (`rounds`, `votes`), idempotent upsert voting, and Git/GitHub push.
- **Phase 2 (In Progress / Verifying):** Multi-replica stateless API (`api1`, `api2`, `api3`) behind an Nginx reverse proxy/load balancer with Redis-backed sessions (`session:<id>`).
