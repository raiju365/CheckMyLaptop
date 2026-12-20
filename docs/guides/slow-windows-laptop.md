# Why is my Windows laptop slow when CPU usage is low?

Total CPU usage averages work across logical processors. A program waiting for one busy thread can stall even when other processors have plenty of capacity. A slow disk, memory pressure or a busy graphics engine can also cause the same symptom.

## Record the task that feels slow

Choose a repeatable task, such as exporting the same short video. Plug in the laptop or use battery power consistently. Keep the same Windows power mode across runs.

1. Open CheckMyLaptop. Set the duration to **30 s** and choose **Record performance**.
2. After approving the recording, wait a few seconds before starting the export. This gives you a quiet interval for comparison.
3. Note the time of the pause. Open **Performance timeline** and select the point nearest that time.
4. Keep the same time selected while switching measurements. Look at the process groups for that interval.

## Read the counters together

- **Busiest logical CPU** near 100% while total CPU is modest can indicate a task waiting on a single thread. The busiest processor can change between samples.
- **Available RAM** falling while pages read per second and the disk queue rise can indicate memory pressure.
- **Disk read latency** rising alongside a queue can indicate competition for the same drive. Look at each physical disk separately.
- **Busiest GPU engine** near capacity may help explain a pause during rendering or video decoding. The driver determines which engines are visible.

## Work through a sample

Select **Try sample**, then **Busiest logical CPU** and **Jump to peak**. At four seconds, a simulated processor reaches 99.19% while total CPU usage is 46.30%. Disk reads average 41.99 ms in the same interval. The process group called `demo-render` leads CPU use. Those are two leads to test, and neither reading establishes a cause on its own.

## Test one change

Save the first recording as JSON. Close one optional background app, repeat the task and choose **Compare**. Select the first recording. Check whether the task actually finishes faster as well as whether the median and P95 readings change.

The recorder samples about once a second. If the pauses are shorter or the cause remains unclear, collect a more detailed trace with Windows Performance Recorder.

[Microsoft Windows Performance Recorder](https://learn.microsoft.com/en-us/windows-hardware/test/wpt/windows-performance-recorder)
