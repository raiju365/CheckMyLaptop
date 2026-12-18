# CheckMyLaptop

Find out why a Windows laptop feels slow, takes longer to start, or runs out of battery sooner than it used to.

**Scan laptop** checks hardware and Windows history. **Record performance** captures what happens while you repeat a slow task. You can save the results and compare two recordings without sending either one anywhere.

[Get started](#get-started) | [Investigate a slowdown](#investigate-a-slowdown) | [How the checks work](docs/diagnostics.md) | [Panduan Bahasa Indonesia](docs/panduan-id.md)

![Performance timeline in demo mode showing the busiest logical processor and the process groups active at the selected time](docs/performance-timeline.png)

*In this demo, one logical processor reaches 94% while the overall CPU load is below 50%. Select a point on the graph to see which apps were busy at that moment.*

## Get started

### Windows app

Download the Windows x64 ZIP from [Releases](https://github.com/raiju365/CheckMyLaptop/releases) when available. You can also sign in to GitHub, open a successful [Windows build](https://github.com/raiju365/CheckMyLaptop/actions/workflows/release.yml), and download **CheckMyLaptop-Windows-x64** under **Artifacts**. Build artifacts expire and may contain changes still under review.

Extract the download. If it contains another ZIP and a checksum file, extract the inner ZIP as well. Keep the entire app folder together and open **CheckMyLaptop.exe**. Start with your normal Windows account.

### From source

On Windows 11, install Python 3.11 or newer with Tcl/Tk. [Download the source](https://github.com/raiju365/CheckMyLaptop/archive/refs/heads/main.zip), extract it, and double-click **CheckMyLaptop.cmd**. If you use Git, run these commands in PowerShell instead.

```powershell
git clone https://github.com/raiju365/CheckMyLaptop.git
cd CheckMyLaptop
py -3 -m checkmylaptop
```

No third-party Python packages are required to run the app. The full scan uses Windows PowerShell 5.1 and built-in Windows tools. The packaged app also includes a Go helper for the short performance check. Source builds fall back to PowerShell if the helper is missing. The recorder works independently of that helper.

To explore the interface without reading your computer, run `py -3 -m checkmylaptop --demo`. All demo readings are simulated.

## Investigate a slowdown

1. Choose a recording length. Start with **30 s** for a short pause or **120 s** for a longer task.
2. Select **Record performance** and approve the local recording. Repeat the action that usually feels slow. Select **Stop** if you finish early.
3. Open **Performance timeline**. Pick a metric, then click the graph or move the slider. Select a table heading to sort the process groups at that moment.
4. Open **Report** to see repeated patterns, short peaks, and suggested next steps. **Save report** before starting another run.
5. To test a change, save the first recording as JSON. Change one thing, repeat the same task, then select **Compare** and open the first JSON file.

For example, if a video export stutters, compare the busiest logical CPU with total CPU usage. Then inspect GPU activity and disk latency at the same time. A busy app is a useful lead. A second recording can help you check whether it explains the slowdown.

| Question | Where to look |
| --- | --- |
| Is one CPU thread limiting my task? | Compare total CPU, each logical processor, and the queue of threads waiting to run. |
| Are drivers taking up CPU time? | Look at time spent handling interrupts and deferred procedure calls. These counters cannot identify a specific driver. |
| Is Windows running low on memory? | Check available RAM, committed memory, pages read from disk, and memory reserved by the kernel. |
| Which drive is responding slowly? | Compare read and write latency with queue length and throughput for each physical disk. |
| Is the GPU busy? | Inspect the busiest GPU engine, such as 3D or video decoding, when the driver exposes it. |
| Which apps were active? | Review CPU, private memory, read and write rates, handles, and threads by process group. Process I/O can include files, devices, and network traffic. |
| Was there a burst of network activity? | Check incoming and outgoing data rates across interfaces. The app does not send test traffic. |

The recorder samples about once a second. The **median** describes a typical reading. **P95** is the value at or below which at least 95% of readings fell. A short spike can appear in the peak even when the median barely changes. Compare recordings on the same computer with the same power mode and workload.

## Check laptop health

Select **Scan laptop**, approve the scan, and start with **Diagnostic summary**. Each finding includes the evidence and a suggested next step. Open **Scan coverage** in the report to see what Windows could provide.

| Area | What the scan checks |
| --- | --- |
| Startup | Up to ten recent Windows starts, time to reach the desktop, background startup time, and the number of startup apps when available |
| Battery and power | Full charge versus design capacity, cycle count, AC power, firmware speed limits, and available thermal zones |
| Storage | Drive health, reported wear, power-on hours, temperature, uncorrected errors, retries, free space, and file-system warnings |
| CPU and memory | Cores and logical processors, reported clock speed, RAM modules, paging, memory pressure, and previous Windows memory test results |
| Devices and drivers | Device Manager errors, installed driver versions, and signing status |
| Windows reliability | Hardware errors, graphics resets, crashes, failed updates, pending restarts, and component-store health |
| Network and protection | Adapter status, packet errors, Secure Boot, TPM, firewall profiles, Defender, and BitLocker status |

If a volume has a file-system warning, CheckMyLaptop checks whether the same physical disk also reports errors. When both point to the same drive, **back up important files first**. A warning alone does not prove a drive has failed.

A **partial** result means some readings were missing. **Unavailable** means the check could not assess that item. A clean report cannot rule out an intermittent fault.

## Command line

Run these examples from the source directory. For a live check, type `ALLOW` when prompted. Use `--allow` only when you intend to authorize that specific run in a script.

```powershell
# Run a health scan and save the results
py -3 -m checkmylaptop --cli --json health.json

# Record for one minute and keep the individual samples
py -3 -m checkmylaptop --record 60 --json before.json --csv before.csv

# Repeat the same task after making one change
py -3 -m checkmylaptop --record 60 --json after.json
py -3 -m checkmylaptop --compare before.json after.json
```

The desktop recorder offers 15, 30, 60, 120, and 300 seconds. The terminal accepts any whole number from 3 to 300 seconds. Save as **TXT** for a readable summary, **JSON** for the complete report, or **CSV** for individual recording measurements. Compare accepts two recording files. It does not compare health scans or mix live and simulated data.

### Optional Windows verification

For a deeper check of the Windows component store, use a trusted copy in a folder other users cannot modify. Run the app as administrator, select **Verify Windows components**, then start a scan. From an elevated PowerShell window, run `py -3 -m checkmylaptop --cli --verify-windows`.

This verification can take up to 15 minutes. Windows writes a servicing log and may also log the quick health check during an elevated scan. Neither check attempts a repair.

## Privacy and limits

CheckMyLaptop runs locally. It asks for permission before each live scan or recording, removes its temporary battery report, and only saves reports when you request an export. Review reports before sharing them. They may contain process names, device models, driver versions, event times, and security settings.

The collectors omit command lines, raw event messages, network addresses, hardware serial numbers, and BitLocker keys. The recorder uses process IDs locally to match readings and leaves those IDs out of exports.

Windows and its drivers decide which counters are available. Firmware thermal zones may not reflect CPU or GPU temperatures. Fan tests, stress tests, crash dump analysis, malware scans, and physical checks of ports or the display require separate tools.

## Development

Live collection requires Windows. You can run tests and simulated reports on Linux or macOS with Python 3.11 or newer.

```sh
python3 -m unittest discover -s tests -v
python3 -m checkmylaptop --demo --cli
python3 -m checkmylaptop --demo --record 30 --json demo.json
```

[Diagnostic rules](docs/diagnostics.md) | [Build and contribution guide](CONTRIBUTING.md) | [Security](SECURITY.md) | [MIT License](LICENSE)
