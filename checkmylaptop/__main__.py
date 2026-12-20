"""Desktop and terminal entry points."""

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .collect import CONSENT_NOTICE, VERIFICATION_NOTICE, scan
from .compare import compare, read_recording
from .demo import snapshot
from .html_report import render_html
from .guidance import plans, explain
from .recording import NOTICE, record, render_csv, render_recording
from .report import build_report, render_text


def main(argv=None):
    parser = argparse.ArgumentParser(description="In-depth Windows laptop diagnostics")
    parser.add_argument("--guide", choices=("id", "en"), help="Print guided diagnosis in Indonesian or English")
    parser.add_argument("--demo", action="store_true", help="Use simulated data")
    parser.add_argument("--cli", action="store_true", help="Run a scan in the terminal")
    parser.add_argument("--allow", action="store_true",
                        help="Allow this live scan to read local Windows diagnostic data")
    parser.add_argument("--verify-windows", action="store_true",
                        help="Also verify the Windows component store (Administrator, up to 15 minutes)")
    parser.add_argument("--json", type=Path, metavar="PATH", help="Export a report as JSON")
    parser.add_argument("--html", type=Path, metavar="PATH", help="Save a standalone offline HTML report")
    parser.add_argument("--hide-apps", action="store_true",
                        help="Replace app names with aliases in the HTML recording only")
    parser.add_argument("--record", type=int, metavar="SECONDS",
                        help="Record local performance for 3 to 300 seconds instead of a full scan")
    parser.add_argument("--csv", type=Path, metavar="PATH", help="Save recording samples as CSV")
    parser.add_argument("--compare", nargs=2, type=Path, metavar=("BEFORE", "AFTER"),
                        help="Compare two saved performance JSON files offline")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    if args.hide_apps and (not args.html or args.record is None):
        parser.error("--hide-apps requires --html and --record.")
    if args.compare:
        if args.record is not None or args.csv or args.json or args.html or args.guide or args.verify_windows or args.demo or args.allow:
            parser.error("Use --compare on its own with two saved recordings.")
        if sys.stdout is None:
            parser.error("Use a terminal to compare reports.")
        try:
            print(compare(*(read_recording(file) for file in args.compare)), end="")
        except (OSError, ValueError) as exc:
            parser.exit(1, f"Could not compare recordings: {exc}\n")
        return 0
    recording = args.record is not None
    if recording and not 3 <= args.record <= 300:
        parser.error("--record accepts 3 to 300 seconds.")
    if recording and args.verify_windows:
        parser.error("Use --verify-windows separately from --record.")
    if args.csv and not recording:
        parser.error("--csv requires --record SECONDS.")
    paths = [path.resolve() for path in (args.csv, args.json, args.html) if path]
    if len(paths) != len(set(paths)):
        parser.error("Choose separate HTML, JSON and CSV paths.")
    if not args.demo and sys.platform != "win32":
        parser.error("Live scans require Windows. Try --demo --cli.")
    if args.cli or args.json or args.html or args.guide or recording:
        allowed = args.allow
        if not args.demo and not allowed:
            if sys.stdin is None or not sys.stdin.isatty() or sys.stdout is None:
                parser.error("Live diagnostics require --allow. " + (NOTICE if recording else CONSENT_NOTICE))
            try:
                notice = NOTICE if recording else CONSENT_NOTICE
                if args.verify_windows:
                    notice += " " + VERIFICATION_NOTICE
                allowed = input(f"{notice}\nType ALLOW to start: ").strip().upper() == "ALLOW"
            except (EOFError, KeyboardInterrupt):
                allowed = False
            if not allowed:
                parser.exit(1, "Scan canceled.\n")
        if recording:
            try:
                if not args.demo and sys.stderr is not None:
                    print(f"Recording for {args.record} seconds. Reproduce the slowdown now.", file=sys.stderr)
                report = record(args.record, allow=allowed, demo=args.demo)
            except OSError as exc:
                parser.exit(1, f"Could not record performance: {exc}\n")
        else:
            data = snapshot() if args.demo else scan(allow=allowed, verify_windows=args.verify_windows)
            report = build_report(data, demo=args.demo)
        try:
            if args.html:
                args.html.write_text(render_html(report, hide_apps=args.hide_apps), encoding="utf-8")
            if args.json:
                args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            if args.csv:
                args.csv.write_text(render_csv(report), encoding="utf-8-sig", newline="")
        except OSError as exc:
            parser.exit(1, f"Could not write report: {exc}\n")
        if sys.stdout is not None:
            output = render_recording(report) if recording else render_text(report)
            if args.guide:
                output = ("DEMO · Simulated data\n\n" if report["demo"] else "")
                for item in plans(report, args.guide):
                    output += explain(item, args.guide) + "\n" + item.source + "\n\n"
            encoding = sys.stdout.encoding or "utf-8"
            print(output.encode(encoding, errors="replace").decode(encoding), end="")
        return 0
    try:
        from .gui import run
        run(demo=args.demo, verify_windows=args.verify_windows)
    except ImportError:
        parser.exit(1, "The Python installation needs Tcl/Tk for the GUI. Try --cli.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
