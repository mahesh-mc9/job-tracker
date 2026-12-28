# MC Scout releases

## v1.1.0 · Search profiles

- Import a Classic search without editing JSON. Preview its main and wide keywords and locations before creating a separate workspace.
- Remove the five-keyword and five-location caps from dashboard searches.
- Keep jobs, notes, alerts and schedules separate. Imported workspaces start with automatic refresh and Telegram off.
- Follow LinkedIn search progress and stop long searches while retaining partial results.

[Profile import guide](docs/SCOUT.md#import-a-classic-search) · [Release downloads](https://github.com/mahesh-mc9/job-tracker/releases/tag/v1.1.0)

## v1.0.1 · Setup and delivery fixes

- Confirm the Telegram destination before enabling alerts. Enter a numeric ID when no recent chat appears.
- Keep Telegram credentials separate from job backups and automatically migrate older workspaces. Existing backups are unchanged.
- Show recovery steps for expired links and interrupted searches. Warn Windows users when the installer detects a running copy.
- Add Docker health checks and a private launch command. New Docker sessions no longer print keys in container logs.
- Exercise Docker volume persistence, session rotation and simulated Telegram uploads in automated checks.

[Upgrade and Docker instructions](docs/SCOUT.md) · [Download v1.0.1](https://github.com/mahesh-mc9/job-tracker/releases/tag/v1.0.1)

## v1.0.0 · First desktop release

- Introduces a local browser dashboard, an x64 Windows installer and an offline HTML demo.
- Adds Jobicy and Arbeitnow feeds, optional LinkedIn listing cards, manual jobs and repeat searches.
- Tracks applications, notes, salary estimates, remote roles and source counts. Adds local résumé keyword ranking.
- Adds full-library Excel export and optional Telegram workbooks for new jobs.
- Keeps the classic command-line tracker and existing profiles separate. No records are migrated automatically.

**Compatibility** · The Windows installer is unsigned. Desktop refreshes require a running app. Docker Compose is provided for self-hosting and has not been runtime-tested. Public feeds can change or restrict access. Salary estimates and keyword counts need human review.

[Install and use MC Scout](docs/SCOUT.md) · [Classic workflow](docs/CLASSIC.md)
