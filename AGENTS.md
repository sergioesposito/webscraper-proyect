## Stack
- Python 3.12
- PostgreSQL 15 (via Docker)
- Docker + docker-compose for the full environment

## Main commands
- `docker compose up -d` — start environment
- `docker compose logs -f scraper` — follow logs
- `docker compose down` — stop environment

## Conventions
- Environment variables in .env (never hardcode credentials)
- Always use context managers for database connections
- Keep error handling explicit

## YAML rules
- When modifying docker-compose.yml always rewrite the entire file, never partial edits
- Validate indentation carefully — YAML is whitespace sensitive
- After any change to docker-compose.yml show the full file content for review before applying
