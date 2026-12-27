![Local Job Tracker — Find openings. Track applications.](docs/banner.svg)

<div align="center">

[**Download ZIP**](https://github.com/mahesh-mc9/job-tracker/archive/refs/heads/main.zip) · [**First search**](#-your-first-search) · [**Telegram alerts**](TELEGRAM.md) · [**Schedule updates**](SETUP.md#optional-scheduling)

</div>

# Local Job Tracker

Choose job titles and locations, then run one command to turn public LinkedIn listings into an Excel workbook. The tracker remembers jobs you’ve seen and keeps your application notes between updates.

🟢 **Runs on your computer** · 🟣 **No coding required** · 🔵 **Optional Telegram delivery**

## 📋 What you’ll get

Here’s a simplified example with fictional jobs. The tracker fills in job details. You fill in the last three columns.

| Job Title | Company | Location | Applied | Response | Notes |
|---|---|---|---|---|---|
| Data Analyst | Maple Studio | Toronto | | | 🟢 Review today |
| Reporting Analyst | Harbor Labs | Toronto | Yes | Pending | 🔵 Follow up Friday |
| Data Analyst | Elm Works | Ottawa | Yes | Interview | 🟡 Prepare portfolio |

The **master workbook** keeps your history. A **daily workbook** highlights new jobs and open leads. A **text summary** lets you catch up without opening a spreadsheet.

## 🚀 Your first search

### 1. Download and open the folder

1. Install [Python 3.10 or newer](https://www.python.org/downloads/). On Windows, select **Add Python to PATH** if offered.
2. [Download the project ZIP](https://github.com/mahesh-mc9/job-tracker/archive/refs/heads/main.zip) and extract it. You don’t need Git.
3. Open the extracted folder containing **README.md**, **profile.json** and **run_update.py**.

> [!TIP]
> You can try the starter search for **Data Analyst** and **Reporting Analyst** in **Toronto**. You won’t need a LinkedIn login, Telegram bot or Excel installation to generate the files.

### 2. Set up Python once

Choose your operating system. Run each line in order. The first command creates a private Python environment called `.venv` inside the project.

#### 🪟 Windows

In File Explorer, open the project folder. Click the address bar, type **powershell** and press **Enter**.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
```

If Windows doesn’t recognize **py**, use `python -m venv .venv` for the first line.

#### 🍎 macOS or 🐧 Linux

Open Terminal. Type `cd ` with a trailing space, drag the project folder into Terminal and press **Enter**.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
```

**Look for OK** at the end. These tests use sample jobs and send no messages. If you see an error, check [setup and troubleshooting](SETUP.md#troubleshooting).

### 3. Choose your roles and locations

For the starter search, skip to step 4. To customize it, make a copy of **profile.json** in the same folder and rename the copy **profile.local.json**. Open the copy in a plain-text editor. Replace its contents with this example and save.

```json
{
  "name": "Finance Ireland",
  "search": {
    "keywords": ["Financial Analyst", "Budget Analyst"],
    "deep_locations": ["Dublin", "Cork"],
    "max_pages": 2,
    "workers": 2,
    "req_delay": [1, 2]
  }
}
```

| Change this | What to enter |
|---|---|
| 🟣 **name** | A unique name for the search. This determines where your results are saved. |
| 🟢 **keywords** | Job titles or skills, each in double quotes. |
| 🔵 **deep_locations** | Cities, regions or countries. Every keyword is searched in each location. |

Leave the other settings as shown for your first run. Save as plain text and check that the filename ends in **.json**, without an extra **.txt**.

### 4. Run the search

Use the same terminal. The first command shows the selected profile and output folder. The second starts the live search.

**Windows**

```powershell
.\.venv\Scripts\python.exe settings.py
.\.venv\Scripts\python.exe -X utf8 run_update.py
```

**macOS and Linux**

```sh
.venv/bin/python settings.py
.venv/bin/python -X utf8 run_update.py
```

Wait for the final job counts. A message saying **Telegram disabled or not configured** is normal.

### 5. Open your results

Open **data** inside the project folder. For the starter search, look for these files after a successful run.

```text
data/
└── jobs-Data_Analyst/
    ├── Data_Analyst_MASTER.xlsx        ← Open this first
    ├── Data_Analyst_Daily_…_AM.xlsx    ← Morning or afternoon snapshot
    └── latest_digest.txt               ← Quick summary
```

For the finance example, open **jobs-Finance_Ireland** instead. Use Excel or a compatible spreadsheet app. Start on **All Jobs** and record your progress in **Applied**, **Applied On**, **Response** and **Notes**. Save and close the master workbook before the next run.

> [!NOTE]
> Next time, repeat step 4. The tracker normally runs once before 13:00 and once from 13:00 onward, in your local time. If you see “Skipping this run”, check the [repeat-run instructions](SETUP.md#troubleshooting).

## 🧭 Where to go next

| I want to… | Open |
|---|---|
| 📲 Receive files on my phone | [Telegram setup, from creating a bot to verifying the chat](TELEGRAM.md) |
| ⏰ Run automatically | [Windows Task Scheduler and cron](SETUP.md#optional-scheduling) |
| 🎯 Filter by experience or group roles | [Profile and workbook guide](MANUAL.md) |
| 🧰 Try an existing search | [Customer support](profiles/_template.json) · [Salesforce](profiles/salesforce.json) · [SAP ABAP](profiles/sap-abap.json) · [ServiceNow](profiles/servicenow.json) · [Teamcenter](profiles/teamcenter.json) |
| 🛠️ Fix an installation problem | [Troubleshooting](SETUP.md#troubleshooting) |
| 🤝 Help improve the project | [Contributing](CONTRIBUTING.md) |

The technology examples cover many regions. Start with a small location list. When adapting them, update their relevance rules as described in the [manual](MANUAL.md#advanced-matching).

> [!IMPORTANT]
> Keep your bot token, workbooks and job records private. Daily files can include contact details and personal notes. Check the Telegram destination before enabling delivery. Share the repository download link instead of zipping your working folder.

Live searches require internet access. LinkedIn may change its public pages, limit requests or return incomplete results. Use this independent project only where permitted, respect site terms and verify openings with the employer.

[MIT license](LICENSE) · [Report an issue](https://github.com/mahesh-mc9/job-tracker/issues)
