"""Pipeline orchestrator — wires 5 agents together with structured data passing."""

import json
import time
from dataclasses import dataclass, field
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.llm.client import LLMClient, LLMConfig
from src.agents import profiler, architect, engineer, quality_agent, monitor
from src.utils import collect_data_files, format_files_for_prompt, collect_data_profiles, format_profiles_for_prompt

console = Console()


@dataclass
class PipelineResult:
    profiler_report: dict = field(default_factory=dict)
    architect_plan: dict = field(default_factory=dict)
    engineer_output: dict = field(default_factory=dict)
    quality_report: dict = field(default_factory=dict)
    monitor_config: dict = field(default_factory=dict)
    token_usage: dict = field(default_factory=dict)
    elapsed_seconds: float = 0.0
    errors: list[str] = field(default_factory=list)

    @property
    def success(self) -> bool:
        return len(self.errors) == 0

    @property
    def quality_verdict(self) -> str:
        return self.quality_report.get("overall_verdict", "unknown")


class Pipeline:
    """DataForge pipeline: Profiler -> Architect -> Engineer -> Quality -> Monitor."""

    def __init__(self, config: LLMConfig | None = None):
        self.client = LLMClient(config)
        self.result = PipelineResult()

    def run(self, target_dir: str, dry_run: bool = False) -> PipelineResult:
        """Execute the full 5-agent pipeline on a target directory."""
        t0 = time.time()

        # Stage 1: Profile data sources
        console.print(Panel.fit(
            "[bold blue]STAGE 1/5: Profiler Agent[/] — analyzing data sources",
            border_style="blue",
        ))
        profiles = collect_data_profiles(target_dir)
        if not profiles:
            # Fall back to file collection if pandas profiling fails
            files = collect_data_files(target_dir)
            if not files:
                self.result.errors.append("No data files found in target directory")
                return self.result
            data_text = format_files_for_prompt(files)
        else:
            data_text = format_profiles_for_prompt(profiles)

        self.result.profiler_report = profiler.run(data_text, self.client)
        self._print_profiler_summary()

        if dry_run:
            self.result.elapsed_seconds = time.time() - t0
            return self.result

        # Stage 2: Design ETL pipeline
        console.print(Panel.fit(
            "[bold yellow]STAGE 2/5: Architect Agent[/] — designing ETL pipeline DAG",
            border_style="yellow",
        ))
        self.result.architect_plan = architect.run(self.result.profiler_report, self.client)
        self._print_architect_summary()

        # Stage 3: Generate transformation code
        console.print(Panel.fit(
            "[bold green]STAGE 3/5: Engineer Agent[/] — generating transformation code",
            border_style="green",
        ))
        self.result.engineer_output = engineer.run(
            self.result.architect_plan,
            data_text,
            self.client,
        )
        self._print_engineer_summary()

        # Stage 4: Run quality checks
        console.print(Panel.fit(
            "[bold red]STAGE 4/5: Quality Agent[/] — running data quality checks",
            border_style="red",
        ))
        self.result.quality_report = quality_agent.run(
            self.result.engineer_output,
            self.result.profiler_report,
            self.client,
        )
        self._print_quality_summary()

        # Stage 5: Create monitoring rules
        console.print(Panel.fit(
            "[bold magenta]STAGE 5/5: Monitor Agent[/] — creating monitoring rules",
            border_style="magenta",
        ))
        self.result.monitor_config = monitor.run(
            self.result.quality_report,
            self.result.architect_plan,
            self.client,
        )
        self._print_monitor_summary()

        self.result.elapsed_seconds = time.time() - t0
        self._print_final_summary()
        return self.result

    def _print_profiler_summary(self):
        r = self.result.profiler_report
        m = r.get("metrics", {})
        table = Table(title="Profiler Results")
        table.add_column("Metric", style="cyan")
        table.add_column("Count", style="magenta")
        for key in ["tables_profiled", "total_rows", "null_issues", "duplicate_issues", "type_mismatches"]:
            table.add_row(key.replace("_", " ").title(), str(m.get(key, "?")))
        console.print(table)
        if r.get("summary"):
            console.print(f"[dim]{r['summary']}[/dim]")

    def _print_architect_summary(self):
        p = self.result.architect_plan
        stages = p.get("stages", [])
        console.print(f"[yellow]Strategy:[/] {p.get('strategy', 'N/A')}")
        console.print(f"[yellow]Stages planned:[/] {len(stages)}")
        for s in stages:
            console.print(f"  • [bold]{s.get('stage_id', '?')}[/] {s.get('title', 'Untitled')}")

    def _print_engineer_summary(self):
        e = self.result.engineer_output
        if "error" in e:
            console.print(f"[yellow]Engineer JSON parse error:[/] {e.get('error')}")
            console.print("[dim]Raw response (first 500 chars):[/]")
            console.print(f"[dim]{str(e.get('raw', ''))[:500]}[/]")
        scripts = e.get("scripts_generated", [])
        total_transforms = sum(len(s.get("transforms", [])) for s in scripts)
        console.print(f"[green]Scripts generated:[/] {len(scripts)}")
        console.print(f"[green]Total transforms:[/] {total_transforms}")

    def _print_quality_summary(self):
        r = self.result.quality_report
        console.print(f"[red]Quality Verdict:[/] [bold]{r.get('overall_verdict', 'unknown').upper()}[/]")
        dims = r.get("dimension_scores", {})
        for dim, score in dims.items():
            color = "green" if score >= 80 else "yellow" if score >= 60 else "red"
            console.print(f"  • [{color}]{dim}:[/] {score}/100")
        if r.get("final_recommendation"):
            console.print(f"[dim]{r['final_recommendation']}[/dim]")

    def _print_monitor_summary(self):
        m = self.result.monitor_config
        rules = m.get("monitoring_rules", [])
        console.print(f"[magenta]Monitoring rules:[/] {len(rules)}")
        alerts = m.get("alert_rules", [])
        console.print(f"[magenta]Alert rules:[/] {len(alerts)}")

    def _print_final_summary(self):
        console.print()
        console.print(Panel.fit(
            f"[bold]Pipeline Complete[/]\n"
            f"Time: {self.result.elapsed_seconds:.1f}s\n"
            f"Quality Verdict: {self.result.quality_verdict.upper()}\n"
            f"Errors: {len(self.result.errors)}",
            border_style="green" if self.result.success else "red",
        ))

    def save_report(self, path: str):
        """Save the full pipeline result as JSON."""
        with open(path, "w", encoding="utf-8") as f:
            json.dump({
                "profiler_report": self.result.profiler_report,
                "architect_plan": self.result.architect_plan,
                "engineer_output": self.result.engineer_output,
                "quality_report": self.result.quality_report,
                "monitor_config": self.result.monitor_config,
                "elapsed_seconds": self.result.elapsed_seconds,
                "errors": self.result.errors,
            }, f, ensure_ascii=False, indent=2)
        console.print(f"[green]Report saved to {path}[/]")
