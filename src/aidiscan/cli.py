"""Command-line interface for the AI Discoverability Scanner."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from urllib.parse import urlparse

import click
from rich.console import Console
from rich.progress import track

from .benchmark import BenchmarkStore
from .fetcher import Fetcher
from .report import render_json, render_markdown, render_terminal
from .service import ScanError, normalize_url, scan_store

console = Console()


@click.group()
@click.version_option(package_name="aidiscan")
def main() -> None:
    """Score how discoverable an e-commerce page is to AI answer engines."""


@main.command()
@click.argument("url")
@click.option(
    "--vertical", "-v", default="general",
    help="Store vertical for benchmarking: beauty, pet, home, general (or custom).",
)
@click.option("--json", "as_json", is_flag=True, help="Emit machine-readable JSON.")
@click.option("--md", "md_path", type=click.Path(dir_okay=False), help="Also write a Markdown report to this path.")
@click.option("--no-llm", is_flag=True, help="Disable LLM enrichment even if configured.")
@click.option("--no-benchmark", is_flag=True, help="Skip category benchmark comparison.")
def scan(
    url: str, vertical: str, as_json: bool, md_path: str,
    no_llm: bool, no_benchmark: bool,
) -> None:
    """Scan a store root (auto-discovers a product page) or a product URL."""
    with Fetcher() as fetcher:
        report = scan_store(fetcher, url, vertical, use_llm=not no_llm)

    if not no_benchmark:
        report.benchmark = BenchmarkStore().compare(report)

    if as_json:
        click.echo(render_json(report))
    else:
        render_terminal(report)

    if md_path:
        Path(md_path).write_text(render_markdown(report), encoding="utf-8")
        console.print(f"[green]Markdown report written to {md_path}[/]")

    sys.exit(0 if report.total_score >= 50 else 2)


@main.command("batch")
@click.argument("file", type=click.Path(exists=True, dir_okay=False))
@click.option(
    "--out", "-o", default="aidiscan_batch_out",
    type=click.Path(file_okay=False),
    help="Output directory for JSON/Markdown/CSV artifacts.",
)
@click.option("--no-llm", is_flag=True, help="Disable LLM enrichment.")
def scan_batch(file: str, out: str, no_llm: bool) -> None:
    """Batch scan stores. Each line: URL or 'vertical,url'. # comments allowed."""
    rows: list[tuple[str, str]] = []
    for line in Path(file).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "," in line:
            vertical, url = line.split(",", 1)
            rows.append((vertical.strip(), url.strip()))
        else:
            rows.append(("general", line))

    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    benchmark = BenchmarkStore()
    summaries: list[dict[str, str | float]] = []

    with Fetcher() as fetcher:
        for vertical, url in track(rows, description="Scanning stores..."):
            host = urlparse(normalize_url(url)).netloc
            try:
                report = scan_store(fetcher, url, vertical, use_llm=not no_llm)
                benchmark.record(report)
                report.benchmark = benchmark.compare(report)
                (out_dir / f"{host}.json").write_text(
                    render_json(report), encoding="utf-8"
                )
                summaries.append(
                    {
                        "host": host,
                        "vertical": vertical,
                        "score": round(report.total_score, 1),
                        "grade": report.grade,
                        "p0": sum(1 for f in report.findings if f.priority == "P0"),
                        "p1": sum(1 for f in report.findings if f.priority == "P1"),
                        "error": "",
                    }
                )
            except ScanError as exc:
                summaries.append(
                    {
                        "host": host, "vertical": vertical,
                        "score": "", "grade": "", "p0": "", "p1": "",
                        "error": str(exc),
                    }
                )

    csv_path = out_dir / "batch_summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["host", "vertical", "score", "grade", "p0", "p1", "error"],
        )
        writer.writeheader()
        writer.writerows(summaries)

    md_lines = [
        "# Batch scan summary", "",
        "| Store | Vertical | Score | Grade | P0 | P1 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in summaries:
        md_lines.append(
            f"| {row['host']} | {row['vertical']} | {row['score']} | {row['grade']} | {row['p0']} | {row['p1']} |"
        )
    (out_dir / "batch_summary.md").write_text("\n".join(md_lines), encoding="utf-8")
    console.print(f"[green]Batch complete. Artifacts in {out_dir}[/]")


@main.command("benchmark")
def show_benchmark() -> None:
    """Show current category benchmark averages."""
    console.print("[bold cyan]Benchmark averages (seed + your observations)[/]")
    for vertical, stats, user_count in BenchmarkStore().all_stats():
        console.print(
            f"[bold]{vertical}[/] n={stats.sample_size} "
            f"(real observations: {user_count}) | avg total: {stats.avg_total} | "
            f"structured {stats.avg_categories.get('structured', '-')}% | "
            f"specs {stats.avg_categories.get('specs', '-')}% | "
            f"crawlers {stats.avg_categories.get('crawlers', '-')}% | "
            f"brand {stats.avg_categories.get('brand', '-')}%"
        )


@main.command("web")
@click.option("--host", default="127.0.0.1")
@click.option("--port", default=8000, type=int)
def run_web(host: str, port: int) -> None:
    """Serve the web version with landing page, scan API and email capture."""
    import uvicorn

    console.print(f"[green]Serving web app on http://{host}:{port}[/]")
    uvicorn.run("aidiscan.web.app:app", host=host, port=port, log_level="info")


if __name__ == "__main__":
    main()
