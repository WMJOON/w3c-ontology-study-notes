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
**SHACL**은 RDF 그래프가 우리가 정한 **필수값·개수·자료형·허용값·대상 클래스 규칙**(Shape)을 지키고 있는지 검사해 통과/위반 리포트를 내주는 표준 검증 어휘다.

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
> 기본 제공 제약(`minCount`, `class`, `in`, `pattern` 등)을 **SHACL Core**라 하고, "모회사 체인에 자기 자신이 다시 나타나는 순환(Cycle)이 없어야 한다"처럼 복잡한 그래프 규칙은 SHACL 안에 SPARQL을 끼워 넣는 **SHACL-SPARQL**(`sh:sparql`)로 검사한다. CI 단계에서 `pyshacl` 등으로 자동 검증 게이트를 세우는 것이 일반적이다.


---

## 4. 전체 어휘 한눈에 보기 (참고용)

W3C SHACL Core 및 SHACL-SPARQL(`http://www.w3.org/ns/shacl#`)의 전체 핵심 어휘를 정리했다.

### 자주 사용하는 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `sh:NodeShape` | 노드 셰이프 | 특정 개체(포커스 노드) 전체에 적용하는 검증 규칙 묶음 | `ex:PlanShape a sh:NodeShape .` |
| `sh:PropertyShape` | 속성 셰이프 | 특정 속성 경로의 값들에 적용하는 검증 규칙 | `ex:PriceProp a sh:PropertyShape .` |
| `sh:property` | 속성 규칙 연결 | `NodeShape`에서 개별 `PropertyShape`를 연결 | `ex:PlanShape sh:property [ sh:path ex:price ] .` |
| `sh:node` | 중첩 셰이프 검증 | 값 노드가 또 다른 `NodeShape`를 만족해야 함을 지정 | `sh:node ex:AddressShape` |
| `sh:targetNode` | 특정 노드 대상 | 특정 개체 IRI 1개를 직접 검사 대상으로 지정 | `sh:targetNode ex:companyA` |
| `sh:targetClass` | 클래스 대상 | 특정 클래스의 모든 인스턴스를 검사 대상으로 지정 | `sh:targetClass ex:PricePlan` |
| `sh:path` | 검사 경로 | `PropertyShape`가 검사할 속성 또는 경로 지정 | `sh:path ex:monthlyPrice` |
| `sh:class` | 클래스 제한 | 값 노드가 지정 클래스(또는 하위 클래스)여야 함 | `sh:class ex:Company` |
| `sh:datatype` | 자료형 제한 | 리터럴 값이 지정 XSD 자료형이어야 함 | `sh:datatype xsd:decimal` |
| `sh:nodeKind` | 노드 종류 제한 | IRI·빈 노드·리터럴 중 허용할 노드 종류 지정 | `sh:nodeKind sh:IRI` |
| `sh:minCount` | 최소 개수 | 속성 값의 최소 개수 (`1`이면 필수값) | `sh:minCount 1` |
| `sh:maxCount` | 최대 개수 | 속성 값의 최대 개수 (`1`이면 단일값) | `sh:maxCount 1` |
| `sh:minExclusive` | 최솟값(초과) | 값이 기준보다 엄격히 커야 함 (`>`) | `sh:minExclusive 0` |
| `sh:minInclusive` | 최솟값(이상) | 값이 기준 이상이어야 함 (`>=`) | `sh:minInclusive 0` |
| `sh:maxExclusive` | 최댓값(미만) | 값이 기준보다 엄격히 작아야 함 (`<`) | `sh:maxExclusive 100` |
| `sh:maxInclusive` | 최댓값(이하) | 값이 기준 이하여야 함 (`<=`) | `sh:maxInclusive 100` |
| `sh:minLength` | 최소 길이 | 문자열 최소 글자 수 제한 | `sh:minLength 2` |
| `sh:maxLength` | 최대 길이 | 문자열 최대 글자 수 제한 | `sh:maxLength 200` |
| `sh:pattern` | 정규식 패턴 | 문자열이 정규표현식과 일치해야 함 | `sh:pattern "^EP-[0-9]{3}$"` |
| `sh:languageIn` | 허용 언어 목록 | 허용할 언어 태그 목록 지정 | `sh:languageIn ( "ko" "en" )` |
| `sh:uniqueLang` | 언어당 유일값 | `true`이면 같은 언어 태그 리터럴 중복 금지 | `sh:uniqueLang true` |
| `sh:not` | 부정 제약(NOT) | 지정 셰이프를 만족하지 않아야 함 | `sh:not [ sh:class ex:Deprecated ]` |
| `sh:and` | 논리곱 제약(AND) | 목록의 모든 셰이프를 동시에 만족해야 함 | `sh:and ( ex:ShapeA ex:ShapeB )` |
| `sh:or` | 논리합 제약(OR) | 목록 중 최소 1개 셰이프를 만족해야 함 | `sh:or ( [ sh:datatype xsd:integer ] [ sh:datatype xsd:decimal ] )` |
| `sh:in` | 허용값 목록(Enum) | 값이 지정된 목록 안에 포함되어야 함 | `sh:in ( "high" "medium" "low" )` |
| `sh:hasValue` | 필수 특정 값 | 지정된 특정 값/IRI를 반드시 포함해야 함 | `sh:hasValue "KRW"` |
| `sh:closed` | 닫힌 셰이프 | `true`이면 셰이프에 선언되지 않은 임의 속성 차단 | `sh:closed true` |
| `sh:ignoredProperties` | 닫힌 셰이프 예외 | `sh:closed true`일 때 예외로 허용할 속성 목록 | `sh:ignoredProperties ( rdf:type )` |
| `sh:ValidationReport` | 검증 리포트 | 검증 실행 결과를 담는 최상위 리포트 클래스 | `_:rep a sh:ValidationReport .` |
| `sh:conforms` | 검증 통과 여부 | 전체 검증 통과 여부 (`true`/`false`) | `_:rep sh:conforms false .` |
| `sh:result` | 위반 결과 연결 | 리포트에 포함된 개별 위반 항목 연결 | `_:rep sh:result _:res1 .` |
| `sh:focusNode` | 위반 대상 노드 | 위반이 발생한 개체(포커스 노드) | `_:res1 sh:focusNode ex:planA .` |
| `sh:resultPath` | 위반 속성 경로 | 위반이 발생한 속성 경로 | `_:res1 sh:resultPath ex:price .` |
| `sh:resultSeverity` | 결과 심각도 | 리포트 결과에 기록된 심각도 등급 | `_:res1 sh:resultSeverity sh:Violation .` |
| `sh:resultMessage` | 결과 오류 메시지 | 리포트 결과에 출력된 안내 메시지 | `_:res1 sh:resultMessage "가격이 누락되었습니다."@ko .` |
| `sh:severity` | 심각도 설정 | 규칙 위반 시 심각도 지정 (`Violation`/`Warning`/`Info`) | `sh:severity sh:Warning` |
| `sh:message` | 사용자 오류 메시지 | 위반 시 출력할 커스텀 메시지 지정 | `sh:message "월 요금은 필수입니다."@ko` |
| `sh:name` | 표시 이름 | 폼·문서 표시용 속성 이름 | `sh:name "월 요금"@ko` |
| `sh:description` | 규칙 설명 | 속성 규칙에 대한 사람이 읽는 설명 | `sh:description "VAT 포함 월 구독료"@ko` |

