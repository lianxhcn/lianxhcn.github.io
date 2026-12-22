# 中文餐厅评论 (ASAP)  |  自编短评
# 教学设计参考 Bu 等 (2021)，ASAP 中文餐厅评论
# 首页的两条短评和这里增加的四条均由编写组自拟。原研究涉及 18 个评价方面，本练习仅选口味、等待与价格。平台评论和原始标注不随包提供。

import csv, io
raw = """review,taste,waiting,price
番茄牛肉面很香，可排队等了四十分钟，实在太久了。,正面,负面,未提及
这家的鱼很入味，价钱嘛，说不上贵，也谈不上便宜。,正面,未提及,中性
面太咸，胜在便宜。,负面,未提及,正面
才坐下就上菜了，味道一般，这个价有点贵。,中性,正面,负面
这顿饭有点贵。,未提及,未提及,负面
小笼包鲜得很，下回还来。,正面,未提及,未提及
"""
data = list(csv.DictReader(io.StringIO(raw)))
print('行数',len(data))

results = []
def report(title, unit, values):
    results.append((title,unit,values))
    print(title, '('+unit+')')
    for key,value in values:
        print(key,round(value,3))

from collections import Counter
for col, label in [('price','价格'),('taste','口味'),('waiting','等待')]:
    freq = Counter(r[col] for r in data)
    report(label,'条',[(k,freq[k]) for k in ['正面','中性','负面','未提及']])
for r in data:
    if '贵' in r['review'] and r['price']!='负面':
        print('反例',r['review'])


