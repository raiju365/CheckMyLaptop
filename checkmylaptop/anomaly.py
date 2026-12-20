"""Detect a short outlier against the same recording. No stored training data."""

from statistics import median

# Metric, display name, minimum peak, minimum separation in percentage points.
SIGNALS = (
    ("dpc_percent", "DPC", 10, 6),
    ("interrupt_percent", "IRQ", 10, 6),
    ("cpu_percent", "CPU", 90, 35),
    ("gpu_percent", "GPU", 95, 35),
    ("busiest_cpu_percent", "CPU (logical)", 90, 35),
)


def isolated_peak(rows):
    """Score the peak by its third nearest neighbour, ignoring missing readings."""
    best = None
    for key, label, floor, gap in SIGNALS:
        points = [(r[key], r["elapsed_s"]) for r in rows if r.get(key) is not None]
        if len(points) < max(15, .8 * len(rows)):
            continue
        peak, second = max(points, key=lambda pair: pair[0])
        if peak < floor:
            continue
        values = sorted(v for v, _ in points)
        center = median(values)
        deviation = median(abs(v - center) for v in values)
        # At the maximum, the three nearest other values precede it in sorted order.
        score = (peak - values[-4]) / max(gap, 6 * deviation)
        if score >= 1 and (best is None or score > best[0]):
            best = score, label, second, peak, center
    return best
