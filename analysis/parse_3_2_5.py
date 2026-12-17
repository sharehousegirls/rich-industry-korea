#!/usr/bin/env python3
"""국세통계연보 3-2-5 업태별 사업소득 구간을 연도별 CSV로 변환한다.

기본 입력/출력은 2024년 파일이며, 2020~2023 파일은 원본 확보 후
--year 옵션으로 같은 구조인지 검증하며 순차 처리한다.
"""
import argparse
import csv
from pathlib import Path

import openpyxl

BRACKETS_OVER_1 = ("2억 이하", "3억 이하", "5억 이하", "5억 초과")
BRACKETS_OVER_3 = ("5억 이하", "5억 초과")
OUTPUT_FIELDS = [
    "업태", "전체건수", "1억초과", "1억초과비율%",
    "3억초과", "3억초과비율%", "5억초과", "5억초과비율%",
]


def parse_workbook(path: Path):
    """Return validated rows from a 3-2-5 workbook; fail loudly on schema drift."""
    if not path.is_file():
        raise FileNotFoundError(f"원본 파일이 없습니다: {path}")

    workbook = openpyxl.load_workbook(path, data_only=True, read_only=True)
    data = {}
    order = []
    try:
        for sheet_name in workbook.sheetnames:
            ws = workbook[sheet_name]
            if ws.max_row < 13:
                raise ValueError(f"{sheet_name}: 데이터 행이 부족합니다.")

            headers = [cell.value for cell in ws[7]]
            bracket_by_col = []
            current_bracket = None
            for header in headers:
                if header is not None and str(header).strip():
                    current_bracket = str(header).replace(chr(10), " ").strip()
                bracket_by_col.append(current_bracket)

            count_columns = [
                (index, bracket_by_col[index])
                for index, cell in enumerate(ws[9])
                if cell.value and "건수" in str(cell.value)
            ]
            if not count_columns:
                raise ValueError(f"{sheet_name}: 건수 열을 찾지 못했습니다.")

            for row in ws.iter_rows(min_row=13, values_only=True):
                label = row[0] if row else None
                if not label or "년" in str(label):
                    continue
                label = str(label).replace(chr(10), " ").strip()
                if label not in data:
                    data[label] = {}
                    order.append(label)

                for column, bracket in count_columns:
                    if not bracket:
                        continue
                    value = row[column] if column < len(row) else None
                    if value is None:
                        continue
                    if isinstance(value, bool) or not isinstance(value, (int, float)):
                        raise ValueError(
                            f"{sheet_name}/{label}/{bracket}: 숫자가 아닌 건수 {value!r}"
                        )
                    if value < 0 or int(value) != value:
                        raise ValueError(
                            f"{sheet_name}/{label}/{bracket}: 유효하지 않은 건수 {value!r}"
                        )
                    if bracket in data[label]:
                        raise ValueError(
                            f"{label}: '{bracket}' 건수 열이 여러 번 발견됐습니다."
                        )
                    data[label][bracket] = int(value)
    finally:
        workbook.close()

    rows = []
    for label in order:
        counts = data[label]
        if "합계" not in counts:
            continue
        required = set(BRACKETS_OVER_1 + ("5억 이하", "합계"))
        missing = sorted(required - counts.keys())
        if missing:
            raise ValueError(f"{label}: 필수 소득구간 누락: {', '.join(missing)}")

        total = counts["합계"]
        if total <= 0:
            raise ValueError(f"{label}: 합계가 0 이하입니다.")
        over1 = sum(counts[key] for key in BRACKETS_OVER_1)
        over3 = sum(counts[key] for key in BRACKETS_OVER_3)
        over5 = counts["5억 초과"]
        if not (0 <= over5 <= over3 <= over1 <= total):
            raise ValueError(
                f"{label}: 소득구간 건수의 포함관계가 깨졌습니다 "
                f"(전체={total}, 1억초과={over1}, 3억초과={over3}, 5억초과={over5})"
            )
        rows.append({
            "업태": label,
            "전체건수": total,
            "1억초과": over1,
            "1억초과비율%": round(over1 / total * 100, 2),
            "3억초과": over3,
            "3억초과비율%": round(over3 / total * 100, 2),
            "5억초과": over5,
            "5억초과비율%": round(over5 / total * 100, 2),
        })

    if not rows:
        raise ValueError("업태 데이터 행을 찾지 못했습니다.")
    if not any(row["업태"] == "전체" for row in rows):
        raise ValueError("전체 합계 행이 없습니다.")

    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, choices=range(2020, 2025), default=2024)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    source = args.input or Path(f"data/raw/table_3-2-5_{args.year}.xlsx")
    destination = args.output or Path(f"data/industry_income_{args.year}.csv")
    rows = parse_workbook(source)

    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8-sig") as output:
        writer = csv.DictWriter(output, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"{args.year}년: {len(rows)}개 행 저장 -> {destination}")
    for row in sorted(rows, key=lambda item: -item["1억초과비율%"]):
        print(
            f"{row['업태'][:28]:30s} 전체 {row['전체건수']:>10,}  "
            f"1억초과 {row['1억초과']:>7,} ({row['1억초과비율%']:5.2f}%)  "
            f"5억초과 {row['5억초과']:>6,} ({row['5억초과비율%']:.2f}%)"
        )


if __name__ == "__main__":
    main()
