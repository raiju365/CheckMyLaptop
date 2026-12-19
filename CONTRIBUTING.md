# Contributing to CheckMyLaptop

Use GitHub Issues for reproducible problems and requests for new diagnostic checks. Include the app version, Windows build, affected check and steps to reproduce. Share only relevant excerpts of reports you have reviewed. Avoid posting raw Windows logs or identifiers.

Run `python -m unittest discover -s tests -v` before opening a pull request. For a new diagnostic rule, include synthetic evidence for both a matching and a nonmatching case. Document the data source, threshold and circumstances where the rule should return an inconclusive result. Keep Windows collection read-only and treat unavailable data as unknown.

## Offline reports

The app uses the Python standard library. Browser tests use Playwright as a development tool. With Chrome or Chromium installed, run the following commands from the repository root.

```sh
python -m pip install playwright==1.55.0
python tests/browser_smoke.py
```

The test uses synthetic data and checks time selection, process ranking, hidden names, finding filters, narrow screens, PDF creation, and unexpected network requests. If your system does not provide Chrome or Chromium on the search path, run `python -m playwright install chromium` first.

## Windows packaging

Use Windows x64 with Python 3.12, Tcl/Tk and Go 1.25. Run these commands in PowerShell.

```powershell
Push-Location native/performance
go build -trimpath -o ../../build/checkmylaptop-performance.exe .
Pop-Location
py -3.12 -m pip install -r requirements-build.txt
py -3.12 -m PyInstaller --clean --noconfirm --onedir --windowed --name CheckMyLaptop --collect-data checkmylaptop --add-binary "build/checkmylaptop-performance.exe;checkmylaptop" run_checkmylaptop.py
```

Launch `dist/CheckMyLaptop/CheckMyLaptop.exe` and verify a live scan and export on a Windows laptop before sharing a build. The release workflow tests the collectors and packaged app on a hosted Windows runner. Physical battery, thermal, and driver readings still need device testing.

## Release checklist

1. Match the version in `pyproject.toml` and `checkmylaptop/__init__.py`. Check CI and run **Windows release build** manually before tagging.
2. Push the matching `vX.Y.Z` tag. The workflow checks the version, runs the packaged app, verifies the ZIP and checksums, and creates a draft.
3. Review the draft assets. Only the Windows ZIP, simulated HTML recording, and checksum list belong in a public release. Keep all live runner reports private.
4. Check the release notes, signing status, and known limitations. After publishing, confirm the README links download the intended assets.
