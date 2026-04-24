# python-web-monitor

![python-web-monitor](./docs/banner.png)

A multi-target webpage monitor with a live terminal dashboard. It watches any number of URLs for content changes using CSS selectors, displays real-time status in a Rich-powered TUI, and dispatches notifications when something changes.

Built-in demo mode lets you see the full workflow — including a simulated price drop — without making any real HTTP requests.

---

## Features

- Monitor multiple URLs simultaneously, each on its own background thread
- CSS selector-based content extraction (powered by BeautifulSoup)
- Live terminal dashboard with three panels: header, targets table, change history
- Color-coded status: green for OK, yellow for CHANGED, red for ERROR
- Notification channels: console output, email (smtplib), Telegram Bot API
- Demo mode with realistic mock data — no network required
- Clean YAML config — add a new target in seconds

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run in demo mode

```bash
python -m src.main
```

The dashboard starts immediately. After ~15 seconds you will see a simulated price drop on the "TechStore Laptop" target and trending repo changes on the other targets. Press `Ctrl+C` to exit.

### 3. Run with a custom config

```bash
python -m src.main --config path/to/my-config.yaml
```

---

## Configuration

`config.yaml` controls everything:

```yaml
demo_mode: true   # set to false to make real HTTP requests

targets:
  - name: "TechStore Laptop"
    url: "https://example-techstore.com/laptop-pro"
    selector: ".price"
    interval: 8          # seconds between checks
    notify: "console"    # console | email | telegram

  - name: "GitHub Trending"
    url: "https://github.com/trending"
    selector: "h2.h3"
    interval: 12
    notify: "console"
```

Set `demo_mode: false` and provide real URLs to monitor live pages.

---

## Notification Channels

| Method     | How to enable |
|------------|---------------|
| `console`  | Works out of the box — prints alerts to stdout |
| `email`    | Set `SMTP_HOST`, `SMTP_USER`, `SMTP_PASS`, `NOTIFY_EMAIL` env vars |
| `telegram` | Set `TELEGRAM_TOKEN` and `TELEGRAM_CHAT_ID` env vars |

---

## Project Structure

```
python-web-monitor/
├── src/
│   ├── monitor.py      # fetch, CSS extraction, diff, background threads
│   ├── notifier.py     # notification dispatch
│   ├── dashboard.py    # Rich Live TUI layout
│   └── main.py         # argparse entry point
├── tests/
│   └── test_monitor.py
├── config.yaml
├── requirements.txt
└── README.md
```

---

## Running Tests

```bash
pytest tests/
```

---

## Extending

- **New notification channel:** add a `_notify_<channel>` function in `src/notifier.py` and handle it in `notify()`.
- **New target:** add an entry to `config.yaml` — no code changes needed.
- **Persistent storage:** replace the in-memory `shared_history` list in `dashboard.py` with a SQLite write.
- **Alerting thresholds:** extend `diff_content` in `monitor.py` to compare numeric values and only alert on significant changes.
