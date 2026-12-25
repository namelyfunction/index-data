# 每天抓 WCI / BDI / DDR5 / SCFI / CCFI，追加到 data.csv（只用標準函式庫，免安裝）
import csv, json, os, re, sys, urllib.request
from datetime import date

HEADERS = {"User-Agent": "Mozilla/5.0"}
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.csv")
FIELDS = ["id", "date", "open", "high", "low", "close"]


def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")


def row(ind_id, day, value):
    return dict(id=ind_id, date=day, open=value, high=value, low=value, close=value)


def fetch_all():
    rows, errors = [], []
    # SCFI / CCFI：上海航運交易所公開接口（本週＋上週）
    for name, ind_id in [("scfi", "SCFI"), ("ccfi", "CCFI")]:
        try:
            data = json.loads(get(f"https://en.sse.net.cn/currentIndex?indexName={name}"))["data"]
            first = data["lineDataList"][0]
            rows.append(row(ind_id, data["lastDate"], float(first["lastContent"])))
            rows.append(row(ind_id, data["currentDate"], float(first["currentContent"])))
        except Exception as e:
            errors.append(f"{ind_id}: {e}")
    # BDI：免費 API 最新一筆
    try:
        d = json.loads(get("https://www.balticdryindex.com/v1/latest"))
        rows.append(row("BDI", d["date"], float(d["value"])))
    except Exception as e:
        errors.append(f"BDI: {e}")
    # WCI：Drewry 每週摘要
    try:
        text = re.sub(r"<[^>]+>", " ", get(
            "https://www.drewry.co.uk/supply-chain-advisors/world-container-index-weekly-update"))
        m = re.search(r"composite[^$]{0,80}\$\s*([\d,]+)", text, re.I)
        rows.append(row("WCI", date.today().isoformat(), float(m.group(1).replace(",", ""))))
    except Exception as e:
        errors.append(f"WCI: {e}")
    # DDR5：DRAMeXchange 首頁現貨表
    try:
        html = get("https://www.dramexchange.com/")
        item = "DDR5 16Gb (2Gx8) 4800/5600"
        m = re.search(re.escape(item) + r".*?([\d,]+\.\d+)\s*</td>\s*<td[^>]*>\s*-?[\d.]+ ?%",
                      html, re.S)
        if not m:
            idx = html.find(item)
            nums = re.findall(r"[\d,]+\.\d+", html[idx:idx + 2000])
            value = float(nums[4].replace(",", ""))
        else:
            value = float(m.group(1).replace(",", ""))
        rows.append(row("DDR5_SPOT", date.today().isoformat(), value))
    except Exception as e:
        errors.append(f"DDR5: {e}")
    return rows, errors


def main():
    existing = {}
    if os.path.exists(FILE):
        with open(FILE, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                existing[(r["id"], r["date"])] = r
    rows, errors = fetch_all()
    for r in rows:
        existing[(r["id"], r["date"])] = {k: str(r[k]) for k in FIELDS}
    with open(FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for key in sorted(existing):
            w.writerow(existing[key])
    print(f"saved {len(existing)} rows")
    if errors:
        print("ERRORS:", "; ".join(errors))
        sys.exit(1)  # 讓 GitHub Actions 顯示失敗並寄信給 repo 主人


if __name__ == "__main__":
    main()
