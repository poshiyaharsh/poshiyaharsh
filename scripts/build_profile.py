"""Unified build CLI for HARSH.DEV GitHub developer profile."""

from __future__ import annotations

import argparse
from pathlib import Path

from fetch_activity import sync_activity
from fetch_contributions import sync_contributions
from fetch_releases import sync_releases
from fetch_repositories import sync_repositories
from generate_achievements import build_achievements
from generate_activity import build_activity
from generate_ai_showcase import build_ai_showcase
from generate_annual_report import build_annual_report
from generate_ecosystem import build_ecosystem
from generate_footer import build_footer
from generate_header import build_header
from generate_identity import build_identity
from generate_project_architectures import build_project_architectures
from generate_project_cards import build_project_cards
from generate_tech_stack import build_tech_stack
from render_heatmap import build_heatmap
from svg_utils import CONFIG_DIR, DATA_DIR, ROOT_DIR, atomic_write_text, load_json


def _picture_block(dark_rel: str, light_rel: str, alt: str, width: str = "100%") -> str:
    return (
        f'<picture>'
        f'<source media="(prefers-color-scheme: dark)" srcset="{dark_rel}" />'
        f'<img src="{light_rel}" width="{width}" alt="{alt}" />'
        f'</picture>'
    )


def render_readme_markdown() -> str:
    """Render GitHub-compatible README.md with <picture> dark/light SVGs and accessible text."""
    profile = load_json(CONFIG_DIR / "profile.json")
    projects = load_json(CONFIG_DIR / "projects.json")["featured"]
    links = profile["links"]

    # Build 2-column project rows cleanly without blank lines inside <div align="center">
    project_rows: list[str] = []
    for i in range(0, len(projects), 2):
        pair = projects[i : i + 2]
        row_items: list[str] = []
        for proj in pair:
            slug = proj["slug"]
            pic = _picture_block(
                f"./assets/projects/{slug}-dark.svg",
                f"./assets/projects/{slug}-light.svg",
                f"{proj['title']} — {proj['description']}",
                width="49%",
            )
            row_items.append(f'<a href="{proj["repo_url"]}">{pic}</a>')
        project_rows.append(" ".join(row_items))

    projects_html = "<br />\n  ".join(project_rows)

    currently_bullets = "\n".join(f"- {item}" for item in profile["currently_building"])
    project_text_list = "\n".join(
        f"- **[{p['title']}]({p['repo_url']})** ({', '.join(p['tech'])}) — {p['description']}"
        + (f" · [Live Demo]({p['live_url']})" if p.get("live_url") else "")
        for p in projects
    )

    return f"""<div align="center">
  {_picture_block("./assets/generated/dark/header.svg", "./assets/generated/light/header.svg", f"{profile['display_name']} — {profile['role']}. {profile['tagline']}")}
</div>

---

### `{profile['prompt']} ./activity --last-year`

<div align="center">
  {_picture_block("./assets/generated/dark/contributions.svg", "./assets/generated/light/contributions.svg", f"{profile['display_name']} GitHub contribution heatmap and streak metrics")}
</div>

---

### `{profile['prompt']} whoami`

<div align="center">
  {_picture_block("./assets/generated/dark/identity.svg", "./assets/generated/light/identity.svg", f"Developer identity panel for {profile['display_name']}")}
</div>

> **{profile['display_name']}** — {profile['role']} ({profile['education']}). {profile['tagline']} {profile['availability_detail']}.

---

### `{profile['prompt']} cat ./tech-stack`

<div align="center">
  {_picture_block("./assets/generated/dark/tech-stack.svg", "./assets/generated/light/tech-stack.svg", "Technology architecture across Frontend, Backend, Databases, AI and Data, Developer Tools, and Infrastructure")}
</div>

<details>
<summary>View layered ecosystem &amp; AI specialization</summary>

<div align="center">
  {_picture_block("./assets/generated/dark/ecosystem.svg", "./assets/generated/light/ecosystem.svg", "Layered technology ecosystem architecture")}
  <br />
  {_picture_block("./assets/generated/dark/ai-showcase.svg", "./assets/generated/light/ai-showcase.svg", "AI and Agentic AI specialization showcase")}
</div>

</details>

---

### `{profile['prompt']} ls -la ./projects`

<div align="center">
  {projects_html}
</div>

<details>
<summary>View project architecture flows &amp; text index</summary>

<div align="center">
  {_picture_block("./assets/generated/dark/project-arch.svg", "./assets/generated/light/project-arch.svg", "Architecture flow diagrams for KRISHISETU-AI, Clutch, and Hackathon Idea Agent")}
</div>

{project_text_list}

</details>

---

### `{profile['prompt']} tail -n 6 ./public-activity.log`

<div align="center">
  {_picture_block("./assets/generated/dark/recent-activity.svg", "./assets/generated/light/recent-activity.svg", "Recent public GitHub development activity")}
</div>

<details>
<summary>View annual GitHub activity report</summary>

<div align="center">
  {_picture_block("./assets/generated/dark/annual-report.svg", "./assets/generated/light/annual-report.svg", "Annual GitHub activity report")}
</div>

</details>

---

### `{profile['prompt']} cat ./achievements.log`

<div align="center">
  {_picture_block("./assets/generated/dark/achievements.svg", "./assets/generated/light/achievements.svg", "Developer achievement timeline including Cybershadez 2026 2nd Prize, MCA, BCA, internships, and certifications")}
</div>

---

### `{profile['prompt']} cat ./currently-building`

{currently_bullets}

---

### `{profile['prompt']} ./connect`

- **Portfolio & Resume:** [{links['portfolio'].replace('https://', '')}]({links['portfolio']})
- **GitHub:** [github.com/{profile['username']}]({links['github']})
- **LinkedIn:** [linkedin.com/in/harshposhiya]({links['linkedin']})
- **Behance:** [behance.net/harshposhiya]({links['behance']})
- **Email:** [{links['email']}](mailto:{links['email']})

---

<div align="center">
  {_picture_block("./assets/generated/dark/footer.svg", "./assets/generated/light/footer.svg", "Build. Learn. Innovate. Repeat.")}
</div>
"""


