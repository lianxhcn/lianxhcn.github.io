# 世界发展指标 (WDI)

世界银行，World Development Indicators，教学版 v02。原表有 7,595 个经济体年度观测，剔除地区合计行。练习表提供 1990–2024 年逐年覆盖数和两项齐全样本的等权均值。原始指标按来源逐项核对使用条件。

网站小表适合检查覆盖范围。第 14、25 章须另取经济体年度原表，年度均值不能代替面板。

打开 Notebook 后从头运行，或执行 python wdi.py。程序内嵌原始练习小表，外部 CSV 另供表格软件使用。

先核对每年的分母。两项指标齐全才能画一个点。

找出覆盖数最高的年份，检查是否有并列。

行数 35
两项齐全 (个)
1990 年 185
2000 年 192
2010 年 198
2023 年 197
2024 年 195
未能配对 (个)
1990 年 32
2000 年 25
2010 年 19
2023 年 20
2024 年 22
2023 年两项齐全样本的等权均值
{'year': '2023', 'economies': '217', 'paired': '197', 'mean_income': '27404.73', 'mean_life': '73.47'}

## 来源与教学处理

世界银行，World Development Indicators。按年度汇总经济体覆盖数与均值，具体指标以原提供方标注为准。

[来源说明](https://datacatalog.worldbank.org/search/dataset/0037712/world-development-indicators) · [原数据标注的 CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [配套数据集](https://lianxhcn.github.io/dabook-data/wdi/)
