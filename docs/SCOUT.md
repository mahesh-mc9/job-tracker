[MC Scout](../README.md) &nbsp; / &nbsp; **Desktop guide** &nbsp; · &nbsp; [Latest release](https://github.com/mahesh-mc9/job-tracker/releases/latest) &nbsp; · &nbsp; [Classic edition](CLASSIC.md)

# Welcome to MC Scout

![Choose roles, run a search and review your results](assets/steps.png)

**Free to use, modify and share** under the [MIT license](../LICENSE). No MC Scout account or subscription is required. The Windows installer includes Python. You can use the dashboard without Excel or Telegram. Live job searches need internet access.

[Install](#install-on-windows) · [First search](#your-first-search) · [Import a profile](#import-a-classic-search) · [Track applications](#track-an-application)

## Install on Windows

1. [Download MC Scout for 64-bit Windows](https://github.com/mahesh-mc9/job-tracker/releases/latest/download/MC_Scout_Setup.exe). The executable is unsigned. Use the official release and follow your computer’s security policy.
2. Open **MC_Scout_Setup.exe**. Scout copies itself to your user account, creates a Start menu shortcut and opens the dashboard in a browser tab.
3. Choose **Try demo** to practice with fictional jobs. Choose **Exit demo** to return to your own workspace.

**Next time**, open **MC Scout** from Start. Closing the tab leaves the app running. Choose **Quit Scout** to stop the local server. To update, choose **Quit Scout** before opening a newer installer. If an older release is still running, the installer may reopen it instead of updating. Check the version at the bottom of the desktop sidebar.

<details>
<summary><strong>Check a download or resolve a launch issue</strong></summary>

Compare the result of the PowerShell command below in your Downloads folder with [SHA256SUMS](https://github.com/mahesh-mc9/job-tracker/releases/latest/download/SHA256SUMS).

```powershell
Get-FileHash .\MC_Scout_Setup.exe -Algorithm SHA256
```

Scout uses local port **8765**. If a different application occupies that port, close it if appropriate or use the source launcher with another port. If a work computer blocks unsigned software, consult your administrator. The offline demo can run in a browser without installation.

</details>

## Your first search

Select **New search**. Enter one or more keywords separated by commas. Try **Engineer** first. Leave the location empty to see a wider range of results. Choose **Search now**.

| Source | What to expect |
| --- | --- |
| [Jobicy](https://jobicy.com/jobs-rss-feed) | Recent remote listings. Locations describe eligibility. |
| [Arbeitnow](https://www.arbeitnow.com/) | A recent page of jobs with location and remote details. |
| LinkedIn | Optional first page of public results per role and location. Access may be limited. Only use it where permitted. |

The first two feeds are filtered on your computer and cached for up to 15 minutes. LinkedIn receives your query and may return only titles and locations. **No results?** Try a shorter phrase, remove location filters or save a posting with **Add job**.

Each search keeps previous jobs. Repeated source IDs refresh links and descriptions while keeping your notes and corrections. Listings from different sources can overlap. A job missing from a later search remains in your library until you remove it.

## Import a Classic search

**Starting from scratch?** Use **New search**. You do not need to create a profile file. The five-item limit has been removed for typed searches too.

1. In the installed dashboard, choose **Import profile** near the workspace selector. Exit the demo first.
2. Pick **profile.local.json** from your existing tracker folder. You can also use [a shared example](../profiles/). You do not need to edit the file.
3. Check the preview. Expand **Main** and **Wide** to see the terms. Choose a unique workspace name.
4. Select **Create workspace**. Nothing runs yet. Choose **Run profile**, review the sources, then choose **Search now**.
5. Use the **Workspace** menu to return to **Main workspace** or open a saved profile. Each has its own jobs, notes, exports, schedule and optional Telegram connection.

### Teamcenter example

| Group | Keywords | Locations | Combinations |
| --- | ---: | ---: | ---: |
| Main | 8 | 8 | 64 |
| Wide | 3 | 43 | 129 |
| **Total** | **8 unique** | **51** | **193** |

Jobicy and Arbeitnow apply both groups to recent feeds locally. To include LinkedIn, select it explicitly where permitted. Scout checks one public results page per combination, so this example can take several minutes. Avoid running a large search at the same time as Classic. **Stop search** keeps collected results and skips alerts for the stopped run.

> [!IMPORTANT]
> Import copies the search name, keywords and locations only. It leaves the original file, spreadsheets, history, alerts and scheduled tasks alone. Classic page depth, experience and relevance rules, skill extraction and contact scoring stay in Classic. Results can differ. New workspaces start with manual refresh and no Telegram connection.

To use a revised profile, import it under another name. To back up imported jobs, quit Scout and keep the **imports** subfolder private. Each imported workspace has its own **workspace.json**. Protect any **telegram.local.json** credentials separately.

## Track an application

| Stage | Suggested action |
| --- | --- |
| **New → Saved** | Open the original listing and check requirements. |
| **Applied** | Record the application and add a follow-up reminder in Notes. |
| **Interview → Offer** | Save interview topics and next steps. |
| **Closed** | Keep a past application in your history. |

Select a job to edit it. **Applied**, **Interview** and **Offer** record the date of your first change into one of those stages. The date remains when you close the job. **Remove** permanently deletes a row and its notes. A subsequent search can collect that listing again.

In **Jobs**, select **Match résumé**. Paste a skills list or résumé text. Scout counts matching distinct terms in the available titles and descriptions. The count helps you sort results. It cannot assess qualifications. Text stays in this browser tab. Clear the input and apply again to reset it.

Salary estimates can be wrong. Bare dollar signs are treated as USD. Choose the currency before filtering by annual pay. Jobs with unknown salaries are omitted when you set a minimum. Edit a job to correct the value or remote status. **Export all to Excel** includes your entire library and notes, regardless of filters. Edit jobs inside Scout because exported changes do not sync back.

## Schedule refreshes and Telegram

Choose **New search → Refresh** and pick 6, 12 or 24 hours. The most recent search replaces the previous schedule. Leave the app running and your computer awake. Use **Settings → Pause refresh** to stop it.

1. In Telegram, open [@BotFather](https://t.me/BotFather), send `/newbot` and follow the prompts.
2. Open the new bot in a private chat and send `/start`.
3. In Scout, open **Settings → Connect Telegram**. Paste the token and select **Find chats**. If the bot cannot see recent messages, expand **Can’t find your chat?** and paste the numeric chat ID instead. Keep any leading minus sign.
4. Choose **Verify & enable**. Read the chat name, type and ID shown in the confirmation, then accept only if they match the intended destination. The check sends no message. A future search with new listings sends an Excel file of those new jobs.

The search summary reports delivery problems. Check attachment permissions if verification succeeds but uploads fail. **Disconnect** removes the saved token. Revoke exposed tokens in BotFather.

## Privacy and backups

- On Windows, your dashboard lives in **%LOCALAPPDATA%\MC Scout**. Paste that path in File Explorer. Other source installations use **~/MC Scout** when LOCALAPPDATA is unset.
- Quit Scout and copy **workspace.json** to a private backup location. It contains your jobs, notes and search settings. Never publish it. Restoring it replaces the job history. Starting in v1.0.1 the app moves Telegram credentials to **telegram.local.json** in the same folder. This file contains a plain-text token. Keep it private and reconnect manually on a new machine. Earlier backups may still include tokens.
- Keep the launcher URL and session file private. Dashboard access uses a temporary key. Sharing the URL from startup can give another local user access.
- To uninstall, quit Scout, back up your workspace, then remove its Start menu shortcut and installed application folder. Deleting the folder also deletes local history.

## Other platforms

<details>
<summary><strong>Run from source on macOS, Linux or Windows</strong></summary>

[Set up Python](SETUP.md#open-your-terminal) and run the command below from the project root in the activated environment.

```sh
python scout_app.py
```

The dashboard uses the same forms as the Windows build. Add `--port 8766` to select a different port. Use a separate `--home` for another workspace. Avoid multiple servers writing to one folder.

</details>

<details>
<summary><strong>Docker Compose · local access only</strong></summary>

With Docker Compose installed, use these commands from the project root.

```sh
docker compose up -d --build --wait
docker compose exec scout python -m scout.launch_url
```

Open the private URL printed by the second command. Run that command again after each restart to get a fresh key. Keep the URL private. The Compose file publishes only to 127.0.0.1. Keep the container off public networks. The named volume stores jobs and credentials across container replacements. Use **docker compose ps** to check the health status. Stop with `docker compose down`. Removing the volume erases the workspace.

</details>

[Back to MC Scout](../README.md) · [Report an issue](https://github.com/mahesh-mc9/job-tracker/issues)