def build(
    mode: str = "all",
    themes: list[str] | None = None,
    skip_fetch: bool = False,
    update_readme: bool = True,
) -> list[Path]:
    """Run static and/or dynamic profile asset generation."""
    selected_themes = themes or ["dark", "light"]
    written: list[Path] = []

    if mode in ("all", "dynamic"):
        if not skip_fetch:
            try:
                sync_contributions()
            except Exception as exc:
                if not (DATA_DIR / "contributions.json").exists():
                    raise
                print(f"Warning: contribution fetch failed, preserving last-known-good data: {exc}")
            try:
                sync_repositories()
            except Exception as exc:
                if not (DATA_DIR / "repositories.json").exists():
                    raise
                print(f"Warning: repository fetch failed, preserving last-known-good data: {exc}")
            try:
                sync_activity()
            except Exception as exc:
                print(f"Warning: activity fetch failed, preserving cached data: {exc}")
            try:
                sync_releases()
            except Exception as exc:
                print(f"Warning: releases fetch failed, skipping: {exc}")

        if (DATA_DIR / "contributions.json").exists():
            written.extend(build_heatmap(themes=selected_themes, include_static=True))
            written.extend(build_annual_report(themes=selected_themes, include_static=True))
        written.extend(build_activity(themes=selected_themes, include_static=True))
        written.extend(build_project_cards(themes=selected_themes))

    if mode in ("all", "static"):
        written.extend(build_header(themes=selected_themes, include_static=True))
        written.extend(build_identity(themes=selected_themes, include_static=True))
        written.extend(build_tech_stack(themes=selected_themes, include_static=True))
        written.extend(build_ecosystem(themes=selected_themes, include_static=True))
        written.extend(build_ai_showcase(themes=selected_themes, include_static=True))
        written.extend(build_project_architectures(themes=selected_themes, include_static=True))
        written.extend(build_achievements(themes=selected_themes, include_static=True))
        written.extend(build_footer(themes=selected_themes, include_static=True))

    if update_readme:
        readme_path = ROOT_DIR / "README.md"
        atomic_write_text(readme_path, render_readme_markdown())
        written.append(readme_path)

    return written


def main() -> int:
    parser = argparse.ArgumentParser(description="Build HARSH.DEV GitHub developer profile assets.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--all", action="store_true", help="Build both static and dynamic assets (default)")
    group.add_argument("--static", action="store_true", help="Build static SVG assets only")
    group.add_argument("--dynamic", action="store_true", help="Fetch data and build dynamic SVG assets")
    parser.add_argument("--theme", choices=["dark", "light", "both"], default="both")
    parser.add_argument("--skip-fetch", action="store_true", help="Use cached data/*.json without network requests")
    parser.add_argument("--no-readme", action="store_true", help="Skip regenerating README.md")
    args = parser.parse_args()

    mode = "static" if args.static else ("dynamic" if args.dynamic else "all")
    themes = ["dark", "light"] if args.theme == "both" else [args.theme]
    files = build(mode=mode, themes=themes, skip_fetch=args.skip_fetch, update_readme=not args.no_readme)
    print(f"Built {len(files)} files (mode={mode}, themes={','.join(themes)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
