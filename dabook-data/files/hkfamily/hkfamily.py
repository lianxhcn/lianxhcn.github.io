# 香港家庭时间分配  |  问卷汇总
# Cheung (2025)，家庭时间分配调查 V2
# 一名受访者可报告本人和配偶的情况。一般家政服务含住家帮工和钟点工。公共版缺少后分层权重，以下仅描述样本。数据标注 CC BY-NC 4.0，出版用途另核。

import csv, io
raw = """definition,count
全部答卷,2003
当前雇用,370
当前或婚后曾雇用,515
"""
data = list(csv.DictReader(io.StringIO(raw)))
print('行数',len(data))

results = []
def report(title, unit, values):
    results.append((title,unit,values))
    print(title, '('+unit+')')
    for key,value in values:
        print(key,round(value,3))

total,now,ever = [int(r['count']) for r in data]
groups = [('当前雇用',now),('曾雇用现未雇用',ever-now),('其余答卷',total-ever)]
assert 0 <= now <= ever <= total
report('互斥分组','份',groups)
report('样本占比','%',[(k,100*v/total) for k,v in groups])


