import html
import os
from datetime import datetime


def _by_type(findings):
    totals = {}
    for f in findings:
        entry = totals.setdefault(f.resource_type, [0, 0.0])
        entry[0] += 1
        entry[1] += f.monthly_cost
    return totals


def write_html(findings, sources, regions, out_dir="reports"):
    os.makedirs(out_dir, exist_ok=True)
    total = sum(f.monthly_cost for f in findings)

    rows = ""
    for f in findings:
        rows += (
            "<tr>"
            f"<td>{html.escape(f.region)}</td>"
            f"<td>{html.escape(f.resource_type)}</td>"
            f"<td>{html.escape(f.resource_id)}</td>"
            f"<td>{html.escape(f.name)}</td>"
            f"<td>{html.escape(f.detail)}</td>"
            f'<td class="num">${f.monthly_cost:,.2f}</td>'
            f"<td>{html.escape(f.recommendation)}</td>"
            "</tr>\n"
        )

    type_rows = ""
    for rtype, (count, cost) in sorted(
        _by_type(findings).items(), key=lambda item: item[1][1], reverse=True
    ):
        type_rows += (
            f"<tr><td>{html.escape(rtype)}</td>"
            f'<td class="num">{count}</td>'
            f'<td class="num">${cost:,.2f}</td></tr>\n'
        )

    source_items = "".join(
        f"<li>{html.escape(label)}: {html.escape(source)}</li>\n"
        for label, source in sorted(sources.items())
    )

    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cloud Cost Report</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; color: #1a1a1a; }}
  h1 {{ margin-bottom: 0.25rem; }}
  .meta {{ color: #666; margin-bottom: 2rem; }}
  .cards {{ display: flex; gap: 1rem; flex-wrap: wrap; margin-bottom: 2rem; }}
  .card {{ flex: 1; min-width: 180px; border: 1px solid #ddd; border-radius: 8px; padding: 1rem; }}
  .card .big {{ font-size: 1.8rem; font-weight: 600; }}
  table {{ border-collapse: collapse; width: 100%; margin-bottom: 2rem; }}
  th, td {{ text-align: left; padding: 0.5rem; border-bottom: 1px solid #eee; }}
  th {{ background: #f6f6f6; }}
  td:first-child {{ white-space: nowrap; }}  
.num {{ text-align: right; }}
  .note {{ color: #666; font-size: 0.9rem; }}
</style>
</head>
<body>
<h1>Cloud Cost Report</h1>
<div class="meta">Generated {stamp} &middot; {len(regions)} regions scanned</div>

<div class="cards">
  <div class="card"><div class="big">{len(findings)}</div>idle resources found</div>
  <div class="card"><div class="big">${total:,.2f}</div>estimated waste per month</div>
  <div class="card"><div class="big">${total * 12:,.2f}</div>estimated waste per year</div>
</div>

<h2>By resource type</h2>
<table>
<tr><th>Type</th><th class="num">Count</th><th class="num">Monthly cost</th></tr>
{type_rows}</table>

<h2>Findings</h2>
<table>
<tr><th>Region</th><th>Type</th><th>ID</th><th>Name</th><th>Detail</th><th class="num">Monthly</th><th>Recommendation</th></tr>
{rows}</table>

<h2>Price sources</h2>
<ul class="note">
{source_items}</ul>
<p class="note">Prices marked "estimate" are fallback values, not live AWS data.
Savings are estimates based on on-demand list prices.</p>
</body>
</html>
"""
    path = os.path.join(out_dir, "cost-report.html")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(page)
    return path
