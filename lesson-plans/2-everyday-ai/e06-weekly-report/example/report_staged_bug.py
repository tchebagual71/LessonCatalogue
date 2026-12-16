"""STAGED BUG VERSION for the episode's catch. Do not use this one for real.

Same as report.py except for three places marked "STAGED BUG".

Weekly sign-up report: one CSV in, one self-contained HTML page out.

Run it:
    python report_staged_bug.py data/signups.csv
    python report_staged_bug.py data/signups.csv --week 2026-11-16 --out report.html

The CSV needs three columns: date (YYYY-MM-DD), session, signups.
Standard library only. The same input always gives the same output file.
"""

import argparse
import csv
import html
import sys
from datetime import date, timedelta
from pathlib import Path

CHART_WEEKS = 8


def week_start(day):
    """The Monday of the week that `day` is in."""
    return day - timedelta(days=day.weekday())


def read_rows(path):
    """Read the CSV. Return (good_rows, skipped).

    good_rows: list of (date, session, signups)
    skipped:   list of (line_number, reason, raw_text), so nothing is dropped silently
    """
    good, skipped = [], []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header is None:
            raise ValueError(f"{path} is empty")
        names = [h.strip().lower() for h in header]
        for needed in ("date", "session", "signups"):
            if needed not in names:
                raise ValueError(f"{path} has no '{needed}' column (found: {', '.join(names)})")
        i_date, i_session, i_count = (names.index(n) for n in ("date", "session", "signups"))

        for cells in reader:
            line = reader.line_num
            raw = ",".join(cells)
            if not any(c.strip() for c in cells):
                continue  # a completely blank line carries no data
            if len(cells) < len(names):
                skipped.append((line, "not enough columns", raw))
                continue
            d, session, count = cells[i_date].strip(), cells[i_session].strip(), cells[i_count].strip()
            if [c.strip().lower() for c in cells] == names:
                skipped.append((line, "repeated header row", raw))
                continue
            # STAGED BUG 1: no check for total rows, so a "Week total" row is counted
            # as if it were one more session.
            try:
                day = date.fromisoformat(d)
            except ValueError:
                skipped.append((line, f"date '{d}' is not YYYY-MM-DD", raw))
                continue
            try:
                n = int(count)
            except ValueError:
                skipped.append((line, f"signups '{count}' is not a whole number", raw))
                continue
            if n < 0:
                skipped.append((line, "signups is negative", raw))
                continue
            if not session:
                skipped.append((line, "no session name", raw))
                continue
            good.append((day, session, n))
    return good, skipped


def totals_by_week(rows):
    """{monday: total} for the weeks that have rows. Weeks with no rows are absent."""
    totals = {}
    for day, _session, n in rows:
        w = week_start(day)
        totals[w] = totals.get(w, 0) + n
    return totals


def totals_by_session(rows, week):
    """{session: total} for one week."""
    totals = {}
    for day, session, n in rows:
        if week_start(day) == week:
            totals[session] = totals.get(session, 0) + n
    return totals


def describe_change(this, last):
    """Week-over-week change as words a person can trust.

    A percentage needs something to divide by. If last week was 0 there is no
    percentage, so say what happened instead of printing 0% or crashing.
    """
    # STAGED BUG 2: "avoid dividing by zero" by calling the change 0%.
    if last == 0:
        return "up 0.0% (+0)"
    diff = this - last
    if diff == 0:
        return "no change"
    pct = diff / last * 100
    return f"{'up' if diff > 0 else 'down'} {abs(pct):.1f}% ({diff:+d})"


