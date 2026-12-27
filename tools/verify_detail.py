#!/usr/bin/env python3
# 机上確認: ローカルサーバー + headless Chrome で実データ1件の詳細画面に
# UNIPAシラバス本文 (概要・授業計画・成績評価・教科書・単位数) が出ることを確認する。
# 使い方: ~/.venvs/fwenv/bin/python tools/verify_detail.py [code]
import http.server, socketserver, threading, os, sys
from playwright.sync_api import sync_playwright
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = sys.argv[1] if len(sys.argv) > 1 else "C10011240"  # ジェンダーと社会生活 (秋学期・grading/plan/credits/numbering 揃った実データ)
EXE = "/home/hatch/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell"
os.chdir(OUT)
httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 8947), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=EXE)
    pg = b.new_page(viewport={"width": 440, "height": 956})
    pg.goto("http://127.0.0.1:8947/index.html")
    pg.wait_for_timeout(5000)
    pg.evaluate("() => { const b = document.querySelector('button.drawer-item[data-view=\"view-syl\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1200)
    pg.fill("#syl-q", CODE)
    pg.wait_for_timeout(2500)
    items = pg.query_selector_all("#syl-list .syl-item, #syl-list [data-code], #syl-list > *")
    print("syl list children:", len(items))
    # 先頭の科目行をタップ
    pg.evaluate("""() => {
      const el = document.querySelector('#syl-list .syl-item') || document.querySelector('#syl-list').firstElementChild;
      if (el) el.click();
    }""")
    pg.wait_for_timeout(3000)
    info = pg.evaluate("""() => {
      const body = document.getElementById('course-body');
      const sheet = document.getElementById('sheet-course');
      return { sheetOn: sheet ? sheet.classList.contains('on') : false,
               text: body ? body.innerText : '' };
    }""")
    print("sheet open:", info["sheetOn"])
    t = info["text"]
    for probe in ["ジェンダーと社会生活", "授業の概要", "ジェンダーをめぐるテーマ", "到達目標", "成績評価",
                  "小テスト", "最終試験", "テキスト（教科書）", "授業中に指示", "2単位", "LWC-1-1-005",
                  "授業計画", "ガイダンス", "シラバスに記載なし"]:
        print(f"  contains {probe!r}:", probe in t)
    print("---- detail text head ----")
    print(t[:1200])
    pg.screenshot(path=os.path.join(OUT, "verify-screenshot-detail.png"))
    b.close()
httpd.shutdown()
