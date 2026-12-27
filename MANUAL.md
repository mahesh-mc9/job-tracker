# Profiles and daily use

## Choose a search

The tracker checks these files in order and uses the first applicable choice.

1. JOB_PROFILE environment variable, if set. Relative paths start at the repository root.
2. profile.local.json, if present. This private copy is ignored by Git.
3. profile.json, the public starter.

Try the [support example](profiles/_template.json) without replacing your local file.

```powershell
$env:JOB_PROFILE = "profiles/_template.json"
python settings.py
python -X utf8 run_update.py
Remove-Item Env:JOB_PROFILE
```

On macOS or Linux, use a one-command override.

```sh
JOB_PROFILE=profiles/_template.json python -X utf8 run_update.py
```

Use a distinct **name** for each independent search. Spaces and punctuation become underscores in folder names. Profiles resolving to the same folder share job records, notes, locks and run windows. Check python settings.py before switching. Changing only the location under an existing name may mark previous jobs as expired.

## Customize a profile

Start with [the small example](profile.json). Use JSON arrays of strings for keywords and locations, even when there is only one entry. You can use cities, regions or countries. Search locations are sent to LinkedIn and do not enforce a strict geographic boundary.

| Setting | Effect |
| --- | --- |
| name | Display label and basis for the output folder and filenames. |
| search.keywords | Role titles, skills or phrases. Matching normally checks for these literal phrases in titles and descriptions, ignoring case. |
| search.deep_locations | Each location gets every keyword up to max_pages pages per keyword. |
| search.wide_locations | Each gets keywords_lite up to max_pages_wide pages. The first three keywords are used if keywords_lite is omitted. |
| search.dead_pages | Stop after this many consecutive pages adding no new IDs. Empty responses also stop that query. |
| search.req_delay | Minimum and maximum seconds between listing pages. |
| search.workers | Parallel description downloads. Start small. |
| filters.min_years | Minimum stated requirement for the experience tab and daily New Today tab. Unknown requirements also appear. This is not a cap on the experience a job can require. |
| filters.direct_reach_score | Minimum contact score for direct leads, normally 55. A high score does not verify a recruiter. |
| filters.min_country_rows, filters.min_role_rows | Minimum group sizes for separate sheets. |
| output.master_workbook, output.daily_prefix | Optional plain filenames within the output folder. The master filename must end in .xlsx. |
| housekeeping | keep_daily_days defaults to 21, drop_text_after_days to 90 for expired descriptions and max_log_mb to 5 for logs in the data folder. |

### Advanced matching

The [support template](profiles/_template.json) shows role categories and skills. When adapting a detailed example, update its relevance rules too. Removing the relevance section restores literal keyword matching.

- **relevance.core** overrides keyword matching with a case-insensitive Python regular expression. For example, use "accountant|accounting specialist". Escape backslashes twice in JSON.
- **relevance.ecosystem** matches related tools. Two distinct matches in a description can qualify a job. Two **context** hits can qualify an adjacent job. Use filters.include_adjacent and filters.include_tool_users to control these groups. See [Teamcenter](profiles/teamcenter.json) for custom verdict labels and tool_user_titles.
- **roles.families** groups results after searching. The first matching title rule wins. Otherwise the family with the most description hits in the first 2,500 characters wins. Unmatched jobs use roles.fallback.
- **skills.terms** lists plain text skills to extract from downloaded descriptions. Existing cached details can retain earlier skill labels.

## Read and update the workbook

Start with **All Jobs** for relevant results, **New Leads** for newly seen contactable jobs or **Filtered Out** to inspect up to 800 rejected rows. The summary and role sheets collapse duplicate postings. Run History counts raw records, so totals can differ. Country, experience and contact extraction are estimates, especially outside English-language listings.

Edit **Applied**, **Applied On**, **Response** and **Notes** on one consistent master sheet. Leave Job ID and headers intact. Save and close the workbook before updating. When a job appears on multiple sheets, the copy with the most populated fields wins, with the first copy winning ties. Clearing a cell may leave an older stored value. Daily files are snapshots and their edits are not imported.

New means first seen in the latest merge. Expired means missing from a sufficiently complete search. Verify availability on the original posting. Runs below half the recent median skip expiry. The daily AM and PM files use a 13:00 boundary.

Back up the profile, master workbook and data folder together. Rebuild locally with python build_excel.py or python daily_excel.py. Neither command searches online or sends Telegram messages.