def build_summary(rows, week=None):
    """Everything the report shows, as plain data (easy to test)."""
    if not rows:
        raise ValueError("no usable rows in the file")
    by_week = totals_by_week(rows)
    this_week = week_start(week) if week else max(by_week)
    # STAGED BUG 3: "last week" is the previous week that has rows, which is the
    # wrong week whenever a week is missing from the file.
    earlier = [w for w in sorted(by_week) if w < this_week]
    last_week = earlier[-1] if earlier else this_week - timedelta(days=7)

    this_sessions = totals_by_session(rows, this_week)
    last_sessions = totals_by_session(rows, last_week)
    this_total = by_week.get(this_week, 0)
    last_total = by_week.get(last_week, 0)

    sessions = []
    for name in sorted(set(this_sessions) | set(last_sessions)):
        t, l = this_sessions.get(name, 0), last_sessions.get(name, 0)
        sessions.append({"name": name, "this": t, "last": l, "change": describe_change(t, l)})
    sessions.sort(key=lambda s: (-s["this"], s["name"]))

    # The chart gets every week in the range, with 0 for weeks that have no rows.
    chart = []
    for back in range(CHART_WEEKS - 1, -1, -1):
        w = this_week - timedelta(days=7 * back)
        chart.append((w, by_week.get(w, 0)))

    return {
        "this_week": this_week,
        "last_week": last_week,
        "this_total": this_total,
        "last_total": last_total,
        "change": describe_change(this_total, last_total),
        "sessions": sessions,
        "chart": chart,
    }


def short(day):
    return f"{day.day} {day.strftime('%b')}"


def svg_chart(chart):
    """Column chart as inline SVG. One series, value on each cap, table below repeats it."""
    width, height = 640, 240
    left, right, top, bottom = 16, 16, 28, 34
    plot_w, plot_h = width - left - right, height - top - bottom
    biggest = max((n for _w, n in chart), default=0) or 1
    slot = plot_w / len(chart)
    bar_w = 24
    base_y = top + plot_h
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="Sign-ups per week, last {len(chart)} weeks">'
    ]
    for i, (w, n) in enumerate(chart):
        cx = left + slot * i + slot / 2
        h = plot_h * n / biggest
        x, y = cx - bar_w / 2, base_y - h
        latest = i == len(chart) - 1
        if n > 0:
            r = min(4, h)
            # rounded at the top, square on the baseline
            path = (f"M{x:.1f},{base_y:.1f} V{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} "
                    f"H{x + bar_w - r:.1f} Q{x + bar_w:.1f},{y:.1f} {x + bar_w:.1f},{y + r:.1f} "
                    f"V{base_y:.1f} Z")
            parts.append(f'<path class="bar" d="{path}"><title>Week of {short(w)}: {n}</title></path>')
        weight = ' font-weight="700"' if latest else ""
        parts.append(f'<text class="val" x="{cx:.1f}" y="{y - 6:.1f}" text-anchor="middle"{weight}>{n}</text>')
        parts.append(f'<text class="tick" x="{cx:.1f}" y="{base_y + 18:.1f}" text-anchor="middle"{weight}>{short(w)}</text>')
    parts.append(f'<line class="axis" x1="{left}" y1="{base_y}" x2="{width - right}" y2="{base_y}"/>')
    parts.append("</svg>")
    return "\n".join(parts)


CSS = """
:root { color-scheme: light dark; --surface:#ffffff; --page:#f5f5f3; --text:#191919;
  --muted:#666666; --line:#dddddd; --series:#257de0; }
@media (prefers-color-scheme: dark) { :root { --surface:#191919; --page:#101010;
  --text:#efefef; --muted:#9c9c9c; --line:#3a3a3a; --series:#338ced; } }
* { box-sizing: border-box; }
body { margin:0; background:var(--page); color:var(--text);
  font:16px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width:720px; margin:32px auto; padding:32px; background:var(--surface);
  border:1px solid var(--line); border-radius:12px; }
h1 { margin:0 0 4px; font-size:26px; } h2 { margin:32px 0 8px; font-size:18px; }
.sub, .note { color:var(--muted); margin:0; } .note { font-size:14px; }
.tiles { display:flex; gap:12px; margin-top:24px; flex-wrap:wrap; }
.tile { flex:1 1 180px; border:1px solid var(--line); border-radius:10px; padding:14px 16px; }
.tile .label { color:var(--muted); font-size:13px; }
.tile .big { font-size:34px; font-weight:700; line-height:1.2; }
.tile .mid { font-size:18px; font-weight:600; margin-top:8px; }
svg { width:100%; height:auto; display:block; }
.bar { fill:var(--series); } .axis { stroke:var(--line); stroke-width:1; }
.val { fill:var(--text); font-size:13px; } .tick { fill:var(--muted); font-size:12px; }
table { border-collapse:collapse; width:100%; }
th, td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); }
th { color:var(--muted); font-size:13px; font-weight:600; }
td.num, th.num { text-align:right; font-variant-numeric:tabular-nums; }
tfoot td { font-weight:700; border-bottom:none; }
code { font-size:13px; }
"""


