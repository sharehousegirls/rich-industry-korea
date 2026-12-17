# 코딩 담당 AI 인수인계 (2026-12-17)

역할 분담: 코딩(웹 개발·파싱·수집 코드)은 ChatGPT, 데이터 확보·검증·
진입장벽 근거·해석문·문서는 구름이(Muse). 저장소는 공개 상태.

## 먼저 읽을 문서
- README.md — 프로젝트 개요와 확보 데이터
- docs/DESIGN.md — 설계 v0.2 (종합점수 금지, 세 독립 축)
- docs/REVIEW_CHATGPT.md — 설계 검토 요약
- docs/FINDINGS_1.md, docs/FINDINGS_SURVIVAL.md — 1차 발견
- docs/BARRIER_RUBRIC.md, docs/BARRIER_EVIDENCE.md — 진입장벽 채점 기준과 근거
- docs/DATA_VERIFICATION.md — 건수 정의(사업장 기준)와 계산식 재검증 결과
- docs/DATA_SOURCES.md — 데이터 출처 인벤토리

## 확보된 데이터 (data/)
- industry_income_2024.csv — 업태 16개, 1억/3억/5억 초과 건수와 비율
- professional_income_2024.csv — 전문직·신종업종 직종별 지표
- survival_by_industry_2024.csv — 산업별 생존율 + 업태 매핑 신뢰도 A/B/C
- qnet_qualifications.csv — 국가자격 종목 613개
- raw/ — 국세청 원본 엑셀·zip

## 코딩 쪽 다음 작업 후보
1. 합격률 API 수집: http://openapi.q-net.or.kr/api/service/rest/InquiryQualPassRateSVC/getList
   파라미터 serviceKey, grdCd(등급코드), baseYY(기준연도), numOfRows.
   참고: 종목 목록 API는 인증키 없이도 응답했다. 합격률도 같은지 먼저 확인.
2. 업태별 과거 연도 3-2-5 표 파싱 확장 (현재 2024 귀속만).
3. 핵심 시각화: 고소득 배출 규모 × 고소득 비율 산점도 (원 크기 = 전체 신고 건수).
4. 웹사이트 MVP: 업태 순위, 업태 상세, 진입장벽 점수+해석문, 방법론·한계 페이지.

## 규칙
- 종합점수 만들지 않기. 독립 순위만 제공.
- "부자 될 확률" 표현 금지. "업태 내 고소득 신고 비율"로 표기.
- 모집단이 다른 지표(개인사업소득 vs 법인 수익성 vs 기업생멸) 합산 금지.
- 데이터 없음은 빈 값으로, 추정값은 추정이라고 명시.
- 인증키를 코드·커밋에 넣지 않기.

## 범위 우선순위 (2026-12-17 사용자 결정)
- 본편: 사업소득 업종 분석 (고소득 배출·생존성·진입장벽)을 먼저 완성한다.
- 근로소득(고소득 직업) 축은 가장 나중 순위로 미룬다.
- 부의 형성 경로(주식·부동산·상속 등 자산 축)는 근로소득보다도 나중, 최후순위다.
- 두 축 모두 본편 완성 전에는 착수하지 않는다.
