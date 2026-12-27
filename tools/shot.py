#!/usr/bin/env python3
# ローカルサーバーで index.html を開き 440x956 でスクリーンショット (机上確認用)
import http.server, socketserver, threading, os, sys
from playwright.sync_api import sync_playwright
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(OUT)
httpd = socketserver.TCPServer(("127.0.0.1", 8931), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width":440,"height":956})
    pg.goto("http://127.0.0.1:8931/index.html")
    pg.wait_for_timeout(6000)
    pg.screenshot(path=os.path.join(OUT,"verify-screenshot-main.png"))
    info = pg.evaluate("""() => {
      const g = document.querySelector('#tt-grid');
      const cells = document.querySelectorAll('#tt-grid .cell');
      const strip = document.querySelector('#next-strip, .next-strip, [id*=next]');
      return { grid: g ? {w: g.offsetWidth, h: g.offsetHeight, rows: getComputedStyle(g).gridTemplateRows} : null,
               ncells: cells.length, bodyText: document.body.innerText.slice(0,200) };
    }""")
    print(info)
    b.close()
httpd.shutdown()
