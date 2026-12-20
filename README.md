![CheckMyLaptop](docs/checkmylaptop-banner.webp)

<p align="center">
  <strong>CheckMyLaptop · Free Windows laptop diagnostics</strong><br>
  Find what slowed down your PC, check hardware warnings and follow a step-by-step repair guide.
</p>

<p align="center">
  <a href="https://github.com/raiju365/CheckMyLaptop/releases/latest/download/CheckMyLaptop-Windows-x64.zip"><strong>Windows x64 ZIP</strong></a> ·
  <a href="docs/recording-guide.md"><strong>Sample report</strong></a>
</p>

<p align="center">
  <a href="https://github.com/raiju365/CheckMyLaptop/actions/workflows/ci.yml"><img src="https://github.com/raiju365/CheckMyLaptop/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI on Windows and Linux"></a>
  <a href="https://github.com/raiju365/CheckMyLaptop/releases/latest"><img src="https://img.shields.io/github/v/release/raiju365/CheckMyLaptop?color=3572a5" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-59636e" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#get-started"><strong>Get started</strong></a> ·
  <a href="#repair-guide">Repair guide</a> ·
  <a href="#troubleshooting-guides">Articles</a> ·
  <a href="#command-line">CLI</a> ·
  <a href="docs/diagnostics.md">Diagnostic rules</a> ·
  <a href="docs/panduan-id.md">Bahasa Indonesia</a>
</p>

## Get started

