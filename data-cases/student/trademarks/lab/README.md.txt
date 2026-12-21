# DGSS2026 R06 v1 | 学生上机

本练习使用人工设定的商标、证券和账面资产记录。选 Python 或 Stata 一种语言。Python 需 pandas 和 NumPy。Stata 路线使用内置命令。先由教师确认课室可用的版本。

## 课前检查

请从网页下载上机任务书。进入此 `lab/` 目录，运行 `check` 核查两个输入 CSV、键和缺失情况。课前完成依赖准备。

```text
python start.py check
```

```stata
do start.do check
```

## 课上填四个选择

复制 `start.py` 为 `work.py`，或复制 `start.do` 为 `work.do`。按题意填两日期的取法 (TODO 1)、Q10 的主表与未知覆盖状态 (TODO 2–3)，以及 Q11 的零比例分母 (TODO 4)。程序已写好日期解析、筛选编号、分组统计和出表。每题填完后可单独运行。

| 题目与建议时间 | Python | Stata | 看哪份结果 |
|---|---|---|---|
| Q9，8 分钟 | `python work.py q9` | `do work.do q9` | `q9-flow.csv`、`q9-records.csv`、`q9-missing.csv` |
| Q10，15 分钟 | `python work.py q10` | `do work.do q10` | `q10-annual.csv`、`q10-checks.csv` |
| Q11，12 分钟 | `python work.py q11` | `do work.do q11` | `q11-firm.csv`、`q11-types.csv` |

这些命令从当前目录读取两张小表，在上级 `results/` 写结果。修改后如需重跑，用另一个目录接收新结果。例如 `python work.py q9 --output-dir ../results-retry`，或 `do work.do q9 "." "../results-retry"`。同一结果目录可以依序接收不同题的文件。

若教师在课堂发了已入样的 `q9-checkpoint.csv`，可先完成 Q10 和 Q11。Python 示范 `python work.py q10 --checkpoint ../q9-checkpoint.csv`。Stata 示范 `do work.do q10 "." "../results" "../q9-checkpoint.csv"`，Q11 同理。之后补做自己的 Q9。

## 提交

交工作程序、Q9 筛选与排除表、Q10 完整年度表与核对表、Q11 两张汇总表，以及 `answers.md`。Q9 写一句日期和入样口径。Q10 写一句未知为何是缺失、本题的金额守恒何时成立。Q11 写两句说明分母改变均值及两类商标的描述性差异。金额用百万 2021 年美元，产出和零值比例以百分比表示。按合理精度报告。完全独立编程的同学使用相同题面和结果列即可。

已知完整覆盖而无合格有值记录时，派生数量与总额为零。未知覆盖时留空。1989 年以前的 ITU 分项留空。数据字典解释所有输入列。
