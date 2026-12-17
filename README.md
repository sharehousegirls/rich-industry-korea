# 한국 고소득 업종 데이터 리포트

한국 공개통계로 **사업소득 고소득 배출 구조·기업 생존성·사업 진입장벽**을 독립적으로 분석하는 데이터 리포트입니다.

> 개인의 성공 가능성이나 미래 수익을 예측하지 않습니다. 개인-사업체 연결 미시자료가 공개되지 않아 미국 원전의 상위 0.1% 사업주 분석을 직접 재현하지 않으며, 공개 통계 기반의 근사 분석입니다.

## 범위
1. 고소득 사업소득 배출 구조: 국세청 3-2-5 업태별 신고 통계의 1억·3억·5억 원 초과 건수 및 비율
2. 사업 지속성: 국가데이터처 기업생멸행정통계의 산업별 1년·5년 생존율
3. 진입장벽: 법적 자격·취득 기간·초기자본·전문지식·고객 네트워크·가격 결정력·대기업 대체 가능성

근로소득(고소득 직업)과 자산 형성 경로(주식·부동산·상속 등)는 사업소득 본편 완성 이후의 후순위이며 현재 버전에 포함하지 않습니다.

## 웹 리포트 실행
저장소 루트에서 실행합니다.
```bash
python -m http.server 8000
```
브라우저에서 `http://localhost:8000/web/`에 접속합니다.

## 3-2-5 연도별 파서
`analysis/parse_3_2_5.py`는 기준연도별 원본 엑셀을 CSV로 변환합니다.
```bash
python -m pip install openpyxl
python analysis/parse_3_2_5.py --year 2024
python analysis/parse_3_2_5.py --year 2023
```
기본 경로는 `data/raw/table_3-2-5_YEAR.xlsx`와 `data/industry_income_YEAR.csv`입니다. 원본 파일이 없는 연도는 먼저 공식 원본을 확보해야 하며, 파서는 필수 소득구간과 건수 포함관계를 검증한 뒤에만 출력합니다. 2020~2023 원본은 아직 저장소에서 확인되지 않아 시계열 데이터가 확보된 것으로 간주하지 않습니다.

## 데이터
- `data/industry_income_2024.csv`: 2024년 귀속 업태별 사업소득 신고
- `data/survival_by_industry_2024.csv`: 산업별 기업 생존율 및 업태 매핑 신뢰도
- `data/professional_income_2024.csv`: 전문직·신종업종 보조 자료(현재 웹 순위에 혼합하지 않음)
- `data/qnet_qualifications.csv`: 국가자격 종목
- `data/raw/`: 원본 엑셀·자료 묶음
- `analysis/`: 파싱 코드

## 분석 규칙
- 종합점수를 만들지 않고 지표별로 독립 제시합니다.
- "부자 될 확률" 표현을 사용하지 않습니다.
- 모집단이 다른 지표(개인사업소득 신고, 기업생멸, 법인 재무)를 합산하지 않습니다.
- 결측값과 0을 구분하며, 근거가 없으면 임의 추정하지 않습니다.
- 기준연도, 출처, 분류 매핑 신뢰도와 한계를 표시합니다.
- 인증키·비밀정보를 소스 코드나 커밋에 넣지 않습니다.

## 연구 문서
`docs/HANDOFF_FOR_CODING_AI.md`, `docs/DESIGN.md`, `docs/DATA_SOURCES.md`, `docs/BARRIER_RUBRIC.md`, `docs/BARRIER_EVIDENCE.md`, `docs/FINDINGS_1.md`, `docs/FINDINGS_SURVIVAL.md` 참조.
