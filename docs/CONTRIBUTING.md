![Contribute](assets/contributing.png)

<div align="center">

[MC Scout](../README.md) &nbsp; · &nbsp; [Classic](CLASSIC.md) &nbsp; · &nbsp; [Setup](SETUP.md) &nbsp; · &nbsp; [Search & Excel](MANUAL.md) &nbsp; · &nbsp; [Telegram](TELEGRAM.md) &nbsp; · &nbsp; **Contribute**

</div>

# Help improve Local Job Tracker

A clearer example, a smaller bug report or a test for a missed job title can all help. Start with the [setup guide](SETUP.md) and keep personal settings in **profile.local.json**.

## Dashboard development

Run `python scout_app.py` with the [Python environment](SETUP.md#open-your-terminal) active. Use the [release checklist](RELEASE.md) before publishing. Keep actual jobs, chat information and tokens out of tests.

## Find your way around

| Folder or file | What lives here |
| --- | --- |
| [scout/](../scout/) | MC Scout dashboard, feeds and workspace |
| [run_update.py](../run_update.py) | Command-line launcher and update sequence |
| [job_tracker/](../job_tracker/) | Search, matching, storage, workbook generation and Telegram delivery |
| [profiles/](../profiles/) | Shareable examples with public search terms |
| [scripts/](../scripts/) | Windows task registration. The batch launcher stays at the root for existing schedules. |
| [tests/](../tests/) | Offline tests using temporary folders and fictional listings |
| [docs/](./) | Guides and their [illustrations](assets/) |

## Pick a starting point

<details>
<summary><strong>Improve a search profile</strong></summary>

Copy [the support example](../profiles/_template.json). Give the profile a distinct name and a short location list. Test your matching rules with sample titles. Remove personal search information before sharing.

</details>

<details>
<summary><strong>Report a problem or fix a parser</strong></summary>

[Open an issue](https://github.com/mahesh-mc9/job-tracker/issues) with your Python version, the command you ran and what you expected. Replace names, contacts and identifying text with fictional examples. Include a regression test with code changes.

</details>

<details>
<summary><strong>Improve a guide</strong></summary>

Use a relative link from the current file. Keep assets under **docs/assets/** and explain useful visual details in alt text. Test commands from the project root.

</details>

## Check your changes

From your [activated environment](SETUP.md#open-your-terminal), run the tests. They simulate listings and Telegram calls, so you can work offline.

```sh
python -m unittest -v
```

Stage only the files you intend to share. Then review the proposed commit.

```sh
git diff --cached --check
git diff --cached --stat
git diff --cached
```

- [ ] Tests pass and the staged diff contains only your changes.
- [ ] Guide links work from their own folders.
- [ ] Tokens, chat IDs, local profiles, workbooks, job records and logs stay private.

---

[← Project home](../README.md) &nbsp; · &nbsp; [Next · First search](CLASSIC.md#your-first-search)
