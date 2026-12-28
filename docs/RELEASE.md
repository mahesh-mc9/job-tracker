[MC Scout](../README.md) · [Contributing](CONTRIBUTING.md)

# Build a release

## 1. Prepare a clean Windows x64 environment

Use Python 3.13 in a dedicated build environment. Set the version in **scout/__init__.py**, update the change log and refresh bundled notices when dependency versions change. Use a matching v-prefixed Git tag.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install openpyxl==3.1.5 pyinstaller==6.22.3
python -m unittest -v
.\scripts\build_windows.ps1
python scripts/build_demo.py
```

## 2. Verify the candidate

- [ ] Open the demo without network access. Confirm reset restores the fictional jobs.
- [ ] Launch the executable with a temporary home and port. Try adding a job, reloading, ranking, filtering and exporting a workbook.
- [ ] Check live results separately from offline tests. Report unavailable sources. Use a dedicated bot if testing delivery.
- [ ] Check installation and removal in a disposable Windows account. Preserve the workspace during upgrades.
- [ ] Review the staged file list, source archive and release downloads for personal information and credentials.

- [ ] Wait for **Release checks** on the candidate commit. The workflow creates its own disposable Docker volume, checks a full container replacement and removes the test volume.
- [ ] Verify the Telegram test opens the multipart workbook in memory. Never send a release test to a real group without permission.

## 3. Publish

Create a GitHub release for the tested commit. Attach **MC_Scout_Setup.exe**, **MC_Scout_Demo.html**, **MC_Scout_Source.zip** and **SHA256SUMS**. Keep these names stable so the README download links continue to work. Build the source ZIP from the release tag and regenerate the checksum list after producing all files.

```powershell
git archive --format=zip -o dist/MC_Scout_Source.zip HEAD
Get-ChildItem dist/MC_Scout* -File | ForEach-Object {
    $digest = (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower()
    "$digest  $($_.Name)"
} | Set-Content dist/SHA256SUMS -Encoding ascii
```