### 기타 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `sh:Shape` | 셰이프(상위) | `NodeShape`와 `PropertyShape`의 공통 상위 클래스 | `ex:MyShape a sh:Shape .` |
| `sh:targetSubjectsOf` | 속성 주어 대상 | 특정 속성의 주어로 등장하는 모든 노드를 검사 대상으로 지정 | `sh:targetSubjectsOf ex:hasPrice` |
| `sh:targetObjectsOf` | 속성 목적어 대상 | 특정 속성의 목적어로 등장하는 모든 노드를 검사 대상으로 지정 | `sh:targetObjectsOf ex:approvedBy` |
| `sh:deactivated` | 규칙 비활성화 | `true`로 설정해 해당 셰이프 검사를 일시 중단 | `sh:deactivated true` |
| `sh:alternativePath` | 대체 경로 | 여러 속성 중 하나라도 따라가는 경로 (`\|`) | `sh:path [ sh:alternativePath ( rdfs:label skos:prefLabel ) ]` |
| `sh:inversePath` | 역방향 경로 | 목적어→주어 반대 방향으로 따라가는 경로 (`^`) | `sh:path [ sh:inversePath ex:owns ]` |
| `sh:zeroOrMorePath` | 0회 이상 경로 | 0회 이상 반복 경로 (`*`) | `sh:path [ sh:zeroOrMorePath ex:parentOf ]` |
| `sh:oneOrMorePath` | 1회 이상 경로 | 1회 이상 반복 경로 (`+`) | `sh:path [ sh:oneOrMorePath prov:wasDerivedFrom ]` |
| `sh:zeroOrOnePath` | 선택 경로 | 0회 또는 1회 경로 (`?`) | `sh:path [ sh:zeroOrOnePath ex:aliasOf ]` |
| `sh:flags` | 정규식 플래그 | `sh:pattern`의 정규식 옵션(예: 대소문자 무시) | `sh:flags "i"` |
| `sh:equals` | 속성 값 일치 | 두 속성의 값 집합이 완전히 같아야 함 | `sh:equals ex:confirmEmail` |
| `sh:disjoint` | 속성 값 배타 | 두 속성의 값 집합이 겹치지 않아야 함 | `sh:disjoint ex:blockedUser` |
| `sh:lessThan` | 속성 값 미만 | 현재 속성 값이 비교 속성 값보다 작아야 함 (`<`) | `sh:lessThan ex:endDate` |
| `sh:lessThanOrEquals` | 속성 값 이하 | 현재 속성 값이 비교 속성 값 이하야 함 (`<=`) | `sh:lessThanOrEquals ex:dueDate` |
| `sh:xone` | 배타논리합(XOR) | 목록 중 정확히 1개 셰이프만 만족해야 함 | `sh:xone ( ex:FreePlanShape ex:PaidPlanShape )` |
| `sh:qualifiedValueShape` | 조건부 개수 셰이프 | 특정 조건을 만족하는 값만 골라 개수를 셀 기준 셰이프 | `sh:qualifiedValueShape [ sh:class ex:HumanAgent ]` |
| `sh:qualifiedMinCount` | 조건부 최소 개수 | `sh:qualifiedValueShape` 만족 값의 최소 개수 | `sh:qualifiedMinCount 1` |
| `sh:qualifiedMaxCount` | 조건부 최대 개수 | `sh:qualifiedValueShape` 만족 값의 최대 개수 | `sh:qualifiedMaxCount 2` |
| `sh:qualifiedValueShapesDisjoint` | 조건부 셰이프 배타 | 형제 조건부 셰이프끼리 값이 겹치지 않도록 제한 | `sh:qualifiedValueShapesDisjoint true` |
| `sh:ValidationResult` | 개별 위반 결과 | 검증 위반 1건을 표현하는 클래스 | `_:res1 a sh:ValidationResult .` |
| `sh:value` | 위반 원인 값 | 위반을 일으킨 실제 값 | `_:res1 sh:value -100 .` |
| `sh:sourceShape` | 위반 발생 셰이프 | 위반을 검출한 셰이프 연결 | `_:res1 sh:sourceShape ex:PriceProp .` |
| `sh:sourceConstraintComponent` | 위반 제약 유형 | 위반된 제약 종류(예: `sh:MinCountConstraintComponent`) | `_:res1 sh:sourceConstraintComponent sh:MinCountConstraintComponent .` |
| `sh:order` | 표시 순서 | 폼·문서에서 표시할 정렬 순번 | `sh:order 1` |
| `sh:group` | 그룹 소속 | 속성 셰이프를 특정 `PropertyGroup`에 연결 | `sh:group ex:PricingGroup` |
| `sh:PropertyGroup` | 속성 그룹 | 관련 속성 셰이프들을 화면/문서 섹션으로 묶는 클래스 | `ex:PricingGroup a sh:PropertyGroup .` |
| `sh:sparql` | SPARQL 규칙 연결 | 셰이프에 `SPARQLConstraint` 규칙을 연결 | `sh:sparql [ a sh:SPARQLConstraint ; ... ]` |
| `sh:SPARQLConstraint` | SPARQL 제약 | SPARQL 쿼리로 복합 검증 규칙을 정의하는 클래스 | `[ a sh:SPARQLConstraint ; sh:select "..." ]` |
| `sh:select` | 검증 SELECT 쿼리 | 위반 행을 반환하는 `SELECT` 쿼리 문자열 | `sh:select "SELECT $this WHERE { ... }"` |
| `sh:prefixes` | 접두사 묶음 참조 | SHACL-SPARQL 쿼리가 사용할 접두사 묶음 연결 | `sh:prefixes ex:PrefixSet` |
| `sh:declare` | 접두사 선언 연결 | 개별 접두사 선언 노드 연결 | `sh:declare [ sh:prefix "ex" ; sh:namespace "..." ]` |
| `sh:prefix` | 접두사 이름 | 선언할 접두사 문자열 지정 | `sh:prefix "ex"` |
| `sh:namespace` | 네임스페이스 URI | 접두사가 가리키는 네임스페이스 URI 지정 | `sh:namespace "https://example.org/#"^^xsd:anyURI` |

> 공식 스펙: [W3C Shapes Constraint Language (SHACL)](https://www.w3.org/TR/shacl/)

---

> **다음 어휘로 이동**: [27-V7-SKOS](07-SKOS-개념과_용어_관리.md) — 복잡한 OWL 논리 대신 **분류체계(택소노미)·동의어·용어집**을 표준화해 관리하는 **SKOS**를 살펴본다.
