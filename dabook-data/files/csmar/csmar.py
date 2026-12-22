# 国泰安迷你数据库  |  自编小表
# 国泰安 CSMAR，课堂版 v04
# 课堂版已合并，2010–2025 年共 3,088 个证券代码。练习另编 A、B 两个虚构代码的 3 条资产和 4 条利润记录，演示如何核查连接键。真实表及其派生明细均须在许可环境使用。

import csv, io
raw = """table_name,code,report_date,kind,value
资产,A,2023-12-31,合并,100
资产,A,2024-12-31,合并,120
资产,B,2024-12-31,合并,90
利润,A,2023-12-31,合并,8
利润,A,2024-12-31,合并,12
利润,A,2024-12-31,母公司,7
利润,B,2024-12-31,合并,9
"""
data = list(csv.DictReader(io.StringIO(raw)))
print('行数',len(data))

results = []
def report(title, unit, values):
    results.append((title,unit,values))
    print(title, '('+unit+')')
    for key,value in values:
        print(key,round(value,3))

import sqlite3
con = sqlite3.connect(':memory:')
con.execute('CREATE TABLE records(table_name,code,report_date,kind,value REAL)')
con.executemany('INSERT INTO records VALUES(?,?,?,?,?)',[tuple(r.values()) for r in data])
print(con.execute('SELECT table_name,COUNT(*),COUNT(DISTINCT code) FROM records GROUP BY table_name').fetchall())
for label, fields in [('只用代码','code'),('加报表日','code,report_date'),('再加类型','code,report_date,kind')]:
    # fields 只来自上方固定清单
    sql = 'SELECT a.code,a.report_date,b.report_date,a.kind,b.kind FROM records a JOIN records b USING('+fields+') WHERE a.table_name=? AND b.table_name=?'
    pairs = con.execute(sql,('资产','利润')).fetchall()
    report(label,'行',[('资产记录',3),('匹配结果',len(pairs)),('日期或类型不符',sum(x[1]!=x[2] or x[3]!=x[4] for x in pairs))])
con.close()


