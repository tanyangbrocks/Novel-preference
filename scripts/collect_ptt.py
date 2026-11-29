"""面向 E：PTT 討論蒐集腳本（低頻率、可續跑、去識別）。

只用標準函式庫。流程四步，每步都會把結果記錄到固定位置（見檔尾說明）：
  search  依看板與關鍵字做 PTT 站內標題搜尋，產生候選討論清單 data_raw/ptt/search_hits.csv
  fetch   下載候選文章（已存在的跳過），解析後存成 data_raw/ptt/articles/<看板>/<文章代碼>.json
  build   整理成留言表 data_processed/ptt_comments.csv（一列一則發文或推文，帳號改成假名）
  stats   統計討論串數與留言數、對照目標，寫進 面向/E_網路討論/E_蒐集進度.md

用法（在專案根目錄）：
  python scripts/collect_ptt.py search --boards CFantasy C_Chat book --since 2020-01-01
  python scripts/collect_ptt.py fetch  --limit 30
  python scripts/collect_ptt.py build
  python scripts/collect_ptt.py stats

規範與界線：
  - PTT robots.txt 對一般爬蟲寫 Content-Signal: search=yes, ai-train=no, use=reference：本腳本只做研究用的
    人工閱讀與編碼，不用來訓練模型；請求間隔預設 1.5 秒，User-Agent 誠實標示，不繞過任何登入或年齡驗證
    （遇到驗證頁就跳過並記錄）。
  - 原始內容只放 data_raw/（已被 .gitignore 排除，不進 GitHub）；帳號用本機金鑰做 HMAC 假名，金鑰放
    data_raw/ptt/.key，不輸出原帳號。
  - 「是否談臺灣作者或臺灣平台」這欄只是關鍵字啟發式（mentions_tw），不是正式編碼，人工編碼另做。
"""
import argparse
import csv
import hashlib
import hmac
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data_raw", "ptt")
ART = os.path.join(RAW, "articles")
HITS = os.path.join(RAW, "search_hits.csv")
KEYF = os.path.join(RAW, ".key")
OUTC = os.path.join(ROOT, "data_processed", "ptt_comments.csv")
PROGRESS = os.path.join(ROOT, "面向", "E_網路討論", "E_蒐集進度.md")
LOG = os.path.join(ROOT, "sources", "collection_log.csv")
MANIFEST = os.path.join(ROOT, "data_raw", "manifest.csv")
UA = "NovelPreferenceCourseResearch/1.0 (course project; manual-reading research; 1.5s delay)"
BASE = "https://www.ptt.cc"
DEFAULT_KW = ["台灣作者", "台灣小說", "台灣網小", "台灣原創", "台版", "台輕", "台文", "本土", "POPO", "CxC", "鏡文學", "角角者", "網文"]
TARGET_THREADS, TARGET_COMMENTS = 20, 300
TW = re.compile(r"(台灣|臺灣|台版|台輕|台文|本土|國產|POPO|CxC|CXC|鏡文學|角角者|KadoKado|Kadokado|Penana)")
TOPIC = re.compile(r"(作者|作家|小說|網文|網小|輕小|平台|創作|讀者|寫手|連載|出版)")


def log(msg):
    print(msg, flush=True)


def get(url, delay=1.5):
    time.sleep(delay)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "zh-TW"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, ""


def key():
    os.makedirs(RAW, exist_ok=True)
    if not os.path.exists(KEYF):
        open(KEYF, "wb").write(os.urandom(32))
    return open(KEYF, "rb").read()


def pseudo(uid, k):
    return "u" + hmac.new(k, uid.strip().encode("utf-8"), hashlib.sha256).hexdigest()[:10]


def norm_title(t):
    t = t.strip()
    t = re.sub(r"^((Re|Fw|FW|RE)\s*:\s*)+", "", t).strip()
    return t


def ts_from_id(aid):
    m = re.match(r"M\.(\d+)\.", aid)
    return int(m.group(1)) if m else 0


