# Changelog

All notable changes to `sentinelforge` are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
### Security
- The API container now installs fastapi 0.115.5. `services/api/requirements.txt` still pinned 0.110.0, so the earlier fix in `pyproject.toml` never reached the image.
- python-multipart 0.0.31.
- Removed python-jose and ecdsa. Nothing used them, and both have security flaws that no release fixes (CVE-2026-85394 and CVE-2024-23342).
- The README now warns that the API has no authentication and must stay off every network.
- Compose publishes every port except Traefik's 80 and 443 on `127.0.0.1` only. The API and Prometheus no longer have a Traefik route, because neither has a login.

### Fixed
- `OTEL_ENABLED=true` now traces requests, database queries and Redis commands. Setup failed before, and the API carried on with only a warning. Telemetry stays off by default.

## [0.1.0] — 2026-03-07
### Added
- Initial SentinelForge architecture and core project structure
- Comprehensive documentation (architecture, threat model, observability design)
- Docker Compose infrastructure stack with PostgreSQL, MinIO, and observability components
- FastAPI service scaffold with health checks and telemetry configuration
- Observability configurations (Prometheus, Loki, Tempo, Grafana)
- Cerbos policy examples for tool access control
- Security research documentation and governance policies
- Database connection handling for asyncpg
- Application health checks and readiness probes

### Changed
- Telemetry configuration adjusted to be opt-in by default
- Database connection handling improved for asyncpg compatibility

[Unreleased]: https://github.com/zebadee2kk/sentinelforge/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/zebadee2kk/sentinelforge/releases/tag/v0.1.0
