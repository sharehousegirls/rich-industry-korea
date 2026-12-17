#!/usr/bin/env python3
"""전문직·신종업종 사업소득금액 규모 표에서 직종별 2024 지표를 계산한다."""
import csv, glob
import openpyxl

BRACKETS_OVER1 = ['2억 이하', '3억 이하', '5억 이하', '5억 초과', '1억 초과', '2억 초과']  # 직종별 구간 절단 대응

def parse(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    out, cur = [], None
    for name in wb.sheetnames:
        ws = wb[name]
        for row in ws.iter_rows(min_row=6, values_only=True):
            label = str(row[1]).strip() if len(row)>1 and row[1] else ''
            if not label:
                continue
            if '규모별' in label:  # 직종 헤더 행: 전체 인원/금액
                cur = {'직종': label.split('\n')[0].strip(),
                       '인원': row[2], '금액백만원': row[3], 'over1': 0}
                out.append(cur)
            elif cur and label in BRACKETS_OVER1 and row[2]:
                cur['over1'] += row[2]
    return out

rows = []
for kind, pat in [('전문직', 'data/raw/professional/3.*'),
                  ('신종업종', 'data/raw/new_industry/3.*')]:
    for r in parse(glob.glob(pat)[0]):
        if not r['인원']:
            continue
        rows.append({'구분': kind, '직종': r['직종'], '인원': r['인원'],
                     '1인당만원': round(r['금액백만원'] * 100 / r['인원']),
                     '1억초과인원': r['over1'],
                     '1억초과비율%': round(r['over1'] / r['인원'] * 100, 1)})

with open('data/professional_income_2024.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

for r in sorted(rows, key=lambda x: -x['1억초과비율%']):
    print(f"{r['구분']} {r['직종'][:24]:26s} {r['인원']:>7,}명 1인당 {r['1인당만원']:>7,}만원 1억초과 {r['1억초과비율%']:5.1f}%")
