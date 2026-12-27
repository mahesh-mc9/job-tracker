# Contributing

Use the [setup guide](SETUP.md) to create a virtual environment. Keep personal settings in profile.local.json. Shared examples belong in profiles/ and should use public search terms and no credentials.

Before submitting changes, run these commands from the repository root.

```sh
python -m unittest -v
git diff --cached --check
git diff --cached --stat
```

The tests run in temporary directories with simulated job listings and Telegram calls. They check profile selection, search locations, workbook generation, application notes, repeat runs and notification behavior.

Review the staged diff. Exclude bot tokens, generated files, local profiles, contact records and logs. Report parser failures with a minimal sanitized example and the Python version. Include a regression test for changed behavior.
