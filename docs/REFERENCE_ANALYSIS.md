# Reference Repository Analysis

Reference: `https://github.com/AVIVASHISHTA29/AVIVASHISHTA29`  
Inspected: 2026-12-18 (read-only via GitHub REST API & raw README)

## 1. Architecture Observed
- **Repository Structure:**
  - `.github/workflows/update-profile-art.yml` — daily automated SVG refresh
  - `scripts/` — modular Python generators (`fetch_contributions.py`, `prep_photo.py`, `make_ascii_svg.py`, `render_heatmap_svg.py`, `render_stats_svg.py`, `generate_streak_svg.py`, `render_readme_cards.py`, `contrib.json`)
  - `cards/` — themed SVG cards rendered into `README.md`
  - `data/`, `fonts/`, `source-photo.png`, `source-prepped.png`
- **README Pattern:**
  - Uses `<div align="center">` with zero blank lines between adjacent inline `<img>` cards so GitHub renders multi-column rows cleanly.
  - Uses `<picture><source media="(prefers-color-scheme: dark)" srcset="..." /><img src="..." /></picture>` for native GitHub Dark/Light mode switching.

## 2. Strengths
- Zero reliance on fragile third-party stats servers (`github-readme-stats`, `streak-stats`, `skillicons`).
- Native SVG SMIL/CSS animations that work inside GitHub's sanitized `<img>` proxy (`camo.githubusercontent.com`).
- Clean separation between data fetching (`fetch_contributions.py`) and SVG rendering.

## 3. Limitations & Risks to Avoid
- **Source Photo Exposure:** The reference repo commits `source-photo.png` and `source-prepped.png` publicly. **Our rule:** Keep original photographs outside the tracked repository via `.gitignore`.
- **License:** The reference repository has **no open-source license** (`license: null`). **Our rule:** Do not copy any code, assets, or branding; implement 100% original Python generators and SVG templates.
- **No Automated Validation/Tests:** No visible `tests/` directory or SVG security/XML validation step in the reference. **Our rule:** Include `pytest` suites and `validate_profile.py` in CI.
- **Mobile Multi-Column Tightness:** 3-column `33.333%` image rows can become cramped on 320px–390px screens. **Our rule:** Design 900px-wide full-width cards (or 2-column max where readable) and test at 320px/375px/390px.
