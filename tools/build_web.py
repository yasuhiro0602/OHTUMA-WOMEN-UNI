#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大妻女子大学 MIKATA Web 構築: 東京女子 master31 を土台に大妻差分を適用する。
土台選定理由: 東女 master31 は直近の新規構築で、共通仕様(口コミ共有/更新告知/
facOpen閉じ開始/友達グリッド等)が最も新しい。シラバス・履修登録の仕組みは
上智由来のものをそのまま保持し、表示面と大学固有データのみ差し替える。
使い方: python3 tools/gen_courses.py && python3 tools/build_web.py
"""
import hashlib, json, os, re, shutil, sys

BASE = os.path.expanduser("~/workspace/tokyo-womens-no-mikata/master31")
OUT = os.path.expanduser("~/workspace/otsuma-no-mikata")
REPO_URL = "https://github.com/yasuhiro0602/OHTUMA-WOMEN-UNI.git"

FILES = ["index.html","terms.html","privacy.html","manifest.webmanifest","sw.js",
         "deferred-i18n.js","deferred-regplan.js","campus-map.jpg","splash-v4.jpg","favicon.ico"]
fails = []
def rep(s, old, new, name, cnt=None):
    n = s.count(old)
    if n == 0:
        fails.append(f"NOT FOUND: {name}")
        return s
    if cnt is not None and n != cnt:
        fails.append(f"COUNT {name}: expected {cnt}, got {n}")
    return s.replace(old, new)

def main():
    os.makedirs(OUT, exist_ok=True)
    for f in FILES:
        shutil.copy2(os.path.join(BASE, f), os.path.join(OUT, f))
    shutil.copytree(os.path.join(BASE, "icons"), os.path.join(OUT, "icons"), dirs_exist_ok=True)

    gen = json.load(open(os.path.join(OUT, "gen-report.json"), encoding="utf-8"))
    NCODES = f'{gen["light_unique_codes"]:,}'; NSLOTS = f'{gen["light_slots"]:,}'

    p = os.path.join(OUT, "index.html")
    s = open(p, encoding="utf-8").read()

    # --- 1. 時限 (大妻 全学共通 90分 8時限) ---
    old_periods = '''      var PERIODS = [
        {n:1, s:"9:00",  e:"10:30", sm:540,  em:630},
        {n:2, s:"10:55", e:"12:25", sm:655,  em:745},
        {n:3, s:"13:15", e:"14:45", sm:795,  em:885},
        {n:4, s:"14:55", e:"16:25", sm:895,  em:985},
        {n:5, s:"16:35", e:"18:05", sm:995,  em:1085},
        {n:6, s:"", e:"", sm:0, em:0}
      ];'''
    new_periods = '''      var PERIODS = [
        {n:1, s:"9:00",  e:"10:30", sm:540,  em:630},
        {n:2, s:"10:40", e:"12:10", sm:640,  em:730},
        {n:3, s:"13:00", e:"14:30", sm:780,  em:870},
        {n:4, s:"14:40", e:"16:10", sm:880,  em:970},
        {n:5, s:"16:20", e:"17:50", sm:980,  em:1070},
        {n:6, s:"18:00", e:"19:30", sm:1080, em:1170},
        {n:7, s:"19:40", e:"21:10", sm:1180, em:1270},
        {n:8, s:"21:20", e:"22:50", sm:1280, em:1370}
      ]; /* 大妻女子大学 全学共通 (公式時間割PDFの印刷時刻で確定): 90分・8時限、昼休み12:10-13:00 */'''
    s = rep(s, old_periods, new_periods, "PERIODS")

    # --- 2. 学年暦 2026 (大妻: 前期4/13-7/29, 後期9/11-1/18) ---
    s = rep(s, 'var TERM_STARTS = { spring:"2026-04-08", autumn:"2026-09-18" };',
            'var TERM_STARTS = { spring:"2026-04-13", autumn:"2026-09-11" };', "TERM_STARTS")
    s = re.sub(r'var CAL_SPECIAL = \{.*?\};',
               'var CAL_SPECIAL = {"2026-04-13": ["class", "前期授業開始"], "2026-07-29": ["class", "前期授業終了"], "2026-09-11": ["class", "後期授業開始"], "2027-01-18": ["class", "後期授業終了"]}; /* 大妻 2026年度学年暦 (前期4/13-7/29, 後期9/11-1/18)。祝日授業日等の詳細は未確認のため最小限のみ */',
               s, count=1, flags=re.S)

    # --- 3. 礼拝行の除去 + 昼休み 12:10-13:00 ---
    s = rep(s, '          if (p.n === 1) rows.push("16px"); /* 礼拝 10:35-10:50 */\n', '', "chapel-rowdef")
    s = rep(s, "if (pi===0) html += '<div></div><div class=\"chapelrow\">礼拝 10:35–10:50</div>';", "/* 大妻: 礼拝行なし */", "chapel-tt", cnt=1)
    s = rep(s, "if (pi === 0) html += '<div></div><div class=\"chapelrow\">礼拝 10:35–10:50</div>';", "/* 大妻: 礼拝行なし */", "chapel-friend", cnt=1)
    s = rep(s, """          if (p.n === 2){
            html += '<tr class="today-lunch"><td class="today-per">礼拝</td><td class="today-time">10:35–10:50</td><td class="today-dur">15分</td><td><div class="today-name">—</div></td></tr>';
          }
