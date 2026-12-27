#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大妻女子大学 MIKATA: pdf-courses.json -> courses-light.js / courses-rich-*.js / plan-meta.js
入力: ~/workspace/otsuma-research/data/pdf-courses.json (entries)
      ~/workspace/otsuma-research/data/unipa-syllabus.json (任意。
        実物形式 = {code: {"detail": {日本語キー: 本文, ...}, ...}} の辞書。
        code をキーに detail を正規化して join する。
        無ければ本文フィールドは空のまま = ダミー本文は書かない)
出力: このスクリプトの親ディレクトリ (otsuma-no-mikata/) に生成。
突合数字は標準出力 + gen-report.json に出す。
"""
import json, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
SRC = os.path.expanduser("~/workspace/otsuma-research/data/pdf-courses.json")
UNI = os.path.expanduser("~/workspace/otsuma-research/data/unipa-syllabus.json")

DAYIDX = {"月":0,"火":1,"水":2,"木":3,"金":4,"土":5}

# ---------- UNIPA detail 正規化 ----------
_FW = str.maketrans("０１２３４５６７８９", "0123456789")
def _fw(s):
    return str(s or "").translate(_FW).replace("％", "%").replace("（", "(").replace("）", ")")

def _clean_name(n):
    n = re.sub(r"^[\s・、,。:：\-—(◆]+", "", n)
    n = re.sub(r"[\s・、,。:：\-—)]+$", "", n).strip()
    if len(n) > 16:
        cut = max(n.rfind("は"), n.rfind(":"), n.rfind("："))
        if cut >= 0 and len(n) - cut - 1 >= 2: n = n[cut+1:].strip()
    n = re.sub(r"(は|が|を|に|で|の)$", "", n).strip()
    return n

def _parse_grade_items(text):
    """index.html の __parseGradeItems の Python 移植。失敗時は None。"""
    if not text: return None
    t = re.sub(r"(\d),(\d)", r"\1\2", _fw(text))
    if len(re.findall(r"\d+(?:\.\d+)?\s*%", t)) < 2: return None
    segs = re.split(r"[、,。\n;；/／]", t)
    items = []
    state = {"pending": ""}
    def add_seg(seg):
        seg = seg.strip()
        if not seg: return True
        ms = re.findall(r"\d+(?:\.\d+)?\s*%", seg)
        if not ms:
            if len(seg) <= 16 and not re.search(r"(は|が|場合|とき|時)$", seg):
                base = re.sub(r"^[◆・\s]+", "", seg)
                state["pending"] = (state["pending"] + "・" + base) if state["pending"] else base
            return True
        if len(ms) > 1:
            parts = [p for p in re.split(r"\s+", seg) if p]
            if len(parts) < 2: return False
            for p in parts:
                if not add_seg(p): return False
            return True
        m = re.match(r"^(.*?)(各)?\s*(\d+(?:\.\d+)?)\s*%\s*(.*)$", seg, flags=re.S)
        if not m: return False
        pct = float(m.group(3))
        if not (0 < pct <= 100): return False
        pct = int(pct) if pct == int(pct) else pct
        rest = (m.group(4) or "").strip()
        if m.group(1).strip() == "" or re.fullmatch(r"\(?", m.group(1).strip()):
            name = _clean_name(re.sub(r"^[)\s]+", "", rest))
            if not name: return False
            items.append([name, "", pct])
        else:
            head = re.sub(r"\($", "", m.group(1))
            name = _clean_name((state["pending"] + "・" if state["pending"] else "") + head)
            if len(name) > 24: name = _clean_name(head)
            state["pending"] = ""
            if not name or len(name) > 30: return False
            if m.group(2) == "各" and "・" in name:
                for p in name.split("・"):
                    p = _clean_name(p)
                    if p: items.append([p, "", pct])
            else:
                items.append([name, "", pct])
        return True
    for s in segs:
        if not add_seg(s): return None
    return items if len(items) >= 2 else None

def parse_grading(text):
    """成績評価テキスト -> [[項目, '', %], ...]。表示側 __splitGrading と同じ受理条件。
    パースできない場合は None (呼び出し側で原文を note に残す)。"""
    items = _parse_grade_items(text)
    if items:
        total = sum(i[2] for i in items)
        return items if 90 <= total <= 110 else None
    mentions = re.findall(r"\d+(?:\.\d+)?\s*%", _fw(text or ""))
    if len(mentions) == 1:
        v = float(mentions[0].replace("%", ""))
        if 0 < v <= 100:
            return [[str(text).strip(), "", int(v) if v == int(v) else v]]
    return None

def parse_credits(s):
    m = re.search(r"(\d+(?:\.\d+)?)\s*単位", str(s or ""))
    if not m: return None
    v = float(m.group(1))
    return int(v) if v == int(v) else v

def normalize_unipa(raw):
    """{code: {"detail": {...}}} -> {code: 正規化dict}"""
    out = {}
    if not isinstance(raw, dict): return out
    for code, v in raw.items():
        if not isinstance(v, dict): continue
        det = v.get("detail") or {}
        if not isinstance(det, dict): continue
        def g(k): return str(det.get(k) or "").strip()
        plan = []
        for k, val in det.items():
            m = re.fullmatch(r"([０-９]+)回", str(k))
            if m and str(val or "").strip():
                plan.append([int(m.group(1).translate(_FW)), str(val).strip()])
        plan.sort(key=lambda x: x[0])
        grading_text = g("成績評価の方法及び基準")
        note_parts = []
        def add(label, val):
            if val: note_parts.append(f"{label}: {val}")
        add("備考", g("備考"))
        add("授業の概要", g("授業の概要、ねらい"))
        add("到達目標", g("到達目標"))
        add("科目区分", g("科目区分"))
        add("授業時間外の学習", g("授業時間外の学習（事前事後学習）"))
        al = g("アクティブ・ラーニング")
        if g("アクティブ・ラーニング（その他詳細）"):
            al = (al + "／" if al else "") + g("アクティブ・ラーニング（その他詳細）")
        add("アクティブ・ラーニング", al)
        fb = g("課題に対するフィードバックの方法")
        if g("フィードバックの方法（その他）"):
            fb = (fb + "／" if fb else "") + g("フィードバックの方法（その他）")
        add("課題等に対するフィードバック方法", fb)
        grading_items = parse_grading(grading_text)
        if grading_text and grading_items is None:
            add("成績評価の方法及び基準", grading_text)
        add("コメント", g("コメント"))
        add("使用言語", g("使用言語"))
        add("実務内容", g("実務内容"))
        add("その他（注意事項等）", g("その他（注意事項等）"))
        add("質問等の受付", g("質問等の受付"))
        add("DPとの関連", g("本授業とディプロマ・ポリシーとの関連性"))
        out[code] = {
            "note": "\n".join(note_parts),
            "textbook": g("教科書・参考書"),
            "grading": grading_items if grading_items is not None else [],
            "grading_parsed": grading_items is not None,
            "grading_text_present": bool(grading_text),
            "plan": plan,
            "credits": parse_credits(g("単位数")),
            "numbering": g("科目ナンバリング"),
            "form": g("授業形態・方法"),
            "grade": g("配当年次"),
        }
    return out

def norm_terms(term):
    t = (term or "").strip()
    if t == "前": return ["spring"]
    if t == "後": return ["autumn"]
    if t == "通": return ["spring","autumn"]
    if t.startswith("通前"): return ["spring"]
    if t.startswith("通後"): return ["autumn"]
    if "前" in t and "後" not in t: return ["spring"]
    if "後" in t: return ["autumn"]
    return ["spring"]

def parse_header(h):
    """header から (fac, cat, grade) を抜く。取れなければ ('', '', '')"""
    s = h or ""
    s = re.sub(r"^\s*\d+\s+", "", s)
    s = re.sub(r"^(令和8年度|2026年度)授業時間割\s*", "", s)
    grade = ""
    m = re.search(r"\s(\d)年\s*$", s)
    if m: grade = m.group(1) + "年"; s = s[:m.start()].strip()
    fac = ""; rest = s
    if s.startswith("大妻女子大学大学院"):
        fac = "大学院"; rest = s[len("大妻女子大学大学院"):].strip()
    elif s.startswith("大妻女子大学短期大学部"):
        fac = "短期大学部"; rest = s[len("大妻女子大学短期大学部"):].strip()
        rest = re.sub(r"^短期大学部\s*", "", rest)
    elif s.startswith("大妻女子大学"):
        rest = s[len("大妻女子大学"):].strip()
        m2 = re.match(r"^(.+?学部)\s*(.*)$", rest)
        if m2: fac = m2.group(1); rest = m2.group(2).strip()
        else:
            m3 = re.match(r"^(.+?研究科)\s*(.*)$", rest)
            if m3: fac = m3.group(1); rest = m3.group(2).strip()
    cat = (fac + " " + rest).strip() if rest else fac
    return fac, cat, grade

def main():
    d = json.load(open(SRC, encoding="utf-8"))
    entries = d["entries"]
    total_entries = len(entries)
    all_codes = set(e["code"] for e in entries)

    dummy = [e for e in entries if "DUMMY" in str(e.get("code","")) or
             (e.get("teachers") and all(t.strip() in ("＊＊","**","") for t in e["teachers"]))]
    dummy_codes = set(e["code"] for e in dummy)
    kept = [e for e in entries if e not in dummy]

    # slot dedup: (code, term, day, period, room, name)
    slots = {}
    for e in kept:
        day = DAYIDX.get(e.get("day"), -1)
        per_raw = e.get("period")
        period = per_raw if isinstance(per_raw, int) else 0
        if day < 0: period = 0  # 集中など曜日なし -> OD/集中扱い (day=-1, period=0)
        fac, cat, grade = parse_header(e.get("header",""))
        for term in norm_terms(e.get("term")):
            key = (e["code"], term, day, period, e.get("room") or "", e.get("name") or "")
            if key not in slots:
                slots[key] = {
                    "code": e["code"], "title": e.get("name") or "", "en": "",
                    "fac": fac, "teacher": "、".join(e.get("teachers") or []),
                    "room": e.get("room") or "", "credits": 0, "color": "#E8F3F6",
                    "lottery": False, "numbering": "", "level": grade, "form": "",
                    "term": term, "check": "pass", "day": day, "period": period,
                    "cat": cat,
                    "_campus": "千代田" if str(e["code"]).startswith("C") else ("多摩" if str(e["code"]).startswith("T") else ""),
                }
    # UNIPA syllabus join (任意): 実物は {code: {"detail": {...}}} 形式
    unipa = {}
    if os.path.exists(UNI):
        unipa = normalize_unipa(json.load(open(UNI, encoding="utf-8")))

    # light スロットへ UNIPA の credits/numbering/form/level を反映する。
    # (詳細画面の合体対象 __DET_FIELDS は grading/plan/note/textbook/checkNote のみで、
    #  credits 等は light 側の値が表示・単位集計に使われるため、ここで入れる)
    for c in slots.values():
        u = unipa.get(c["code"])
        if not u: continue
        if u["credits"] is not None: c["credits"] = u["credits"]
        if u["numbering"]: c["numbering"] = u["numbering"]
        if u["form"]: c["form"] = u["form"]
        if u["grade"]: c["level"] = u["grade"]

    light = sorted(slots.values(), key=lambda c: (c["code"], c["term"], c["day"], c["period"]))
    light_codes = set(c["code"] for c in light)
    joined_codes = set()
    joined_records = 0

    rich_by_term = collections.defaultdict(list)
    seen_rich = set()
    for c in light:
        rk = (c["code"], c["term"])
        if rk in seen_rich: continue
        seen_rich.add(rk)
        r = {k: v for k, v in c.items() if not k.startswith("_")}
        r["campus"] = c["_campus"]
        r["checkNote"] = "大妻女子大学 2026年度授業時間割PDFの掲載値（科目名・担当教員・教室・学期・曜日時限）です。シラバス本文はUNIPAゲスト照会に掲載が無かったため収録していません。"
        r["grading"] = []; r["textbook"] = ""; r["plan"] = []; r["note"] = ""
        u = unipa.get(c["code"])
        if u:
            joined_codes.add(c["code"]); joined_records += 1
            if u["note"]: r["note"] = u["note"]
            if u["textbook"]: r["textbook"] = u["textbook"]
            if u["grading"]: r["grading"] = u["grading"]
            if u["plan"]: r["plan"] = u["plan"]
            r["checkNote"] = "大妻女子大学UNIPAシラバス（ゲスト照会・2026年度）の掲載値と、授業時間割PDFの曜日時限・教室を授業コードで結合したものです。"
        rich_by_term[c["term"]].append(r)

    # light 出力 (内部キー除去)
    light_out = [{k: v for k, v in c.items() if not k.startswith("_")} for c in light]
    with open(os.path.join(OUT, "courses-light.js"), "w", encoding="utf-8") as f:
        f.write("window.__LIGHT = " + json.dumps(light_out, ensure_ascii=False) + ";\n")

    # rich は term 別に分割 (spring -> odd files, autumn -> even はせず、単純に連番分割)
    rich_all = sorted(rich_by_term["spring"] + rich_by_term["autumn"], key=lambda r: r["code"])
    # code 単位でチャンク分割 (同一 code の全 term レコードを同じファイルに収め、
    # index.html の __CODE_FILE (code->ファイル番号) と一致させる)
    chunks = []; cur = []; cur_codes = set()
    for r in rich_all:
        if len(cur) >= 700 and r["code"] not in cur_codes:
            chunks.append(cur); cur = []; cur_codes = set()
        cur.append(r); cur_codes.add(r["code"])
    if cur: chunks.append(cur)
    nfiles = 0; code_file = {}
    for part in chunks:
        nfiles += 1
        for r in part: code_file[r["code"]] = nfiles
        with open(os.path.join(OUT, f"courses-rich-{nfiles}.js"), "w", encoding="utf-8") as f:
            f.write(f"window.__RC{nfiles} = " + json.dumps(part, ensure_ascii=False) + ";\n")
    with open(os.path.join(OUT, "code_file_map.json"), "w", encoding="utf-8") as f:
        json.dump(code_file, f, ensure_ascii=False)

    # plan-meta: code|term|teacher -> 回数ルール (plan 実データがある科目はその回数に合わせる)
    pm = {}
    for r in rich_all:
        n = len(r["plan"]) if r["plan"] else 15
        pm[f'{r["code"]}|{r["term"]}|{r["teacher"]}'] = {"conf": "rule", "items": ",".join(f"s{i}" for i in range(1, n + 1))}
    with open(os.path.join(OUT, "plan-meta.js"), "w", encoding="utf-8") as f:
        f.write("window.__PLANMETA = " + json.dumps(pm, ensure_ascii=False) + ";\n")

    report = {
        "source_entries": total_entries,
        "source_unique_codes": len(all_codes),
        "dummy_entries_excluded": len(dummy),
        "dummy_codes": sorted(dummy_codes),
        "light_slots": len(light_out),
        "light_unique_codes": len(light_codes),
        "missing_codes_vs_source_nondummy": sorted((all_codes - dummy_codes) - light_codes),
        "rich_records": len(rich_all), "rich_files": nfiles,
        "planmeta_keys": len(pm),
        "unipa_file_present": os.path.exists(UNI),
        "unipa_total_codes": len(unipa),
        "unipa_joined_codes": len(joined_codes),
        "unipa_joined_records": joined_records,
        "pdf_only_codes": len(light_codes - set(unipa.keys())),
        "unipa_only_codes": len(set(unipa.keys()) - light_codes),
        "credits_filled_codes": len({code for code in joined_codes if unipa[code]["credits"] is not None}),
        "numbering_filled_codes": len({code for code in joined_codes if unipa[code]["numbering"]}),
        "form_filled_codes": len({code for code in joined_codes if unipa[code]["form"]}),
        "plan_filled_codes": len({code for code in joined_codes if unipa[code]["plan"]}),
        "grading_parsed_codes": len({code for code in joined_codes if unipa[code]["grading_parsed"]}),
        "grading_unparsed_codes": len({code for code in joined_codes if unipa[code]["grading_text_present"] and not unipa[code]["grading_parsed"]}),
    }
    with open(os.path.join(OUT, "gen-report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
