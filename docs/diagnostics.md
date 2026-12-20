# Diagnostic rules

CheckMyLaptop collects 11 sections after explicit consent. The optional Windows component-store verification has its own coverage entry. A failed query is marked unavailable and the remaining checks still run. Reports sort findings by severity and preserve the observations that triggered each rule. JSON report schema version 2 retains the existing fields and adds `administrator`, `conclusions` and `measurements.diagnostic_details`.

| Finding | Evidence and interpretation |
| --- | --- |
| Storage needs attention | Windows reports warning/unhealthy status, or the drive reports at least one uncorrected read/write error. The raw error count may be historical. At least two Event ID 153 retries tied to that Windows disk number during the current boot add supporting evidence when Windows exposes the device reference. Disk numbers can be reassigned, especially for removable drives. |
| Storage interruptions | Selected disk/controller events within the 14-day window. Possible causes include the drive, controller, driver or connection. |
| Reduced battery capacity | Reported full-charge capacity is below 75% of design capacity. This is a screening threshold and should be compared with actual runtime. |
| Low free space | Free space is below the lesser of 10% of the system volume or 15 GiB. |
| Memory pressure with disk activity | At least 60% of the scan samples, with a minimum of three, have available RAM below the lesser of 1,024 MiB or 10% of visible memory, at least 50 pages input per second and a disk queue of at least one. Paging counters include reads other than the pagefile. |
| Low available memory | At least 60% of the scan samples, with a minimum of three, meet the low-memory condition, with weaker evidence linking it to disk activity. |
| High memory commit | Commit reaches at least 90% of its reported limit in at least 60% of samples, with a minimum of three. A combined low-RAM finding requires both conditions to coincide in those samples. |
| Sustained CPU use or disk queue | CPU load reaches 90%, or the combined disk queue reaches two, in at least 60% of samples, with a minimum of three. Disk queue alone can reflect normal work. |
| Memory test errors | Windows Memory Diagnostic Event ID 1202. The application reads past results. |
| Graphics recovery near a crash | A display recovery was logged within two minutes of a bugcheck report. A crash dump can help investigate whether the two events share a cause. |
| Graphics recovery | Display Event ID 4101. Timeout and recovery can have software or hardware causes. |
| Hardware error reports near a crash | Selected WHEA IDs (18, 20, 46) appear within two minutes of a bugcheck report. Compare the original records in diagnostics before attributing the crash to any component. |
| Hardware events | Selected WHEA events, including some corrected errors. The events alone do not identify a part to replace. |
| System crash or unexpected shutdown | Selected bugcheck reports or Kernel-Power Event ID 41. Event 41 records an unclean shutdown. |
| Device problem | A present Plug and Play device has a nonzero configuration-manager code other than intentionally disabled (22). |
| File-system warning | A local fixed volume has its dirty flag set, or Windows logged a selected NTFS corruption event. The dirty flag can also follow an interrupted shutdown. |
| Firmware frequency limit | Kernel-Processor-Power Event ID 37 records firmware limiting CPU speed. It does not distinguish power policy, heat, or other platform limits. |
| Windows servicing | Reports component-store health, recorded installation failures and reboot indicators. The optional Administrator verification uses DISM ScanHealth; the quick query reads previously recorded health. An update failure can be historical. |
| Virtual-memory exhaustion | Windows logged Resource-Exhaustion-Detector Event ID 2004. Correlation with current performance depends on measurements from the current scan. |
| Local network addressing | An active physical adapter has only link-local IPv4 addressing and Windows reports limited connectivity on both address families. The finding does not imply a DHCP fault on networks designed for local traffic. |

## Diagnostic summary

`corroborated` means compatible observations support a specific condition. For example, a dirty volume and a storage warning must map to the same single Windows disk. Low RAM, paging and disk activity must overlap in repeated samples for a memory-pressure conclusion. Historical memory-exhaustion events add context to the live measurements.

`possible association` indicates that the observations warrant a joint investigation. A crash close to graphics or WHEA events and servicing corruption alongside update failures fall in this category. A single unclean shutdown, for example, leaves the cause undetermined. Multiple independent issues can appear in one report.

The event collector fetches at most 80 matching records per provider query from the last 14 days. The app starts eight live performance samples alongside the other checks, with approximately one second or more between sample starts. If the parallel samples meet a sustained CPU, memory, commit or disk queue threshold, it repeats all eight samples after the other collectors finish and uses the isolated measurements for the report. If that recheck fails, performance coverage is marked unavailable. Both paths finish before any requested DISM verification. Process names are grouped and ranked by total resident working set, which can double-count shared pages. Changes compare name groups rather than individual processes. A name entering or leaving the tracked groups, or a change in the number of running instances, can affect the comparison.

The Go collector reads Windows PDH and Win32 APIs after consent. If the helper or its required data is unavailable, the app uses the PowerShell performance collector. The JSON field `measurements.performance_source` records the collector used. Native throughput and latency combine all physical disks. Latency medians use only samples with reported activity in that direction. These measurements help describe the workload and do not identify a failing disk by themselves. Process totals cover processes the current Windows session could read.

