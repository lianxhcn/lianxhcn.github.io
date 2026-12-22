# 台湾地区信用卡次月违约  |  评估汇总
# Yeh，UCI 350，2005 年历史样本
# 原表以客户为单位，6,636 人次月违约。按 18,000、6,000、6,000 划分训练、验证和独立评估样本。练习使用同一批评估客户的 Logit 结果。原数据标注 CC BY 4.0。

import csv, io
raw = """threshold,fp,fn,n
0.5,219,848,6000
0.18,1243,445,6000
"""
data = list(csv.DictReader(io.StringIO(raw)))
print('行数',len(data))

results = []
def report(title, unit, values):
    results.append((title,unit,values))
    print(title, '('+unit+')')
    for key,value in values:
        print(key,round(value,3))

for penalty in [1,5]:
    values = []
    for r in data:
        loss = int(r['fp']) + penalty*int(r['fn'])
        values.append(('阈值 '+format(float(r['threshold']),'.2f'),loss))
    report('漏报代价 '+str(penalty),'点',values)
print('原始错误计数',data)


