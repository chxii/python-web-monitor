"""
monitor.py — fetch, extract, diff, and thread logic for web monitoring.
"""

import threading
import time
from datetime import datetime
from typing import Optional
from bs4 import BeautifulSoup
import requests

# ---------------------------------------------------------------------------
# Mock HTML versions per target name — simulates real page changes
# ---------------------------------------------------------------------------

_MOCK_PAGES: dict[str, list[str]] = {
    "TechStore Laptop": [
        '<html><body><span class="price">$1,299.00</span></body></html>',
        '<html><body><span class="price">$1,299.00</span></body></html>',
        '<html><body><span class="price">$999.00</span></body></html>',  # price drop ~16s
        '<html><body><span class="price">$999.00</span></body></html>',
        '<html><body><span class="price">$849.00</span></body></html>',  # another drop
        '<html><body><span class="price">$849.00</span></body></html>',
    ],
    "GitHub Trending": [
        '<html><body><h2 class="h3">awesome-python</h2></body></html>',
        '<html><body><h2 class="h3">awesome-python</h2></body></html>',
        '<html><body><h2 class="h3">rust-lang/rust</h2></body></html>',
        '<html><body><h2 class="h3">rust-lang/rust</h2></body></html>',
        '<html><body><h2 class="h3">microsoft/vscode</h2></body></html>',
        '<html><body><h2 class="h3">microsoft/vscode</h2></body></html>',
    ],
    "HN Front Page": [
        '<html><body><span class="titleline"><a href="#">Ask HN: Best tools for 2025?</a></span></body></html>',
        '<html><body><span class="titleline"><a href="#">Ask HN: Best tools for 2025?</a></span></body></html>',
        '<html><body><span class="titleline"><a href="#">Show HN: I built a terminal dashboard</a></span></body></html>',
        '<html><body><span class="titleline"><a href="#">Show HN: I built a terminal dashboard</a></span></body></html>',
        '<html><body><span class="titleline"><a href="#">OpenAI releases new model</a></span></body></html>',
        '<html><body><span class="titleline"><a href="#">OpenAI releases new model</a></span></body></html>',
    ],
}

_mock_counters: dict[str, int] = {}
_mock_lock = threading.Lock()


def extract_content(html: str, selector: str) -> str:
    """Extract text from the first element matching a CSS selector."""
    soup = BeautifulSoup(html, "html.parser")
    el = soup.select_one(selector)
    if el is None:
        return ""
    return el.get_text(strip=True)


def diff_content(old: str, new: str) -> Optional[tuple[str, str]]:
    """Return (old, new) if content changed, else None."""
    if old != new:
        return (old, new)
    return None


def mock_fetch(name: str, selector: str) -> str:
    """Cycle through preset HTML versions for a named target."""
    pages = _MOCK_PAGES.get(name)
    if not pages:
        return f"<html><body><p>Mock page for {name}</p></body></html>"
    with _mock_lock:
        idx = _mock_counters.get(name, 0)
        html = pages[idx % len(pages)]
        _mock_counters[name] = idx + 1
    return extract_content(html, selector)


def real_fetch(url: str, selector: str, timeout: int = 10) -> str:
    """Fetch a live URL and extract content via CSS selector."""
    try:
        resp = requests.get(url, timeout=timeout, headers={"User-Agent": "python-web-monitor/1.0"})
        resp.raise_for_status()
        return extract_content(resp.text, selector)
    except requests.RequestException as exc:
        return f"[error: {exc}]"


# ---------------------------------------------------------------------------
# Background monitor thread
# ---------------------------------------------------------------------------

class TargetMonitor(threading.Thread):
    """
    Background thread that polls a single target and writes results into
    a shared state dict and history list.

    state[name] = {
        "status": "OK" | "CHANGED" | "ERROR",
        "value":  <current extracted text>,
        "last_check": <datetime string>,
    }
    history entries: {"time": str, "name": str, "old": str, "new": str}
    """

    def __init__(
        self,
        target: dict,
        state: dict,
        history: list,
        history_lock: threading.Lock,
        demo_mode: bool = True,
    ):
        super().__init__(daemon=True)
        self.target = target
        self.state = state
        self.history = history
        self.history_lock = history_lock
        self.demo_mode = demo_mode
        self._stop_event = threading.Event()

        name = target["name"]
        self.state[name] = {
            "status": "STARTING",
            "value": "—",
            "last_check": "—",
        }

    def stop(self):
        self._stop_event.set()

    def run(self):
        name = self.target["name"]
        url = self.target.get("url", "")
        selector = self.target.get("selector", "body")
        interval = int(self.target.get("interval", 10))
        notify_method = self.target.get("notify", "console")

        previous: Optional[str] = None

        while not self._stop_event.is_set():
            if self.demo_mode:
                current = mock_fetch(name, selector)
            else:
                current = real_fetch(url, selector)

            now = datetime.now().strftime("%H:%M:%S")

            if current.startswith("[error:"):
                self.state[name] = {"status": "ERROR", "value": current, "last_check": now}
            else:
                changed = diff_content(previous, current) if previous is not None else None
                if changed:
                    old_val, new_val = changed
                    self.state[name] = {"status": "CHANGED", "value": new_val, "last_check": now}
                    with self.history_lock:
                        self.history.append({"time": now, "name": name, "old": old_val, "new": new_val})

                    # Import here to avoid circular imports at module level
                    from src.notifier import notify
                    notify(name, old_val, new_val, notify_method)
                else:
                    self.state[name] = {"status": "OK", "value": current, "last_check": now}

                previous = current

            self._stop_event.wait(interval)
