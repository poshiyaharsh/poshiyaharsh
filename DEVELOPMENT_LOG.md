# HARSH.DEV — Development Log

## 2026-12-18
- **Phase 00–01:** Completed read-only audit of `poshiyaharsh/poshiyaharsh`, `AVIVASHISHTA29/AVIVASHISHTA29`, and local workspace. Created `feature/premium-developer-profile` branch so `main` remains untouched.
- **Phase 02:** Designed Dark/Light Graphite Terminal tokens and 3 header concepts; user approved Concept A and confirmed `https://harshposhiya.tech`.
- **Phase 03–10:** Implemented `config/*.json`, `scripts/svg_utils.py`, data fetchers (`fetch_contributions.py`, `fetch_repositories.py`), SVG generators (`header`, `contributions`, `identity`, `tech-stack`, `projects`, `achievements`, `footer`), portrait pipeline (`prepare_portrait.py`, `generate_ascii.py`), `build_profile.py`, `validate_profile.py`, and `.github/workflows/{update-profile,validate-profile}.yml`.
- **Phase 11–13:** Fixed `validate_profile.py` & `test_svg_generation.py` to exclude standard `xmlns="http://www.w3.org/2000/svg"` from external URL checks. Ran `build_profile.py --all`, `validate_profile.py` (36 SVGs passed), and `pytest -v` (9/9 passed).
