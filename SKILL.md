---
name: cloak-browser
description: "Stealth browser automation via CloakBrowser — a modified Chromium with 58 source-level fingerprint patches that passes bot detection (Cloudflare, FingerprintJS, reCAPTCHA, BrowserScan). Drop-in Playwright replacement for Python. Use when: (1) fetching/scraping pages protected by anti-bot systems, (2) taking screenshots that require passing bot detection, (3) testing anti-bot detection effectiveness, (4) automating browser tasks on sites that block headless browsers, (5) user mentions CloakBrowser, stealth browser, anti-detection, bot detection bypass, or anti-fingerprint."
---

# CloakBrowser Stealth Browser

Stealth Chromium with C++ source-level fingerprint patches. Playwright API compatible — same code, just swap the import.

## Prerequisites

```bash
pip install cloakbrowser
```

Binary auto-downloads on first use (~200MB, cached at `~/.cloakbrowser/`).

## Quick Start

```python
from cloakbrowser import launch

browser = launch()
page = browser.new_page()
page.goto("https://target.com")
print(page.title())
browser.close()
```

## Launch Options

```python
browser = launch(
    headless=True,        # False for visible browser
    proxy="socks5://user:pass@host:port",  # or http://
    geoip=True,           # auto-detect timezone/locale from proxy IP
    humanize=True,        # human-like mouse/keyboard/scroll
)

# Persistent profile (keeps cookies/localStorage across sessions)
ctx = launch_persistent_context("./profile", headless=True)
page = ctx.new_page()
ctx.close()
```

## Decision Tree

- **Simple page fetch / text extraction** — use `scripts/cloak_fetch.py`
- **Anti-bot detection testing** — use `scripts/cloak_test.py`
- **Custom multi-step automation** — write Python with `from cloakbrowser import launch`
- **Site has Cloudflare/Kasada/DataDome** — add `humanize=True`, use residential proxy, consider `headless=False`
- **Need login state persistence** — use `launch_persistent_context()`

## Scripts

### cloak_fetch.py — Stealth page fetcher

```bash
SKILL_DIR="<skill-root>/scripts"

# Basic fetch (returns page metadata as JSON)
python3 $SKILL_DIR/cloak_fetch.py https://example.com

# Get visible text
python3 $SKILL_DIR/cloak_fetch.py https://example.com --text

# Get full HTML
python3 $SKILL_DIR/cloak_fetch.py https://example.com --html

# Screenshot
python3 $SKILL_DIR/cloak_fetch.py https://example.com --screenshot /tmp/page.png

# Custom JS evaluation
python3 $SKILL_DIR/cloak_fetch.py https://example.com --eval "document.title"

# With proxy + humanize for protected sites
python3 $SKILL_DIR/cloak_fetch.py https://target.com --proxy socks5://user:pass@host:1080 --humanize --geoip

# Save to file
python3 $SKILL_DIR/cloak_fetch.py https://example.com --text --output /tmp/out.txt

# Persistent session (cookies survive across calls)
python3 $SKILL_DIR/cloak_fetch.py https://target.com --persist /tmp/my-profile --text
```

### cloak_test.py — Anti-bot detection test suite

```bash
SKILL_DIR="<skill-root>/scripts"

# Run all tests (headless)
python3 $SKILL_DIR/cloak_test.py

# With proxy
python3 $SKILL_DIR/cloak_test.py --proxy http://user:pass@proxy:8080 --geoip --humanize
```

Tests: bot.sannysoft.com, bot.incolumitas.com, browserscan.net, reCAPTCHA v3 score.

## Common Patterns

### Scrape a protected page

```python
from cloakbrowser import launch

browser = launch(proxy="socks5://user:pass@residential:1080", geoip=True, humanize=True)
page = browser.new_page()
page.goto("https://protected-site.com", wait_until="networkidle", timeout=30000)
text = page.inner_text("body")
browser.close()
```

### Multi-page crawl with persistent session

```python
from cloakbrowser import launch_persistent_context

ctx = launch_persistent_context("./crawl-profile", humanize=True)
page = ctx.new_page()
for url in urls:
    page.goto(url, wait_until="networkidle")
    data = page.evaluate("() => document.body.innerText")
    # process data...
ctx.close()
```

### Extract structured data with JS

```python
result = page.evaluate("""() => {
    return Array.from(document.querySelectorAll('.item')).map(el => ({
        title: el.querySelector('h2')?.innerText,
        price: el.querySelector('.price')?.innerText,
    }));
}""")
```

## Notes

- macOS supported natively (Apple Silicon + Intel). Docker works on Linux with KVM.
- Free tier = Chromium 146. Pro tier (subscription) = latest Chromium 148.
- `humanize=True` adds Bézier curve mouse movement, per-character typing with typo simulation, realistic scroll patterns.
- `geoip=True` requires `pip install cloakbrowser[geoip]` on first use (downloads ~70MB GeoLite2 database).
- Anti-bot detection evolves constantly; if a specific site blocks you, try: headless=False + humanize + residential proxy + geoip.
