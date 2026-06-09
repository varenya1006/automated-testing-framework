import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

REPORT_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test Report &mdash; {run_name}</title>
    <style>
        :root {{ --accent: #2251cc; --pass: #0d7059; --fail: #c9252d; --bg: #f9f8f5; }}
        * {{ box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
               max-width: 960px; margin: 0 auto; padding: 2rem; background: var(--bg); color: #18170f; }}
        header {{ border-bottom: 2px solid var(--accent); padding-bottom: 1rem; margin-bottom: 2rem; }}
        h1 {{ margin: 0; font-size: 1.8rem; }}
        .meta {{ color: #5c5a52; font-size: 0.9rem; margin-top: 0.5rem; }}
        .summary {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin: 2rem 0; }}
        .stat-box {{ background: #fff; border: 1px solid #e6e4dd; border-radius: 8px; padding: 1rem; text-align: center; }}
        .stat-value {{ font-size: 1.6rem; font-weight: 700; color: var(--accent); }}
        .stat-label {{ font-size: 0.75rem; color: #9e9b90; text-transform: uppercase; letter-spacing: 0.05em; margin-top: 0.25rem; }}
        .pass-val {{ color: var(--pass); }}
        .fail-val {{ color: var(--fail); }}
        table {{ width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px;
                overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }}
        th {{ background: #f1efe9; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em;
             padding: 0.75rem 1rem; text-align: left; color: #5c5a52; }}
        td {{ padding: 0.85rem 1rem; border-bottom: 1px solid #f1efe9; font-size: 0.9rem; }}
        tr:last-child td {{ border-bottom: none; }}
        .badge {{ display: inline-block; padding: 0.2rem 0.6rem; border-radius: 4px; font-size: 0.75rem; font-weight: 600; }}
        .badge-pass {{ background: #d1fae5; color: var(--pass); }}
        .badge-fail {{ background: #fee2e2; color: var(--fail); }}
        .score-wrap {{ display: flex; align-items: center; gap: 0.5rem; }}
        .score-bar {{ height: 6px; background: #e6e4dd; border-radius: 3px; overflow: hidden; width: 80px; flex-shrink: 0; }}
        .score-fill {{ height: 100%; background: var(--accent); border-radius: 3px; }}
        footer {{ margin-top: 3rem; text-align: center; font-size: 0.8rem; color: #9e9b90; border-top: 1px solid #e6e4dd; padding-top: 1rem; }}
    </style>
</head>
<body>
    <header>
        <h1>Test Evaluation Report</h1>
        <div class="meta">
            Run: <strong>{run_name}</strong> &nbsp;&middot;&nbsp;
            Sprint: <strong>{sprint_id}</strong> &nbsp;&middot;&nbsp;
            Generated: <strong>{generated_at}</strong>
        </div>
    </header>

    <div class="summary">
        <div class="stat-box">
            <div class="stat-value">{total}</div>
            <div class="stat-label">Total Tests</div>
        </div>
        <div class="stat-box">
            <div class="stat-value pass-val">{passed}</div>
            <div class="stat-label">Passed</div>
        </div>
        <div class="stat-box">
            <div class="stat-value fail-val">{failed}</div>
            <div class="stat-label">Failed</div>
        </div>
        <div class="stat-box">
            <div class="stat-value">{avg_score}%</div>
            <div class="stat-label">Avg Similarity</div>
        </div>
    </div>

    <table>
        <thead>
            <tr>
                <th>#</th>
                <th>Test Case</th>
                <th>Score</th>
                <th>Status</th>
                <th>Time (ms)</th>
            </tr>
        </thead>
        <tbody>
{rows}
        </tbody>
    </table>

    <footer>
        Automated Testing &amp; Evaluation Framework &nbsp;&middot;&nbsp;
        Model: {model_used} &nbsp;&middot;&nbsp; Threshold: {threshold}
    </footer>
</body>
</html>
"""

ROW_TEMPLATE = """\
            <tr>
                <td style="color:#9e9b90">{idx}</td>
                <td>{name}</td>
                <td>
                    <div class="score-wrap">
                        <div class="score-bar"><div class="score-fill" style="width:{pct}%"></div></div>
                        <span>{score_str}%</span>
                    </div>
                </td>
                <td><span class="badge {badge_cls}">{status}</span></td>
                <td>{ms}</td>
            </tr>"""


class ReportGenerator:
    def __init__(self, report_dir: str = "./reports"):
        self.report_dir = Path(report_dir)
        self.report_dir.mkdir(parents=True, exist_ok=True)

    def generate(
        self,
        run_name: str,
        sprint_id: Optional[str],
        results: List[Dict],
        model_used: str,
        threshold: float,
    ) -> str:
        passed = sum(1 for r in results if r.get("passed"))
        failed = len(results) - passed
        avg_score = (
            round(sum(r.get("similarity_score", 0) for r in results) / len(results) * 100, 2)
            if results
            else 0
        )

        rows = []
        for i, r in enumerate(results, 1):
            pct = round(r.get("similarity_score", 0) * 100, 2)
            is_pass = r.get("passed", False)
            rows.append(
                ROW_TEMPLATE.format(
                    idx=i,
                    name=self._escape(r.get("test_case_name", "—")),
                    pct=pct,
                    score_str=f"{pct:.2f}",
                    badge_cls="badge-pass" if is_pass else "badge-fail",
                    status="PASS" if is_pass else "FAIL",
                    ms=r.get("execution_time_ms", "—"),
                )
            )

        html = REPORT_TEMPLATE.format(
            run_name=self._escape(run_name),
            sprint_id=self._escape(sprint_id or "N/A"),
            generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            total=len(results),
            passed=passed,
            failed=failed,
            avg_score=avg_score,
            rows="\n".join(rows),
            model_used=self._escape(str(model_used)),
            threshold=threshold,
        )

        slug = run_name.replace(" ", "_").replace("/", "-")[:40]
        filename = f"report_{slug}_{uuid.uuid4().hex[:8]}.html"
        filepath = self.report_dir / filename
        filepath.write_text(html, encoding="utf-8")

        return str(filepath)

    @staticmethod
    def _escape(text: str) -> str:
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )
