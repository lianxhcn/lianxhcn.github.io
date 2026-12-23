# 一个商标值多少钱？ | 《数据分析：从问题到证据》教学算例
# 仅使用 Python 3 标准库。请将本页的 CSV 和本程序放在同一目录。
from pathlib import Path
import csv


def read(name):
    with Path(__file__).with_name(name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


rows = read("trademark-returns.csv")
beta = 1.0
daily = [float(r["firm_return"]) - beta * float(r["market_return"]) for r in rows]
growth = 1
for a in daily:
    growth *= 1 + a
print("加总与复合收益", format(sum(daily), ".6%"), format(growth - 1, ".6%"))
# 独立试算，过滤收益率由题目给定，市值以万美元计。
g, market_cap, p, n = 0.004, 200000, 0.8, 2
print("单项估值 (万美元)", round(g * market_cap / (1 - p) / n, 2))
