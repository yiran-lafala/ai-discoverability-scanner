"""Terminal (rich), JSON and Markdown report rendering in plain English."""

from __future__ import annotations

import json

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .copy import CATEGORY_COPY, translate_finding, translate_report
from .models import ScanReport

PRIORITY_STYLE = {
    "P0": "bold white on red",
    "P1": "bold red",
    "P2": "yellow",
    "P3": "dim",
}


def _bar(pct: float, width: int = 18) -> str:
    filled = int(width * pct / 100)
    color = "green" if pct >= 70 else "yellow" if pct >= 50 else "red"
    return f"[{color}]" + "█" * filled + "░" * (width - filled) + "[/]"


def render_terminal(report: ScanReport) -> None:
    console = Console()

    headline = Text()
    headline.append(f"{report.total_score:.1f}", style="bold")
    headline.append(" / 100   ")
    grade_style = {
        "A": "bold green", "B": "green", "C": "yellow",
        "D": "red", "F": "bold red",
    }[report.grade]
    headline.append(f"Grade {report.grade}", style=grade_style)
    console.print(
        Panel(
            headline,
            title=f"AI Visibility Audit — {report.store_host}",
            subtitle=f"store type: {report.vertical} | AI assistants checked: 11",
            border_style="cyan",
        )
    )

    table = Table(show_header=True, header_style="bold cyan", box=None)
    table.add_column("What we check")
    table.add_column("Score", justify="right")
    table.add_column("Bar")
    for category in report.categories:
        plain = CATEGORY_COPY.get(category.key, {})
        table.add_row(
            plain.get("label", category.label),
            f"{category.score:.1f}/{category.max_score} ({category.pct}%)",
            _bar(category.pct),
        )
    console.print(table)

    if report.benchmark:
        bm = report.benchmark
        console.print(
            f"Stores like yours ({bm.category}, based on {bm.sample_size} stores) "
            f"score {bm.avg_total} on average — you're ahead of "
            f"[bold]{bm.rank_pct:.0f}%[/] of them."
        )

    if not report.findings:
        console.print(
            "\n[green]Nothing to fix. AI assistants can understand this store clearly.[/]"
        )
        return

    console.rule(f"[bold]Your simple fix list ({len(report.findings)})")
    for finding in report.findings:
        plain = translate_finding(finding)
        badge = Text(
            f" {plain['priority_words']} ", style=PRIORITY_STYLE[finding.priority]
        )
        console.print(badge + Text(f" {plain['plain_title']}", style="bold"))
        console.print(f"  Why it matters: {plain['plain_why']}", style="dim")
        console.print(f"  [cyan]What to do:[/] {plain['plain_fix']}")
        if finding.impact:
            console.print(f"  [green]Possible score gain: ~{finding.impact} pts[/]")
        console.print()

    for error in report.errors:
        console.print(f"[yellow]Note:[/] {error}")


def render_json(report: ScanReport) -> str:
    return json.dumps(translate_report(report), indent=2, ensure_ascii=False)


def render_markdown(report: ScanReport) -> str:
    lines: list[str] = []
    lines.append(f"# AI Visibility Audit — {report.store_host}")
    lines.append("")
    lines.append(
        f"- **Your score:** {report.total_score:.1f} / 100 (Grade **{report.grade}**)"
    )
    lines.append(f"- **Page checked:** {report.scanned_url}")
    lines.append(f"- **Store type:** {report.vertical}")
    lines.append(
        "- **AI assistants checked:** ChatGPT, Perplexity, Claude, Gemini, "
        "Apple Intelligence and the public data they learn from"
    )
    if report.benchmark:
        bm = report.benchmark
        lines.append(
            f"- **How you compare:** similar stores score {bm.avg_total} on average "
            f"({bm.sample_size} stores); you're ahead of **{bm.rank_pct:.0f}%** of them."
        )
    lines.append("")

    lines.append("## Your score at a glance")
    lines.append("")
    lines.append("| What we check | Score | % |")
    lines.append("| --- | --- | --- |")
    for category in report.categories:
        plain = CATEGORY_COPY.get(category.key, {})
        lines.append(
            f"| {plain.get('label', category.label)} | "
            f"{category.score:.1f}/{category.max_score} | {category.pct}% |"
        )
    lines.append("")

    lines.append("## What each score means")
    lines.append("")
    for category in report.categories:
        plain = CATEGORY_COPY.get(category.key, {})
        lines.append(
            f"**{plain.get('label', category.label)}** — {plain.get('explain', '')}"
        )
        lines.append("")

    lines.append("## Your simple fix list, most important first")
    lines.append("")
    for finding in report.findings:
        plain = translate_finding(finding)
        lines.append(f"### {plain['priority_words']}: {plain['plain_title']}")
        lines.append("")
        lines.append(f"**Why it matters:** {plain['plain_why']}")
        lines.append("")
        lines.append(f"**What to do:** {plain['plain_fix']}")
        if finding.impact:
            lines.append("")
            lines.append(f"_Possible score gain: ~{finding.impact} points_")
        lines.append("")
        lines.append("<details><summary>Technical note for your developer</summary>")
        lines.append("")
        lines.append(plain["developer_note"])
        lines.append("")
        lines.append("</details>")
        lines.append("")
    return "\n".join(lines)
