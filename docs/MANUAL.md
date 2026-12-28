![Search & Excel](assets/manual.png)

<div align="center">

[MC Scout](../README.md) &nbsp; · &nbsp; [Classic](CLASSIC.md) &nbsp; · &nbsp; [Setup](SETUP.md) &nbsp; · &nbsp; **Search & Excel** &nbsp; · &nbsp; [Telegram](TELEGRAM.md) &nbsp; · &nbsp; [Contribute](CONTRIBUTING.md)

</div>

> **Classic edition** · These instructions use Python. For the Windows dashboard, follow the [MC Scout guide](SCOUT.md).

# From search to shortlist

[Choose a profile](#choose-a-profile) · [Read the workbook](#read-the-workbook) · [Fine-tune results](#fine-tune-results)

![Choose roles and locations, run the search, and review your notes.](assets/steps.png)

## Choose a profile

Copy [profile.json](../profile.json) to **profile.local.json** in the same folder as **run_update.py**. Open the copy in a text editor and replace the example values. Save as plain text.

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

**What will this search?** Each role is searched in each city. This gives four searches, with up to two pages each. Locations are search hints and nearby listings may appear.

| Priority | Profile | When it’s used |
| --- | --- | --- |
| 1 | `JOB_PROFILE` | You’ve set a file path in your terminal. Relative paths start at the project root. |
| 2 | `profile.local.json` | You’ve saved a private copy. Git ignores this file. |
| 3 | `profile.json` | You’re using the public starter. |

> [!TIP]
> Choose a distinct **name** for each history. Spaces and punctuation become underscores. Matching folders share jobs, notes and time windows. Changing only a location can mark older listings as expired.

From an [activated terminal](SETUP.md#open-your-terminal), check that the printed folder is **data/jobs-Nursing_Canada** before starting.

```sh
python run_update.py --profile-info
python -X utf8 run_update.py
```

<details>
<summary><strong>Try another example without replacing your private profile</strong></summary>

[Customer support](../profiles/_template.json) · [Salesforce](../profiles/salesforce.json) · [SAP ABAP](../profiles/sap-abap.json) · [ServiceNow](../profiles/servicenow.json) · [Teamcenter](../profiles/teamcenter.json)

**PowerShell**

```powershell
$env:JOB_PROFILE = "profiles/_template.json"
python run_update.py --profile-info
python -X utf8 run_update.py
Remove-Item Env:JOB_PROFILE
```

**macOS and Linux**

```sh
JOB_PROFILE=profiles/_template.json python -X utf8 run_update.py
```

The technology examples cover many regions. Narrow the location lists in a private copy before running a large search.

</details>

## Read the workbook

[![Fictional workbook with Applied, Applied On, Response and Notes highlighted in peach.](assets/workbook.png)](assets/workbook.png)

| If you want to… | Open this master tab |
| --- | --- |
| Review all relevant results | **All Jobs** |
| Find newly seen contactable jobs | **New Leads** |
| See why a posting disappeared | **Filtered Out** shows up to 800 rejected rows. |
| Compare search volumes | **Run History** counts raw records. Summary and role sheets collapse duplicates. |

**Edit the four peach columns** on a consistent master sheet. Keep the headers and Job ID intact. Save and close before the next run. Daily files are snapshots, so edits there won’t carry forward.

> [!IMPORTANT]
> If you edit the same job on several tabs, the tracker keeps the copy with the most populated fields. The first copy wins a tie. Clearing a cell can leave an older saved value.

**New** means first seen in the latest merge. **Expired** means absent from a sufficiently complete run. Runs below half the recent median skip expiry. Always check the original posting. Country, experience and contact details are estimates.

<details>
<summary><strong>Back up or rebuild your files offline</strong></summary>

Save the profile, master workbook and data folder together. Close Excel and choose the command for the file you need. Neither command searches online or sends alerts.

```sh
python -m job_tracker.build_excel
python -m job_tracker.daily_excel
```

</details>

## Fine-tune results

| Setting | What it controls |
| --- | --- |
| `search.wide_locations` | A lighter search using `keywords_lite` and `max_pages_wide`. Defaults to the first three keywords when the short list is omitted. |
| `search.dead_pages` | Consecutive pages with no new IDs before stopping. An empty response also stops that query. |
| `search.req_delay` · `search.workers` | Range of seconds between listing pages and parallel detail downloads. Start small. |
| `filters.min_years` | Minimum stated requirement for the experience tab and daily New Today tab. Unknown requirements also appear. |
| `filters.direct_reach_score` | Contact score threshold, normally 55. Verify recruiters independently. |
| `filters.min_country_rows` · `filters.min_role_rows` | Minimum group sizes for separate tabs. |
| `output.master_workbook` · `output.daily_prefix` | Plain filenames inside the data folder. The master name must end in .xlsx. |
| `housekeeping` | Defaults keep daily files for 21 days, drop expired descriptions after 90 days and trim data-folder logs above 5 MB. |

### Advanced matching

<details>
<summary><strong>How keywords, related tools and role categories work</strong></summary>

Start with [the support example](../profiles/_template.json). Remove the **relevance** section to match literal keyword phrases again.

- **relevance.core** replaces literal matching with a case-insensitive regular expression such as `accountant|accounting specialist`. Double backslashes in JSON.
- **relevance.ecosystem** qualifies a description with two distinct tool matches. Two **context** hits can qualify an adjacent job. Control these groups with **filters.include_adjacent** and **filters.include_tool_users**.
- **roles.families** uses the first matching title rule, then the most description hits in the first 2,500 characters. Unmatched jobs use **roles.fallback**.
- **skills.terms** lists plain text skills for downloaded descriptions. Cached jobs can retain earlier skill labels.

</details>

---

[← Project home](../README.md) &nbsp; · &nbsp; [Next · Telegram](TELEGRAM.md)
