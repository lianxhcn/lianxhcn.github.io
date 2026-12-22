# 携程混合办公实验  |  分组汇总
# Bloom、Han 与 Liang (2024)，教学版 v02
# 按实验分配汇总离职记录。原始离职表每人一行，本站练习表每组一行。不同匿名表之间没有共同员工键，不能依赖行号拼接。数据与程序分别核对使用条款。

import csv, io
raw = """group,participants,exits
到岗组,820,59
混合办公组,792,38
"""
data = list(csv.DictReader(io.StringIO(raw)))
print('行数',len(data))

results = []
def report(title, unit, values):
    results.append((title,unit,values))
    print(title, '('+unit+')')
    for key,value in values:
        print(key,round(value,3))

rates = [int(r['exits'])/int(r['participants']) for r in data]
report('离职率','%',[(r['group'],100*p) for r,p in zip(data,rates)])
report('离职人数','人',[(r['group'],int(r['exits'])) for r in data])
print('混合办公组减去到岗组，百分点',round(100*(rates[1]-rates[0]),3))

from random import Random
rng = Random(2026)
a,b = [int(r['participants']) for r in data]
k = sum(int(r['exits']) for r in data)
reps,extreme = 2000,0
for _ in range(reps):
    left = sum(i<a for i in rng.sample(range(a+b),k))
    extreme += abs((k-left)/b-left/a) >= abs(rates[1]-rates[0])-1e-12
print('完全随机重排下，绝对差至少同样大的比例',round(extreme/reps,4))
