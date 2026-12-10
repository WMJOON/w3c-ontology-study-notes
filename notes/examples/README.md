# 실습 예제 (`notes/examples/`)

> **목차:** [전체 목차 (README)](../../README.md) · **이전:** [Part 1. 온톨로지 기초](../concepts/01-문제에서_출발하기.md) · **다음:** [Part 2. 표준 어휘 지도](../standard-vocabularies/00-INDEX-표준_어휘_지도.md)

Part 1(온톨로지 기초)에서 다루는 **가상 경쟁사 시장조사** 사례의 RDF 데이터(`Turtle`)와 조회 쿼리(`SPARQL`) 예제 모음입니다.

---

## 시장조사 예제 (`market-research/`)

관련 본문: [3장. 공통 의미와 개별 사실 나누기](../concepts/03-0-공통_의미와_개별_사실.md) · [5장. 필요한 정보 찾기](../concepts/05-0-필요한_정보_찾기.md) · [5장a. 자주 묻는 질문 예시](../concepts/05-1-자주_묻는_질문_예시.md)

### 데이터 (`data/` — `ABox`)

| 파일 | 설명 |
|---|---|
| [요금제.ttl](market-research/data/요금제.ttl) | A사(`TeamBoard` — Basic/Team 요금제)와 B사(`Workspace` — 가격 미확인 `BPlan`)의 가상 요금제 사실 |
| [경쟁관계.ttl](market-research/data/경쟁관계.ttl) | A사·B사·C사 간의 가상 경쟁 관계(`ex:competesWith`) 사실 |

### 조회 쿼리 (`queries/` — `SPARQL`)

| 파일 | 다루는 질문 |
|---|---|
| [01-요금제_가격.rq](market-research/queries/01-요금제_가격.rq) | 확인된 요금제별 월 가격과 통화 조회 |
| [02-가격_자료형.rq](market-research/queries/02-가격_자료형.rq) | 가격 리터럴의 자료형(`datatype`) 확인 |
| [03-미확인_가격.rq](market-research/queries/03-미확인_가격.rq) | 월 가격이 누락된(미확인) 요금제 찾기 |
| [04-평균_가격.rq](market-research/queries/04-평균_가격.rq) | 확인된 요금제의 평균 월 가격 계산 |
| [05-경쟁_밀도.rq](market-research/queries/05-경쟁_밀도.rq) | 기업별 경쟁 관계 수(경쟁 밀도) 집계 |
