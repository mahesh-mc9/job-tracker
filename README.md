<div align="center">

<img src="scout/web/mark.svg" width="74" alt="MC Scout compass">

# MC Scout

### Find your next role. Remember every follow-up.

Search public job listings, compare them with your résumé and track applications on your computer.

**Free and open source** · [MIT license](LICENSE) · No MC Scout account or subscription

**[Download for Windows ↓](https://github.com/mahesh-mc9/job-tracker/releases/latest/download/MC_Scout_Setup.exe)** &nbsp; · &nbsp; **[Try the offline demo ↓](https://github.com/mahesh-mc9/job-tracker/releases/latest/download/MC_Scout_Demo.html)**

[First steps](docs/SCOUT.md) &nbsp; · &nbsp; [Classic edition](docs/CLASSIC.md) &nbsp; · &nbsp; [Release notes](CHANGELOG.md) &nbsp; · &nbsp; [Checksums](https://github.com/mahesh-mc9/job-tracker/releases/latest/download/SHA256SUMS)

</div>

<picture>
  <source media="(max-width: 620px)" srcset="docs/assets/scout-phone.png">
  <img src="docs/assets/scout-desktop.png" width="100%" alt="MC Scout dashboard with fictional jobs, application stages and a shortlist">
</picture>

## Your first search

**Windows x64** · Download **MC_Scout_Setup.exe** and open it. It installs for your Windows account and opens your default browser. No Python installation, account or settings file is needed. The download is unsigned, so Windows may show a publisher warning. [Check the release](https://github.com/mahesh-mc9/job-tracker/releases/latest) before running it.

1. **Choose New search.** Enter `Engineer`, leave the location blank, keep the default sources and select **Search now**.
2. **Open Jobs.** Select a listing, review the source and change the stage to **Saved**. Add a reminder in Notes.
3. **Come back to Insights.** Compare your application stages and see which sources found the jobs.

**Already using Classic?** Choose **Import profile**, select your existing `profile.local.json` and check the preview. Choose **Create workspace → Run profile**. [See exactly what transfers →](docs/SCOUT.md#import-a-classic-search)

**Curious first?** Open the downloaded demo HTML in a browser. Explore twelve fictional jobs. Your edits disappear when you refresh. Live search, scheduled checks, Telegram and exports require the installed or self-hosted app.

## What can I do?

| Goal | Where to go |
| --- | --- |
| Find a role | **New search** checks recent Jobicy and Arbeitnow listings. LinkedIn is optional. |
| Save a lead from anywhere | **Add job** accepts a role, employer and optional posting link. |
| Compare your skills | **Jobs → Match résumé** ranks available listing text by keyword overlap inside your browser tab. |
| Narrow results | **Jobs** filters by role, company, location, source, stage, remote work and annual pay. |
| Track progress | **Insights** shows stage counts, applications, offers and sources. |
| Get alerts | **Settings** connects Telegram and lets you schedule refreshes while Scout runs. |
| Keep a spreadsheet | **Export all to Excel** downloads a snapshot of your library, including notes. |

> [!NOTE]
> The dashboard and the original **Local Job Tracker** use separate storage. Existing searches, scheduled tasks and Excel files keep working. The dashboard starts empty. [Classic instructions →](docs/CLASSIC.md)

## Choose your edition

| | Best for | Start here |
| --- | --- | --- |
| **MC Scout desktop** | Windows users who prefer a visual dashboard | [Windows guide](docs/SCOUT.md) |
| **MC Scout demo** | Anyone who wants to try the interface offline | [Download HTML](https://github.com/mahesh-mc9/job-tracker/releases/latest/download/MC_Scout_Demo.html) |
| **Source or Docker** | macOS, Linux and self-hosted use | [Run from source](docs/SCOUT.md#other-platforms) |
| **Classic** | Detailed LinkedIn searches, advanced matching rules and editable Excel workflows | [Classic setup](docs/SETUP.md) |

## Privacy and coverage

Your library stays on your computer. Searches contact selected job sources. Enabling Telegram shares new listings with the chat you choose. [Read about local storage and alerts](docs/SCOUT.md#privacy-and-backups).

[Jobicy](https://jobicy.com/jobs-rss-feed) and [Arbeitnow](https://www.arbeitnow.com/) provide recent listings. Each result links to its source. Availability varies by location, and a feed is not a complete job index. LinkedIn may block requests or change its pages. Use sources only where permitted. Check salary, location and eligibility with the employer.

---

[Report an issue](https://github.com/mahesh-mc9/job-tracker/issues) &nbsp; · &nbsp; [Contributing](docs/CONTRIBUTING.md) &nbsp; · &nbsp; [MIT license](LICENSE) &nbsp; · &nbsp; [Third-party notices](THIRD_PARTY_NOTICES.txt)
