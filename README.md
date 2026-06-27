# cloak-browser-skill

[English](#english) | [中文](#中文)

---

# English

> A [Codex](https://github.com/openai/codex) skill for stealth browser automation via [CloakBrowser](https://github.com/CloakHQ/CloakBrowser) — a modified Chromium with 58 source-level C++ fingerprint patches that passes every major bot detection system.

## Overview

This skill integrates [CloakBrowser](https://github.com/CloakHQ/CloakBrowser) into the Codex agent workflow, providing stealth web page fetching, anti-bot detection testing, and human-like browser automation. Unlike JS injection or config-level stealth tools, CloakBrowser patches fingerprints at the Chromium C++ source level — detection sites see a real browser because it *is* a real browser.

### What This Skill Provides

- **Stealth page fetching** — bypass Cloudflare, Kasada, DataDome, FingerprintJS, and 30+ detection systems
- **Anti-bot test suite** — automated verification against bot.sannysoft.com, bot.incolumitas.com, BrowserScan, reCAPTCHA v3
- **Human-like behavior** — Bézier curve mouse movement, per-character typing with typo simulation, realistic scroll patterns
- **Proxy + GeoIP** — auto-detect timezone/locale from proxy IP, residential proxy support
- **Persistent sessions** — cookies and localStorage survive across invocations

## Installation

### Prerequisites

- Python 3.10+
- [Codex](https://github.com/openai/codex) installed
- macOS (Apple Silicon / Intel) or Linux

### Install CloakBrowser

```bash
pip install cloakbrowser
```

The stealth Chromium binary (~200MB) auto-downloads on first use and is cached at `~/.cloakbrowser/`.

### Install This Skill

Copy the skill folder to your Codex skills directory:

```bash
git clone https://github.com/ken861222/cloak-browser-skill.git
cp -r cloak-browser-skill ~/.codex/skills/cloak-browser
```

Or install via Codex's skill installer if available.

## Quick Start

### As a Codex Skill

Simply mention any of these in your Codex conversation to trigger the skill:

- "Fetch the content of https://protected-site.com"
- "Take a screenshot of this page that has Cloudflare protection"
- "Test anti-bot detection effectiveness"
- "Scrape this site that blocks headless browsers"

### Standalone Scripts

```bash
SKILL_DIR="$HOME/.codex/skills/cloak-browser/scripts"

# Fetch page text
python3 $SKILL_DIR/cloak_fetch.py https://example.com --text

# Take a screenshot
python3 $SKILL_DIR/cloak_fetch.py https://example.com --screenshot /tmp/page.png

# Fetch a protected site with proxy + humanize
python3 $SKILL_DIR/cloak_fetch.py https://target.com \
  --proxy socks5://user:pass@host:1080 \
  --humanize --geoip

# Run anti-bot detection tests
python3 $SKILL_DIR/cloak_test.py
```

### Direct Python Usage

```python
from cloakbrowser import launch

browser = launch(headless=True, humanize=True)
page = browser.new_page()
page.goto("https://target.com")
print(page.title())
browser.close()
```

## Scripts

### cloak_fetch.py

Stealth page fetcher with multiple output modes.

```
Usage: python3 cloak_fetch.py <url> [options]

Options:
  --headed            Show browser window (default: headless)
  --humanize          Human-like mouse/keyboard/scroll behavior
  --geoip             Auto-detect timezone/locale from proxy IP
  --proxy URL         Proxy (http://user:pass@host:port or socks5://...)
  --wait SECS         Wait after page load (default: 2)
  --timeout SECS      Page load timeout (default: 30)
  --screenshot PATH   Save screenshot to file
  --text              Print visible text only
  --html              Print full HTML
  --eval JS           Execute JS expression and print result (JSON)
  --persist DIR       Use persistent profile directory (keeps cookies)
  --output PATH       Save output to file instead of stdout
```

#### Examples

| Use Case | Command |
|----------|---------|
| Basic fetch | `cloak_fetch.py https://example.com` |
| Extract text | `cloak_fetch.py https://example.com --text` |
| Full HTML | `cloak_fetch.py https://example.com --html` |
| Screenshot | `cloak_fetch.py https://example.com --screenshot page.png` |
| Run JS | `cloak_fetch.py https://example.com --eval "document.title"` |
| Protected site | `cloak_fetch.py https://target.com --proxy socks5://... --humanize --geoip` |
| Save to file | `cloak_fetch.py https://example.com --text --output out.txt` |
| Persistent session | `cloak_fetch.py https://target.com --persist ./profile --text` |

### cloak_test.py

Anti-bot detection test suite. Tests against 4 major detection services and outputs structured JSON results.

```
Usage: python3 cloak_test.py [options]

Options:
  --headed        Show browser window
  --proxy URL     Proxy URL
  --geoip         Auto-detect timezone from proxy IP
  --humanize      Human-like behavior
```

#### Test Coverage

| Service | What It Tests | Pass Criteria |
|---------|--------------|---------------|
| bot.sannysoft.com | WebDriver, plugins, languages, WebGL, etc. | All checks green |
| bot.incolumitas.com | 30+ bot detection signals | All pass (except known false positives) |
| browserscan.net | UA, CDP, Navigator consistency | Zero abnormal signals |
| reCAPTCHA v3 (Google) | Google's bot score | Score >= 0.7 (human-level) |

## Launch Options Reference

| Option | Default | Description |
|--------|---------|-------------|
| `headless` | `True` | Run without visible browser window |
| `proxy` | `None` | Proxy URL (HTTP/SOCKS5) |
| `geoip` | `False` | Auto-detect timezone/locale from proxy IP |
| `humanize` | `False` | Human-like mouse, keyboard, scroll behavior |
| `human_preset` | `"default"` | Humanize preset: `"default"` or `"careful"` |
| `extension_paths` | `None` | List of Chrome extension paths to load |
| `license_key` | `None` | CloakBrowser Pro license key |

## Advanced Patterns

### Scrape a Protected Page

```python
from cloakbrowser import launch

browser = launch(
    proxy="socks5://user:pass@residential:1080",
    geoip=True,
    humanize=True,
)
page = browser.new_page()
page.goto("https://protected-site.com", wait_until="networkidle", timeout=30000)
text = page.inner_text("body")
browser.close()
```

### Multi-Page Crawl with Persistent Session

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

### Extract Structured Data with JS

```python
result = page.evaluate("""() => {
    return Array.from(document.querySelectorAll('.item')).map(el => ({
        title: el.querySelector('h2')?.innerText,
        price: el.querySelector('.price')?.innerText,
    }));
}""")
```

### Use with Residential Proxy for Maximum Stealth

```python
browser = launch(
    proxy="socks5://user:pass@residential-proxy:1080",
    geoip=True,       # match timezone + locale to proxy location
    humanize=True,    # human-like mouse/keyboard/scroll
    headless=False,   # some sites detect headless even with patches
)
```

## Platform Support

| Platform | Status | Notes |
|----------|--------|-------|
| macOS (Apple Silicon) | Native | Full support |
| macOS (Intel) | Native | Full support |
| Linux (x86_64) | Native | Also works in Docker |
| Linux (ARM64) | Native | Chromium 146.0.7680.177.3 |
| Windows (x64) | Native | Supported |

## CloakBrowser Tiers

| Tier | Chromium Version | Cost | Notes |
|------|-----------------|------|-------|
| Free | 146.0.7680.177.5 | Free forever | Previous major version |
| Pro | 148.0.7778.215.2 | Subscription | Latest patches, all platforms |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Site still blocks you | Try `headless=False` + `humanize=True` + residential proxy |
| GeoIP not working | Run `pip install cloakbrowser[geoip]` |
| Timeout on page load | Increase `--timeout` or use `wait_until="domcontentloaded"` instead of `"networkidle"` |
| macOS Gatekeeper warning | Binary quarantine attrs auto-removed; if persists: `xattr -cr ~/.cloakbrowser/` |

## License

This skill (SKILL.md, scripts, agents) is released under the [MIT License](LICENSE).

CloakBrowser itself (the Chromium binary) is subject to the [CloakBrowser Binary License](https://github.com/CloakHQ/CloakBrowser/blob/main/BINARY-LICENSE.md) — free for personal and commercial use; redistribution and reverse engineering prohibited.

## Acknowledgments

- [CloakBrowser](https://github.com/CloakHQ/CloakBrowser) by CloakHQ — the stealth Chromium binary
- [Playwright](https://playwright.dev/) — browser automation framework
- [Codex](https://github.com/openai/codex) — AI coding agent

---

# 中文

> 一个 [Codex](https://github.com/openai/codex) 技能，通过 [CloakBrowser](https://github.com/CloakHQ/CloakBrowser) 实现隐身浏览器自动化 — 基于 58 个 C++ 源码级指纹补丁的修改版 Chromium，可绕过所有主流反 bot 检测系统。

## 概述

这个技能将 [CloakBrowser](https://github.com/CloakHQ/CloakBrowser) 集成到 Codex 智能体工作流中，提供隐身页面抓取、反 bot 检测测试和拟人化浏览器自动化。与 JS 注入或配置级隐身工具不同，CloakBrowser 在 Chromium C++ 源码层面修改指纹 — 检测系统看到的是一个真实浏览器，因为它确实*就是*一个真实浏览器。

### 提供的能力

- **隐身页面抓取** — 绕过 Cloudflare、Kasada、DataDome、FingerprintJS 等 30+ 检测系统
- **反 bot 检测测试套件** — 自动化验证 bot.sannysoft.com、bot.incolumitas.com、BrowserScan、reCAPTCHA v3
- **拟人化行为** — 贝塞尔曲线鼠标移动、逐字打字（含打字错误模拟）、真实滚动模式
- **代理 + GeoIP** — 从代理 IP 自动推断时区和语言环境，支持住宅代理
- **持久化会话** — Cookies 和 localStorage 跨调用保持

## 安装

### 前置条件

- Python 3.10+
- 已安装 [Codex](https://github.com/openai/codex)
- macOS（Apple Silicon / Intel）或 Linux

### 安装 CloakBrowser

```bash
pip install cloakbrowser
```

隐身 Chromium 二进制文件（约 200MB）首次使用时自动下载，缓存在 `~/.cloakbrowser/`。

### 安装本技能

将技能文件夹复制到 Codex 技能目录：

```bash
git clone https://github.com/ken861222/cloak-browser-skill.git
cp -r cloak-browser-skill ~/.codex/skills/cloak-browser
```

## 快速开始

### 作为 Codex 技能使用

在 Codex 对话中提到以下任何一种即可触发：

- "帮我抓取 https://protected-site.com 的内容"
- "这个网站有 Cloudflare 保护，帮我截个图"
- "测试下这个站点的反爬能力"
- "这个网站屏蔽了无头浏览器，帮我绕过"

### 独立脚本使用

```bash
SKILL_DIR="$HOME/.codex/skills/cloak-browser/scripts"

# 抓取页面文本
python3 $SKILL_DIR/cloak_fetch.py https://example.com --text

# 截图
python3 $SKILL_DIR/cloak_fetch.py https://example.com --screenshot /tmp/page.png

# 带代理 + 拟人行为抓取受保护站点
python3 $SKILL_DIR/cloak_fetch.py https://target.com \
  --proxy socks5://user:pass@host:1080 \
  --humanize --geoip

# 运行反 bot 检测测试
python3 $SKILL_DIR/cloak_test.py
```

### 直接 Python 调用

```python
from cloakbrowser import launch

browser = launch(headless=True, humanize=True)
page = browser.new_page()
page.goto("https://target.com")
print(page.title())
browser.close()
```

## 脚本说明

### cloak_fetch.py — 隐身页面抓取器

```
用法: python3 cloak_fetch.py <url> [选项]

选项:
  --headed            显示浏览器窗口（默认无头模式）
  --humanize          拟人化鼠标/键盘/滚动行为
  --geoip             从代理 IP 自动检测时区和语言环境
  --proxy URL         代理地址（http://user:pass@host:port 或 socks5://...）
  --wait SECS         页面加载后等待秒数（默认 2）
  --timeout SECS      页面加载超时秒数（默认 30）
  --screenshot PATH   保存截图到文件
  --text              仅输出可见文本
  --html              输出完整 HTML
  --eval JS           执行 JS 表达式并输出结果（JSON 格式）
  --persist DIR       使用持久化配置文件目录（保留 cookies）
  --output PATH       输出保存到文件（而非标准输出）
```

#### 使用示例

| 场景 | 命令 |
|------|------|
| 基本抓取 | `cloak_fetch.py https://example.com` |
| 提取文本 | `cloak_fetch.py https://example.com --text` |
| 完整 HTML | `cloak_fetch.py https://example.com --html` |
| 截图 | `cloak_fetch.py https://example.com --screenshot page.png` |
| 执行 JS | `cloak_fetch.py https://example.com --eval "document.title"` |
| 受保护站点 | `cloak_fetch.py https://target.com --proxy socks5://... --humanize --geoip` |
| 保存到文件 | `cloak_fetch.py https://example.com --text --output out.txt` |
| 持久化会话 | `cloak_fetch.py https://target.com --persist ./profile --text` |

### cloak_test.py — 反 bot 检测测试套件

```
用法: python3 cloak_test.py [选项]

选项:
  --headed        显示浏览器窗口
  --proxy URL     代理地址
  --geoip         从代理 IP 自动检测时区
  --humanize      拟人化行为
```

#### 测试覆盖

| 检测服务 | 检测内容 | 通过标准 |
|----------|----------|----------|
| bot.sannysoft.com | WebDriver、插件、语言、WebGL 等 | 所有检查项绿色 |
| bot.incolumitas.com | 30+ bot 检测信号 | 全部通过（已知误报除外） |
| browserscan.net | UA、CDP、Navigator 一致性 | 零异常信号 |
| reCAPTCHA v3（Google） | Google bot 评分 | 分数 >= 0.7（人类级别） |

## 启动参数参考

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `headless` | `True` | 无头模式运行（不显示浏览器窗口） |
| `proxy` | `None` | 代理 URL（HTTP/SOCKS5） |
| `geoip` | `False` | 从代理 IP 自动检测时区和语言环境 |
| `humanize` | `False` | 拟人化鼠标、键盘、滚动行为 |
| `human_preset` | `"default"` | 拟人化预设：`"default"`（正常）或 `"careful"`（更谨慎） |
| `extension_paths` | `None` | Chrome 扩展路径列表 |
| `license_key` | `None` | CloakBrowser Pro 许可证密钥 |

## 高级用法

### 抓取受保护页面

```python
from cloakbrowser import launch

browser = launch(
    proxy="socks5://user:pass@residential:1080",
    geoip=True,
    humanize=True,
)
page = browser.new_page()
page.goto("https://protected-site.com", wait_until="networkidle", timeout=30000)
text = page.inner_text("body")
browser.close()
```

### 持久化会话的多页面爬取

```python
from cloakbrowser import launch_persistent_context

ctx = launch_persistent_context("./crawl-profile", humanize=True)
page = ctx.new_page()

for url in urls:
    page.goto(url, wait_until="networkidle")
    data = page.evaluate("() => document.body.innerText")
    # 处理数据...

ctx.close()
```

### 用 JS 提取结构化数据

```python
result = page.evaluate("""() => {
    return Array.from(document.querySelectorAll('.item')).map(el => ({
        title: el.querySelector('h2')?.innerText,
        price: el.querySelector('.price')?.innerText,
    }));
}""")
```

### 住宅代理 + 最大隐身度

```python
browser = launch(
    proxy="socks5://user:pass@residential-proxy:1080",
    geoip=True,       # 匹配代理地区的时区和语言环境
    humanize=True,    # 拟人化鼠标/键盘/滚动
    headless=False,   # 某些站点即使有补丁也会检测无头模式
)
```

## 平台支持

| 平台 | 状态 | 备注 |
|------|------|------|
| macOS（Apple Silicon） | 原生支持 | 完全支持 |
| macOS（Intel） | 原生支持 | 完全支持 |
| Linux（x86_64） | 原生支持 | 也支持 Docker 运行 |
| Linux（ARM64） | 原生支持 | Chromium 146.0.7680.177.3 |
| Windows（x64） | 原生支持 | 已支持 |

## CloakBrowser 版本

| 版本 | Chromium 版本 | 费用 | 说明 |
|------|--------------|------|------|
| 免费版 | 146.0.7680.177.5 | 永久免费 | 上一个大版本 |
| Pro 版 | 148.0.7778.215.2 | 订阅制 | 最新补丁，全平台 |

## 常见问题

| 问题 | 解决方案 |
|------|----------|
| 站点仍然屏蔽 | 尝试 `headless=False` + `humanize=True` + 住宅代理 |
| GeoIP 不工作 | 运行 `pip install cloakbrowser[geoip]` |
| 页面加载超时 | 增大 `--timeout` 或使用 `wait_until="domcontentloaded"` 替代 `"networkidle"` |
| macOS 安全提示 | 二进制文件隔离属性会自动移除；如仍出现：`xattr -cr ~/.cloakbrowser/` |

## 许可证

本技能（SKILL.md、脚本、agents）基于 [MIT 许可证](LICENSE) 发布。

CloakBrowser 本体（Chromium 二进制文件）受 [CloakBrowser 二进制许可证](https://github.com/CloakHQ/CloakBrowser/blob/main/BINARY-LICENSE.md) 约束 — 允许个人和商业使用，禁止再分发和逆向工程。

## 致谢

- [CloakBrowser](https://github.com/CloakHQ/CloakBrowser) by CloakHQ — 隐身 Chromium 二进制文件
- [Playwright](https://playwright.dev/) — 浏览器自动化框架
- [Codex](https://github.com/openai/codex) — AI 编程智能体
