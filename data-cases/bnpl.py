# 先买后付与电商盈利 | 《数据分析：从问题到证据》教学算例
# 仅使用 Python 3 标准库。请将本页的 CSV 和本程序放在同一目录。
from pathlib import Path
import csv


def read(name):
    with Path(__file__).with_name(name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


people = read("bnpl-customers.csv")
orders = read("bnpl-orders.csv")
# 教学设定下观察期完整，先为每位结账顾客保留位置。
amount = {r["customer"]: 0 for r in people}
assert len(amount) == len(people)
assert len({r["order_id"] for r in orders}) == len(orders)
for r in orders:
    amount[r["customer"]] += int(r["gross"]) - int(r["cancelled"])
for z in ("0", "1"):
    group = [amount[r["customer"]] for r in people if r["allowed"] == z]
    sold = [v for v in group if v > 0]
    print("申请机会", z, "成交率", len(sold) / len(group))
    print("成交者人均", sum(sold) / len(sold) if sold else None, "结账者人均", sum(group) / len(group))
print("合计欧元", sum(amount.values()))
