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

W3C OWL 2 네임스페이스(`http://www.w3.org/2002/07/owl#`)의 주요 어휘를 역할별로 정리했다. 실무에서는 보통 OWL 2 RL 프로필에 속한 어휘 위주로 사용한다.

| 범주 | 어휘 목록 | 요약 역할 |
|------|-----------|-----------|
| **온톨로지 메타·버전** | `owl:Ontology`, `owl:imports`, `owl:versionIRI`, `owl:versionInfo`, `owl:priorVersion`, `owl:backwardCompatibleWith`, `owl:incompatibleWith`, `owl:deprecated`, `owl:OntologyProperty`, `owl:AnnotationProperty` | 온톨로지 파일 자체의 식별, 가져오기, 버전 이력 및 폐기 표시 |
| **클래스 선언·집합 연산** | `owl:Class`, `owl:Thing`, `owl:Nothing`, `owl:equivalentClass`, `owl:disjointWith`, `owl:AllDisjointClasses`, `owl:disjointUnionOf`, `owl:unionOf`, `owl:intersectionOf`, `owl:complementOf`, `owl:oneOf`, `owl:members` | 클래스 정의, 동치·배타 공리, 합·교·여집합 및 열거 클래스 |
| **클래스 제약 (Restriction)** | `owl:Restriction`, `owl:onProperty`, `owl:allValuesFrom`, `owl:someValuesFrom`, `owl:hasValue`, `owl:hasSelf`, `owl:cardinality`, `owl:minCardinality`, `owl:maxCardinality`, `owl:qualifiedCardinality`, `owl:minQualifiedCardinality`, `owl:maxQualifiedCardinality`, `owl:onClass`, `owl:onDataRange`, `owl:hasKey` | 특정 속성의 값 타입·존재·개수 조건으로 클래스를 정의하거나 키(Key) 선언 |
| **속성 선언·관계 공리 (RBox)** | `owl:ObjectProperty`, `owl:DatatypeProperty`, `owl:FunctionalProperty`, `owl:InverseFunctionalProperty`, `owl:TransitiveProperty`, `owl:SymmetricProperty`, `owl:AsymmetricProperty`, `owl:ReflexiveProperty`, `owl:IrreflexiveProperty`, `owl:inverseOf`, `owl:equivalentProperty`, `owl:propertyDisjointWith`, `owl:AllDisjointProperties`, `owl:propertyChainAxiom`, `owl:topObjectProperty`, `owl:bottomObjectProperty`, `owl:topDataProperty`, `owl:bottomDataProperty` | 개체/값 속성 구분 및 대칭·전이·역관계·함수성·관계 연쇄 추론 규칙 |
| **개체 동일·구분·부정** | `owl:NamedIndividual`, `owl:sameAs`, `owl:differentFrom`, `owl:AllDifferent`, `owl:distinctMembers`, `owl:NegativePropertyAssertion`, `owl:sourceIndividual`, `owl:assertionProperty`, `owl:targetIndividual`, `owl:targetValue` | 개체 선언, 동일/상이 선언, 특정 관계가 성립하지 않음(부정 사실) 명시 |
| **자료형 범위·공리 주석** | `owl:DataRange`, `owl:onDatatype`, `owl:withRestrictions`, `owl:datatypeComplementOf`, `owl:Axiom`, `owl:annotatedSource`, `owl:annotatedProperty`, `owl:annotatedTarget` | XSD 자료형에 세부 제약(범위 등) 추가 및 공리 자체에 출처·주석 부착 |

> 공식 스펙: [W3C OWL 2 Web Ontology Language Quick Reference](https://www.w3.org/TR/owl2-quick-reference/)
---

> **다음 어휘로 이동**: [24-V4-XSD](04-XSD-값의_자료형.md) — 방금 본 `owl:DatatypeProperty`의 값(리터럴)에 어떤 표준 자료형(`xsd:integer`, `xsd:date` 등)을 쓰는지 **XSD**로 정리한다.