def append_log(row):
    exists = os.path.exists(LOG)
    with open(LOG, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(row)


def update_manifest(path_label, n, note):
    rows = []
    if os.path.exists(MANIFEST):
        rows = list(csv.reader(open(MANIFEST, encoding="utf-8")))
    rows = [r for r in rows if not (r and r[0] == path_label)]
    rows.append([path_label, BASE, datetime.now().strftime("%Y-%m-%d"), n, "", note])
    with open(MANIFEST, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


# ---------------------------------------------------------------- search
def cmd_search(a):
    since = datetime.strptime(a.since, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() if a.since else 0
    os.makedirs(RAW, exist_ok=True)
    hits = {}
    if os.path.exists(HITS):
        for r in csv.DictReader(open(HITS, encoding="utf-8-sig")):
            hits[r["url"]] = r
    n0 = len(hits)
    for b in a.boards:
        for kw in a.keywords:
            for page in range(1, a.max_pages + 1):
                url = f"{BASE}/bbs/{b}/search?q={urllib.parse.quote(kw)}&page={page}"
                st, t = get(url, a.delay)
                if st != 200:
                    log(f"[search] {b} {kw} p{page}: HTTP {st}，略過")
                    break
                ents = re.findall(r'<div class="r-ent">(.*?)</div>\s*</div>|<div class="r-ent">(.*?)<div class="mark">', t, re.S)
                blocks = re.findall(r'<div class="r-ent">.*?<div class="mark"', t, re.S)
                found = 0
                for blk in blocks:
                    m = re.search(r'<a href="(/bbs/[^"]+/(M\.\d+\.A\.[0-9A-F]+)\.html)">([^<]*)</a>', blk)
                    if not m:
                        continue
                    ts = ts_from_id(m.group(2))
                    if ts < since:
                        continue
                    u = BASE + m.group(1)
                    found += 1
                    if u not in hits:
                        hits[u] = {"board": b, "aid": m.group(2), "title": html.unescape(m.group(3)), "ts": ts, "keywords": kw}
                    elif kw not in hits[u]["keywords"].split("|"):
                        hits[u]["keywords"] += "|" + kw
                if len(blocks) < 20:
                    break
            log(f"[search] {b} 「{kw}」完成，累計 {len(hits)} 篇候選")
    with open(HITS, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["url", "board", "aid", "title", "ts", "keywords"], lineterminator="\n")
        w.writeheader()
        for u, r in hits.items():
            w.writerow({"url": u, **{k: r[k] for k in ["board", "aid", "title", "ts", "keywords"]}})
    new = len(hits) - n0
    append_log([datetime.now().strftime("%Y-%m-%d"), "E", "E1", f"PTT 標題搜尋 看板 {' '.join(a.boards)}；{len(a.keywords)} 個關鍵字；自 {a.since or '不限'} 起",
                "scripts/collect_ptt.py search", f"候選清單共 {len(hits)} 篇（本次新增 {new}）", "候選討論清單（標題命中）", "內文才談的討論；相關性尚未判斷", "fetch 下載候選文章"])
    update_manifest("data_raw/ptt/search_hits.csv", len(hits), "PTT 標題搜尋候選清單（腳本產生）")
    log(f"[search] 完成：共 {len(hits)} 篇，新增 {new}；已記錄到蒐集日誌與 manifest")


# ---------------------------------------------------------------- fetch
def parse_article(html_text, board, aid, k):
    m = re.search(r'<div id="main-content"[^>]*>(.*)', html_text, re.S)
    if not m:
        return None
    body = m.group(1)
    metas = re.findall(r'<span class="article-meta-tag">([^<]*)</span><span class="article-meta-value">([^<]*)</span>', body)
    meta = {t.strip(): html.unescape(v).strip() for t, v in metas}
    author = re.split(r"\s*\(", meta.get("作者", ""))[0]
    pushes = []
    for pm in re.finditer(r'<div class="push">(.*?)</div>', body, re.S):
        blk = pm.group(1)
        tag = re.search(r'<span class="[^"]*push-tag">([^<]*)</span>', blk)
        uid = re.search(r'<span class="[^"]*push-userid">([^<]*)</span>', blk)
        txt = re.search(r'<span class="[^"]*push-content">(.*?)</span>', blk, re.S)
        tm = re.search(r'<span class="[^"]*push-ipdatetime">([^<]*)</span>', blk)
        if not (uid and txt):
            continue
        pushes.append({"tag": (tag.group(1).strip() if tag else ""), "user": pseudo(uid.group(1), k),
                       "text": re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", txt.group(1)))).lstrip(": ").strip(),
                       "time": re.sub(r"\s+", " ", html.unescape(tm.group(1))).strip() if tm else ""})
    main = body
    main = re.sub(r'<div class="article-metaline[^>]*>.*?</div>', "", main, flags=re.S)
    main = re.sub(r'<div class="push">.*?</div>', "", main, flags=re.S)
    cut = main.find('<span class="f2">※ 發信站')
    if cut > 0:
        main = main[:cut]
    main = re.sub(r"<br\s*/?>", "\n", main)
    main = html.unescape(re.sub(r"<[^>]+>", "", main))
    main = re.sub(r"\n{3,}", "\n\n", main).strip()
    return {"board": board, "aid": aid, "title": html.unescape(meta.get("標題", "")), "date": meta.get("時間", ""),
            "ts": ts_from_id(aid), "author": pseudo(author, k) if author else "", "text": main, "pushes": pushes}


def cmd_fetch(a):
    k = key()
    if not os.path.exists(HITS):
        sys.exit("找不到 search_hits.csv，請先執行 search")
    rows = list(csv.DictReader(open(HITS, encoding="utf-8-sig")))
    rows.sort(key=lambda r: -int(r["ts"]))
    todo = []
    for r in rows:
        p = os.path.join(ART, r["board"], r["aid"] + ".json")
        if not os.path.exists(p):
            todo.append(r)
    if a.urls:
        for u in open(a.urls, encoding="utf-8").read().split():
            m = re.search(r"/bbs/([^/]+)/(M\.\d+\.A\.[0-9A-F]+)\.html", u)
            if m and not os.path.exists(os.path.join(ART, m.group(1), m.group(2) + ".json")):
                todo.insert(0, {"url": u, "board": m.group(1), "aid": m.group(2), "title": "", "ts": ts_from_id(m.group(2)), "keywords": "manual"})
    todo = todo[: a.limit] if a.limit else todo
    ok = skip = 0
    for r in todo:
        st, t = get(r["url"], a.delay)
        if st != 200:
            log(f"[fetch] {r['url']}: HTTP {st}，略過（可能已刪除或需驗證）")
            skip += 1
            continue
        art = parse_article(t, r["board"], r["aid"], k)
        if not art:
            skip += 1
            continue
        art["url"] = r["url"]
        art["fetched_at"] = datetime.now().isoformat(timespec="seconds")
        os.makedirs(os.path.join(ART, r["board"]), exist_ok=True)
        json.dump(art, open(os.path.join(ART, r["board"], r["aid"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
        ok += 1
        log(f"[fetch] {ok}/{len(todo)} {art['title'][:30]}（推文 {len(art['pushes'])}）")
    total = sum(len(fs) for _, _, fs in os.walk(ART)) if os.path.exists(ART) else 0
    append_log([datetime.now().strftime("%Y-%m-%d"), "E", "E1 E2", "PTT 文章下載（候選清單）", "scripts/collect_ptt.py fetch",
                f"本次下載 {ok} 篇，略過 {skip}；累計 {total} 篇原始文章存於 data_raw/ptt/articles/", "原始發文與推文（假名）",
                "尚未人工編碼；相關性只有關鍵字啟發式", "build 整理留言表，再 stats 對照目標"])
    update_manifest("data_raw/ptt/articles/", total, "PTT 原始文章 JSON（帳號為假名；不進 git）")
    log(f"[fetch] 完成：下載 {ok}，略過 {skip}，累計 {total} 篇；已記錄到蒐集日誌與 manifest")


# ---------------------------------------------------------------- build / stats
def load_articles():
    for b in sorted(os.listdir(ART)) if os.path.exists(ART) else []:
        for f in sorted(os.listdir(os.path.join(ART, b))):
            if f.endswith(".json"):
                yield json.load(open(os.path.join(ART, b, f), encoding="utf-8"))


def mentions_tw(text):
    return bool(TW.search(text) and TOPIC.search(text))


def cmd_build(a):
    os.makedirs(os.path.dirname(OUTC), exist_ok=True)
    n = 0
    with open(OUTC, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["thread_key", "board", "article_id", "thread_date", "thread_title", "kind", "tag", "speaker", "text", "mentions_tw"])
        for art in load_articles():
            tkey = art["board"] + "|" + norm_title(art["title"])
            d = datetime.fromtimestamp(art["ts"], tz=timezone.utc).strftime("%Y-%m-%d") if art["ts"] else ""
            w.writerow([tkey, art["board"], art["aid"], d, norm_title(art["title"]), "post", "", art["author"], art["text"], int(mentions_tw(art["text"]))])
            n += 1
            for p in art["pushes"]:
                w.writerow([tkey, art["board"], art["aid"], d, norm_title(art["title"]), "push", p["tag"], p["user"], p["text"], int(mentions_tw(p["text"]))])
                n += 1
    log(f"[build] 已輸出 {n} 列到 {OUTC}")


def cmd_stats(a):
    if not os.path.exists(OUTC):
        cmd_build(a)
    rows = list(csv.DictReader(open(OUTC, encoding="utf-8-sig")))
    threads = {}
    for r in rows:
        t = threads.setdefault(r["thread_key"], {"n": 0, "rel": 0, "date": r["thread_date"], "title": r["thread_title"], "board": r["board"]})
        t["n"] += 1
        t["rel"] += int(r["mentions_tw"])
    rel_comments = sum(int(r["mentions_tw"]) for r in rows)
    rel_threads = [k for k, v in threads.items() if v["rel"] >= 1]
    speakers = {r["speaker"] for r in rows if r["speaker"]}
    by_year = {}
    for v in threads.values():
        y = v["date"][:4]
        by_year[y] = by_year.get(y, 0) + 1
    big = sorted(threads.values(), key=lambda v: -v["rel"])[:5]
    today = datetime.now().strftime("%Y-%m-%d")
    md = [f"# 面向 E　PTT 蒐集進度（{today}，由 scripts/collect_ptt.py stats 自動產生）", "",
          "數字是關鍵字啟發式的候選相關（mentions_tw），不是人工編碼結果；留言＝發文＋推文，一個討論串＝同看板同標題（去掉 Re:、Fw: 前綴）。", "",
          "| 項目 | 數量 | 目標 |", "|---|---|---|",
          f"| 已下載討論串（去重後） | {len(threads)} | — |",
          f"| 其中候選相關討論串（至少 1 則留言提到臺灣＋作者或平台關鍵字） | {len(rel_threads)} | ≥ {TARGET_THREADS} |",
          f"| 留言總數（發文＋推文） | {len(rows)} | — |",
          f"| 候選相關留言 | {rel_comments} | ≥ {TARGET_COMMENTS} |",
          f"| 不同發言者（假名） | {len(speakers)} | — |", "",
          "各年份討論串數：" + "、".join(f"{y} 年 {c}" for y, c in sorted(by_year.items())), "",
          "候選相關留言最多的 5 個討論串（檢查是否由少數大討論串主導）：", ""]
    for v in big:
        md.append(f"- {v['board']}｜{v['date']}｜{v['title'][:40]}：候選相關留言 {v['rel']}／全部 {v['n']}")
    md += ["", "限制：只有 PTT；Dcard 與其他場域另記；標題搜尋找不到標題沒提到的討論；尚未人工編碼。"]
    os.makedirs(os.path.dirname(PROGRESS), exist_ok=True)
    open(PROGRESS, "w", encoding="utf-8").write("\n".join(md) + "\n")
    append_log([today, "E", "E1", "data_processed/ptt_comments.csv", "scripts/collect_ptt.py stats",
                f"討論串 {len(threads)}（候選相關 {len(rel_threads)}）；留言 {len(rows)}（候選相關 {rel_comments}）；不同發言者 {len(speakers)}",
                f"對照目標（≥{TARGET_THREADS} 討論串、≥{TARGET_COMMENTS} 留言）的進度見 面向/E_網路討論/E_蒐集進度.md", "相關性為關鍵字啟發式，尚未人工編碼", "擴大關鍵字或場域，或開始編碼"])
    log("\n".join(md))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("--boards", nargs="+", default=["CFantasy", "C_Chat", "book"])
    s.add_argument("--keywords", nargs="+", default=DEFAULT_KW); s.add_argument("--since", default="2020-01-01")
    s.add_argument("--max-pages", type=int, default=3); s.add_argument("--delay", type=float, default=1.5); s.set_defaults(f=cmd_search)
    f = sub.add_parser("fetch"); f.add_argument("--limit", type=int, default=0); f.add_argument("--urls", default="")
    f.add_argument("--delay", type=float, default=1.5); f.set_defaults(f=cmd_fetch)
    b = sub.add_parser("build"); b.set_defaults(f=cmd_build)
    t = sub.add_parser("stats"); t.set_defaults(f=cmd_stats)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
