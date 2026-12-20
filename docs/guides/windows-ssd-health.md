# How to check SSD health in Windows 11

A slow file copy and a failing drive can look similar. Start with Windows drive health, then check whether the slowdown lines up with heavy disk activity or recorded errors.

## Protect your files first

If files have started disappearing, the drive disconnects, or Windows reports a critical storage warning, back up irreplaceable files before running tests. If the drive cannot be read reliably and the files are essential, consider professional recovery before further use.

## Read the drive status

Open PowerShell and list the physical drives Windows can see. Match the model and capacity to the drive you want to inspect.

```powershell
Get-PhysicalDisk | Select-Object FriendlyName, MediaType, HealthStatus, OperationalStatus, Size
```

For additional counters, run the following read-only command. Some drivers, USB enclosures and storage controllers expose only a subset of these values. Access can also depend on permissions.

```powershell
Get-PhysicalDisk | Get-StorageReliabilityCounter |
  Select-Object DeviceId, Temperature, Wear, PowerOnHours, ReadErrorsUncorrected, WriteErrorsUncorrected
```

- **HealthStatus** summarizes the status available to Windows. A healthy result cannot rule out intermittent problems.
- **Wear** estimates endurance already consumed when supported. Confirm the interpretation with the SSD manufacturer's utility.
- **Uncorrected errors** may be historical. New errors or repeated retries during ordinary use deserve prompt attention.
- **Empty fields** mean the counter was unavailable. Treat them as unknown.

## Match a warning to the right disk

In CheckMyLaptop, choose **Scan laptop**. Look for file system warnings, drive errors and the mapping between the affected volume and physical disk. An interrupted shutdown can leave a volume marked dirty. A separate drive reporting an error does not explain that flag.

When both warnings point to the same drive, back up important files and use the drive manufacturer's diagnostic. Avoid relying on the disk number across restarts or after reconnecting external drives.

## Investigate slow reads

If there are no urgent warnings, use **Record performance** during a slow file operation. Check read latency and queue length on the same disk at the same time. Compare those readings with a quiet interval. High latency during a busy transfer can reflect competing work, even on a healthy SSD.

[Microsoft storage reliability counters](https://learn.microsoft.com/en-us/powershell/module/storage/get-storagereliabilitycounter) · [Get-PhysicalDisk reference](https://learn.microsoft.com/en-us/powershell/module/storage/get-physicaldisk)
