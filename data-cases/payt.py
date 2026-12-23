# 垃圾按量收费与居民响应 | 《数据分析：从问题到证据》教学算例
# 仅使用 Python 3 标准库。请将本页的 CSV 和本程序放在同一目录。
from pathlib import Path
import csv


def read(name):
    with Path(__file__).with_name(name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


rows = read("payt.csv")
pairs = {}
for r in rows:
    key = r["household"], r["period"]
    assert key not in pairs
    pairs[key] = r
# 每户每期各有一周可靠记录。遇到空值不自动填零。
for h in sorted({r["household"] for r in rows}):
    before, after = pairs[h, "before"], pairs[h, "after"]
    for k in ["trash_lb", "recycle_lb"]:
        print(h, k, "人均周变化", float(after[k])/int(after["size"]) - float(before[k])/int(before["size"]))
