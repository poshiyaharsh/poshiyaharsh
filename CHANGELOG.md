# Changelog

## [1.0.0] - 2026-12-18
### Added
- Graphite Terminal (`HARSH.DEV V1.0`) Dark & Light SVG design system (`config/theme.json`, `docs/DESIGN_SYSTEM.md`).
- Modular Python SVG generators (`header`, `contributions`, `identity`, `tech-stack`, `projects`, `achievements`, `footer`) with static fallbacks and `prefers-reduced-motion` support.
- Resilient public GitHub contribution scraper (`scripts/fetch_contributions.py`) and repository metadata sync (`scripts/fetch_repositories.py`) with atomic writes.
- Photo-to-ASCII portrait pipeline (`scripts/prepare_portrait.py`, `scripts/generate_ascii.py`) ready for local photo input.
- Unified build & validation CLIs (`scripts/build_profile.py`, `scripts/validate_profile.py`).
- GitHub Actions workflows for daily sync (`06:17 UTC`) and read-only PR/push validation.
- Automated `pytest` suite (`tests/`).
