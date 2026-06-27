#!/usr/bin/env python3
"""Stealth page fetcher via CloakBrowser.

Usage:
  python3 cloak_fetch.py <url> [options]

Options:
  --headed          Show browser window (default: headless)
  --humanize        Human-like mouse/keyboard/scroll behavior
  --geoip           Auto-detect timezone/locale from proxy IP
  --proxy URL       Proxy (http://user:pass@host:port or socks5://...)
  --wait SECS       Wait after page load (default: 2)
  --timeout SECS    Page load timeout (default: 30)
  --screenshot PATH Save screenshot to file
  --text            Print visible text only
  --html            Print full HTML
  --eval JS         Execute JS expression and print result (JSON)
  --persist DIR     Use persistent profile directory (keeps cookies)
  --output PATH     Save output to file instead of stdout
"""
import argparse
import json
import sys
import time


def main():
    p = argparse.ArgumentParser(description="CloakBrowser stealth page fetcher")
    p.add_argument("url", help="URL to fetch")
    p.add_argument("--headed", action="store_true")
    p.add_argument("--humanize", action="store_true")
    p.add_argument("--geoip", action="store_true")
    p.add_argument("--proxy")
    p.add_argument("--wait", type=float, default=2)
    p.add_argument("--timeout", type=int, default=30)
    p.add_argument("--screenshot")
    p.add_argument("--text", action="store_true")
    p.add_argument("--html", action="store_true")
    p.add_argument("--eval", dest="eval_js")
    p.add_argument("--persist", help="Persistent profile directory")
    p.add_argument("--output", help="Save output to file")
    args = p.parse_args()

    from cloakbrowser import launch, launch_persistent_context

    launch_kwargs = dict(
        headless=not args.headed,
        proxy=args.proxy,
        geoip=args.geoip,
        humanize=args.humanize,
    )

    if args.persist:
        context = launch_persistent_context(args.persist, **launch_kwargs)
        page = context.new_page()
    else:
        browser = launch(**launch_kwargs)
        page = browser.new_page()

    try:
        page.goto(args.url, wait_until="networkidle", timeout=args.timeout * 1000)
        time.sleep(args.wait)

        result = None

        if args.screenshot:
            page.screenshot(path=args.screenshot, full_page=True)
            print(f"Screenshot saved: {args.screenshot}", file=sys.stderr)

        if args.eval_js:
            result = page.evaluate(args.eval_js)
            if not isinstance(result, str):
                result = json.dumps(result, ensure_ascii=False, indent=2)
        elif args.html:
            result = page.content()
        elif args.text:
            result = page.inner_text("body")
        else:
            result = page.evaluate("""() => ({
                title: document.title,
                url: location.href,
                textLength: document.body.innerText.length,
                links: document.querySelectorAll('a').length,
                images: document.querySelectorAll('img').length,
            })""")
            result = json.dumps(result, ensure_ascii=False, indent=2)

        if result:
            if args.output:
                with open(args.output, "w", encoding="utf-8") as f:
                    f.write(result)
                print(f"Output saved: {args.output}", file=sys.stderr)
            else:
                print(result)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        if args.persist:
            context.close()
        else:
            browser.close()


if __name__ == "__main__":
    main()
