# CheckMyLaptop and Windows Task Manager

Use Task Manager to see what is happening right now. Use CheckMyLaptop when you want a saved record of a slowdown, a comparison between two runs, or a health check that includes Windows event history.

## When Task Manager is the quickest choice

Press **Ctrl + Shift + Esc**. Open **Processes** and sort by CPU, Memory, Disk or Network. If the laptop is still slow, you can often identify the busiest app in a few seconds. Save work before closing anything.

For a closer look at CPU use, open **Performance**, select **CPU**, right-click the graph and choose **Change graph to** followed by **Logical processors**. You can see whether work is concentrated on a small number of processors.

Task Manager is also useful for managing startup apps and ending an unresponsive process. CheckMyLaptop does not change startup settings or terminate processes.

## When a recording helps

Suppose the laptop stalls for several seconds and recovers before you can inspect the process list. Open CheckMyLaptop, start **Record performance** and reproduce the problem. After the task ends, select a time on the graph to see which process groups were active.

The recorder groups instances by name and keeps leading groups across several measurements. It can miss short-lived processes. To measure the effect of a change, save the first run as JSON, record again, and choose **Compare**.

## When the problem is broader than a slowdown

A shorter battery life, slower startup over several weeks, or a drive warning calls for different evidence. **Scan laptop** reviews battery capacity, available drive counters, startup history and selected Windows events. **Scan coverage** shows which readings were available.

For a technician, save a report as HTML. When saving a live performance recording, choose to hide app names if needed. Review the report before sharing because timestamps and activity patterns remain visible.

[Microsoft Windows keyboard shortcuts](https://support.microsoft.com/en-us/windows/keyboard-shortcuts-in-windows-dcc61a57-8ff0-cffe-9796-cb9706c75eec)