The storage collector first queries reliability counters using the Windows disk object. If the key counters are missing, it retries through a physical disk object when a unique device identifier matches. The identifier is used locally and omitted from exported reports. Missing counters remain visible as partial coverage.

Network counters reflect adapter statistics reported by Windows. The scan sends no traffic and does not test internet reachability. The scan does not change workload or run a stress test.

ACPI thermal zones are firmware-defined and may have no direct mapping to the CPU or GPU. Windows protection statuses are local configuration observations. Defender can be passive on a device using another antivirus, and unavailable checks may require Administrator access or hardware support.

## Startup and drive checks

- Startup history reads up to ten records from Diagnostics-Performance event 100, newest first. A finding needs at least six valid records. The median of the latest three starts must exceed the earlier median by at least 15 seconds and be at least 1.5 times as long. Windows can omit this log. Updates, power state and startup tasks can affect these times.
- Drive wear from 90% through 100% triggers a reminder to check the manufacturer's endurance estimate. Unknown and out-of-range values do not trigger it. Power-on hours and maximum temperature are historical counters. Each device decides what it exposes.
- Other fixed volumes use the same low-space threshold as the Windows volume. Small recovery partitions without drive letters are outside this check.
- During a scan, a read or write latency of at least 25 ms counts only when that direction is active and the combined average disk queue is at least one. The scan uses the same repetition threshold as the other performance findings. Recording separates individual disks.

## Performance recording

The recorder reads Windows Performance Data Helper (PDH) counters directly. It primes the query once, then samples at roughly one-second intervals without the other scan collectors running. The requested duration limits the number of samples. Slow queries may leave fewer samples. Check actual elapsed times in the output. Stopping early keeps completed samples. If a query fails after recording starts, the report marks the result as partial.

All thresholds here are screening heuristics. A pattern must occur in at least 60% of the captured intervals and at least three intervals. Missing readings do not count toward a match. An occasional peak still appears in the timeline.

| Pattern | Evidence in the same interval |
| --- | --- |
| High CPU | Total processor time reaches 90%. |
| Localized CPU load | The busiest logical processor reaches 90% while total processor time stays below 70%. The busiest processor can change each second. |
| Interrupt or deferred procedure load | Either total interrupt time or total DPC time reaches 10%. This cannot identify a driver. |
| Busy GPU | The busiest engine reaches 95%. The recorder sums process use of a single engine on one adapter, caps that engine at 100%, then selects the busiest engine. |
| High commit | Committed memory reaches 90% of the reported limit. |
| Slow reads or writes | A single disk has at least 25 ms of average latency during active transfers in that direction and an average queue of at least one. Disk numbering is local to the recording. |

### Reading the results

- The JSON recording uses `kind: recording`, schema 1. It contains the actual sample offsets, summary statistics, per-disk readings, process peaks and findings. The separate health scan retains schema 2.
- Process counters are matched by Windows instance name and PID across adjacent snapshots. Unmatched instances, Idle, System and the recorder itself are excluded. The app drops IDs before reporting. It groups remaining instances by name and divides CPU usage by the number of logical processors. It keeps the union of the five highest active groups for each of CPU, read rate, write rate, private bytes, handles and threads per sample. Short-lived processes may be missed. I/O includes nondisk traffic.
- Network rates sum interfaces, including virtual interfaces. A transfer can appear on more than one interface. These rates are not a speed test.
- CSV stores one numeric reading per row with elapsed time, scope, instance, metric, value and demo status. Display units are in the metric names. JSON also includes the GPU engine type.
- The median, nearest-rank 95th percentile and peak use available measurements. Latency excludes inactive intervals. The comparison recomputes system statistics from two recording files of up to 32 MiB each. Each metric needs at least three readings covering at least 60% of each recording. Reports contain no unique machine identifier, so the operator must ensure both runs used the same machine. Differences are after minus before.
- **Compare** in the desktop app uses a saved recording as the baseline and the current recording as the second run. Saving the report exports only the current run. To keep the comparison as text, run `py -3 -m checkmylaptop --compare before.json after.json > changes.txt`.

## How the repair guide works

The guide has three local components. None needs a login or a cloud model.

1. [Rules](../checkmylaptop/guidance.py) combine measurements and select [written instructions](../checkmylaptop/playbook.py). Each path has an interpretation, steps, a retest, an alternative and a Microsoft background reference. These rules are project heuristics. A reference explains the underlying Windows feature and does not certify a diagnosis.
2. A small [multinomial Naive Bayes classifier](../checkmylaptop/symptoms.py) uses a hand-labelled English and Indonesian vocabulary to rank short symptom descriptions. It checks only the first 500 characters. A low score margin, unknown terms or a missing matching finding can leave the complaint unmatched. The classifier cannot add a finding or bypass urgent priorities. Separate safety wording for possible smoke, swelling or burning directs users to stop testing and seek help.
3. The [peak detector](../checkmylaptop/anomaly.py) compares each signal with its own recording. It needs at least 15 usable samples and 80% coverage for that signal. The maximum must exceed or equal 90% for total or busiest logical CPU, 95% for GPU, or 10% for DPC or interrupt time. Its distance from the third nearest other value must be at least six median absolute deviations and at least 35 percentage points for CPU or GPU, or 6 for DPC or interrupts. The guide reports the strongest qualifying peak with its timestamp and median. A short peak can be routine.

