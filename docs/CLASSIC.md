[← MC Scout](../README.md) · **Classic command-line edition**

![Local Job Tracker. Your search, saved in one workbook.](assets/cover.png)

<div align="center">

**[Download ZIP ↓](https://github.com/mahesh-mc9/job-tracker/archive/refs/heads/main.zip)** &nbsp; · &nbsp; [Setup](SETUP.md) &nbsp; · &nbsp; [Search & Excel](MANUAL.md) &nbsp; · &nbsp; [Telegram](TELEGRAM.md) &nbsp; · &nbsp; [Contribute](CONTRIBUTING.md)

</div>

# Local Job Tracker

Ever opened a job listing and wondered, *“Did I already apply for this one?”*

Choose the roles and places you care about. Local Job Tracker searches public LinkedIn listings, marks newly seen jobs and keeps your application notes in an Excel workbook on your computer.

![Choose roles and places, run the search, then review the results and update your notes.](assets/steps.png)

## Your first search

**New to Python?** You can try the included search for data and reporting analysts in Toronto before changing a single setting. You’ll need a computer, an internet connection and [Python 3.10 or newer](https://www.python.org/downloads/). No Git, LinkedIn login or Telegram account is needed.

1. **Install Python.** On Windows, select **Add Python to PATH** if the installer offers it.
2. **[Download the ZIP](https://github.com/mahesh-mc9/job-tracker/archive/refs/heads/main.zip)** and extract it. Open the folder containing `README.md`, `profile.json` and `run_update.py`.
3. **Open your operating system below.** Copy each command into the terminal and press **Enter**. Wait for each command to finish before running the next.

<details>
<summary><strong>🪟 Windows &nbsp; · &nbsp; Open the PowerShell instructions</strong></summary>

In File Explorer, click the folder’s address bar, type **powershell** and press **Enter**.

**Set up once** — these commands create a project-only Python environment, install the Excel library and run the offline tests.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
```

If Windows doesn’t recognize `py`, use `python -m venv .venv` for the first command.

**Look for `OK`**, then check the selected search and run it.

```powershell
.\.venv\Scripts\python.exe run_update.py --profile-info
.\.venv\Scripts\python.exe -X utf8 run_update.py
```

**Next time**, open PowerShell in this same folder and repeat just the last command.

</details>

<details>
<summary><strong>🍎 macOS &nbsp; / &nbsp; 🐧 Linux &nbsp; · &nbsp; Open the Terminal instructions</strong></summary>

Open Terminal, type `cd ` including the space, drag the extracted folder into the window and press **Enter**.

**Set up once** — create a project-only Python environment, install the Excel library and run the offline tests.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
```

**Look for `OK`**, then check the selected search and run it.

```sh
.venv/bin/python run_update.py --profile-info
.venv/bin/python -X utf8 run_update.py
```

**Next time**, return to this directory and repeat just the last command.

</details>

> [!TIP]
> The tests use fictional jobs. The live search begins when you run `run_update.py`. Wait for the final job counts. Seeing “Telegram disabled or not configured” is fine. If you get stuck, use the [troubleshooting guide](SETUP.md#troubleshooting).

## Read your results

After a successful starter search, open **data → jobs-Data_Analyst → Data_Analyst_MASTER.xlsx** in Excel or a compatible spreadsheet app. Select the **All Jobs** tab at the bottom.

[![Example with fictional records. The tracker fills in job details. Four peach columns hold your application progress.](assets/workbook.png)](assets/workbook.png)

**Try this first.** Pick a job, type “Review tomorrow” in **Notes**, save and close the workbook. The tracker reads your edits before it rebuilds the file. Use the same sheet for your edits so different copies of a job don’t conflict.

| When you want to… | Open |
| --- | --- |
| Check which jobs you applied for | **Master workbook** → All Jobs → Applied |
| See new jobs from the latest run | **Daily workbook** → New Today |
| Catch up without a spreadsheet | **latest_digest.txt** in the same folder |

The daily file is a snapshot. **Save your edits in the master workbook.** New means the tracker first saw the listing on this run. Check the employer’s posting before applying.

## Make it yours

Suppose you want to find nursing jobs in two cities. In the project folder, copy `profile.json` and name the copy **`profile.local.json`**. Open the copy in a plain-text editor, replace its contents with the example below and save it.

```json
{
  "name": "Nursing Canada",
  "search": {
    "keywords": ["Registered Nurse", "Clinic Nurse"],
    "deep_locations": ["Toronto", "Ottawa"],
    "max_pages": 2,
    "workers": 2,
    "req_delay": [1, 2]
  }
}
```

- **`name`** gives this search its own folder. Pick a different name for each search history you want to keep separate.
- **`keywords`** lists the titles or skills to search for. Keep the double quotes and commas.
- **`deep_locations`** lists cities, regions or countries. The example searches both roles in both cities.

Run the two commands starting with the settings check in your [operating system instructions](#your-first-search). You should see **profile.local.json** and **jobs-Nursing_Canada**. If you still see Data Analyst, check that the editor didn’t add `.txt` to your filename.

<details>
<summary><strong>Prefer a ready-made profile? Browse five examples</strong></summary>

[Customer support](../profiles/_template.json) · [Salesforce](../profiles/salesforce.json) · [SAP ABAP](../profiles/sap-abap.json) · [ServiceNow](../profiles/servicenow.json) · [Teamcenter](../profiles/teamcenter.json)

Copy the contents of one example into `profile.local.json`. The technology profiles cover many regions. Start with a short location list. If you change the profession, update the [advanced matching rules](MANUAL.md#advanced-matching) too.

</details>

## Where things live

Most days you only need **profile.local.json**, **run_update.py** and **data/**. You can leave the code folders alone.

| I want to… | Go to |
| --- | --- |
| Change a search | [profile.json](../profile.json) for the starter or [profiles/](../profiles/) for more examples. Edit your private copy in the top folder. |
| Run a search | [run_update.py](../run_update.py) in the top folder |
| Find my results | **data/** on your computer after the first successful search |
| Learn more | [Setup](SETUP.md) · [Search & Excel](MANUAL.md) · [Telegram](TELEGRAM.md) |
| Explore the code | [job_tracker/](../job_tracker/) · [tests/](../tests/) · [scripts/](../scripts/) |

## Build a daily routine

| | Guide |
| --- | --- |
| **01 · Get a phone alert** | [Create your Telegram bot, find your chat and verify the destination](TELEGRAM.md) |
| **02 · Run hands-free** | [Schedule morning and evening searches](SETUP.md#optional-scheduling) |
| **03 · Refine matches** | [Group roles, adjust experience filters and track applications](MANUAL.md) |

The tracker normally runs once before 13:00 and once from 13:00 onward, local time. If you see “Skipping this run”, [check the reason before repeating it](SETUP.md#troubleshooting).

> [!IMPORTANT]
> Workbooks can contain personal notes and contact details. If you enable Telegram, the daily workbook goes to the selected chat. Keep your bot token private and share the GitHub download link instead of zipping your working folder.

LinkedIn may limit requests, change its pages or return incomplete results. Use this independent project only where permitted and respect site terms.

---

<div align="center">

[Report a problem](https://github.com/mahesh-mc9/job-tracker/issues) &nbsp; · &nbsp; [Contribute](CONTRIBUTING.md) &nbsp; · &nbsp; [MIT license](../LICENSE) &nbsp; · &nbsp; [Back to top ↑](#local-job-tracker)

</div>
