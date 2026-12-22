# 最低工资与快餐店就业  |  两州两期汇总
# Card 与 Krueger (1994)，Hansen 教学版
# 以新泽西与宾夕法尼亚两州政策前后调查为例。全职当量等于全职雇员数加经理数，再加兼职雇员数的一半。练习展示汇总，派生明细不随包分发。

import csv, io
raw = """rule,state,wave,stores,mean_fte
available,宾夕法尼亚,0,77,23.3311688312
available,宾夕法尼亚,1,77,21.1655844156
available,新泽西,0,321,20.4394080997
available,新泽西,1,319,21.0274294671
respondent_pairs,宾夕法尼亚,0,74,23.4459459459
respondent_pairs,宾夕法尼亚,1,74,21.3817567568
respondent_pairs,新泽西,0,304,20.5832236842
respondent_pairs,新泽西,1,304,21.2409539474
permanent_zero,宾夕法尼亚,0,75,23.38
permanent_zero,宾夕法尼亚,1,75,21.0966666667
permanent_zero,新泽西,0,309,20.4305825243
permanent_zero,新泽西,1,309,20.8972491909
"""
data = list(csv.DictReader(io.StringIO(raw)))
print('行数',len(data))

results = []
def report(title, unit, values):
    results.append((title,unit,values))
    print(title, '('+unit+')')
    for key,value in values:
        print(key,round(value,3))

for rule, label in [('respondent_pairs','同店配对'),('available','各期可用'),('permanent_zero','永久关店计零')]:
    selected = [r for r in data if r['rule']==rule]
    m = {(r['state'],r['wave']):float(r['mean_fte']) for r in selected}
    nj,pa = [m[s,'1']-m[s,'0'] for s in ['新泽西','宾夕法尼亚']]
    report(label,'人/店',[('新泽西变化',nj),('宾州变化',pa),('两州变化差',nj-pa)])


