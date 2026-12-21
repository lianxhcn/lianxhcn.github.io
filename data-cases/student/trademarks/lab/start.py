"""课堂工作稿。先执行 python start.py check，再按题意填写四个选择。"""

from pathlib import Path

from lab import cli

# Q9：两个日期都有或只剩一个时，日期选择 earliest / registration。
EVENT_DATE = ""  # TODO 1
# Q10：只保留有匹配的组，还是保留完整证券年度？panel / matches。
PANEL_BASE = ""  # TODO 2
# Q10：覆盖未知的年度如何标记？missing / zero。
UNKNOWN = ""  # TODO 3
# Q11：零比例用当前统计样本还是完整骨架作分母？sample / all_keys。
ZERO_DENOMINATOR = ""  # TODO 4

if __name__ == "__main__":
    cli(Path(__file__).resolve().parent,
        (EVENT_DATE, PANEL_BASE, UNKNOWN, ZERO_DENOMINATOR), "check")
