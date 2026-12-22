# 华盛顿共享单车  |  误差汇总
# Fanaee-T 与 Gama，UCI 275，小时表
# 每到整点预测该小时的租借总量。只用日历和当时可得的历史信息。原表存在 165 个整点缺口。表内为 2012 年第四季度 2,168 个共同评估小时上的历史试验，原数据标注 CC BY 4.0。

import csv, io
raw = """model,hours,mae,rmse
上周同小时,2168,70.1655904059,117.0672479572
线性回归,2168,44.7795157142,67.3215735935
单棵树,2168,42.2059827092,68.5576035968
随机森林,2168,32.5790767812,52.6342195054
梯度提升,2168,26.9288995772,43.3637916166
"""
data = list(csv.DictReader(io.StringIO(raw)))
print('行数',len(data))

results = []
def report(title, unit, values):
    results.append((title,unit,values))
    print(title, '('+unit+')')
    for key,value in values:
        print(key,round(value,3))

assert {int(r['hours']) for r in data} == {2168}
for metric in ['mae','rmse']:
    values = [(r['model'],float(r[metric])) for r in data]
    report(metric.upper(),'次/小时',values)
    print('本次最小值对应',min(values,key=lambda v:v[1])[0])


