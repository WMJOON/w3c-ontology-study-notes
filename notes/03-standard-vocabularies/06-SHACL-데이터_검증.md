---
title: V6. SHACL — 그래프 데이터 품질 검증 어휘
module: V6
parent: "../../docs/04-목차.md"
prev: "[25-V5-SPARQL](05-SPARQL-정보_조회.md)"
next: "[27-V7-SKOS](07-SKOS-개념과_용어_관리.md)"
estimated_time: 10분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 어휘, SHACL, V6]
---

# V6. SHACL (Shapes Constraint Language)

> **소요 시간**: 약 10분 · **접두사**: `sh:` · **이전**: [25-V5-SPARQL](05-SPARQL-정보_조회.md) · **다음**: [27-V7-SKOS](07-SKOS-개념과_용어_관리.md)

## 한 줄 정의
**SHACL**은 RDF 그래프가 우리가 정한 **필수값·개수·자료형·허용값·대상 클래스 규칙(Shape)**을 지키고 있는지 검사해 통과/위반 리포트를 내주는 표준 검증 어휘다.

- **답하는 질문**: "현재 저장된 데이터에 빠진 값, 잘못된 타입, 정책 위반이 없는가?"
- **비유**: 그래프 세계의 **JSON Schema + 자동화 품질 게이트(Linter)**.

---

## 1. 자주 만나는 핵심 어휘 8개

| 어휘 | 자연어 뜻 | 경쟁사 사례 예 |
|------|-----------|----------------|
| **`sh:NodeShape`** | 하나의 검사 규칙 묶음(형태 정의) | `ex:CompetitorShape a sh:NodeShape .` |
| **`sh:targetClass`** | 이 규칙을 적용할 대상 클래스 | `sh:targetClass ex:Competitor` |
| **`sh:property`** | 검사할 개별 속성/관계 블록 | `sh:property [ sh:path ... ]` |
| **`sh:path`** | 어떤 속성/관계를 검사할지 지정 | `sh:path ex:threatLevel` |
| **`sh:minCount` / `sh:maxCount`** | 최소 / 최대 개수 제약 (필수·단일 여부) | `sh:minCount 1 ; sh:maxCount 1` |
| **`sh:datatype` / `sh:class`** | 값의 자료형(`xsd:string`) / 연결 대상의 클래스 제한 | `sh:class ex:Company` |
| **`sh:in`** | 허용되는 값의 고정 목록(Enum) | `sh:in ("high" "medium" "low")` |
| **`sh:severity` / `sh:message`** | 위반 심각도(`Violation`·`Warning`)와 안내 문구 | `sh:severity sh:Warning ; sh:message "가격 미입력"` |

---

## 2. 짧은 예시 읽기

```turtle
@prefix sh:  <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix ex:  <https://example.org/copilot#> .

ex:CompetitorShape  a  sh:NodeShape ;                        # 검사 규칙 묶음 정의
    sh:targetClass  ex:Competitor ;                          # 검사 대상: 모든 경쟁사
    sh:property [                                            # [규칙 1] 위협도 검사
        sh:path     ex:threatLevel ;                         # 대상 속성: 위협도
        sh:minCount 1 ;                                      # 최소 1개 (필수 입력)
        sh:maxCount 1 ;                                      # 최대 1개 (중복 금지)
        sh:in       ( "high" "medium" "low" ) ;              # 허용 값 목록
        sh:message  "경쟁사 위협도는 high/medium/low 중 정확히 1개여야 합니다." ;
    ] ;
    sh:property [                                            # [규칙 2] 경쟁 상대 검사
        sh:path     ex:competesWith ;                        # 대상 관계: 경쟁한다
        sh:class    ex:Competitor ;                          # 문자열이 아니라 Competitor 개체여야 함
        sh:message  "경쟁 상대는 문자열이 아니라 Competitor 개체로 연결해야 합니다." ;
    ] ;
    sh:property [                                            # [규칙 3] 월 가격 검사
        sh:path     ex:monthlyPrice ;                        # 대상 속성: 월 가격
        sh:datatype xsd:integer ;                            # 값이 있으면 정수여야 함
        sh:minCount 1 ;                                      # 비어 있으면
        sh:severity sh:Warning ;                             # 에러 대신 '경고'만 띄움
        sh:message  "월 가격 정보가 아직 조사되지 않았습니다." ;
    ] .
```

---

## 3. 먼저 예측해보기 (Predict)
> 위 `ex:CompetitorShape`로 아래 데이터를 검사했다.
> ```turtle
> ex:competitor-a  a                ex:DirectCompetitor ;
>                  ex:threatLevel   "high" ;
>                  ex:competesWith  "경쟁사 B" .
> ```
> **질문**: SHACL 검증 결과에서 어떤 위반(Violation)과 경고(Warning)가 각각 발생할까?

**확인 및 해설**

- **위반 (Violation) 1건**: `ex:competesWith`의 값이 개체(`ex:competitor-b`)가 아니라 문자열 리터럴 `"경쟁사 B"`이므로 `sh:class ex:Competitor` 조건을 위반한다.
- **경고 (Warning) 1건**: `ex:monthlyPrice`가 비어 있어 `sh:severity sh:Warning` 경고가 발생한다. *(단, Warning은 파이프라인을 중단시키지 않고 "아직 조사 안 됨"을 알려 주는 용도로 쓴다.)*
- **참고**: `ex:competitor-a`는 `ex:DirectCompetitor`이지만, `DirectCompetitor ⊂ Competitor` 계층이 있으므로 `sh:targetClass ex:Competitor`의 검사 대상에 포함된다.

> [!note] 개발·데이터 관점 짚고 가기: SHACL Core vs SHACL-SPARQL
> 기본 제공 제약(`minCount`, `class`, `in`, `pattern` 등)을 **SHACL Core**라 하고, "모회사 체인에 자기 자신이 다시 나타나는 순환(Cycle)이 없어야 한다"처럼 복잡한 그래프 규칙은 SHACL 안에 SPARQL을 끼워 넣는 **SHACL-SPARQL(`sh:sparql`)**로 검사한다. CI 단계에서 `pyshacl` 등으로 자동 검증 게이트를 세우는 것이 일반적이다.

---

> **다음 어휘로 이동**: [27-V7-SKOS](07-SKOS-개념과_용어_관리.md) — 복잡한 OWL 논리 대신 **분류체계(택소노미)·동의어·용어집**을 표준화해 관리하는 **SKOS**를 살펴본다.
