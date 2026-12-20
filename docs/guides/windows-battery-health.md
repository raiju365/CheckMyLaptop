# How to check laptop battery health in Windows 11

A laptop can show 100% charge and still last half as long as it did when new. Windows measures the charge against the battery's current capacity. To check wear, compare that capacity with the amount of energy the battery was designed to hold.

## Get a battery report from Windows

Open PowerShell and run these two commands. The first saves a report to your Windows profile. The second opens it in your default browser.

```powershell
powercfg /batteryreport /output "$env:USERPROFILE\battery-report.html"
Start-Process "$env:USERPROFILE\battery-report.html"
```

Find **Installed batteries**. Write down **Design capacity** and **Full charge capacity** for the same battery. Both readings should use the same units, usually mWh. On laptops with more than one battery, check each pack separately.

## Estimate remaining capacity

Divide full charge capacity by design capacity and multiply by 100. In the CheckMyLaptop demo, a battery that originally held 50,000 mWh now holds 31,000 mWh.

```text
31,000 / 50,000 × 100 = 62% capacity remaining
100% - 62% = 38% estimated wear
```

That battery can now store about 62% of its original energy. Actual runtime also depends on screen brightness, graphics use, power mode and background work. A charge limit set by the manufacturer can stop charging at 80% even on a healthy pack.

## Check whether the change is recent

Review **Battery capacity history** in the Windows report. A sustained drop over several weeks is more informative than a single reading. If capacity is stable but runtime changed suddenly, check battery usage by app under Settings, System, Power & battery.

In CheckMyLaptop, select **Scan laptop** and look for **Battery reports reduced capacity**. The scan flags a full charge below 75% of design capacity. This is a screening threshold. Compare it with actual runtime and the manufacturer's battery test before deciding to replace the pack.

If Windows omits either capacity or reports zero design capacity, skip the calculation. Missing cycle counts are common. If the battery is swollen or visibly damaged, stop using the laptop and contact the manufacturer for safe service.

[Microsoft battery care guidance](https://support.microsoft.com/en-us/windows/caring-for-your-battery-in-windows-2db3e37f-5e7d-488e-9086-ed15320519e4) · [Windows powercfg documentation](https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/powercfg-command-line-options)
