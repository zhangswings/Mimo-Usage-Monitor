from playwright.sync_api import sync_playwright

cli_html = """<!DOCTYPE html>
<html>
<head>
<style>
  body { margin: 0; padding: 40px; background: #1e1e2e; display: flex; justify-content: center; }
  .terminal {
    background: #181825; border-radius: 12px; padding: 0; font-family: 'SF Mono', 'Menlo', 'Monaco', monospace;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4); overflow: hidden; min-width: 580px;
  }
  .titlebar {
    background: #313244; padding: 10px 16px; display: flex; align-items: center; gap: 8px;
  }
  .dot { width: 12px; height: 12px; border-radius: 50%; }
  .dot-r { background: #f38ba8; }
  .dot-y { background: #f9e2af; }
  .dot-g { background: #a6e3a1; }
  .titlebar span { color: #6c7086; font-size: 12px; margin-left: 8px; }
  .content { padding: 20px 24px; color: #cdd6f4; font-size: 14px; line-height: 1.8; white-space: pre; }
  .green { color: #a6e3a1; }
  .bar { color: #89b4fa; }
  .dim { color: #6c7086; }
</style>
</head>
<body>
<div class="terminal">
  <div class="titlebar">
    <div class="dot dot-r"></div>
    <div class="dot dot-y"></div>
    <div class="dot dot-g"></div>
    <span>Terminal — mimo_usage.py</span>
  </div>
  <div class="content">  <span class="dim">$</span> python3 scripts/mimo_usage.py

  Xiaomi MIMO Token Usage
  <span class="dim">────────────────────────────────────────</span>
  Monthly:   <span class="green"> 9.1%</span>  <span class="bar">\u2588\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591</span>  7.50B / 82.00B
  Plan:      <span class="green"> 9.0%</span>  <span class="bar">\u2588\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591\u2591</span>  7.50B / 82.00B
</div>
</div>
</body>
</html>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 800, "height": 400})
    page.set_content(cli_html)
    page.wait_for_timeout(500)
    page.screenshot(path="/Users/woody/Documents/Mimo-Usage-Monitor/screenshots/cli.png")
    browser.close()
    print("CLI screenshot saved!")
