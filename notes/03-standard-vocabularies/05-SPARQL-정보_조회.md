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

> **다음 어휘로 이동**: [26-V6-SHACL](06-SHACL-데이터_검증.md) — 저장된 그래프가 정책 제약을 지키는지 검사하는 검증 어휘 **SHACL**을 살펴본다.