def render_html(summary, skipped, title, source_name, rows_read):
    e = html.escape
    s = summary
    this_label = f"{short(s['this_week'])} to {short(s['this_week'] + timedelta(days=6))} {s['this_week'].year}"
    top = s["sessions"][0] if s["sessions"] and s["sessions"][0]["this"] > 0 else None

    session_rows = "\n".join(
        f"<tr><td>{e(x['name'])}</td><td class='num'>{x['this']}</td>"
        f"<td class='num'>{x['last']}</td><td>{e(x['change'])}</td></tr>"
        for x in s["sessions"]
    )
    if skipped:
        items = "\n".join(
            f"<li>Line {line}: {e(reason)} <code>{e(raw)}</code></li>" for line, reason, raw in skipped
        )
        skipped_html = (f"<h2>Rows left out</h2>\n<p class='note'>These lines are in the file "
                        f"but are not counted.</p>\n<ul class='note'>\n{items}\n</ul>")
    else:
        skipped_html = ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}: week of {short(s['this_week'])}</title>
<style>{CSS}</style>
</head>
<body>
<main>
<h1>{e(title)}</h1>
<p class="sub">Weekly sign-ups, {this_label}</p>

<div class="tiles">
  <div class="tile"><div class="label">Sign-ups this week</div><div class="big" id="total">{s['this_total']}</div></div>
  <div class="tile"><div class="label">Compared with last week ({s['last_total']})</div><div class="mid" id="change">{e(s['change'])}</div></div>
  <div class="tile"><div class="label">Busiest session</div><div class="mid">{e(top['name']) + ' (' + str(top['this']) + ')' if top else 'none'}</div></div>
</div>

<h2>Last {len(s['chart'])} weeks</h2>
{svg_chart(s['chart'])}
<p class="note">Each column is one week, labelled with its Monday. A week with no rows in the file counts as 0.</p>

<h2>By session</h2>
<table>
<thead><tr><th>Session</th><th class="num">This week</th><th class="num">Last week</th><th>Change</th></tr></thead>
<tbody>
{session_rows}
</tbody>
<tfoot><tr><td>All sessions</td><td class="num">{s['this_total']}</td><td class="num">{s['last_total']}</td><td>{e(s['change'])}</td></tr></tfoot>
</table>

{skipped_html}
<p class="note" style="margin-top:28px">Made from <code>{e(source_name)}</code>: {rows_read} rows counted, {len(skipped)} left out.</p>
</main>
</body>
</html>
"""


def main(argv=None):
    parser = argparse.ArgumentParser(description="Turn a sign-ups CSV into a weekly HTML report.")
    parser.add_argument("csv_file", help="CSV with columns: date, session, signups")
    parser.add_argument("--week", help="any date (YYYY-MM-DD) in the week to report; default is the latest week in the file")
    parser.add_argument("--out", default="report.html", help="where to write the report (default: report.html)")
    parser.add_argument("--title", default="Fernhill Board Game Club", help="heading at the top of the report")
    args = parser.parse_args(argv)

    try:
        week = date.fromisoformat(args.week) if args.week else None
    except ValueError:
        print(f"--week must look like 2026-11-30, not '{args.week}'", file=sys.stderr)
        return 2
    try:
        rows, skipped = read_rows(args.csv_file)
        summary = build_summary(rows, week)
    except (OSError, ValueError) as err:
        print(f"Could not make the report: {err}", file=sys.stderr)
        return 1

    page = render_html(summary, skipped, args.title, Path(args.csv_file).name, len(rows))
    Path(args.out).write_text(page, encoding="utf-8")

    print(f"Week of {summary['this_week']}: {summary['this_total']} sign-ups, "
          f"last week {summary['last_total']}, {summary['change']}")
    print(f"Rows counted: {len(rows)}. Rows left out: {len(skipped)}.")
    for line, reason, _raw in skipped:
        print(f"  line {line}: {reason}")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
