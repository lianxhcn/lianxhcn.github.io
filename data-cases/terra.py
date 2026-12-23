# Terra 的交易网络 | 《数据分析：从问题到证据》教学算例
# 仅使用 Python 3 标准库。请将本页的 CSV 和本程序放在同一目录。
from pathlib import Path
import csv


def read(name):
    with Path(__file__).with_name(name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


rows = read("terra.csv")
edges = [(r["source"], r["target"], float(r["amount"])) for r in rows]
total = sum(w for i, j, w in edges)
for node in "ABC":
    incoming = sum(w for i, j, w in edges if j == node)
    outgoing = sum(w for i, j, w in edges if i == node)
    loop = sum(w for i, j, w in edges if i == j == node)
    print(node, "流入、流出、自环", incoming, outgoing, loop, "关联占比", (incoming + outgoing - loop) / total)
# 边只需满足一个端点条件，不要把两个节点的关联金额直接相加。
selected = {"B"}
print("联合覆盖率", sum(w for i, j, w in edges if i in selected or j in selected) / total)
