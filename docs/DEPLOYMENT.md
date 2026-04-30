# AutoRPA Studio - Production Deployment Guide

This document covers production deployment with reverse proxy, SSL/TLS, monitoring, rate limiting, and automated backups.

---

## Stack Overview

The production stack (`docker-compose.prod.yml`) adds:

| Service | Purpose | Port (internal) |
|---|---|---|
| **nginx** | Reverse proxy, SSL/TLS termination, rate limiting | 80, 443 |
| **prometheus** | Metrics scraping & storage | 9090 |
| **grafana** | Metrics visualization | 3000 |
| **postgres-backup** | Daily PostgreSQL dumps with retention | — |

The `backend` and `frontend` services no longer expose ports directly — all traffic flows through Nginx.

---

## 1. Initial Setup

### 1.1. Configure environment

```bash
cp .env.production.example .env.production
# Edit .env.production with strong secrets:
#   python -c "import secrets; print(secrets.token_urlsafe(48))"
```

### 1.2. Generate SSL certificates

For development/staging — self-signed:

```bash
mkdir -p infra/nginx/certs
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout infra/nginx/certs/server.key \
  -out infra/nginx/certs/server.crt \
  -subj "/CN=autorpa.yourdomain.com"
```

For production — Let's Encrypt:

```bash
docker run --rm -v "$(pwd)/certbot:/etc/letsencrypt" certbot/certbot certonly \
  --standalone -d autorpa.yourdomain.com \
  --email admin@yourdomain.com --agree-tos --non-interactive
cp certbot/live/autorpa.yourdomain.com/fullchain.pem infra/nginx/certs/server.crt
cp certbot/live/autorpa.yourdomain.com/privkey.pem  infra/nginx/certs/server.key
```

### 1.3. Update nginx server_name

Edit `infra/nginx/conf.d/autorpa.conf` — replace `_` (catch-all) with your real domain in both `server_name` directives.

---

## 2. Deploy

```bash
docker compose --env-file .env.production \
  -f docker-compose.yml \
  -f docker-compose.prod.yml \
  up -d --build
```

Verify:

```bash
docker compose ps
curl -k https://autorpa.yourdomain.com/health         # Nginx health
curl -k https://autorpa.yourdomain.com/api/health     # Backend health
curl -k https://autorpa.yourdomain.com/api/metrics/prometheus  # Prometheus metrics
```

---

## 3. Monitoring

### 3.1. Access Grafana

Browse to `https://autorpa.yourdomain.com/grafana/`

Default login:
- User: `admin`
- Password: `${GRAFANA_ADMIN_PASSWORD}` from `.env.production`

The Prometheus datasource is pre-provisioned. Add your own dashboards in `infra/grafana/provisioning/dashboards/`.

### 3.2. Available metrics

The backend exposes Prometheus-format metrics at `/metrics/prometheus`:

- `autorpa_uptime_seconds` — application uptime
- `autorpa_requests_total` — total HTTP requests
- `autorpa_requests_by_status{class="2xx|4xx|5xx"}` — request breakdown
- `autorpa_response_time_avg_ms` — avg response time

---

## 4. Backups

The `postgres-backup` service runs daily backups with this retention:

- Daily: 7 days
- Weekly: 4 weeks
- Monthly: 6 months

Backups are stored in the `autorpa-postgres-backups` Docker volume.

### Manual backup

```bash
docker exec autorpa-postgres-backup /backup.sh
```

### Restore

```bash
# Find the backup file
docker exec autorpa-postgres-backup ls -la /backups/daily

# Restore
docker exec -i autorpa-postgres psql -U autorpa autorpa_db \
  < <(docker exec autorpa-postgres-backup zcat /backups/daily/autorpa_db-YYYY-MM-DD.sql.gz)
```

### Off-site backups

The Docker volume `autorpa-postgres-backups` should be synced to off-site storage (S3, B2, etc.). Example with AWS CLI in cron:

```bash
0 3 * * * aws s3 sync /var/lib/docker/volumes/autorpa-postgres-backups/_data/ s3://your-bucket/autorpa-backups/
```

---

## 5. Rate Limiting

Two layers of rate limiting are enforced:

### Application-level (FastAPI middleware)
- `/auth/login`, `/auth/register`, `/auth/refresh`: **10 req/min** per IP
- All other endpoints: **60 req/min** per IP

Returns `429 Too Many Requests` with `Retry-After` header.

