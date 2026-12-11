---
title: V5. SPARQL — 그래프에서 답을 꺼내는 질의 언어
module: V5
parent: "../../docs/04-목차.md"
prev: "[24-V4-XSD](04-XSD-값의_자료형.md)"
next: "[26-V6-SHACL](06-SHACL-데이터_검증.md)"
estimated_time: 10분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 어휘, SPARQL, V5]
---

# V5. SPARQL (SPARQL Protocol and RDF Query Language)

> **소요 시간**: 약 10분 · **유형**: 질의 언어 · **이전**: [24-V4-XSD](04-XSD-값의_자료형.md) · **다음**: [26-V6-SHACL](06-SHACL-데이터_검증.md)

## 한 줄 정의
**SPARQL**은 RDF 그래프에서 패턴이 일치하는 트리플을 찾아 **표로 꺼내거나(`SELECT`), 참/거짓을 묻거나(`ASK`), 새 트리플을 만들어 내는(`CONSTRUCT`)** 표준 질의 언어다.

- **답하는 질문**: "그래프 안에서 이 조건을 만족하는 개체와 관계는 무엇인가?"
- **읽는 법**: RDF 그래프의 트리플 패턴에 맞는 결과를 찾는다.

---

## 1. 자주 만나는 핵심 키워드 7개

| 키워드 / 기호 | 자연어 뜻 | 경쟁사 사례 예 |
|---------------|-----------|----------------|
| **`SELECT`** | 조건에 맞는 변수(`?x`)를 표 형태로 반환 | 모든 경쟁사의 이름과 위협도 목록 조회 |
| **`ASK`** | 조건에 맞는 사실이 있는지 **참/거짓(`true/false`)**만 반환 | "경쟁사 A와 B가 경쟁 관계인가?" |
| **`CONSTRUCT`** | 매칭된 결과로 **새로운 트리플(그래프)**을 생성 | 대칭·전이 규칙으로 파생 트리플 생성 |
| **`WHERE { ... }`** | 그래프에서 찾을 트리플 패턴 묶음 | `?x a ex:Competitor ; rdfs:label ?name .` |
| **`OPTIONAL { ... }`** | 값이 없어도 결과 행을 버리지 말고 비워 둔 채 반환 | 가격 정보가 없는 경쟁사 A도 목록에 유지 |
| **`FILTER (...)`** | 값 비교·문자열 조건 등으로 결과 거르기 | `FILTER(?threat = "high")` |
| **경로 기호 (`+`, `*`, `/`)** | 1회 이상(`+`), 0회 이상(`*`), 연쇄(`/`) 경로 탐색 | `ex:ownedBy+` (1단계 이상 모든 모회사) |

---

## 2. 짧은 예시 읽기

```sparql
PREFIX ex:   <https://example.org/copilot#>          # ex: 접두사 정의
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> # rdfs: 접두사 정의

SELECT ?name ?threat ?price                          # 이름·위협도·가격 3개 열을 보여 줘
WHERE {
  ?c  a               ex:Competitor ;                # 1) 모든 경쟁사(?c)를 찾고
      rdfs:label      ?name ;                        # 2) 이름(?name)을 꺼내고
      ex:threatLevel  ?threat .                      # 3) 위협도(?threat)를 꺼낸 뒤
  OPTIONAL { ?c  ex:monthlyPrice  ?price . }         # 4) 가격(?price)은 있으면 가져오고, 없어도 행을 버리지 마
}
ORDER BY ?name                                       # 이름 가나다순 정렬
```

---

## 3. 먼저 예측해보기 (Predict)
> 위 SPARQL 질의에서 **`OPTIONAL { ... }`을 빼고** 그냥 아래처럼 적었다.
> ```sparql
> SELECT ?name ?threat ?price
> WHERE {
>   ?c  a               ex:Competitor ;
>       rdfs:label      ?name ;
>       ex:threatLevel  ?threat ;
>       ex:monthlyPrice ?price .
> }
> ```
> 우리 데이터에서 **경쟁사 A**는 아직 가격(`ex:monthlyPrice`)이 입력되어 있지 않다.
>
> **질문**: 이 질의를 실행하면 **경쟁사 A**는 결과 표에 어떻게 나올까? (① 가격이 빈 칸으로 나온다 / ② 경쟁사 A 자체가 결과에서 통째로 빠진다)

**확인 및 해설**

