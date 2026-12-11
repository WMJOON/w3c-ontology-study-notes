---
title: V3. OWL — 관계의 성질과 추론 공리
module: V3
parent: "../../docs/04-목차.md"
prev: "[22-V2-RDFS](02-RDFS-분류와_관계_계층.md)"
next: "[24-V4-XSD](04-XSD-값의_자료형.md)"
estimated_time: 12분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 어휘, OWL, V3]
---

# V3. OWL (Web Ontology Language)

> **소요 시간**: 약 12분 · **접두사**: `owl:` · **이전**: [22-V2-RDFS](02-RDFS-분류와_관계_계층.md) · **다음**: [24-V4-XSD](04-XSD-값의_자료형.md)

## 한 줄 정의
**OWL**은 RDFS 위에 **대칭·전이·역관계·상호배타·동일성** 같은 정교한 논리 공리를 선언해, 추론기가 새로운 사실이나 논리적 모순을 계산하게 하는 표준 어휘다.

- **답하는 질문**: "이 관계는 어떤 논리적 성질을 가지며, 어떤 개념들은 서로 같거나 절대 겹칠 수 없는가?"
- **비유**: 온톨로지의 **추론 엔진 규칙서**.

---

## 1. 자주 만나는 핵심 어휘 8개

| 어휘 | 자연어 뜻 | 경쟁사 사례 예 |
|------|-----------|----------------|
| **`owl:Class`** | OWL 온톨로지의 클래스 | `ex:Competitor a owl:Class .` |
| **`owl:ObjectProperty`** | 개체 ↔ 개체 관계 | `ex:competesWith a owl:ObjectProperty .` |
| **`owl:DatatypeProperty`** | 개체 → 값(문자열·숫자 등) 속성 | `ex:threatLevel a owl:DatatypeProperty .` |
| **`owl:SymmetricProperty`** | **대칭**: A→B이면 B→A | `ex:competesWith a owl:SymmetricProperty .` |
| **`owl:TransitiveProperty`** | **전이**: A→B, B→C이면 A→C | `ex:ownedBy a owl:TransitiveProperty .` |
| **`owl:inverseOf`** | **역관계**: A가 B에 소유됨 ↔ B가 A를 소유함 | `ex:owns owl:inverseOf ex:ownedBy .` |
| **`owl:disjointWith`** | **상호 배타**: 두 클래스는 동시에 속할 수 없음 | `ex:DirectCompetitor owl:disjointWith ex:SubstituteCompetitor .` |
| **`owl:sameAs`** | **동일 개체**: 서로 다른 두 ID가 사실 같은 대상 | `ex:comp-a owl:sameAs ext:company-102 .` |

---