""", "", "chapel-today")
    s = s.replace("昼休み 12:25–13:15", "昼休み 12:10–13:00")
    s = s.replace('<td class="today-time">12:25–13:15</td>', '<td class="today-time">12:10–13:00</td>')
    # chapel幾何補正 (東女専用) を無効化: 大妻は礼拝行が無いので上智の素の幾何に戻す
    s = re.sub(r'<style id="chapel-size-fix">.*?</style>',
               '<style id="chapel-size-fix">/* 大妻: 礼拝行なし。東女の礼拝行ぶん幾何補正は適用しない (上智と同一セル幾何) */</style>',
               s, count=1, flags=re.S)

    # --- 4. TT_MAXP: 配置科目の最大時限 (5..8) に追従 ---
    s = rep(s, 'var TT_MAXP = 5;      /* TWCU default: 5 periods (6 exists only for graduate courses) */',
            'var TT_MAXP = 5;      /* 大妻 default: 5 periods (6-8限は資格課程・大学院中心。配置科目にあれば自動で広がる) */', "TT_MAXP-default")
    old_maxp = '''          if (typeof d.ttMaxP === "number" && d.ttMaxP === 5) TT_MAXP = 5;
          else TT_MAXP = COURSES.some(function(c){ return isPlaced(c) && c.period === 6; }) ? 6 : 5;'''
    new_maxp = '''          if (typeof d.ttMaxP === "number" && d.ttMaxP === 5) TT_MAXP = 5;
          else { TT_MAXP = 5; COURSES.forEach(function(c){ if (isPlaced(c) && c.period > TT_MAXP && c.period <= 8) TT_MAXP = c.period; }); }'''
    s = rep(s, old_maxp, new_maxp, "TT_MAXP-restore")
    s = rep(s, 'var plen = (c.period >= 1 && c.period <= 6) ? (PERIODS[c.period - 1].em - PERIODS[c.period - 1].sm) : 90;',
            'var plen = (c.period >= 1 && c.period <= 8) ? (PERIODS[c.period - 1].em - PERIODS[c.period - 1].sm) : 90;', "plen8")

    # --- 5. キャンパス座標 (千代田・多摩 2フェンス) ※座標は概略値・要公式確認 ---
    s = rep(s, 'var GEO_CAMPUS = { lat: 35.7098017, lon: 139.5913725, radiusM: 350 };',
            'var GEO_CAMPUS = { lat: 35.6925, lon: 139.7420, radiusM: 350 }; /* 大妻 千代田キャンパス(千代田区三番町)概略座標 ※推測値・公式確認未了 */', "GEO_CAMPUS")
    s = rep(s, 'var CAMPUS_FENCES = [ { id: "campus-center", lat: 35.7098017, lon: 139.5913725, radiusM: 560 } ] /* TWCU: 建物円がないため中心1円のみ */;',
            'var CAMPUS_FENCES = [ { id: "chiyoda", lat: 35.6925, lon: 139.7420, radiusM: 560 }, { id: "tama", lat: 35.6155, lon: 139.4085, radiusM: 560 } ] /* 大妻: 千代田+多摩の2キャンパス ※座標は公式所在地からの概略値・推測を含む (BUILD-REPORT参照) */;', "CAMPUS_FENCES")
    s = rep(s, 'var GEO_AUTO_LABEL = { a:"出席（善福寺で自動）", l:"遅刻（善福寺で自動）" };',
            'var GEO_AUTO_LABEL = { a:"出席（自動記録）", l:"遅刻（自動記録）" };', "GEO_AUTO_LABEL")
    s = s.replace('srcTxt = "善福寺で自動"', 'srcTxt = "自動記録"')
    s = s.replace('（善福寺キャンパス記録から自動）', '（キャンパス記録から自動）')
    s = s.replace('善福寺キャンパス記録から自動（薄色）', 'キャンパス記録から自動（薄色）')
    s = s.replace('善福寺キャンパスにいた記録から自動で', 'キャンパスにいた記録から自動で')
    s = s.replace('授業時間帯に善福寺キャンパスにいた記録から自動で埋まりました。', '授業時間帯にキャンパスにいた記録から自動で埋まりました。')
    s = s.replace('"現在地：出席圏内（善福寺キャンパス内）です。"', '"現在地：出席圏内（キャンパス内）です。"')
    s = s.replace('"現在地：出席圏外（善福寺キャンパスの外）です。"', '"現在地：出席圏外（キャンパスの外）です。"')
    s = s.replace('var state = "in", label = "善福寺キャンパス内";', 'var state = "in", label = "キャンパス内";')

    # --- 6. iCalフォールバックパネル (大妻は発行なし: 取込を作らず正直な案内) ---
    anchor = '            <div id="task-list"></div>'
    panel = '''            <div class="trem-card" id="ical-fallback-card">
              <p style="font-size:13.5px;line-height:1.7;margin:4px 0 8px">大妻女子大学はカレンダーURL（iCal）の発行がないため、課題の自動取込はできません。締切は manaba で確認して、このタブに手入力してください（手入力した課題は締切リマインドの対象になります）。</p>
              <p style="display:flex;flex-direction:column;gap:8px;margin:0">
                <a class="task-item sys-link" href="https://otsuma.manaba.jp/" target="_blank" rel="noopener"><span><b>manabaで課題・締切を確認する</b></span></a>
                <a class="task-item sys-link" href="https://unipa.otsuma.ac.jp" target="_blank" rel="noopener"><span><b>UNIPAを開く</b>（ログイン後トップ→スケジュールで授業予定・行事を確認）</span></a>
              </p>
              <p style="font-size:12px;color:var(--app-sub);line-height:1.7;margin:8px 0 4px">手順：① manaba で課題の締切を確認 → ② 右上の＋からこのタブに手入力 → ③ 必要なら上の「締切リマインド」をONにする</p>
            </div>
            <div id="task-list"></div>'''
    s = rep(s, anchor, panel, "ical-fallback", cnt=1)

    # --- 7. Firebase プレースホルダ (未作成: 流用禁止。初期化は明示的に止める) ---
    old_fb = re.search(r'      const firebaseConfig = \{.*?\};', s, flags=re.S)
    if not old_fb: fails.append("NOT FOUND: firebaseConfig block")
    else:
        new_fb = '''      const firebaseConfig = {
        apiKey: "OTSUMA_FIREBASE_NOT_CONFIGURED",
        authDomain: "OTSUMA_FIREBASE_NOT_CONFIGURED",
        projectId: "OTSUMA_FIREBASE_NOT_CONFIGURED",
        storageBucket: "OTSUMA_FIREBASE_NOT_CONFIGURED",
        messagingSenderId: "OTSUMA_FIREBASE_NOT_CONFIGURED",
        appId: "OTSUMA_FIREBASE_NOT_CONFIGURED"
      }; /* 大妻用Firebaseプロジェクトは未作成 (康裕が a2023001softbank0602@gmail.com で作成する工程が残っている)。
            既存大学の設定は流用しない。作成後にこのブロックへ実値を入れること。 */'''
        s = s[:old_fb.start()] + new_fb + s[old_fb.end():]
    s = rep(s, '        const app = initializeApp(firebaseConfig);',
            '        if (firebaseConfig.apiKey === "OTSUMA_FIREBASE_NOT_CONFIGURED") throw new Error("otsuma-firebase-not-configured");\n        const app = initializeApp(firebaseConfig);', "fb-guard")
    s = rep(s, 'setLoginStatus("ログイン機能を読み込めませんでした。通信環境を確認してください。");',
            'setLoginStatus(firebaseConfig.apiKey === "OTSUMA_FIREBASE_NOT_CONFIGURED" ? "ログインは準備中です（Firebase未接続）。時間割・課題などログイン不要の機能は使えます。" : "ログイン機能を読み込めませんでした。通信環境を確認してください。");', "fb-status")

    # --- 8. 大学固有の説明文 (About) ---
    s = rep(s, '<p class="lead">東京女子大学の公式シラバス（公開データ）から、2026年度の<b>3,360科目（コマ展開3,539件）</b>を収録した時間割アプリです。春学期・秋学期・集中の科目を、学部・学科や科目区分で絞り込んで探せます。評価割合・授業計画はシラバスの掲載値のまま表示しています。教室はシラバスに掲載がないため、詳細画面に教室の行は出ません。</p>',
            f'<p class="lead">大妻女子大学の公式授業時間割PDF（2026年度・全29本）から、<b>{NCODES}科目（コマ展開{NSLOTS}件）</b>を収録した時間割アプリです。前期・後期・通年・集中の科目を、学部・学科で絞り込んで探せます。科目名・担当教員・教室・曜日時限・学期はPDFの掲載値です。シラバス本文（概要・到達目標・授業計画・成績評価など）はUNIPAシラバス（ゲスト照会・2026年度）を授業コードで結合し、{gen["unipa_joined_codes"]:,}科目に収録しています。本文が無い科目（{gen["pdf_only_codes"]}科目）には何も書きません。</p>', "about-lead")
    s = rep(s, '<p class="sub">東京女子大学は90分授業・5時限制です。チャペル（礼拝）の行と、オンデマンド・集中の扱いは次のとおりです。</p>',
            '<p class="sub">大妻女子大学は全学共通90分授業・8時限制です。集中・実習の扱いは次のとおりです。</p>', "about-sub")
    s = rep(s, '<div class="pcard"><span class="tag tag-repro">時限</span><h3>90分授業・5時限</h3><p>1限 9:00–10:30／2限 10:55–12:25／3限 13:15–14:45／4限 14:55–16:25／5限 16:35–18:05。昼休みは 12:25–13:15 です。</p></div>',
            '<div class="pcard"><span class="tag tag-repro">時限</span><h3>90分授業・8時限</h3><p>1限 9:00–10:30／2限 10:40–12:10／3限 13:00–14:30／4限 14:40–16:10／5限 16:20–17:50／6限 18:00–19:30／7限 19:40–21:10／8限 21:20–22:50。昼休みは 12:10–13:00 です。学部は主に1〜5限、6限は資格課程等、7・8限は大学院中心です。</p></div>', "about-periods")
    s = re.sub(r'<div class="pcard"><span class="tag tag-repro">礼拝</span>.*?</div>', '', s, count=1, flags=re.S)
    s = rep(s, '<p>現代教養学部1学部6学科の単一キャンパスです。</p>',
            '<p>千代田キャンパス（家政・文学・社会情報・比較文化・データサイエンス・短期大学部・大学院）と多摩キャンパス（人間共生・人間関係）の2キャンパスです。教室コードの先頭 C=千代田、T=多摩です。</p>', "about-campus")
    s = rep(s, '<p>〒167-8585 東京都杉並区善福寺2-6-1／西荻窪駅（JR中央線・総武線、東京メトロ東西線）北口から徒歩約12分。吉祥寺駅・上石神井駅からバスで「東京女子大前」下車。</p>',
            '<p>千代田キャンパス：東京都千代田区三番町（市ケ谷・半蔵門・九段下エリア）／多摩キャンパス：東京都多摩市唐木田2-7-1。詳細な住所表記は公式確認後に確定します。</p>', "about-address")
    s = rep(s, '<p class="sub">2025年度からの現行体制は、現代教養学部1学部6学科です。大学院の科目もシラバスに含まれるため対象にしています。</p>',
            '<p class="sub">学部は家政・文学・社会情報・比較文化・データサイエンス（千代田）と人間共生（多摩、2026年度新設。人間関係学部は在学生用に併存）、短期大学部、大学院 人間文化研究科です。時間割PDFに載る科目はすべて対象にしています。</p>', "about-fac-sub")
    s = rep(s, '<li><b>現代教養学部</b>：人文学科、国際社会学科、経済経営学科、心理学科、社会コミュニケーション学科、情報数理科学科</li>',
            '<li><b>家政学部</b>（千代田）：被服学科、食物学科、児童学科、ライフデザイン学科／<b>文学部</b>（千代田）：日本文学科、英語英文学科、コミュニケーション文化学科／<b>社会情報学部</b>（千代田）：社会情報学科／<b>比較文化学部</b>（千代田）／<b>データサイエンス学部</b>（千代田）／<b>人間共生学部</b>（多摩）：共生デザイン学科、心理学科、社会学科、福祉学科／<b>人間関係学部</b>（多摩・在学生用）／<b>短期大学部</b>（千代田）：家政科</li>', "about-fac-list")
    s = rep(s, '<li><b>大学院</b>：人間科学研究科（人間文化科学専攻・人間社会科学専攻）、理学研究科（数学専攻）</li>',
            '<li><b>大学院</b>：人間文化研究科（人間生活学・言語文化・臨床心理・社会情報学系の専攻）</li>', "about-grad")
    s = rep(s, '<li><b>出典</b>：東京女子大学「2025年度からの学科再編について」（公式サイト）</li>',
            '<li><b>出典</b>：大妻女子大学 公式授業時間割PDF 2026年度（全29本）</li>', "about-src")
    s = rep(s, '<li><b>6限の時刻</b>：公式に定めがないため、時刻欄は空欄のままです。推測では入れていません。</li>',
            '<li><b>9限の科目</b>：時間割PDFに9限表記の科目が少数あります（公式PDF末尾のテンプレート行の可能性が調査で指摘済み）。データには残していますが、時限表（8時限）には時刻が無いためグリッドには出しません。要確認事項です。</li>', "about-p9")
    s = rep(s, '<li><b>キャンパスの緯度経度</b>：大学公式サイトに公開がないため、Google Mapsの東京女子大学プレイスピン（35.7098017, 139.5913725）を概略値として使っています。公式確認はまだです。</li>',
            '<li><b>キャンパスの緯度経度</b>：千代田（35.6925, 139.7420）・多摩（35.6155, 139.4085）は公式所在地からの概略値で、推測を含みます。公式確認はまだです。</li>', "about-geo")

    # --- 8.5 __CODE_FILE を大妻データ用に再生成 (東女のハードコードを残さない) ---
    cfm = json.load(open(os.path.join(OUT, "code_file_map.json"), encoding="utf-8"))
    new_map = "var __CODE_FILE = " + json.dumps(cfm, ensure_ascii=False, separators=(",", ":")) + ";"
    s2, nsub = re.subn(r"var __CODE_FILE = \{.*?\};", lambda m: new_map, s, count=1, flags=re.S)
    if nsub != 1: fails.append("NOT FOUND: __CODE_FILE")
    s = s2
    nfiles = max(cfm.values())
    s = rep(s, "var __richState = {1:0,2:0,3:0,4:0,5:0,6:0,7:0,8:0,9:0};",
            "var __richState = {" + ",".join(f"{i}:0" for i in range(1, nfiles+1)) + "};", "richState")
    s = rep(s, "var __richCbs = {1:[],2:[],3:[],4:[],5:[],6:[],7:[],8:[],9:[]};",
            "var __richCbs = {" + ",".join(f"{i}:[]" for i in range(1, nfiles+1)) + "};", "richCbs")

    # --- 9. ブランド置換 (全ファイル共通) ---
    BRAND = [
        ("東京女子大学", "大妻女子大学"), ("東女生のミカタ", "大妻生のミカタ"),
        ("東女", "大妻"), ("TWCU", "OTSUMA"), ("twcu.ac.jp", "otsuma.ac.jp"),
        ("tokyo-womens-no-mikata", "otsuma-no-mikata"), ("tokyo-womens", "otsuma"),
        ("善福寺", "千代田"),
    ]
    for old, new in BRAND: s = s.replace(old, new)
    open(p, "w", encoding="utf-8").write(s)

    for f in ["terms.html", "privacy.html", "manifest.webmanifest", "deferred-i18n.js", "deferred-regplan.js"]:
        fp = os.path.join(OUT, f)
        t = open(fp, encoding="utf-8").read()
        for old, new in BRAND: t = t.replace(old, new)
        open(fp, "w", encoding="utf-8").write(t)

    # --- 10. sw.js: バージョン刻印 (index MD5先頭10桁) + 名前 ---
    idx = open(p, "rb").read()
    ver = hashlib.md5(idx).hexdigest()[:10]
    sp = os.path.join(OUT, "sw.js")
    sw = open(sp, encoding="utf-8").read()
    for old, new in BRAND: sw = sw.replace(old, new)
    sw = sw.replace("tokyo-womens-", "otsuma-")
    sw = re.sub(r'const VERSION = "[0-9a-f]+";', f'const VERSION = "{ver}";', sw)
    open(sp, "w", encoding="utf-8").write(sw)

    # --- 11. firebase-config.js プレースホルダ + version.json ---
    open(os.path.join(OUT, "firebase-config.js"), "w", encoding="utf-8").write(
        "/* 大妻女子大学 MIKATA: Firebase設定プレースホルダ\n"
        "   Firebaseプロジェクトは未作成 (康裕が a2023001softbank0602@gmail.com で作成予定)。\n"
        "   既存大学の設定は流用しない。作成後に実値をここへ入れ、index.html 内の\n"
        "   firebaseConfig ブロックにも同じ値を反映すること。現状ログインは未接続。 */\n"
        "window.__FIREBASE_CONFIG__ = null; /* NOT_CONFIGURED */\n")
    open(os.path.join(OUT, "version.json"), "w", encoding="utf-8").write(
        json.dumps({"latest": "1.0.0", "min": "1.0.0"}, indent=1) + "\n")

    print("FAILS:", fails if fails else "none")
    print("index MD5ver:", ver)
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
