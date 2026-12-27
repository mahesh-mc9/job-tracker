# Local setup

Use Python 3.10 or newer with pip and venv. Install from [python.org](https://www.python.org/downloads/) or your operating system package manager. Run commands from the extracted project folder. On Linux you may need the python3-venv package.

## Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest -v
if (!(Test-Path profile.local.json)) { Copy-Item profile.json profile.local.json }
```

If the launcher is missing, try python instead of py -3. If activation is blocked, skip activation and replace python in subsequent commands with .\.venv\Scripts\python.exe.

## macOS and Linux

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
test -f profile.local.json || cp profile.json profile.local.json
```

## First run

The tests simulate listings in a temporary directory. They require no live search or Telegram credentials. Edit **profile.local.json** using the [profile guide](MANUAL.md). Check the selected file and output folder before starting.

```sh
python settings.py
python -X utf8 run_update.py
```

A successful run writes an Excel master, a daily workbook and a text digest. Telegram is optional and [configured separately](TELEGRAM.md). In a new terminal, activate the same environment again.

## Optional scheduling

On Windows, run the following from PowerShell after testing a manual update. The batch file prefers the project virtual environment and appends output to update_log.txt in the project root. Use a unique prefix because registration replaces tasks with matching names.

```powershell
.\setup_schedule.ps1 -Morning 08:00 -Evening 18:00 -Prefix MyJobs
Get-ScheduledTask -TaskName 'MyJobs_*'
```

This registers two daily tasks and a catch-up trigger three minutes after sign-in. Use one time before 13:00 and one at or after 13:00 local time. A successful merge fills that time window, including manual runs. Use a persistent local profile for scheduled runs. A temporary shell variable may be absent in Task Scheduler.

Remove these tasks with the same prefix.

```powershell
.\setup_schedule.ps1 -Prefix MyJobs -Remove
```

On macOS or Linux, an example crontab entry follows. Replace both absolute paths. The computer must be running.

```cron
0 8,18 * * * cd "/path/to/job-tracker" && .venv/bin/python -X utf8 run_update.py >> update_log.txt 2>&1
```

## Troubleshooting

- **Missing openpyxl** — run python -m pip install -r requirements.txt with the same interpreter used for updates.
- **Profile error** — check double quotes, commas and bracket pairs. Use python -m json.tool profile.local.json to locate JSON syntax errors.
- **Skipped run** — check the printed reason. To intentionally repeat the current window, run python -X utf8 run_update.py --force. This can replace today's snapshot and send another notification. It still respects the running-process lock.
- **No jobs** — check the search manually, reduce the scope and retry later. A zero-result run leaves the master unchanged. Site changes may require parser updates.
- **Permission error** — close Excel, check folder permissions, then use python build_excel.py to rebuild from stored jobs.
- **Upgrading an older installation** — back up your original profile, workbooks and JSON data first. To reuse records stored beside the scripts, put the old profile in profile.local.json, preserve its output filenames and set output.legacy_root to true. Use this only for the original search. Existing Windows tasks keep their original prefix.