- **정답**: **② 경쟁사 A 자체가 결과에서 통째로 빠진다.**
- **이유**: `WHERE` 블록 안의 모든 패턴은 기본적으로 `AND`(모두 존재해야 매칭)로 동작한다. 가격 트리플이 없는 경쟁사 A는 패턴을 만족하지 못해 누락된다.
- **리뷰 포인트**: 시장 조사처럼 미확인 필드가 많은 데이터에서 `OPTIONAL`이 빠지면, 데이터가 불완전한 주요 경쟁사가 리포트에서 조용히 사라지는 실수가 자주 생긴다.

> [!note] 개발·데이터 관점 짚고 가기: Property Path(`+`, `*`)와 추론의 관계
> 추론기를 미리 돌리지 않은(역방향) 환경에서도 SPARQL의 Property Path를 쓰면 `ex:sub-a ex:ownedBy+ ?parent`처럼 전이 관계를 질의 시점에 바로 따라갈 수 있다. 다만 이 경우 M4에서 본 것처럼 규칙이 모델이 아니라 다시 쿼리 안으로 들어오므로, 팀 내 규칙 공유 범위를 보고 Materialization과 Property Path를 적절히 선택한다.


---

## 4. 전체 키워드·연산자 한눈에 보기 (참고용)

W3C SPARQL 1.1 Query & Update의 주요 키워드, 경로 연산자, 내장 함수를 항목별로 정리했다.

