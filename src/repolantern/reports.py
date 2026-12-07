"""Terminal, JSON, Markdown, and standalone HTML report rendering."""

from __future__ import annotations

import html
import json
from collections import OrderedDict

from ._version import __version__
from .models import ScanReport, Status


def _categories(report: ScanReport) -> OrderedDict[str, tuple[int, int]]:
    categories: OrderedDict[str, list[int]] = OrderedDict()
    for result in report.results:
        category = categories.setdefault(result.check.category, [0, 0])
        category[0] += result.earned_weight
        category[1] += result.check.weight
    return OrderedDict((name, (values[0], values[1])) for name, values in categories.items())


def render_terminal(report: ScanReport, color: bool = False) -> str:
    """Render an aligned, readable report without third-party terminal packages."""

    def paint(text: str, code: str) -> str:
        return f"\033[{code}m{text}\033[0m" if color else text

    lines = [
        paint(f"RepoLantern {__version__}", "1"),
        f"Target: {report.target}",
        paint(f"Score: {report.score:.1f}/100 ({report.grade})", "1"),
        f"Checks: {report.passed_count} passed, {report.failed_count} failed, {len(report.excluded)} excluded",
        "",
        "Category       Score",
        "-------------  ---------",
    ]
    for name, (earned, possible) in _categories(report).items():
        lines.append(f"{name:<13}  {earned:>3}/{possible:<3}")
    lines.extend(("", "Checks", "------"))
    for result in report.results:
        if result.status is Status.PASS:
            label = paint("[PASS]", "32")
        else:
            label = paint("[FAIL]", "31")
        lines.append(
            f"{label} {result.check.id:<24} {result.earned_weight:>2}/{result.check.weight:<2}  {result.evidence.detail}"
        )
    failures = [result for result in report.results if result.status is Status.FAIL]
    if failures:
        lines.extend(("", "Recommended next steps", "----------------------"))
        for result in failures:
            lines.append(f"- {result.check.id}: {result.check.recommendation}")
    if report.excluded:
        lines.extend(("", f"Excluded by configuration: {', '.join(report.excluded)}"))
    return "\n".join(lines) + "\n"


def render_json(report: ScanReport) -> str:
    return json.dumps(report.to_dict(), indent=2, ensure_ascii=False) + "\n"


