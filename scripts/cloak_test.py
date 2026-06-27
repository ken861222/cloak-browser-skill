#!/usr/bin/env python3
"""Anti-bot detection test suite via CloakBrowser.

Tests stealth effectiveness against major detection services.
Outputs JSON results for programmatic consumption.

Usage:
  python3 cloak_test.py [--headed] [--proxy URL] [--geoip]
"""
import argparse
import json
import sys
import time


TESTS = [
    {
        "name": "bot.sannysoft",
        "url": "https://bot.sannysoft.com",
        "script": """() => {
            const rows = document.querySelectorAll('table tr');
            const data = {};
            rows.forEach(r => {
                const cells = r.querySelectorAll('td');
                if (cells.length >= 2) {
                    const key = cells[0].innerText.trim();
                    const val = cells[1].innerText.trim();
                    const cls = cells[1].className || '';
                    data[key] = {value: val, passed: !cls.includes('failed')};
                }
            });
            return data;
        }""",
        "judge": lambda r: all(v["passed"] for v in r.values()),
        "summary": lambda r: f"{sum(1 for v in r.values() if v['passed'])}/{len(r)} passed",
    },
    {
        "name": "bot.incolumitas",
        "url": "https://bot.incolumitas.com",
        "script": """() => {
            const text = document.body.innerText;
            const ok = text.match(/"\\w+":\\s*"OK"/g) || [];
            const fail = text.match(/"\\w+":\\s*"FAIL"/g) || [];
            const failedTests = fail.map(m => m.match(/"(\\w+)"/)[1]);
            return {passed: ok.length, failed: failedTests, total: ok.length + fail.length};
        }""",
        "judge": lambda r: set(r.get("failed", [])) <= {"WEBDRIVER", "connectionRTT"},
        "summary": lambda r: f"{r['passed']}/{r['total']} passed"
            + (f" (known: {', '.join(r.get('failed', []))})" if r.get("failed") else ""),
    },
    {
        "name": "browserscan",
        "url": "https://www.browserscan.net/bot-detection",
        "script": """() => {
            const text = document.body.innerText;
            return {
                normal: (text.match(/Normal/g) || []).length,
                abnormal: (text.match(/Abnormal/g) || []).length,
            };
        }""",
        "judge": lambda r: r.get("abnormal", 1) == 0,
        "summary": lambda r: f"Normal: {r['normal']}, Abnormal: {r['abnormal']}",
    },
    {
        "name": "recaptcha_v3",
        "url": "https://recaptcha-demo.appspot.com/recaptcha-v3-request-scores.php",
        "script": """() => {
            const text = document.body.innerText;
            const match = text.match(/"score":\\s*(\\d+\\.\\d+)/);
            return {score: match ? parseFloat(match[1]) : null};
        }""",
        "judge": lambda r: (r.get("score") or 0) >= 0.7,
        "summary": lambda r: f"Score: {r.get('score', 'N/A')}",
    },
]


def run_test(page, test, timeout=30000):
    page.goto(test["url"], wait_until="networkidle", timeout=timeout)
    # Poll for results (some sites run tests progressively)
    for _ in range(10):
        time.sleep(2)
        try:
            result = page.evaluate(test["script"])
            if result and (result.get("total", 0) > 0 or result.get("score") is not None):
                break
        except Exception:
            continue

    passed = test["judge"](result)
    return {
        "name": test["name"],
        "url": test["url"],
        "passed": passed,
        "verdict": test["summary"](result),
        "raw": result,
    }


def main():
    p = argparse.ArgumentParser(description="CloakBrowser anti-bot detection test suite")
    p.add_argument("--headed", action="store_true")
    p.add_argument("--proxy")
    p.add_argument("--geoip", action="store_true")
    p.add_argument("--humanize", action="store_true")
    args = p.parse_args()

    from cloakbrowser import launch

    browser = launch(
        headless=not args.headed,
        proxy=args.proxy,
        geoip=args.geoip,
        humanize=args.humanize,
    )
    page = browser.new_page()

    results = []
    for test in TESTS:
        print(f"Testing {test['name']}...", file=sys.stderr)
        try:
            r = run_test(page, test)
            results.append(r)
            status = "PASS" if r["passed"] else "FAIL"
            print(f"  [{status}] {r['verdict']}", file=sys.stderr)
        except Exception as e:
            results.append({"name": test["name"], "url": test["url"], "passed": False, "error": str(e)})
            print(f"  [ERROR] {e}", file=sys.stderr)

    browser.close()

    print(json.dumps(results, ensure_ascii=False, indent=2))
    passed_count = sum(1 for r in results if r.get("passed"))
    print(f"\n{passed_count}/{len(results)} tests passed", file=sys.stderr)


if __name__ == "__main__":
    main()
