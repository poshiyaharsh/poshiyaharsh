# HARSH.DEV — Test & Validation Report (`V1.0.0`)

Executed: 2026-12-18 on branch `feature/premium-developer-profile`

## 1. Automated Test Suite (`pytest -v`)
- **Result:** **9 passed in 1.06s** (0 failed, 0 skipped)
- `tests/test_configuration.py` — config JSON schemas, privacy guardrails (`examveriq`, `examai`, `nexora`, `junagadh` absent), workflow YAML validity (`3/3` passed)
- `tests/test_contributions.py` — HTML parsing, streak calculation, yesterday-anchor streak rule, missing-tooltip non-fabrication (`3/3` passed)
- `tests/test_repository_data.py` — public repo normalization and private repo filtering (`1/1` passed)
- `tests/test_svg_generation.py` — Dark/Light/Static XML validity, SVG security, dynamic calendar grid (`2/2` passed)

## 2. Profile & SVG Validation (`scripts/validate_profile.py`)
- **SVGs Validated:** 36 files (dark, light, static fallbacks, and 12 project cards)
- **Total Loaded Assets (Dark or Light):** `165.2 KB` (Target: `< 1024 KB`)
- **Largest Single SVG:** `49.5 KB` (Target: `< 200 KB`)
- **Security & Compatibility:** Zero `<script>`, zero `on*` handlers, zero external URLs inside SVGs, all `README.md` relative `./assets/...` paths verified.

## 3. Live Data Sync Verification
- **Contributions (`poshiyaharsh`):** `377` total contributions, `46` active days, `0d` current streak, `7d` longest streak, busiest day `2026-11-26` (`46` contributions), `counts_complete=True`.
- **Repositories:** Synced public repository metadata to `data/repositories.json`.

## 4. Known Limitations / Pending Items
- **ASCII Portrait:** Paused pending user-provided local photograph (`identity.svg` currently displays the clean `HARSH` terminal monogram).
- **Browser Screenshot Previews:** Headless browser PNG screenshots (`previews/*.png`) were not captured in this pass; SVGs are directly inspectable locally.
