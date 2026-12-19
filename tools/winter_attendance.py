"""
Winter call-out attendance - READ ONLY, one-off check.

Average members per call-out in winter (December to March), per winter,
for as far back as D4H goes. Counts only: the Actions log is public.
"""

import collections
import datetime as dt
import statistics
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_stats import clean, TEAM  # noqa: E402
from d4h_discovery import get_all  # noqa: E402

WINTER = {12, 1, 2, 3}


def season(start):
    y = start.year if start.month == 12 else start.year - 1
    return f"{y}/{str(y + 1)[-2:]}"


def line(label, rs):
    m = [r["members"] for r in rs if r["members"] > 0]
    if not m:
        print(f"  {label:<22} call-outs {len(rs):>3}   no attendance recorded")
        return
    m.sort()
    p90 = m[min(len(m) - 1, int(round(0.9 * (len(m) - 1))))]
    print(f"  {label:<22} call-outs {len(rs):>3}   with attendance {len(m):>3}   "
          f"average {statistics.mean(m):5.1f}   median {statistics.median(m):4.1f}   "
          f"90% of jobs at or under {p90:>3}   most {m[-1]:>3}")


def main():
    incidents, _ = get_all(f"/team/{TEAM}/incidents")
    tags, _ = get_all(f"/team/{TEAM}/tags")
    titles = {t["id"]: t.get("title", "") for t in tags}
    rows, _, _ = clean(incidents, titles)

    print(f"Call-outs in D4H: {len(rows)}, from {rows[0]['start']:%b %Y} to {rows[-1]['start']:%b %Y}")
    winter = [r for r in rows if r["start"].month in WINTER]
    other = [r for r in rows if r["start"].month not in WINTER]

    print("\nWINTER (Dec to Mar), all call-out types:")
    by = collections.defaultdict(list)
    for r in winter:
        by[season(r["start"])].append(r)
    for s in sorted(by):
        line(s, by[s])
    line("ALL WINTERS", winter)

    print("\nWINTER, Full Team and Limited only (no Alerts):")
    wf = [r for r in winter if r["type"] != "Alert"]
    by = collections.defaultdict(list)
    for r in wf:
        by[season(r["start"])].append(r)
    for s in sorted(by):
        line(s, by[s])
    line("ALL WINTERS", wf)

    print("\nWINTER by type:")
    for t in sorted({r["type"] for r in winter}):
        line(t, [r for r in winter if r["type"] == t])

    print("\nFor comparison, rest of year (Apr to Nov):")
    line("ALL YEARS", other)
    print("\nDone. Nothing in D4H was changed.")


if __name__ == "__main__":
    main()