### Nginx-level
- Auth: 10 req/min, burst 5
- API: 60 req/min, burst 20
- General: 120 req/min, burst 50

---

## 6. Security Headers

Nginx automatically sets:

- `Strict-Transport-Security: max-age=31536000; includeSubDomains`
- `X-Frame-Options: DENY`
- `X-Content-Type-Options: nosniff`
- `X-XSS-Protection: 1; mode=block`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy: geolocation=(), microphone=(), camera=()`

---

## 7. Secrets Management

### GitHub Actions

Store secrets in GitHub repository settings → Secrets and variables → Actions:

```yaml
# .github/workflows/deploy.yml example
env:
  POSTGRES_PASSWORD: ${{ secrets.POSTGRES_PASSWORD }}
  JWT_SECRET: ${{ secrets.JWT_SECRET }}
  REDIS_PASSWORD: ${{ secrets.REDIS_PASSWORD }}
  GRAFANA_ADMIN_PASSWORD: ${{ secrets.GRAFANA_ADMIN_PASSWORD }}
  LLM_API_KEY: ${{ secrets.LLM_API_KEY }}
```

### HashiCorp Vault (advanced)

For multi-environment deployments, integrate with Vault using the [vault-agent](https://developer.hashicorp.com/vault/docs/agent-and-proxy/agent) sidecar pattern.

---

## 8. Troubleshooting

### Logs

```bash
docker compose logs -f nginx
docker compose logs -f backend
docker compose logs -f prometheus
```

### Reload Nginx config without downtime

```bash
docker exec autorpa-nginx nginx -t   # Validate config
docker exec autorpa-nginx nginx -s reload
```

### Reload Prometheus config

```bash
curl -X POST http://prometheus:9090/-/reload
```

---

## 9. Automated CI/CD Deployment (GitHub Actions)

The workflow `.github/workflows/deploy.yml` builds, scans, and deploys Docker images automatically on every push to `main`/`master` and on semver tags (`v*.*.*`).

### Pipeline stages

1. **build-backend** — builds backend image, pushes to `ghcr.io/<owner>/autorpa-backend`
2. **build-frontend** — builds frontend image, pushes to `ghcr.io/<owner>/autorpa-frontend`
3. **scan-images** — Trivy scan for CRITICAL/HIGH vulnerabilities, results uploaded to GitHub Security tab
4. **deploy** — SSH into production server, pulls new images, restarts services with zero-downtime, runs health checks

### Required GitHub repository secrets

| Secret | Description |
|---|---|
| `DEPLOY_SSH_HOST` | Production server hostname or IP |
| `DEPLOY_SSH_USER` | SSH user with docker permissions |
| `DEPLOY_SSH_KEY` | Private SSH key (contents, not path) |
| `DEPLOY_PATH` | Path to AutoRPA repo on the server (e.g., `/opt/autorpa`) |

If these secrets are not configured, the deploy step is **skipped gracefully** (build & scan still run).

### Image tags

- `latest` — only on default branch pushes
- `sha-<short>` — for every build (used by deploy)
- `v1.2.3`, `1.2`, `1` — on semver tags

### Manual trigger

Go to **Actions → Docker Build & Publish → Run workflow** and set `deploy` to `true` to force a deploy.

### First-time server setup

On the production server:

```bash
# Install Docker + Compose
curl -fsSL https://get.docker.com | sh

# Clone repo to DEPLOY_PATH
git clone https://github.com/<owner>/autorpa-studio.git /opt/autorpa
cd /opt/autorpa

# Create .env.production from template (see section 1.1)
cp .env.production.example .env.production
nano .env.production

# Generate SSL certs (section 1.2)
# ...

# Initial deploy
docker compose --env-file .env.production \
  -f docker-compose.yml -f docker-compose.prod.yml up -d
```

After this, every push to main triggers automatic redeployment.

---

## 10. Checklist before going live

- [ ] All secrets in `.env.production` are unique and strong
- [ ] SSL certificates from a trusted CA (Let's Encrypt or commercial)
- [ ] `server_name` in `infra/nginx/conf.d/autorpa.conf` matches your domain
- [ ] DNS A/AAAA records point to your server
- [ ] Firewall: only ports 80/443 exposed publicly
- [ ] Postgres and Redis are NOT exposed externally (no `ports:` in prod compose)
- [ ] Off-site backup sync configured
- [ ] Monitoring alerts configured in Grafana
- [ ] Default Grafana admin password changed
- [ ] CSP / advanced security headers reviewed for your use case