def _md(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_markdown(report: ScanReport) -> str:
    lines = [
        "# RepoLantern report",
        "",
        f"**Target:** {_md(report.target)}  ",
        f"**Score:** {report.score:.1f}/100 ({report.grade})  ",
        f"**Checks:** {report.passed_count} passed, {report.failed_count} failed, {len(report.excluded)} excluded",
        "",
        "RepoLantern checks local repository readiness signals. A high score is not a security certification or a measure of code quality.",
        "",
        "## Category summary",
        "",
        "| Category | Earned | Possible |",
        "| --- | ---: | ---: |",
    ]
    for name, (earned, possible) in _categories(report).items():
        lines.append(f"| {_md(name)} | {earned} | {possible} |")
    lines.extend(
        (
            "",
            "## Check results",
            "",
            "| Status | Check | Category | Points | Evidence |",
            "| --- | --- | --- | ---: | --- |",
        )
    )
    for result in report.results:
        status = "PASS" if result.status is Status.PASS else "FAIL"
        lines.append(
            f"| {status} | `{result.check.id}` | {_md(result.check.category)} | "
            f"{result.earned_weight}/{result.check.weight} | {_md(result.evidence.detail)} |"
        )
    failures = [result for result in report.results if result.status is Status.FAIL]
    if failures:
        lines.extend(("", "## Recommended next steps", ""))
        for result in failures:
            lines.append(f"- **`{result.check.id}`:** {_md(result.check.recommendation)}")
    if report.excluded:
        lines.extend(("", f"Excluded by configuration: `{', '.join(report.excluded)}`", ""))
    lines.extend(("", f"Generated locally by RepoLantern {__version__}.", ""))
    return "\n".join(lines)


HTML_STYLE = """
:root{color-scheme:light dark;--bg:#0b1120;--panel:#111a2e;--text:#e5edf9;--muted:#9baac0;--line:#29364d;--pass:#42d392;--fail:#ff7b72;--accent:#f7b955}
@media(prefers-color-scheme:light){:root{--bg:#f4f7fb;--panel:#fff;--text:#172033;--muted:#536179;--line:#d9e1ec;--pass:#087f5b;--fail:#c92a2a;--accent:#9c5700}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.6 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1180px;margin:auto;padding:48px 24px}header{margin-bottom:28px}h1{margin:0 0 6px;font-size:32px;letter-spacing:-.03em}h2{margin-top:34px}.muted{color:var(--muted)}.score{font-size:52px;font-weight:750;letter-spacing:-.05em;color:var(--accent);margin:18px 0 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:24px 0}.card,.table-wrap{background:var(--panel);border:1px solid var(--line);border-radius:12px}.card{padding:16px}.card strong{display:block;font-size:22px}.table-wrap{overflow:auto}table{border-collapse:collapse;width:100%}th,td{padding:12px 14px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.05em}tr:last-child td{border-bottom:0}.status{font-weight:700;white-space:nowrap}.pass{color:var(--pass)}.fail{color:var(--fail)}code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}footer{margin-top:28px;color:var(--muted);font-size:13px}@media(max-width:640px){main{padding:28px 14px}th,td{padding:10px}.score{font-size:42px}}
"""


def render_html(report: ScanReport) -> str:
    """Render an accessible report with inline CSS and no scripts or remote assets."""

    cards = "".join(
        f'<div class="card"><span class="muted">{html.escape(name)}</span><strong>{earned}/{possible}</strong></div>'
        for name, (earned, possible) in _categories(report).items()
    )
    rows = []
    for result in report.results:
        passed = result.status is Status.PASS
        status = "PASS" if passed else "FAIL"
        css_class = "pass" if passed else "fail"
        rows.append(
            "<tr>"
            f'<td class="status {css_class}">{status}</td>'
            f'<td><code>{html.escape(result.check.id)}</code><br><span class="muted">{html.escape(result.check.title)}</span></td>'
            f"<td>{html.escape(result.check.category)}</td>"
            f"<td>{result.earned_weight}/{result.check.weight}</td>"
            f"<td>{html.escape(result.evidence.detail)}</td>"
            "</tr>"
        )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="generator" content="RepoLantern {__version__}">
<title>RepoLantern report — {html.escape(report.target)}</title>
<style>{HTML_STYLE}</style>
</head>
<body><main>
<header><h1>RepoLantern report</h1><div class="muted">{html.escape(report.target)}</div>
<div class="score">{report.score:.1f}<small>/100</small></div>
<div>Grade {report.grade} · {report.passed_count} passed · {report.failed_count} failed · {len(report.excluded)} excluded</div></header>
<p class="muted">Local repository readiness signals only. This is not a security certification or a measure of code quality.</p>
<section aria-labelledby="categories"><h2 id="categories">Categories</h2><div class="grid">{cards}</div></section>
<section aria-labelledby="checks"><h2 id="checks">Checks</h2><div class="table-wrap"><table>
<thead><tr><th scope="col">Status</th><th scope="col">Check</th><th scope="col">Category</th><th scope="col">Points</th><th scope="col">Evidence</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></div></section>
<footer>Generated locally by RepoLantern {__version__}. No repository data was transmitted.</footer>
</main></body></html>
"""


def render(report: ScanReport, output_format: str, color: bool = False) -> str:
    renderers = {
        "terminal": lambda: render_terminal(report, color=color),
        "json": lambda: render_json(report),
        "markdown": lambda: render_markdown(report),
        "html": lambda: render_html(report),
    }
    try:
        return renderers[output_format]()
    except KeyError as exc:
        raise ValueError(f"Unknown report format: {output_format}") from exc