> [!note] 공리로 읽는 OWL
> 클래스·속성 선언은 이름의 종류를 밝힌다. `subClassOf`, 대칭·전이·역관계는 의미를 정하고, 개별 개체의 타입과 관계는 사실을 주장한다. OWL 2 형식에서는 이 셋이 모두 공리의 종류다. 함의는 이 공리들이 함께 성립할 때 따라오는 결론이다. [W3C OWL 2 구조 명세](https://www.w3.org/TR/owl2-syntax/)

## 2. 짧은 예시 읽기: 선언(TBox) → 사실(ABox) → 추론 결과

[M2](../01-concepts/02-0-온톨로지의_뼈대.md)에서 본 `owl:Class`·`owl:ObjectProperty`·`owl:DatatypeProperty` 선언 위에, OWL 공리가 실제로 어떻게 쓰이고 어떤 새 사실을 만들어 내는지 한 번에 보자.

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix ex:  <https://example.org/copilot#> .

# ── [1] TBox: 클래스 · 관계 · 속성 선언과 공리 ──────────────────
ex:DirectCompetitor      a owl:Class ; owl:disjointWith ex:SubstituteCompetitor .
ex:SubstituteCompetitor  a owl:Class .

ex:competesWith  a owl:ObjectProperty , owl:SymmetricProperty .    # 대칭 관계
ex:ownedBy       a owl:ObjectProperty , owl:TransitiveProperty .   # 전이 관계
ex:owns          a owl:ObjectProperty ; owl:inverseOf ex:ownedBy . # 역관계
ex:threatLevel   a owl:DatatypeProperty .                          # 값 속성 (→ V4 XSD)

# ── [2] ABox: 직접 입력한 사실 ──────────────────────────────────
ex:sub-a  ex:ownedBy  ex:sub-b .
ex:sub-b  ex:ownedBy  ex:parent-x .

# ── [3] 추론기가 자동으로 도출하는 함의 ─────────────────────────
# ex:sub-a    ex:ownedBy  ex:parent-x .  ← owl:TransitiveProperty
# ex:sub-b    ex:owns     ex:sub-a .     ← owl:inverseOf
# ex:parent-x ex:owns     ex:sub-b .     ← owl:inverseOf
# ex:parent-x ex:owns     ex:sub-a .     ← 전이 + 역관계 결합
```

---

## 3. 실무에서 주의할 점: `owl:sameAs` 남용 금지

외부 데이터와 매핑할 때 "비슷해 보인다"는 이유만으로 `owl:sameAs`를 붙이면 큰 사고가 난다. `owl:sameAs`는 **"두 개체의 모든 속성과 관계가 완전히 하나로 합쳐진다"**는 가장 강한 동치 선언이기 때문이다.
- 두 기업이 단순히 관련이 있거나 비슷한 개념이라면 `owl:sameAs` 대신 `skos:closeMatch`([27-V7-SKOS](07-SKOS-개념과_용어_관리.md))나 별도 매핑 관계를 써야 한다.

---

## 4. 먼저 예측해보기 (Predict)
> 모델에 아래 공리가 선언되어 있다.
> ```turtle
> ex:DirectCompetitor  owl:disjointWith  ex:SubstituteCompetitor .
> ```
> 그런데 데이터 담당자가 어떤 회사에 실수로 두 타입을 모두 붙였다.
> ```turtle
> ex:competitor-z  a  ex:DirectCompetitor , ex:SubstituteCompetitor .
> ```
> **질문**: OWL 추론기(비일관성 검사)를 돌리면 어떤 결과가 나올까?

**확인 및 해설**

- **결과**: **논리적 비일관성(Inconsistency / 모순)**이 탐지된다.
- **이유**: `owl:disjointWith`는 "두 집합의 교집합은 공집합이다"라는 공리다. 한 개체가 두 클래스에 동시에 속하면 논리 모순이 발생하므로, 추론기가 모델에 오류가 있음을 경고한다.
- **리뷰 포인트**: 기획자가 "우리 기준에서 직접경쟁사와 대체경쟁사는 절대 중복 분류되면 안 됩니다(MECE)"라고 정했다면, 개발자의 TTL에 `owl:disjointWith`가 들어가 있는지 확인하면 된다.

> [!note] 개발·데이터 관점 짚고 가기: OWL 2 프로필 (RL · QL · EL)
> OWL 2 전체(OWL Full / DL)를 다 쓰면 추론 계산량이 기하급수적으로 커진다. 그래서 실무에서는 목적에 맞게 제약된 **OWL 2 프로필**을 선택한다.
> - **OWL 2 RL (Rule Language)**: 규칙 기반 정방향 추론(Materialization)에 최적화. Python `owlrl` 등 경량 추론기에서 가장 널리 쓰인다.
> - **OWL 2 QL**: RDB 위에서 질의를 SQL로 재작성(Query Rewriting)할 때 적합.
> - **OWL 2 EL**: 수십만 개의 대규모 클래스 계층(예: 의료 온톨로지 SNOMED CT)을 빠르게 분류할 때 적합.


---

## 5. 전체 어휘 한눈에 보기 (참고용)

W3C OWL 2 네임스페이스(`http://www.w3.org/2002/07/owl#`)의 주요 어휘를 항목별로 정리했다.

| 어휘 | 구분 | 설명 |
|---|---|---|
| `owl:Ontology` | 온톨로지 | 온톨로지 문서/그래프 자체를 선언하는 클래스 |
| `owl:imports` | 온톨로지 | 다른 온톨로지를 현재 온톨로지에 포함(가져오기) |
| `owl:versionIRI` | 온톨로지 | 특정 버전 스냅샷을 식별하는 버전 전용 IRI |
| `owl:versionInfo` | 온톨로지 | 사람이 읽는 버전 문자열 주석 |
| `owl:priorVersion` | 온톨로지 | 이전 버전 온톨로지 연결 |
| `owl:backwardCompatibleWith` | 온톨로지 | 하위 호환되는 이전 버전 명시 |
| `owl:incompatibleWith` | 온톨로지 | 하위 호환되지 않는 이전 버전 명시 |
| `owl:deprecated` | 주석 | `true`로 설정해 더 이상 쓰지 않는 클래스·속성 표시 |
| `owl:OntologyProperty` | 온톨로지 | 온톨로지 간 관계를 기술하는 속성 클래스 |
| `owl:AnnotationProperty` | 주석 | 추론에 영향을 주지 않는 메타데이터·주석용 속성 선언 |
| `owl:Class` | 클래스 | OWL 도메인 클래스(분류) 선언 |
| `owl:Thing` | 클래스 | 모든 개체가 속하는 최상위 클래스 |
| `owl:Nothing` | 클래스 | 인스턴스를 가질 수 없는 공집합 클래스(모순 검출 기준) |
| `owl:equivalentClass` | 클래스 공리 | 두 클래스가 완전히 동일한 외연(동치)임을 선언 |
| `owl:disjointWith` | 클래스 공리 | 두 클래스가 서로 배타적(동시에 속할 수 없음)임을 선언 |
| `owl:AllDisjointClasses` | 클래스 공리 | 3개 이상의 클래스가 모두 쌍마다 배타적임을 묶어 선언 |
| `owl:disjointUnionOf` | 클래스 공리 | 상위 클래스가 서로 배타적인 하위 클래스들의 합집합임을 선언 |
| `owl:unionOf` | 클래스 연산 | 여러 클래스의 합집합(OR)으로 새 클래스 정의 |
| `owl:intersectionOf` | 클래스 연산 | 여러 클래스의 교집합(AND)으로 새 클래스 정의 |
| `owl:complementOf` | 클래스 연산 | 특정 클래스의 여집합(NOT) 정의 |
| `owl:oneOf` | 클래스 연산 | 허용되는 개체 목록을 직접 열거해 클래스 정의 |
| `owl:members` | 공리 보조 | `AllDisjointClasses`·`AllDisjointProperties`·`AllDifferent`의 대상 목록 |
| `owl:Restriction` | 클래스 제약 | 특정 속성의 조건으로 익명 클래스를 정의하는 제약 블록 |
| `owl:onProperty` | 클래스 제약 | `Restriction`이 적용되는 대상 속성 지정 |
| `owl:allValuesFrom` | 클래스 제약 | 해당 속성의 **모든** 값이 지정 클래스/자료형이어야 함 (∀) |
| `owl:someValuesFrom` | 클래스 제약 | 해당 속성의 값이 지정 클래스/자료형인 것이 **최소 1개** 존재 (∃) |
| `owl:hasValue` | 클래스 제약 | 해당 속성이 특정 개체 또는 리터럴 값을 반드시 가짐 |
| `owl:hasSelf` | 클래스 제약 | 개체가 자기 자신과 해당 속성으로 연결됨을 선언 |
| `owl:cardinality` | 클래스 제약 | 속성 값의 정확한 개수 제약 |
| `owl:minCardinality` | 클래스 제약 | 속성 값의 최소 개수 제약 |
| `owl:maxCardinality` | 클래스 제약 | 속성 값의 최대 개수 제약 |
| `owl:qualifiedCardinality` | 클래스 제약 | 특정 클래스/자료형에 해당하는 값의 정확한 개수 제약 |
| `owl:minQualifiedCardinality` | 클래스 제약 | 특정 클래스/자료형에 해당하는 값의 최소 개수 제약 |
| `owl:maxQualifiedCardinality` | 클래스 제약 | 특정 클래스/자료형에 해당하는 값의 최대 개수 제약 |
| `owl:onClass` | 클래스 제약 | Qualified 개수 제약에서 대상 클래스 지정 |
| `owl:onDataRange` | 클래스 제약 | Qualified 개수 제약에서 대상 자료형 범위 지정 |
| `owl:hasKey` | 클래스 공리 | 지정 속성 조합 값이 같으면 동일 개체로 추론하는 키 선언 |
| `owl:ObjectProperty` | 속성 선언 | 개체와 개체를 연결하는 관계 속성 |
| `owl:DatatypeProperty` | 속성 선언 | 개체와 리터럴 값을 연결하는 데이터 속성 |
| `owl:FunctionalProperty` | 속성 공리 | 주어 하나당 목적어 값이 최대 1개뿐인 함수적 속성 |
| `owl:InverseFunctionalProperty` | 속성 공리 | 목적어 값이 같으면 주어도 같은 개체로 추론되는 역함수적 속성 |
| `owl:TransitiveProperty` | 속성 공리 | A→B이고 B→C이면 A→C가 성립하는 전이 관계 |
| `owl:SymmetricProperty` | 속성 공리 | A→B이면 B→A도 성립하는 대칭 관계 |
| `owl:AsymmetricProperty` | 속성 공리 | A→B이면 B→A는 성립할 수 없는 비대칭 관계 |
| `owl:ReflexiveProperty` | 속성 공리 | 모든 개체가 자기 자신과 해당 관계를 맺는 반사 관계 |
| `owl:IrreflexiveProperty` | 속성 공리 | 자기 자신과 해당 관계를 맺을 수 없는 비반사 관계 |
| `owl:inverseOf` | 속성 공리 | 두 속성이 서로 반대 방향의 역관계임을 선언 |
| `owl:equivalentProperty` | 속성 공리 | 두 속성이 동일한 의미(동치)임을 선언 |
| `owl:propertyDisjointWith` | 속성 공리 | 두 속성이 같은 주어–목적어 쌍에 동시에 성립할 수 없음 |
| `owl:AllDisjointProperties` | 속성 공리 | 3개 이상의 속성이 쌍마다 배타적임을 묶어 선언 |
| `owl:propertyChainAxiom` | 속성 공리 | 여러 속성의 연쇄 경로(p1 ∘ p2)가 특정 속성으로 함의됨을 선언 |
| `owl:topObjectProperty` | 속성 선언 | 모든 개체 쌍을 연결하는 최상위 ObjectProperty |
| `owl:bottomObjectProperty` | 속성 선언 | 어떤 개체 쌍도 연결하지 않는 최하위 ObjectProperty |
| `owl:topDataProperty` | 속성 선언 | 모든 개체와 리터럴을 연결하는 최상위 DatatypeProperty |
| `owl:bottomDataProperty` | 속성 선언 | 어떤 값도 연결하지 않는 최하위 DatatypeProperty |
| `owl:NamedIndividual` | 개체 | 명시적으로 이름이 부여된 개별 인스턴스 선언 |
| `owl:sameAs` | 개체 공리 | 두 IRI가 현실 세계의 완전히 동일한 개체임을 선언 |
| `owl:differentFrom` | 개체 공리 | 두 IRI가 서로 다른 개체임을 명시 |
| `owl:AllDifferent` | 개체 공리 | 목록의 모든 개체가 서로 다름을 묶어 선언 |
| `owl:distinctMembers` | 개체 공리 | `AllDifferent`에 속한 서로 다른 개체 목록 |
| `owl:NegativePropertyAssertion` | 부정 사실 | 특정 개체 쌍/값 사이에 해당 속성이 성립하지 않음을 명시 |
| `owl:sourceIndividual` | 부정 사실 | `NegativePropertyAssertion`의 주어 개체 |
| `owl:assertionProperty` | 부정 사실 | `NegativePropertyAssertion`의 대상 속성 |
| `owl:targetIndividual` | 부정 사실 | `NegativePropertyAssertion`의 목적어 개체 |
| `owl:targetValue` | 부정 사실 | `NegativePropertyAssertion`의 목적어 리터럴 값 |
| `owl:DataRange` | 자료형 범위 | 사용자 정의 자료형 제약 범위 클래스 |
| `owl:onDatatype` | 자료형 범위 | 제약을 걸 기반 XSD 자료형 지정 |
| `owl:withRestrictions` | 자료형 범위 | 최소/최대값·패턴 등 패싯(Facet) 제약 목록 연결 |
| `owl:datatypeComplementOf` | 자료형 범위 | 특정 자료형 범위를 제외한 여집합 자료형 |
| `owl:Axiom` | 공리 주석 | 공리(트리플) 자체에 출처·신뢰도 주석을 달기 위한 클래스 |
| `owl:annotatedSource` | 공리 주석 | 주석 대상 공리의 주어 |
| `owl:annotatedProperty` | 공리 주석 | 주석 대상 공리의 술어 |
| `owl:annotatedTarget` | 공리 주석 | 주석 대상 공리의 목적어 |

> 공식 스펙: [W3C OWL 2 Web Ontology Language Quick Reference](https://www.w3.org/TR/owl2-quick-reference/)
---

> **다음 어휘로 이동**: [24-V4-XSD](04-XSD-값의_자료형.md) — 방금 본 `owl:DatatypeProperty`의 값(리터럴)에 어떤 표준 자료형(`xsd:integer`, `xsd:date` 등)을 쓰는지 **XSD**로 정리한다.
