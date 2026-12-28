"""Draw assets/heatmap.svg from GitHub's public contribution calendar (no token needed)."""
import datetime as dt, re, urllib.request

USER = "AnshulShende07"
COLORS = ["#2B1420", "#451126", "#701A3D", "#C77B9B", "#E5B5C7"]

req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                             headers={"User-Agent": "profile-heatmap"})
html = urllib.request.urlopen(req, timeout=30).read().decode()
days = []
for tag in re.findall(r"<td[^>]*data-date=[^>]*>", html):
    date = re.search(r'data-date="([\d-]+)"', tag).group(1)
    level = int(re.search(r'data-level="(\d)"', tag).group(1))
    days.append((dt.date.fromisoformat(date), level))
if len(days) < 300:
    raise SystemExit("Calendar not found; keeping the existing heatmap.")
days.sort()

first = days[0][0] - dt.timedelta(days=(days[0][0].weekday() + 1) % 7)  # Sunday
cells, months, last = [], [], None
for date, level in days:
    week, row = divmod((date - first).days, 7)
    x, y = 30 + week * 16, 52 + row * 16
    cells.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="2" fill="{COLORS[level]}"/>')
    if date.day <= 7 and row == 0 and date.month != last:
        last = date.month
        months.append(f'<text x="{x}" y="40">{date:%b}</text>')

width = 30 + ((days[-1][0] - first).days // 7 + 1) * 16 + 26
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 200" width="{width}" height="200" role="img" aria-label="GitHub contribution calendar for {USER}, last 12 months">
<rect width="{width}" height="200" rx="12" fill="#10070C"/>
<g font-family="Segoe UI,Helvetica,Arial,sans-serif" font-size="12" fill="#E5B5C7">{"".join(months)}
<text x="30" y="185">Public GitHub data, {days[0][0]:%d %b %Y} to {days[-1][0]:%d %b %Y}</text></g>
{"".join(cells)}
</svg>'''
open("assets/heatmap.svg", "w").write(svg)
