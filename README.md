# 大妻生のミカタ (Otsuma Women's University timetable app)

MIKATAシリーズ・大妻女子大学版のWebアプリ一式。

- リポジトリ: https://github.com/yasuhiro0602/OHTUMA-WOMEN-UNI.git （綴りは OHTUMA のまま）
- 構築レポート: `BUILD-REPORT-web.md`
- データ生成: `python3 tools/gen_courses.py`（`~/workspace/otsuma-research/data/pdf-courses.json` → courses-light.js / courses-rich-*.js / plan-meta.js。UNIPAシラバス `unipa-syllabus.json` があれば code で join）
- Web再構築: `python3 tools/build_web.py`（土台=東京女子 master31 に大妻差分を適用）
- 同梱www鮮度検証: `tools/verify-www.sh <Web成果物dir> <同梱www dir>`

## 未完了（最終形ではない）
- Firebaseプロジェクト otsuma-mikata 作成済み・実値設定済み（2026-12-27）。ログインは実機未検証。
  作成後に index.html の firebaseConfig ブロックへ実値を入れる。
- push はまだしない（上記が理由）。
