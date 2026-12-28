![Setup](assets/setup.png)

<div align="center">

[MC Scout](../README.md) &nbsp; · &nbsp; [Classic](CLASSIC.md) &nbsp; · &nbsp; **Setup** &nbsp; · &nbsp; [Search & Excel](MANUAL.md) &nbsp; · &nbsp; [Telegram](TELEGRAM.md) &nbsp; · &nbsp; [Contribute](CONTRIBUTING.md)

</div>

> **Classic edition** · These instructions use Python. For the Windows dashboard, follow the [MC Scout guide](SCOUT.md).

# Set up your computer

**First time using Python?** [Download the ZIP](https://github.com/mahesh-mc9/job-tracker/archive/refs/heads/main.zip), extract it and install [Python 3.10 or newer](https://www.python.org/downloads/). On Windows, select **Add Python to PATH** if offered.

| Find this in your folder | What it means |
| --- | --- |
| `run_update.py` | You’re in the right place to run commands. |
| `profile.json` | The starter search is ready. |
| `.venv/` | Python has created a separate environment for this project. |

## Open your terminal

<details open>
<summary><strong>🪟 Windows · PowerShell</strong></summary>

In File Explorer, open the folder with **run_update.py**. Click the address bar, type **powershell** and press **Enter**. Run each line separately.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest -v
```

If `py` is unavailable, use `python -m venv .venv` first. If Windows blocks activation, skip that line and use `.\.venv\Scripts\python.exe` in place of `python` in every later command.

</details>

<details>
<summary><strong>🍎 macOS and 🐧 Linux · Terminal</strong></summary>

Type `cd ` with a trailing space, drag the project folder into Terminal and press **Enter**. On Linux, install your distribution’s Python venv package if needed.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
```

If you skip activation, use `.venv/bin/python` in place of `python` in every later command.

</details>

> [!TIP]
> Look for **OK** after the tests. They run on fictional data without searching online or sending messages. When you reopen your terminal, return to this folder and repeat only the activation line.

## Run your first search

```sh
python run_update.py --profile-info
python -X utf8 run_update.py
```

The first command prints the selected profile and output folder. The second searches online. With the starter profile, open **data → jobs-Data_Analyst** after a successful run.

[See the workbook example →](MANUAL.md#read-the-workbook)

## Optional scheduling

| Local time | What happens |
| --- | --- |
| Midnight to 12:59 | One morning run |
| 13:00 to 23:59 | One afternoon or evening run |
| Three minutes after Windows sign-in | Catch up if the current window is empty |

A successful merge fills the current window. Use **profile.local.json** for scheduled searches. A temporary terminal variable may be absent when the scheduler starts.

<details>
<summary><strong>Windows · Create or remove scheduled tasks</strong></summary>

Test a manual run first. Choose a unique prefix. Registration replaces tasks with the same names.

```powershell
.\scripts\setup_schedule.ps1 -Morning 08:00 -Evening 18:00 -Prefix MyJobs
Get-ScheduledTask -TaskName 'MyJobs_*'
```

The tasks use **run_update.bat** in the project root and append output to **update_log.txt**. Keep the project in the same location. To remove these tasks, use the same prefix.

```powershell
.\scripts\setup_schedule.ps1 -Prefix MyJobs -Remove
```

</details>

<details>
<summary><strong>macOS and Linux · Schedule with cron</strong></summary>

Run `crontab -e` and add the following line with your project’s absolute path. The computer needs to be running at the scheduled times.

```cron
0 8,18 * * * cd "/path/to/job-tracker" && .venv/bin/python -X utf8 run_update.py >> update_log.txt 2>&1
```

</details>

## Troubleshooting

| What you see | What to try |
| --- | --- |
| Missing openpyxl | Activate the environment and run `python -m pip install -r requirements.txt`. |
| Profile error | Run `python -m json.tool profile.local.json` to locate a syntax error. |
| Skipping this run | Check the printed reason. To repeat a time window, run `python -X utf8 run_update.py --force`. This can replace the snapshot and send another notification. |
| Zero jobs | Check the search manually and retry later. Site changes or limits can interrupt searches. The master stays unchanged. |
| Workbook locked | Close Excel and run `python -m job_tracker.build_excel` to rebuild from saved jobs. |

<details>
<summary><strong>Upgrading from an older project folder</strong></summary>

Back up your profile, JSON records and workbooks. If records are stored next to the launcher, preserve the old filenames in **profile.local.json** and set `output.legacy_root` to `true` for that original search only. Existing Windows tasks keep their prefix and batch launcher. The scheduling script is now in **scripts/**.

</details>

---

[← Project home](../README.md) &nbsp; · &nbsp; [Next · Search & Excel](MANUAL.md)
