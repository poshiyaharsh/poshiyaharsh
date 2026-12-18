# HARSH.DEV — Maintenance Guide

## 1. Local Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements\dev.txt
```

## 2. Common Commands
- **Full build (fetch live GitHub data + regenerate all SVGs & README):**
  ```powershell
  .\.venv\Scripts\python.exe scripts\build_profile.py --all
  ```
- **Offline / cached build:**
  ```powershell
  .\.venv\Scripts\python.exe scripts\build_profile.py --all --skip-fetch
  ```
- **Static or dynamic only:**
  ```powershell
  .\.venv\Scripts\python.exe scripts\build_profile.py --static
  .\.venv\Scripts\python.exe scripts\build_profile.py --dynamic
  ```
- **Validate SVGs, README, and tests:**
  ```powershell
  .\.venv\Scripts\python.exe scripts\validate_profile.py
  .\.venv\Scripts\pytest.exe -v
  ```

## 3. Updating Content
- **Bio / Tagline / Links / Focus:** Edit `config/profile.json`, then run `--static`.
- **Skills:** Edit `config/skills.json`, then run `--static`.
- **Featured Projects:** Edit `config/projects.json`, then run `--dynamic --skip-fetch`.
- **Achievements:** Edit `config/achievements.json`, then run `--static`.
- **Colors / Theme:** Edit `config/theme.json`, then run `--all --skip-fetch`.

## 4. Adding Your ASCII Portrait (When Ready)
Keep your original photo in `private/` (gitignored):
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements\portrait.txt
.\.venv\Scripts\python.exe scripts\prepare_portrait.py private\my-photo.jpg --cols 100
.\.venv\Scripts\python.exe scripts\generate_ascii.py private\source-prepped.png
.\.venv\Scripts\python.exe scripts\build_profile.py --static
```

## 5. Rollback to Previous README
Your original `README.md` is preserved in git history on `main`. To restore:
```powershell
git checkout main -- README.md
```
