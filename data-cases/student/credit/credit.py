# 没有信用评分，信用卡该发给谁？ | 《数据分析：从问题到证据》教学算例
# 仅使用 Python 3 标准库。请将本页的 CSV 和本程序放在同一目录。
from pathlib import Path
import csv


def read(name):
    with Path(__file__).with_name(name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


rows = read("credit.csv")
# 逐个尝试不同的截点，同分者一起纳入。
for limit in [-1] + sorted({float(r["risk"]) for r in rows}):
    keep = [r for r in rows if float(r["risk"]) <= limit]
    total = sum(int(r["profit"]) for r in keep)
    print("门槛", limit if limit >= 0 else "全拒", "人数", len(keep), "总利润", total,
          "每名候选人", round(total / len(rows), 3))
