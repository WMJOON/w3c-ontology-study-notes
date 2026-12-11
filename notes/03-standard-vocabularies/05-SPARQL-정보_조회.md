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
| **`ASK`** | 조건에 맞는 사실이 있는지 **참/거짓**(`true/false`)만 반환 | "경쟁사 A와 B가 경쟁 관계인가?" |
| **`CONSTRUCT`** | 매칭된 결과로 **새로운 트리플**(그래프)을 생성 | 대칭·전이 규칙으로 파생 트리플 생성 |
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

W3C SPARQL 1.1 Query & Update의 주요 키워드, 경로 연산자, 내장 함수를 정리했다.

### 자주 사용하는 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `PREFIX` | 접두사 선언 | 긴 네임스페이스 URI의 짧은 접두사 선언 | `PREFIX ex: <https://example.org/#>` |
| `SELECT` | 표 형태 조회 | 조건에 맞는 변수 값을 테이블 형태로 조회 | `SELECT ?name ?price WHERE { ... }` |
| `DISTINCT` | 중복 행 제거 | 조회 결과에서 중복되는 행을 제거 | `SELECT DISTINCT ?step WHERE { ... }` |
| `CONSTRUCT` | 그래프 생성 조회 | 조회 결과를 새 RDF 트리플 그래프로 구성해 반환 | `CONSTRUCT { ?a ex:related ?b } WHERE { ... }` |
| `ASK` | 존재 여부 판별 | 패턴 일치 여부를 `true`/`false`로만 반환 | `ASK { ex:compA ex:competesWith ex:compB }` |
| `WHERE` | 패턴 본문 | 매칭할 그래프 패턴 블록 시작 | `WHERE { ?s a ex:Plan . }` |
| `GRAPH` | 특정 그래프 탐색 | 특정 Named Graph 내부에서만 패턴 매칭 | `GRAPH ?g { ?s ex:hasPrice ?p }` |
| `OPTIONAL` | 선택 매칭(LEFT JOIN) | 값이 없어도 기존 행을 유지하는 선택 패턴 | `OPTIONAL { ?plan ex:price ?p }` |
| `UNION` | 합집합 매칭(OR) | 둘 이상의 패턴 중 하나라도 일치하면 포함 | `{ ?x a ex:A } UNION { ?x a ex:B }` |
| `MINUS` | 차집합 제외 | 뒤쪽 패턴과 일치하는 결과를 제외 | `MINUS { ?x ex:deprecated true }` |
| `FILTER` | 조건 필터 | 비교·정규식·함수 조건식으로 결과 걸러내기 | `FILTER (?price >= 10000)` |
| `EXISTS` | 서브패턴 존재 조건 | `FILTER` 안에서 특정 패턴이 존재할 때 참 | `FILTER EXISTS { ?x ex:approvedBy ?u }` |
| `NOT EXISTS` | 서브패턴 부재 조건 | `FILTER` 안에서 특정 패턴이 없을 때 참 | `FILTER NOT EXISTS { ?x ex:price ?p }` |
| `BIND` | 변수 계산 할당 | 계산식·변환 결과를 새 변수에 할당 | `BIND (?price * 12 AS ?annual)` |
| `VALUES` | 인라인 값 주입 | 허용 값 목록을 테이블 형태로 직접 주입 | `VALUES ?tier { ex:Pro ex:Enterprise }` |
| `GROUP BY` | 그룹 묶기 | 지정 변수 기준으로 행을 묶어 집계 | `GROUP BY ?company` |
| `HAVING` | 집계 조건 필터 | `GROUP BY` 집계 결과에 조건 적용 | `HAVING (COUNT(?plan) > 2)` |
| `ORDER BY` | 결과 정렬 | 지정 변수·표현식 기준으로 결과 정렬 | `ORDER BY DESC(?price)` |
| `ASC` | 오름차순 | `ORDER BY`에서 오름차순 정렬 지정 | `ORDER BY ASC(?name)` |
| `DESC` | 내림차순 | `ORDER BY`에서 내림차순 정렬 지정 | `ORDER BY DESC(?cost)` |
| `LIMIT` | 결과 개수 제한 | 반환할 최대 행 수 제한 | `LIMIT 10` |
| `OFFSET` | 시작 위치 건너뛰기 | 지정 행 수만큼 건너뛰고 조회 시작 | `OFFSET 20` |
| `COUNT` | 건수 집계 | 그룹 내 일치 건수 계산 | `SELECT (COUNT(?s) AS ?cnt)` |
| `SUM` | 합계 집계 | 그룹 내 수치 값의 합계 계산 | `SELECT (SUM(?cost) AS ?totalCost)` |
| `AVG` | 평균 집계 | 그룹 내 수치 값의 평균 계산 | `SELECT (AVG(?price) AS ?avgPrice)` |
| `MIN` | 최솟값 집계 | 그룹 내 최솟값 계산 | `SELECT (MIN(?price) AS ?minPrice)` |
| `MAX` | 최댓값 집계 | 그룹 내 최댓값 계산 | `SELECT (MAX(?price) AS ?maxPrice)` |
| `GROUP_CONCAT` | 문자열 결합 집계 | 그룹 내 문자열을 구분자로 이어 붙임 | `(GROUP_CONCAT(?tag; SEPARATOR=", ") AS ?tags)` |
| `/` (연쇄 경로) | 경로 연쇄 | 속성 `p1` 다음에 `p2`를 연속으로 따라감 | `?a prov:wasGeneratedBy/p-plan:correspondsToStep ?step` |
| `\|` (대체 경로) | 경로 선택 | 속성 `p1` 또는 `p2` 중 하나를 따라감 | `?x (rdfs:label\|skos:prefLabel) ?name` |
| `^` (역방향 경로) | 역방향 경로 | 속성을 목적어→주어 반대 방향으로 따라감 | `?parent ^org:subOrganizationOf ?child` |
| `*` (0회 이상) | 0회 이상 반복 경로 | 경로를 0회 이상 반복 탐색(자기 자신 포함) | `?step p-plan:isPrecededBy* ?origin` |
| `+` (1회 이상) | 1회 이상 반복 경로 | 경로를 1회 이상 반복 탐색 | `?artifact prov:wasDerivedFrom+ ?raw` |
| `?` (0~1회) | 선택 경로 | 경로를 0회 또는 1회 탐색 | `?x ex:alias? ?y` |
| `STR` | 문자열 변환 | 리터럴이나 IRI를 일반 문자열로 변환 | `STR(?label)` |
| `LANG` | 언어 태그 추출 | 리터럴의 언어 태그 추출 | `FILTER (LANG(?lbl) = "ko")` |
| `DATATYPE` | 자료형 추출 | 리터럴의 자료형 IRI 추출 | `DATATYPE(?price)` |
| `BOUND` | 값 존재 확인 | 변수에 값이 바인딩되어 있는지 확인 | `FILTER (!BOUND(?price))` |
| `COALESCE` | 첫 유효값 선택 | 오류 없이 값이 있는 첫 번째 인자 반환 | `COALESCE(?pref, ?alt, "미지정")` |
| `IF` | 조건 분기 | 조건 참/거짓에 따라 다른 값 반환 | `IF(?cost > 10, "고비용", "저비용")` |
| `REGEX` | 정규식 검사 | 정규표현식 패턴 일치 여부 검사 | `FILTER REGEX(?name, "^Pro", "i")` |
| `CONTAINS` | 부분 문자열 포함 | 특정 문자열 포함 여부 검사 | `FILTER CONTAINS(?title, "AI")` |
| `REPLACE` | 문자열 치환 | 정규식 일치 부분을 새 문자열로 치환 | `REPLACE(?code, "-", "_")` |

