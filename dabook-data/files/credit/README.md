# 台湾地区信用卡次月违约

Yeh，UCI 350，2005 年历史样本。原表以客户为单位，6,636 人次月违约。按 18,000、6,000、6,000 划分训练、验证和独立评估样本。练习使用同一批评估客户的 Logit 结果。原数据标注 CC BY 4.0。

阈值取自历史教学试验。更改代价只是在比较两项既定方案，并未对新情境重新寻找最优阈值。

打开 Notebook 后从头运行，或执行 python credit.py。程序内嵌原始练习小表，外部 CSV 另供表格软件使用。

误报成本固定为 1，比较同一批客户在不同代价设定下的总损失。

把漏报代价换成 2 和 3，两个阈值的排序会怎样变？

行数 2
漏报代价 1 (点)
阈值 0.50 1067
阈值 0.18 1688
漏报代价 5 (点)
阈值 0.50 4459
阈值 0.18 3468
原始错误计数 [{'threshold': '0.5', 'fp': '219', 'fn': '848', 'n': '6000'}, {'threshold': '0.18', 'fp': '1243', 'fn': '445', 'n': '6000'}]

## 来源与教学处理

I. Yeh, Default of Credit Card Clients。仅提供固定评估集上的分类计数。

[来源说明](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) · [原数据标注的 CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [配套数据集](https://lianxhcn.github.io/dabook-data/credit/)
