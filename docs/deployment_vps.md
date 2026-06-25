# VPS Deployment

## Production compose

1. Copy `.env.production.example` to `.env.production`.
2. Set `TEXT2SQL_API_TOKEN`, `TEXT2SQL_ALLOWED_ORIGINS`, and `TEXT2SQL_LLAMA_BASE_URL`.
3. Validate production readiness:

```bash
make prod-check
```

4. Start:

```bash
docker compose -f docker-compose.prod.yml --env-file .env.production up -d --build
```

5. Check health:

```bash
curl -H "x-api-token: $TEXT2SQL_API_TOKEN" https://your-api.example.com/api/v1/health/deep
```

## Tailscale llama.cpp

Install Tailscale on the VPS and join the same tailnet as the workstation running llama.cpp.

Use MagicDNS:

```bash
TEXT2SQL_LLAMA_BASE_URL=http://justin-computer:8080/v1
```

If Docker containers cannot resolve MagicDNS, use the current Tailscale IP:

```bash
TEXT2SQL_LLAMA_BASE_URL=http://100.111.87.28:8080/v1
```

## Security

- Set `TEXT2SQL_API_TOKEN` in production.
- Set `TEXT2SQL_ALLOWED_ORIGINS` to the frontend origin.
- Persist `/app/data` via Docker volume.
- Keep llama.cpp private behind Tailscale; do not expose it directly to the public internet.

## Demo seed

Run this after deployment or locally to create a stable demo dataset:

```bash
make demo-data
```

It creates sample data, mock baseline runs, retrieval ablation runs, a regression suite, and a report. If llama.cpp is reachable, it also creates a llama.cpp baseline run.