| 키워드 / 연산자 | 구분 | 설명 |
|---|---|---|
| `BASE` | 프롤로그 | 상대 IRI를 해석할 기준 URI 선언 |
| `PREFIX` | 프롤로그 | 긴 네임스페이스 URI의 짧은 접두사 선언 |
| `SELECT` | 질의 형식 | 조건에 맞는 변수 값을 표(테이블) 형태로 조회 |
| `DISTINCT` | 결과 수식 | 조회 결과에서 완전히 중복되는 행 제거 |
| `REDUCED` | 결과 수식 | 중복 제거를 엔진 최적화에 맡겨 허용 |
| `CONSTRUCT` | 질의 형식 | 조회 결과를 새 RDF 트리플 그래프로 변환·생성 |
| `DESCRIBE` | 질의 형식 | 특정 리소스를 설명하는 RDF 그래프 반환 |
| `ASK` | 질의 형식 | 패턴 일치 여부를 참(`true`)/거짓(`false`)으로만 반환 |
| `FROM` | 데이터셋 | 기본 그래프(Default Graph)로 사용할 그래프 지정 |
| `FROM NAMED` | 데이터셋 | 질의 대상 Named Graph 지정 |
| `WHERE` | 패턴 매칭 | 탐색할 그래프 패턴 본문 블록 시작 |
| `GRAPH` | 패턴 매칭 | 특정 Named Graph 내부에서만 패턴 매칭 |
| `OPTIONAL` | 패턴 매칭 | 값이 없어도 기존 행을 버리지 않는 좌외부 조인(LEFT JOIN) |
| `UNION` | 패턴 매칭 | 둘 이상의 그래프 패턴 중 하나라도 일치하면 포함(합집합) |
| `MINUS` | 패턴 매칭 | 뒤쪽 패턴과 일치하는 결과를 제외(차집합) |
| `FILTER` | 조건 | 비교·정규식·함수 조건식으로 매칭 결과 필터링 |
| `EXISTS` | 조건 | `FILTER` 안에서 특정 서브패턴이 존재할 때 참 |
| `NOT EXISTS` | 조건 | `FILTER` 안에서 특정 서브패턴이 존재하지 않을 때 참 |
| `BIND` | 바인딩 | 계산식이나 변환 결과를 새 변수에 할당 |
| `VALUES` | 바인딩 | 인라인 데이터 테이블로 허용 값 목록을 직접 주입 |
| `SERVICE` | 연합 질의 | 원격 SPARQL 엔드포인트에 부분 질의를 위임 |
| `GROUP BY` | 집계 | 지정 변수 기준으로 행을 묶어 집계 |
| `HAVING` | 집계 | `GROUP BY` 집계 결과에 대한 조건 필터 |
| `ORDER BY` | 정렬 | 지정 변수·표현식 기준으로 결과 행 정렬 |
| `ASC` | 정렬 | `ORDER BY`에서 오름차순 정렬 지정 |
| `DESC` | 정렬 | `ORDER BY`에서 내림차순 정렬 지정 |
| `LIMIT` | 페이징 | 반환할 최대 행 수 제한 |
| `OFFSET` | 페이징 | 지정한 행 수만큼 건너뛰고 조회 시작 |
| `COUNT` | 집계 함수 | 그룹 내 일치 건수 계산 |
| `SUM` | 집계 함수 | 그룹 내 수치 값의 합계 계산 |
| `AVG` | 집계 함수 | 그룹 내 수치 값의 평균 계산 |
| `MIN` | 집계 함수 | 그룹 내 최솟값 계산 |
| `MAX` | 집계 함수 | 그룹 내 최댓값 계산 |
| `GROUP_CONCAT` | 집계 함수 | 그룹 내 문자열 값을 구분자로 이어 붙임 |
| `SAMPLE` | 집계 함수 | 그룹 내에서 임의의 대표값 1개 선택 |
| `/` (연쇄 경로) | Property Path | 속성 `p1/p2`를 순서대로 이어 따라감 |
| `\|` (대체 경로) | Property Path | 속성 `p1` 또는 `p2` 중 하나를 따라감 |
| `^` (역방향 경로) | Property Path | 속성 `^p`를 목적어→주어 반대 방향으로 따라감 |
| `*` (0회 이상) | Property Path | 경로를 0회 이상 반복 탐색 (자기 자신 포함) |
| `+` (1회 이상) | Property Path | 경로를 1회 이상 반복 탐색 |
| `?` (0~1회) | Property Path | 경로를 0회 또는 1회 선택적으로 탐색 |
| `!` (부정 경로) | Property Path | 지정 속성을 제외한 나머지 속성 매칭 |
| `STR` | 내장 함수 | 리터럴이나 IRI를 일반 문자열로 변환 |
| `LANG` | 내장 함수 | 리터럴의 언어 태그(예: `"ko"`) 추출 |
| `DATATYPE` | 내장 함수 | 리터럴의 자료형 IRI 추출 |
| `BOUND` | 내장 함수 | 변수에 값이 바인딩되어 있는지(결측 여부) 확인 |
| `COALESCE` | 내장 함수 | 인자 중 오류가 없고 값이 있는 첫 번째 값 반환 |
| `IF` | 내장 함수 | 조건식에 따라 참/거짓 분기 값 반환 |
| `REGEX` | 내장 함수 | 정규표현식 패턴 일치 여부 검사 |
| `CONTAINS` | 내장 함수 | 특정 부분 문자열 포함 여부 검사 |
| `REPLACE` | 내장 함수 | 정규식 패턴에 일치하는 문자열 치환 |
| `STRSTARTS` | 내장 함수 | 문자열이 특정 접두사로 시작하는지 검사 |
| `STRENDS` | 내장 함수 | 문자열이 특정 접미사로 끝나는지 검사 |
| `SUBSTR` | 내장 함수 | 지정 위치·길이만큼 부분 문자열 추출 |
| `STRLEN` | 내장 함수 | 문자열 길이 반환 |
| `NOW` | 내장 함수 | 쿼리 실행 시점의 현재 `xsd:dateTime` 반환 |
| `YEAR` | 내장 함수 | 날짜·시각 리터럴에서 연도 추출 |
| `MONTH` | 내장 함수 | 날짜·시각 리터럴에서 월 추출 |
| `DAY` | 내장 함수 | 날짜·시각 리터럴에서 일 추출 |
| `ISIRI` | 내장 함수 | 값이 IRI인지 판별 |
| `ISBLANK` | 내장 함수 | 값이 빈 노드(Blank Node)인지 판별 |
| `ISLITERAL` | 내장 함수 | 값이 리터럴인지 판별 |
| `ISNUMERIC` | 내장 함수 | 값이 숫자형 리터럴인지 판별 |
| `INSERT DATA` | Update | 고정 트리플 데이터를 그래프에 직접 추가 |
| `DELETE DATA` | Update | 고정 트리플 데이터를 그래프에서 직접 삭제 |
| `DELETE ... INSERT ... WHERE` | Update | 패턴 조건에 맞는 기존 트리플을 찾아 수정·교체 |
| `LOAD` | Update | 외부 RDF 문서의 트리플을 그래프에 적재 |
| `CLEAR` | Update | 그래프 내부의 모든 트리플 삭제 (그래프는 유지) |
| `CREATE` | Update | 새 빈 Named Graph 생성 |
| `DROP` | Update | Named Graph 자체를 완전히 삭제 |
| `COPY` | Update | 원본 그래프 내용을 대상 그래프로 덮어쓰기 복사 |
| `MOVE` | Update | 원본 그래프 내용을 대상 그래프로 이동 후 원본 삭제 |
| `ADD` | Update | 원본 그래프 내용을 대상 그래프에 추가 병합 |

> 공식 스펙: [W3C SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/) · [SPARQL 1.1 Update](https://www.w3.org/TR/sparql11-update/)
---

> **다음 어휘로 이동**: [26-V6-SHACL](06-SHACL-데이터_검증.md) — 저장된 그래프가 정책 제약을 지키는지 검사하는 검증 어휘 **SHACL**을 살펴본다.