### 기타 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `BASE` | 기준 URI 선언 | 상대 IRI를 해석할 기준 URI 선언 | `BASE <https://example.org/>` |
| `REDUCED` | 중복 제거 허용 | 중복 제거 여부를 엔진 최적화에 위임 | `SELECT REDUCED ?x WHERE { ... }` |
| `DESCRIBE` | 리소스 설명 조회 | 특정 리소스를 설명하는 RDF 그래프 반환 | `DESCRIBE ex:companyA` |
| `FROM` | 기본 그래프 지정 | 질의 대상 기본 그래프(Default Graph) 지정 | `FROM <https://example.org/data.ttl>` |
| `FROM NAMED` | 명명 그래프 지정 | 질의 대상 Named Graph 지정 | `FROM NAMED <https://example.org/g1>` |
| `SERVICE` | 연합 질의 | 원격 SPARQL 엔드포인트에 부분 질의 위임 | `SERVICE <https://query.wikidata.org/sparql> { ... }` |
| `SAMPLE` | 대표값 선택 | 그룹 내 임의의 대표값 1개 선택 | `SELECT (SAMPLE(?label) AS ?lbl)` |
| `!` (부정 경로) | 제외 경로 | 지정 속성을 제외한 나머지 속성 매칭 | `?x !rdf:type ?y` |
| `STRSTARTS` | 접두사 일치 | 문자열이 특정 접두사로 시작하는지 검사 | `FILTER STRSTARTS(?id, "EP-")` |
| `STRENDS` | 접미사 일치 | 문자열이 특정 접미사로 끝나는지 검사 | `FILTER STRENDS(?url, ".pdf")` |
| `SUBSTR` | 부분 문자열 추출 | 지정 위치와 길이만큼 부분 문자열 추출 | `SUBSTR(?dateStr, 1, 4)` |
| `STRLEN` | 문자열 길이 | 문자열의 글자 수 반환 | `STRLEN(?name)` |
| `NOW` | 현재 시각 | 질의 실행 시점의 현재 `xsd:dateTime` 반환 | `BIND (NOW() AS ?checkedAt)` |
| `YEAR` | 연도 추출 | 날짜·시각 리터럴에서 연도 추출 | `YEAR(?issuedDate)` |
| `MONTH` | 월 추출 | 날짜·시각 리터럴에서 월 추출 | `MONTH(?issuedDate)` |
| `DAY` | 일 추출 | 날짜·시각 리터럴에서 일 추출 | `DAY(?issuedDate)` |
| `ISIRI` | IRI 여부 | 값이 IRI인지 판별 | `FILTER ISIRI(?target)` |
| `ISBLANK` | 빈 노드 여부 | 값이 빈 노드(Blank Node)인지 판별 | `FILTER (!ISBLANK(?x))` |
| `ISLITERAL` | 리터럴 여부 | 값이 리터럴인지 판별 | `FILTER ISLITERAL(?val)` |
| `ISNUMERIC` | 숫자 여부 | 값이 숫자형 리터럴인지 판별 | `FILTER ISNUMERIC(?val)` |
| `INSERT DATA` | 데이터 직접 삽입 | 고정 트리플을 그래프에 직접 추가 | `INSERT DATA { ex:A ex:price 10000 . }` |
| `DELETE DATA` | 데이터 직접 삭제 | 고정 트리플을 그래프에서 직접 삭제 | `DELETE DATA { ex:A ex:price 10000 . }` |
| `DELETE ... INSERT ... WHERE` | 조건부 수정 | 패턴 조건에 맞는 기존 트리플을 찾아 교체 | `DELETE { ?s ex:p ?old } INSERT { ?s ex:p ?new } WHERE { ... }` |
| `LOAD` | 외부 파일 적재 | 외부 RDF 문서의 트리플을 그래프에 적재 | `LOAD <https://example.org/data.ttl>` |
| `CLEAR` | 그래프 비우기 | 그래프 안의 모든 트리플 삭제 | `CLEAR GRAPH <https://example.org/g1>` |
| `CREATE` | 그래프 생성 | 새 빈 Named Graph 생성 | `CREATE GRAPH <https://example.org/g2>` |
| `DROP` | 그래프 삭제 | Named Graph 자체를 완전히 삭제 | `DROP GRAPH <https://example.org/g2>` |
| `COPY` | 그래프 복사 | 원본 그래프 내용을 대상 그래프로 덮어쓰기 복사 | `COPY <g1> TO <g2>` |
| `MOVE` | 그래프 이동 | 원본 그래프 내용을 대상으로 이동 후 원본 삭제 | `MOVE <g1> TO <g2>` |
| `ADD` | 그래프 병합 | 원본 그래프 내용을 대상 그래프에 추가 병합 | `ADD <g1> TO <g2>` |

> 공식 스펙: [W3C SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/) · [SPARQL 1.1 Update](https://www.w3.org/TR/sparql11-update/)

---

> **다음 어휘로 이동**: [26-V6-SHACL](06-SHACL-데이터_검증.md) — 저장된 그래프가 정책 제약을 지키는지 검사하는 검증 어휘 **SHACL**을 살펴본다.
