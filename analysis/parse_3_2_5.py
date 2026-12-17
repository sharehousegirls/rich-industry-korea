#!/usr/bin/env python3
"""국세통계연보 3-2-5 표(2024 귀속, 업태 16개)에서 고소득 지표를 계산한다.
구간: 결손, 1천만 이하, 2천만, 4천만, 6천만, 8천만, 1억, 2억, 3억, 5억 이하, 5억 초과
1억 초과 = 2억이하+3억이하+5억이하+5억초과 구간 건수 합
3억 초과 = 5억이하+5억초과
"""
import csv
import openpyxl

wb = openpyxl.load_workbook('data/raw/table_3-2-5_2024.xlsx', data_only=True)
# 시트 (1)~(4)에 구간이 나뉘어 있고, 각 시트 행 구조는 동일하다.
# 각 시트의 구간 헤더(7행)와 건수 열 위치를 읽어 업태별 건수를 모은다.
data = {}   # 업태 -> {구간: 건수}
order = []
for name in wb.sheetnames:
    ws = wb[name]
    headers = [c.value for c in ws[7]]
    # 건수 열: 9행에서 '건수'인 열, 구간명은 7행에서 앞쪽으로 채움
    brackets, last = [], None
    for h in headers:
        if h and str(h).strip():
            last = str(h).strip()
        brackets.append(last)
    count_cols = [(i, brackets[i]) for i, c in enumerate(ws[9])
                  if c.value and '건수' in str(c.value)]
    for row in ws.iter_rows(min_row=13, values_only=True):
        label = row[0]
        if not label or '년' in str(label):
            continue
        label = str(label).replace(chr(10),' ').strip()
        if label not in data:
            data[label] = {}
            order.append(label)
        for i, bracket in count_cols:
            if bracket and row[i] is not None:
                data[label][bracket] = row[i]

rows = []
for label in order:
    d = data[label]
    total = d.get('합계')
    if not total:
        continue
    over1 = sum(d.get(k, 0) for k in ['2억 이하', '3억 이하', '5억 이하', '5억 초과'])
    over3 = sum(d.get(k, 0) for k in ['5억 이하', '5억 초과'])
    over5 = d.get('5억 초과', 0)
    rows.append({
        '업태': label, '전체건수': total,
        '1억초과': over1, '1억초과비율%': round(over1 / total * 100, 2),
        '3억초과': over3, '3억초과비율%': round(over3 / total * 100, 2),
        '5억초과': over5, '5억초과비율%': round(over5 / total * 100, 2),
    })

with open('data/industry_income_2024.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)

for r in sorted(rows, key=lambda x: -x['1억초과비율%']):
    print(f"{r['업태'][:28]:30s} 전체 {r['전체건수']:>10,}  1억초과 {r['1억초과']:>7,} ({r['1억초과비율%']:5.2f}%)  5억초과 {r['5억초과']:>6,} ({r['5억초과비율%']:.2f}%)")
