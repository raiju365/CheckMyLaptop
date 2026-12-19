# Why can a laptop stutter at 46% CPU?

A single busy thread can hold up an export while other processors have time to spare. This walkthrough uses a simulated 30-second recording so you can inspect the same readings on any device.

[Download the interactive sample](https://github.com/raiju365/CheckMyLaptop/releases/latest/download/CheckMyLaptop-Sample.html) and open the file in a browser. The sample runs offline. It cannot inspect your laptop.

![The sample report at four seconds, with the busiest logical processor at 99.19% and demo-render leading the CPU list.](sample-report.png)

## Follow the slow interval

1. Select **Busiest logical CPU** and **Jump to peak**. The first peak occurs at **4 s**.
2. Switch the measurement to **CPU**. The time stays fixed. Total CPU usage is just **46.30%**.
3. Switch to **Disk 0 · Read latency**. Reads average **41.99 ms** in that interval. Check the average queue too. Two requests are outstanding on average.
4. Under **Process groups**, switch between CPU and private memory. The renderer leads for CPU, while the browser uses more private memory. A memory ranking alone could send you to the wrong app.

The sample captures two clues at once. It cannot tell you whether the renderer waited on disk, the CPU, or both. Process I/O also includes traffic to devices and the network.

## Try it on your laptop

Start a **30 s** recording just before the slow task. Reproduce it, then save a JSON baseline. Keep the workload, power mode and laptop the same. Change one thing, repeat the recording and choose **Compare**.

For a video export, try closing a separate background render. Check whether the export finishes sooner and whether the same CPU and disk patterns still occur. Repeat each run if the difference is small.

## Share what you found

Choose **Save report** and save an HTML copy. On a live recording, choose **Yes** to replace process names with labels in this copy. The labels stay consistent within the file. Timestamps, measurements and activity patterns remain visible.

To share a single view instead, select a metric and sample in the HTML report, then use **Print / PDF**. Review the print preview before sharing. For a health report, printing includes all findings even when a search filter is active.

[Back to CheckMyLaptop](../README.md) · [How diagnostic rules work](diagnostics.md#performance-recording)
