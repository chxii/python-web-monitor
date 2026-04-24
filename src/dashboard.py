"""
dashboard.py — Rich Live terminal dashboard for web-monitor.
"""

import threading
import time
from datetime import datetime
from typing import Optional

import yaml
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

from src.monitor import TargetMonitor

console = Console()

_STATUS_STYLE = {
    "OK": "green",
    "CHANGED": "bold yellow",
    "ERROR": "bold red",
    "STARTING": "dim",
}


def _header(demo_mode: bool) -> Panel:
    mode_tag = Text(" DEMO MODE ", style="bold black on yellow") if demo_mode else Text(" LIVE ", style="bold black on green")
    title = Text("  Web Monitor  ", style="bold white")
    ts = Text(f"  {datetime.now().strftime('%Y-%m-%d  %H:%M:%S')}  ", style="dim")
    line = Text.assemble(title, "  |  ", mode_tag, "  |  ", ts)
    return Panel(line, style="bold blue", box=box.HEAVY)


def _targets_table(state: dict, targets: list) -> Panel:
    table = Table(
        box=box.SIMPLE_HEAVY,
        expand=True,
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("Target", style="bold", min_width=20)
    table.add_column("Status", justify="center", min_width=10)
    table.add_column("Current Value", min_width=30)
    table.add_column("Last Check", justify="right", min_width=10)

    for t in targets:
        name = t["name"]
        info = state.get(name, {"status": "STARTING", "value": "—", "last_check": "—"})
        status = info["status"]
        style = _STATUS_STYLE.get(status, "white")
        table.add_row(
            name,
            Text(status, style=style),
            Text(info["value"], overflow="fold"),
            info["last_check"],
        )

    return Panel(table, title="[bold cyan]Monitored Targets[/bold cyan]", border_style="cyan")


def _history_panel(history: list) -> Panel:
    recent = history[-8:] if len(history) > 8 else history
    lines: list[Text] = []

    if not recent:
        lines.append(Text("No changes detected yet…", style="dim italic"))
    else:
        for entry in reversed(recent):
            line = Text.assemble(
                Text(f"[{entry['time']}] ", style="dim"),
                Text(entry["name"], style="bold yellow"),
                Text("  ", style=""),
                Text(entry["old"], style="red strike"),
                Text(" → ", style="dim"),
                Text(entry["new"], style="bold green"),
            )
            lines.append(line)

    content = Text("\n").join(lines) if lines else Text("")
    return Panel(
        content,
        title="[bold magenta]Change History[/bold magenta]",
        border_style="magenta",
        padding=(0, 1),
    )


def _build_layout(state: dict, targets: list, history: list, demo_mode: bool) -> Layout:
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="body"),
    )
    layout["body"].split_row(
        Layout(name="targets", ratio=3),
        Layout(name="history", ratio=2),
    )
    layout["header"].update(_header(demo_mode))
    layout["targets"].update(_targets_table(state, targets))
    layout["history"].update(_history_panel(history))
    return layout


def run(config_path: str = "config.yaml") -> None:
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    demo_mode: bool = config.get("demo_mode", False)
    targets: list = config.get("targets", [])

    shared_state: dict = {}
    shared_history: list = []
    history_lock = threading.Lock()

    threads: list[TargetMonitor] = []
    for t in targets:
        monitor = TargetMonitor(
            target=t,
            state=shared_state,
            history=shared_history,
            history_lock=history_lock,
            demo_mode=demo_mode,
        )
        monitor.start()
        threads.append(monitor)

    try:
        with Live(
            _build_layout(shared_state, targets, shared_history, demo_mode),
            console=console,
            refresh_per_second=1,
            screen=True,
        ) as live:
            while True:
                time.sleep(1)
                live.update(_build_layout(shared_state, targets, shared_history, demo_mode))
    except KeyboardInterrupt:
        pass
    finally:
        for t in threads:
            t.stop()
        console.print("\n[dim]Monitor stopped.[/dim]")