1. **Download** the [Windows 11 x64 ZIP](https://github.com/raiju365/CheckMyLaptop/releases/latest/download/CheckMyLaptop-Windows-x64.zip) and extract the entire folder. Python is included.
2. **Open** `CheckMyLaptop.exe` with your regular Windows account. Keep the files in the folder together.
3. **Try sample** opens a simulated recording without reading your laptop. For a live check, choose **Scan laptop** or **Record performance** and review the permission prompt.

The Windows app is unsigned. See the [release notes and checksums](https://github.com/raiju365/CheckMyLaptop/releases/latest) before running it.

<details>
<summary><strong>Verify the ZIP in PowerShell</strong></summary>

Open PowerShell in the download folder. Compare the result with the ZIP entry in [SHA256SUMS.txt](https://github.com/raiju365/CheckMyLaptop/releases/latest/download/SHA256SUMS.txt). If they differ, discard the download. The checksum only confirms that your copy matches the published file.

```powershell
Get-FileHash .\CheckMyLaptop-Windows-x64.zip -Algorithm SHA256
```

</details>

<details>
<summary><strong>Run from source with Python 3.11+</strong></summary>

On Windows, install [Python](https://www.python.org/downloads/windows/) with Tcl/Tk. [Download the source ZIP](https://github.com/raiju365/CheckMyLaptop/archive/refs/heads/main.zip), extract it, and double-click **CheckMyLaptop.cmd**. No extra Python packages are required. If you prefer Git, run these commands in PowerShell.

```powershell
git clone https://github.com/raiju365/CheckMyLaptop.git
cd CheckMyLaptop
py -3 -m checkmylaptop
```

On Linux or macOS, use `python3 -m checkmylaptop --demo --cli` to explore a simulated health scan. Live diagnostics require Windows.

</details>

## Repair guide

After a scan, open **Repair guide · Panduan** and choose **English** or **Indonesia**. Pick a finding or enter a short symptom such as “my screen flickers” and select **Explore**. The guide explains what Windows recorded, what might cause it, and what to try first. Each path includes a way to check the result and a Microsoft reference.

**No clear finding yet?** Pick a symptom directly. Type “my laptop shuts down” and select **Explore**, or pick **Shuts down or restarts**. Choose what happened last time. **I'm not sure** walks you through Windows reliability history. Use **Change answer** to try another path without scanning again. Never force a shutdown to reproduce the issue.

For example, a storage warning changes meaning as more evidence comes in.

| What the scan found | What to do first |
| --- | --- |
| A drive reports uncorrected errors | If the drive is stable, protect important files. An old error count can persist. |
| The same disk also needed repeated retries since startup | Check the drive and its connection. Keep the result of the manufacturer's short test. |
| Windows also flagged a file system on that disk | Prioritize data recovery. Avoid stress tests, formatting and automatic repairs. |

**Stop using a drive that disappears, makes unusual sounds or fails to read.** Seek data recovery help if important files are at risk.

For a brief freeze, record the affected task for 30 seconds. Open the guide to see when an unusual spike occurred or whether a busy logical CPU and slow disk overlapped. Change one thing and repeat the task to check the result.

- **Still happening** shows the next option and unlocks **Find service**. You can search by city without sharing your device location.
- **Manufacturer** opens the brand's support site where available. In Indonesia, the app can also search published Acer and Advan addresses by city. Coverage varies.
- **Maps near me** opens Google Maps in your browser by default. Confirm the address and model coverage with the manufacturer before visiting. A Maps listing alone cannot establish authorization.

The [local model and diagnostic rules](docs/diagnostics.md#how-the-repair-guide-works) use measurements to choose from 34 written guides. A symptom can select a finding or start a separate guided interview. It cannot establish a hardware failure. The app never applies a repair automatically.

## Troubleshooting guides

- [Why is my Windows laptop slow when CPU usage is low?](docs/guides/slow-windows-laptop.md)
- [How to check laptop battery health in Windows 11](docs/guides/windows-battery-health.md)
- [How to check SSD health and interpret drive warnings](docs/guides/windows-ssd-health.md)
- [When to use Task Manager or CheckMyLaptop](docs/guides/windows-task-manager.md)
- [Cara cek kesehatan laptop Windows 11](docs/guides/cara-cek-kesehatan-laptop.md)

## Investigate a slowdown

A video export stutters, but total CPU usage stays below 50%. Where do you look next?

[Download the 30-second sample](https://github.com/raiju365/CheckMyLaptop/releases/latest/download/CheckMyLaptop-Sample.html) and open it in your browser. The interactive HTML file works offline on simulated data. You can also [follow the walkthrough](docs/recording-guide.md) here on GitHub.

| Measurement | Median | Peak |
| :--- | ---: | ---: |
| Total CPU | 43.03% | 46.30% |
| Busiest logical CPU | **93.39%** | **99.19%** |
| Disk 0 read latency | 34.73 ms | 41.99 ms |

**At the four-second mark**, the busiest logical CPU hits 99.19% and disk reads take 41.99 ms on average. Select **Jump to peak** with **Busiest logical CPU** selected. The process list puts `demo-render` first for CPU use. Switch to private memory and the browser takes the lead. That difference helps you decide which app to investigate first.

### Record and compare your own runs

1. **Capture the pause.** Choose **30 s**, select **Record performance**, approve the recording, and repeat the slow task. Use **Stop** to finish early.
2. **Find the moment.** Open **Performance timeline**, select **Busiest logical CPU**, and click a spike. Sort the process groups by CPU or I/O. Check disk latency and GPU activity at the same point.
3. **Save a baseline.** Read **Report** for recurring patterns and suggested next steps. Select **Save report** and choose JSON.
4. **Test one change.** Close an unused app, for example. Repeat the task on the same laptop and power mode. Select **Compare** and open the first recording.

The recorder samples about once a second. Compare uses the median for typical load and the 95th percentile (P95) for the upper end. A brief spike can change the peak while barely moving the median.

<details>
<summary><strong>What the timeline tracks</strong></summary>

| Area | Available readings |
| :--- | :--- |
| CPU | Total load, each logical processor, queued threads, interrupts, and deferred procedure calls |
| Memory | Available RAM, committed memory, pages read per second, and the nonpaged pool |
| Storage | Read and write latency, throughput, and queue length for each physical disk |
| Graphics | Busiest GPU engine and its type, when the driver provides it |
| Processes | CPU, private memory, read and write rates, handles, and threads grouped by name |
| Network | Incoming and outgoing traffic across interfaces, without sending test traffic |

Process I/O can include files, devices, and network traffic. Interrupt counters alone cannot identify a particular driver. See [how the recorder interprets these measurements](docs/diagnostics.md#performance-recording).

</details>

## Check laptop health

Select **Scan laptop** and open **Diagnostic summary**. Each finding explains what Windows reported and what to check next.

| What you notice | What the scan checks |
| :--- | :--- |
| Windows takes longer to start | Up to ten recent starts, time to reach the desktop, and background startup time |
| The battery runs down faster | Full charge versus design capacity, cycle count, and power status |
| Files open slowly or fail to save | Drive wear, uncorrected errors, retries, free space, and file system warnings |
| Apps freeze or run out of memory | Available RAM, paging, memory limits, and earlier Windows memory test results |
| The screen goes black or Windows restarts | Graphics resets, hardware errors, crashes, and nearby events |
| A device stops working | Device Manager errors, driver versions, and signing status |

The scan also checks network adapters, Windows updates, Secure Boot, TPM, firewall profiles, Defender, and BitLocker.

> **If both a file system warning and drive errors point to the same disk, back up important files first.** Then run the drive manufacturer's diagnostic before deciding whether to replace it.

Open **Scan coverage** to see which checks ran. **Partial** means some readings were missing. **Unavailable** means the app could not assess that item. The [diagnostic rules](docs/diagnostics.md) explain the thresholds and the evidence behind each finding.

## Command line

Run these commands from the source folder in PowerShell. Type `ALLOW` when prompted for a live scan or recording. For scripts, use `--allow` only when you intend to approve that run.

```powershell
# Explore the guide with simulated data in either language
py -3 -m checkmylaptop --demo --guide id
py -3 -m checkmylaptop --demo --record 30 --guide en

# Save a health report and a searchable HTML summary
py -3 -m checkmylaptop --cli --json health.json --html health.html

# Create a recording with app names hidden in the HTML copy
py -3 -m checkmylaptop --record 30 --html timeline.html --hide-apps

# Record the same task before and after one change
py -3 -m checkmylaptop --record 60 --json before.json --csv before.csv
py -3 -m checkmylaptop --record 60 --json after.json

# Compare the saved recordings offline
py -3 -m checkmylaptop --compare before.json after.json
```

The CLI accepts recordings from 3 to 300 seconds. The desktop app offers 15, 30, 60, 120, and 300 seconds.

- **HTML** opens in a browser. Filter scan findings, explore a recording, or print to PDF.
- **TXT** gives you a readable summary from the desktop app.
- **JSON** keeps the full report. Compare accepts two recordings of the same kind, either both live or both simulated. Health scans cannot be compared.
- **CSV** contains individual measurements from a recording for use in a spreadsheet.

<details>
<summary><strong>Optional Windows component verification</strong></summary>

Use a trusted copy in a folder other users cannot modify. Run the app as administrator, select **Verify Windows components**, and start a scan. You can also run this command from an elevated PowerShell window.

```powershell
py -3 -m checkmylaptop --cli --verify-windows
```

Allow up to 15 minutes. Windows writes a servicing log and may also log the quick health check during an elevated scan. Neither check attempts a repair.

</details>

## Privacy and limits

Scans, recordings and symptom matching run locally. Reports are saved only when you ask. Opening references, manufacturer sites or Maps uses the network. Service searches do not include your report or symptom text. See [location permissions and optional Google Places](docs/diagnostics.md#service-search-and-location).

**Review reports before sharing them.** They can include process names, device models, driver versions, event times, and security settings.

When saving a live recording as HTML, choose **Yes** to replace app names with labels. In the CLI, `--hide-apps` affects only the HTML recording. Terminal output, JSON, CSV, and text reports can still include names. Timestamps and activity patterns remain visible.

The app removes its temporary battery report. Exports omit command lines, raw event messages, network addresses, hardware serial numbers, BitLocker keys, and process IDs.

Available readings depend on Windows, firmware, drivers, and permissions. Thermal zones may not reflect CPU or GPU temperatures. A clean scan can miss intermittent faults. Fan tests, stress tests, crash dump analysis, malware scans, and physical checks of the screen or ports require separate tools.

## Contributing

Found a measurement that looks wrong? [Report a bug](https://github.com/raiju365/CheckMyLaptop/issues/new?template=bug_report.md) with your Windows build, steps to reproduce, and a short, reviewed excerpt. For sensitive issues, follow the [security policy](SECURITY.md).

Have a symptom we missed? [Suggest a new check](https://github.com/raiju365/CheckMyLaptop/issues/new?template=diagnostic_request.yml) or read the [contribution guide](CONTRIBUTING.md) to add a diagnostic rule.

<details>
<summary><strong>Development setup and tests</strong></summary>

The health scan uses Windows PowerShell 5.1 and built-in tools. The packaged app includes a Go helper for short performance checks, with a PowerShell fallback. The recorder works independently.

Run the tests and simulated reports with Python 3.11 or newer. On Windows, replace `python3` with `py -3`.

```sh
python3 -m unittest discover -s tests -v
python3 -m checkmylaptop --demo --cli
python3 -m checkmylaptop --demo --record 30 --json demo.json
```

</details>

If CheckMyLaptop helped you solve a problem, consider starring the project on GitHub.

## License

CheckMyLaptop is available under the [MIT License](LICENSE).
