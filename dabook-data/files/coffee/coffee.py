# 自动售货机咖啡交易  |  交易汇总
# Isaienkov，Coffee Sales，Kaggle v21
# 两台自动售货机的交易记录。站内提供按原商品名汇总的 34 行小表，以及机器 1 的两种饮品日表。汇总不含卡号。原项目标注 CC0。

import csv, io
raw = """coffee_name,transactions,amount_uah
Americano,593,15437.26
Americano with Milk,824,25269.12
Americano with milk,44,1100.00
Cappuccino,517,18514.14
Caramel,1,22.00
Caramel coffee,2,56.00
Caramel with Irish whiskey,8,224.00
Caramel with chocolate,4,112.00
Caramel with milk,3,75.00
Chocolate,1,25.00
Chocolate with coffee,5,150.00
Chocolate with milk,12,324.00
Cocoa,243,8678.16
Coffee with Irish whiskey,16,464.00
Coffee with chocolate,1,28.00
Cortado,292,7534.86
Double Irish whiskey,12,336.00
Double chocolate,1,25.00
Double espresso,1,27.00
Double espresso with milk,2,64.00
Double ristretto,1,27.00
Double vanilla,2,47.00
Espresso,152,3187.28
Hot Chocolate,282,10172.46
Hot milkshake,1,30.00
Irish whiskey,21,525.00
Irish whiskey with milk,15,405.00
Irish with chocolate,5,135.00
Latte,806,28658.30
Mochaccino,5,150.00
Super chocolate,6,168.00
Tea,16,240.00
Vanilla coffee,1,27.00
Vanilla with Irish whiskey,3,84.00
"""
data = list(csv.DictReader(io.StringIO(raw)))
print('行数',len(data))
daily_text = """date,latte,milk_americano
2024-12-30,2,3
2024-12-31,2,4
2025-01-02,0,2
2025-01-03,1,2
2025-01-04,1,1
2025-01-05,1,2
2025-01-06,0,0
2025-01-07,0,0
2025-01-08,1,1
2025-01-09,3,3
2025-01-10,0,3
2025-01-11,6,4
2025-01-12,0,3
2025-01-13,3,2
2025-01-14,3,3
2025-01-15,5,1
2025-01-16,3,2
2025-01-17,1,2
2025-01-18,1,1
2025-01-20,1,3
2025-01-21,2,1
2025-01-22,1,3
2025-01-24,1,0
2025-01-25,0,0
2025-01-26,0,0
2025-01-27,3,3
2025-01-28,2,1
2025-01-29,0,1
2025-01-30,0,4
2025-01-31,2,4
2025-02-01,1,5
2025-02-02,4,1
2025-02-03,4,7
2025-02-04,0,4
2025-02-05,2,4
2025-02-06,1,2
2025-02-07,2,3
2025-02-08,0,1
2025-02-09,2,1
2025-02-10,4,4
2025-02-11,2,5
2025-02-12,2,1
2025-02-13,2,5
2025-02-14,1,2
2025-02-15,0,2
2025-02-16,1,3
2025-02-17,3,5
2025-02-18,0,5
2025-02-19,2,2
2025-02-20,2,1
2025-02-21,3,1
2025-02-22,0,1
2025-02-23,0,3
2025-02-24,5,7
2025-02-25,0,2
2025-02-26,4,3
2025-02-27,4,1
2025-02-28,3,4
2025-03-01,1,1
2025-03-02,1,2
2025-03-03,5,2
2025-03-04,2,2
2025-03-05,3,3
2025-03-06,1,3
2025-03-07,3,3
2025-03-08,0,3
2025-03-09,0,2
2025-03-10,5,3
2025-03-11,2,1
2025-03-12,4,1
2025-03-13,2,4
2025-03-14,7,1
2025-03-15,0,3
2025-03-16,1,1
"""
daily = list(csv.DictReader(io.StringIO(daily_text)))

results = []
def report(title, unit, values):
    results.append((title,unit,values))
    print(title, '('+unit+')')
    for key,value in values:
        print(key,round(value,3))

from decimal import Decimal
labels = {'Americano with Milk':'加奶美式','Latte':'拿铁','Cappuccino':'卡布奇诺',
          'Cocoa':'可可','Hot Chocolate':'热巧克力','Americano':'美式','Cortado':'科尔塔多'}
print('交易笔数合计',sum(int(r['transactions']) for r in data))
for key, name, unit in [('transactions','交易笔数','笔'),('amount_uah','销售金额','UAH')]:
    top = sorted(data,key=lambda r: Decimal(r[key]),reverse=True)[:5]
    values = [(labels.get(r['coffee_name'],r['coffee_name']),float(r[key])) for r in top]
    report(name, unit, values)

# 每个星期日晚锁定预测，不能使用下一周已经发生的交易。
from datetime import date, timedelta
from statistics import mean
drinks = ['latte','milk_americano']
days = {date.fromisoformat(r['date']):r for r in daily}
scores = []
for week in range(7):
    monday = date(2025,1,27) + timedelta(weeks=week)
    hist = [d for d in days if 1 <= (monday-d).days <= 28]
    for j in range(7):
        target = monday + timedelta(days=j)
        like = [d for d in hist if d.weekday() == j]
        if target not in days or len(hist) < 21 or len(like) < 3:
            continue
        scores.append([abs(int(days[target][x])-mean(int(days[d][x]) for d in window))
                       for x in drinks for window in (hist, like)])
print('共同评分天数',len(scores))
for i,x in enumerate(drinks):
    print(x,'近 28 天日均与同星期几均值的平均绝对误差',
          [round(mean(row[2*i+j] for row in scores),3) for j in (0,1)])