### When the scan is inconclusive

The desktop [symptom interview](../checkmylaptop/triage.py) works even when no rule fires. An unexpected shutdown opens six follow-up choices covering battery power, charging, heavy use, display loss, restart and uncertainty. Other unmatched descriptions open a symptom menu. Safety alerts and urgent findings take priority. The answers provide conditional advice and never change the scan, export, or send the complaint.

### Combining findings

- A storage warning can be reinforced by two or more disk event 153 retries in the current boot on that disk. A dirty volume only joins this path when it maps unambiguously to the same disk. Earlier log entries and warnings from other disks stay separate.
- The combined memory path requires low available memory, at least 50 incoming pages per second, a disk queue of at least one and commit at or above 90% in the same samples. The threshold is 60% of all samples, rounded up, with a minimum of three. A Windows Memory Diagnostic failure is a separate hardware lead.
- During recording, a busy logical processor and queued disk latency must coincide in at least 60% of all samples, with a minimum of three. The rule keeps each disk separate and requires overall CPU below 70%, busiest logical CPU at least 90%, queue at least one and read or write latency at least 25 ms.
- The startup guide compares post-boot time with the overall regression. If the increase after the desktop appears accounts for at least 60% of the slowdown, start with optional startup apps. Missing phase data keeps the diagnosis general.

## Service search and location

After the initial instructions, **Still happening** shows a fallback and enables service lookup. A possible immediate safety hazard can skip further testing. The app suggests a brand using the scan's manufacturer and model. Recordings carry no model, so choose a brand manually. Check the selected brand before searching.

| Action | Information used |
| --- | --- |
| Manufacturer | Opens the brand's Indonesian support page in the browser. Ten support links are included. |
| Search city for Acer or Advan | Downloads a public manufacturer directory after confirmation and filters the page locally. Only addresses present in the returned HTML are available. Dynamic or paginated entries can be missing. |
| Google Maps in the browser | Opens a [Maps search](https://developers.google.com/maps/documentation/urls/get-started) after confirmation. The search contains the brand and city, a selected service address, or “near me”. Browser location permissions apply. |
| Optional Google Places | A separate confirmation allows a one-time Windows location reading and a [Text Search](https://developers.google.com/maps/documentation/places/web-service/text-search). The request includes a brand query and a location bias centered on coordinates rounded to 0.01°. The 30 km bias is a preference, so results can fall outside that area. |

The app works without a key. To show Google candidates inside the desktop app, set the process environment variable `CHECKMYLAPTOP_PLACES_KEY` to your own key for Places API (New). Restrict the key to the required API, set usage limits and check Google billing first. Never put a key in the repository, shared ZIP or bug reports. A missing key uses browser Maps. If Windows location or the API is unavailable, use a city or open the manufacturer site.

The app requests up to five candidates and displays operational listings with a matching brand name and address. “Operational” does not mean open now. Verify authorization, hours, model support and warranty terms directly with the manufacturer. Neither local reports nor exports include the complaint, search results, API key or coordinates. External sites may retain visits and searches under their own privacy policies.

## Upstream references

- [Windows Performance Data Helper](https://learn.microsoft.com/en-us/windows/win32/perfctrs/using-the-pdh-functions-to-consume-counter-data)

- [Windows PowerCfg options](https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/powercfg-command-line-options)
- [Storage reliability counters](https://learn.microsoft.com/en-us/powershell/module/storage/get-storagereliabilitycounter)
- [Windows hardware error events](https://learn.microsoft.com/en-us/windows-hardware/drivers/whea/whea-hardware-error-events)
- [Graphics timeout detection and recovery](https://learn.microsoft.com/en-us/windows-hardware/drivers/display/timeout-detection-and-recovery)
- [Troubleshooting Kernel-Power Event ID 41](https://learn.microsoft.com/en-us/troubleshoot/windows-client/performance/event-id-41-restart)

- [Windows memory counters](https://learn.microsoft.com/en-us/windows/win32/memory/memory-performance-information)
- [Windows network adapter statistics](https://learn.microsoft.com/en-us/powershell/module/netadapter/get-netadapterstatistics)
- [Win32_LogicalDisk and the VolumeDirty flag](https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-logicaldisk)
- [Firmware processor limits and Event ID 37](https://learn.microsoft.com/en-us/troubleshoot/windows-server/setup-upgrade-and-drivers/event-id-37-windows-kernel-processor-power)
- [DISM CheckHealth and ScanHealth](https://learn.microsoft.com/en-us/powershell/module/dism/repair-windowsimage)
- [Secure Boot status and permissions](https://learn.microsoft.com/en-us/powershell/module/secureboot/confirm-securebootuefi)
