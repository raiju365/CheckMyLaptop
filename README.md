![CheckMyLaptop](docs/checkmylaptop-banner.webp)

<p align="center">
  <strong>Windows laptop diagnostics</strong><br>
  Check battery and drive health, trace slowdowns, and compare runs. Your data stays local.
</p>

<p align="center">
  <a href="https://github.com/raiju365/CheckMyLaptop/actions/workflows/ci.yml"><img src="https://github.com/raiju365/CheckMyLaptop/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI on Windows and Linux"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11%2B-3572a5" alt="Python 3.11 or newer"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-59636e" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#get-started"><strong>Get started</strong></a> ·
  <a href="#investigate-a-slowdown">Walkthrough</a> ·
  <a href="#command-line">CLI</a> ·
  <a href="docs/diagnostics.md">Diagnostic rules</a> ·
  <a href="docs/panduan-id.md">Bahasa Indonesia</a>
</p>

## Get started

1. On Windows 11, install [Python 3.11 or newer](https://www.python.org/downloads/windows/) with Tcl/Tk. No extra Python packages are required.
2. [Download the source ZIP](https://github.com/raiju365/CheckMyLaptop/archive/refs/heads/main.zip), extract it, and double-click **CheckMyLaptop.cmd**.
3. Choose **Scan laptop** for a health check or **Record performance** to capture a slowdown. Both ask for permission before reading live data.

Start with your normal Windows account. If you prefer Git, use PowerShell for step 2.

```powershell
git clone https://github.com/raiju365/CheckMyLaptop.git
cd CheckMyLaptop
py -3 -m checkmylaptop
```

<details>
<summary><strong>Windows x64 preview without Python</strong></summary>

1. Sign in to GitHub and open the latest successful [Windows release build](https://github.com/raiju365/CheckMyLaptop/actions/workflows/release.yml).
2. Under **Artifacts**, download **CheckMyLaptop-Windows-x64**. Extract the download, then extract the ZIP inside it.
3. Keep the extracted folder together and open **CheckMyLaptop.exe**.

Preview builds expire and may include changes still under review. Published builds appear on the [Releases page](https://github.com/raiju365/CheckMyLaptop/releases).

</details>

<details>
<summary><strong>Try the demo with simulated data</strong></summary>

From the source folder, run `py -3 -m checkmylaptop --demo` to explore the desktop app with simulated data. For a sample report in the terminal, run `py -3 -m checkmylaptop --demo --cli`.

On Linux or macOS, use `python3 -m checkmylaptop --demo --cli`. Live diagnostics require Windows.

</details>

## Investigate a slowdown

A video export stutters, but total CPU usage stays below 50%. Where do you look next?

In the **30-second demo**, one logical processor approaches 100% while the rest have capacity to spare. Run `py -3 -m checkmylaptop --demo --record 30` from the source folder to reproduce these simulated readings.

| Measurement | Median | Peak |
| :--- | ---: | ---: |
| Total CPU | 43.03% | 46.30% |
| Busiest logical CPU | **93.39%** | **99.19%** |
| Disk 0 read latency | 34.73 ms | 41.99 ms |

**At the four-second mark**, the busiest logical CPU hits 99.19% and disk reads take 41.99 ms on average. In the desktop demo, record 30 seconds and click that point on the timeline. You’ll see `demo-render` at the top of the CPU column. On a real laptop, that’s the app you’d investigate first.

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
# Save a health report
py -3 -m checkmylaptop --cli --json health.json

# Record the same task before and after one change
py -3 -m checkmylaptop --record 60 --json before.json --csv before.csv
py -3 -m checkmylaptop --record 60 --json after.json

# Compare the saved recordings offline
py -3 -m checkmylaptop --compare before.json after.json
```

The CLI accepts recordings from 3 to 300 seconds. The desktop app offers 15, 30, 60, 120, and 300 seconds.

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

CheckMyLaptop runs locally and saves reports only when you ask. **Review reports before sharing them.** They can include process names, device models, driver versions, event times, and security settings.

The app removes its temporary battery report. Exports omit command lines, raw event messages, network addresses, hardware serial numbers, BitLocker keys, and process IDs.

Available readings depend on Windows, firmware, drivers, and permissions. Thermal zones may not reflect CPU or GPU temperatures. A clean scan can miss intermittent faults. Fan tests, stress tests, crash dump analysis, malware scans, and physical checks of the screen or ports require separate tools.

## Contributing

Found a measurement that looks wrong? [Report a bug](https://github.com/raiju365/CheckMyLaptop/issues/new?template=bug_report.md) with your Windows build, steps to reproduce, and a short, reviewed excerpt. For sensitive issues, follow the [security policy](SECURITY.md).

See the [contribution guide](CONTRIBUTING.md) for Windows packaging and how to add a diagnostic rule.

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

## License

CheckMyLaptop is available under the [MIT License](LICENSE).
