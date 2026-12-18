# Changelog

## [4.0.0] - 2026-12-18
### Added
- **V2.0:** Geometric `HP` developer monogram (`svg_utils.monogram_mark`), 100-col HD ASCII portrait upgrade, 12-month contribution bar sparkline in `contributions.svg`, and live public development activity feed (`fetch_activity.py`, `generate_activity.py`).
- **V3.0:** Layered technology ecosystem diagram (`generate_ecosystem.py`), featured project architecture flows (`generate_project_architectures.py`), AI & Agentic AI specialization showcase (`generate_ai_showcase.py`), and public GitHub releases fetcher (`fetch_releases.py`).
- **V4.0:** Factual annual GitHub activity report (`generate_annual_report.py`), automated profile health checks (`health_check.py`), WCAG 2.1 contrast validation in `validate_profile.py`, and Portfolio & Resume integration.

## [1.0.0] - 2026-12-18
### Added
- Graphite Terminal (`HARSH.DEV V1.0`) Dark & Light SVG design system (`config/theme.json`, `docs/DESIGN_SYSTEM.md`).
- Modular Python SVG generators (`header`, `contributions`, `identity`, `tech-stack`, `projects`, `achievements`, `footer`) with static fallbacks and `prefers-reduced-motion` support.
- Resilient public GitHub contribution scraper (`scripts/fetch_contributions.py`) and repository metadata sync (`scripts/fetch_repositories.py`) with atomic writes.
- Photo-to-ASCII portrait pipeline (`scripts/prepare_portrait.py`, `scripts/generate_ascii.py`) ready for local photo input.
- Unified build & validation CLIs (`scripts/build_profile.py`, `scripts/validate_profile.py`).
- GitHub Actions workflows for daily sync (`06:17 UTC`) and read-only PR/push validation.
- Automated `pytest` suite (`tests/`).
