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

W3C OWL 2 네임스페이스(`http://www.w3.org/2002/07/owl#`)의 주요 어휘와 **OWL 2 프로필별 지원 여부**를 정리했다.

### OWL 2 프로필 구분 (DL · EL · QL · RL)

OWL 2는 표현력과 추론 속도 사이의 균형을 맞추기 위해 **결정 가능한 최대 언어(DL)**와 목적별 **3대 경량 프로필(EL · QL · RL)**을 정의한다. *(RDF와 완전 호환되지만 추론 종료가 보장되지 않는 **OWL 2 Full**은 실무 추론에서 거의 쓰지 않는다.)*

| 프로필 | 성격 | 핵심 강점 (언제 쓰나) | 대표 도구 · 사례 |
|---|---|---|---|
| **DL** *(Description Logic)* | 결정 가능한 최대 표현력 | `unionOf`, `complementOf`, `cardinality` 등 거의 모든 공리 지원 (대규모 데이터 추론은 무거움) | HermiT, Pellet, Protégé 설계 검증 |
| **EL** *(Existential Logic)* | 경량 프로필 ① *(TBox 특화)* | 수십만 개의 **대규모 클래스 계층** 분류를 다항 시간에 처리 (`someValuesFrom`, `propertyChainAxiom` 지원) | SNOMED CT(의료), ELK |
| **QL** *(Query Language)* | 경량 프로필 ② *(RDB 질의 특화)* | 데이터를 옮기지 않고 **SPARQL을 SQL로 재작성**해 대용량 RDB 조회 (`subClassOf`, `inverseOf` 등 최소 공리) | Ontop (OBDA) |
| **RL** *(Rule Language)* | 경량 프로필 ③ *(규칙 추론 특화)* | **규칙 엔진 기반 정방향 추론(Materialization)**으로 대규모 ABox에 새 트리플 도출 (`Transitive`, `Symmetric`, `inverseOf`, `propertyChainAxiom`, `sameAs`, `hasKey` 지원) | Python `owlrl`, GraphDB, Jena |

> **프로필 표기 범례**: `✅` 지원 · `⚠️` 제한적 지원 *(예: RL의 서브/슈퍼클래스 위치 제한·`maxCardinality` 0/1만 허용, EL의 데이터 속성 한정 `FunctionalProperty`·단일 개체 `oneOf`, QL의 `owl:Thing` 대상 `someValuesFrom`)* · `—` 미지원 *(OWL 2 Full 전용 포함)*

### 자주 사용하는 어휘

| 어휘 | 한글명 | 정의 | 예시 | DL | EL | QL | RL |
|---|---|---|---|---|---|---|---|
| `owl:Ontology` | 온톨로지 | 온톨로지 문서/그래프 자체를 선언하는 클래스 | `<https://example.org/ont> a owl:Ontology .` | ✅ | ✅ | ✅ | ✅ |
| `owl:imports` | 가져오기 | 다른 온톨로지 파일을 현재 온톨로지에 포함 | `<https://example.org/ont> owl:imports <http://www.w3.org/ns/prov-o#> .` | ✅ | ✅ | ✅ | ✅ |
| `owl:versionIRI` | 버전 IRI | 특정 버전 스냅샷을 식별하는 버전 전용 IRI | `<https://example.org/ont> owl:versionIRI <https://example.org/ont/1.0> .` | ✅ | ✅ | ✅ | ✅ |
| `owl:versionInfo` | 버전 정보 | 사람이 읽는 버전 문자열 주석 | `<https://example.org/ont> owl:versionInfo "1.0.0" .` | ✅ | ✅ | ✅ | ✅ |
| `owl:deprecated` | 폐기 표시 | 더 이상 쓰지 않는 클래스·속성임을 표시 | `ex:oldProp owl:deprecated true .` | ✅ | ✅ | ✅ | ✅ |
| `owl:AnnotationProperty` | 주석 속성 | 추론에 영향을 주지 않는 메타데이터용 속성 선언 | `ex:reviewNote a owl:AnnotationProperty .` | ✅ | ✅ | ✅ | ✅ |
| `owl:Class` | 클래스 | OWL 도메인 분류(클래스) 선언 | `ex:Competitor a owl:Class .` | ✅ | ✅ | ✅ | ✅ |
| `owl:equivalentClass` | 동치 클래스 | 두 클래스가 완전히 같은 외연임을 선언 | `ex:Firm owl:equivalentClass ex:Company .` | ✅ | ✅ | ✅ | ⚠️ |
| `owl:disjointWith` | 배타 클래스 | 두 클래스에 동시에 속할 수 없음을 선언 | `ex:Company owl:disjointWith ex:Product .` | ✅ | ✅ | ✅ | ✅ |
| `owl:AllDisjointClasses` | 다중 배타 클래스 | 3개 이상 클래스가 모두 쌍마다 배타적임을 묶어 선언 | `[ a owl:AllDisjointClasses ; owl:members ( ex:A ex:B ex:C ) ] .` | ✅ | ✅ | ✅ | ✅ |
| `owl:unionOf` | 합집합(OR) | 여러 클래스 중 하나 이상에 속하는 합집합 정의 | `[ owl:unionOf ( ex:Partner ex:Vendor ) ]` | ✅ | — | — | ⚠️ |
| `owl:intersectionOf` | 교집합(AND) | 여러 클래스에 동시에 속하는 교집합 정의 | `[ owl:intersectionOf ( ex:Company ex:SaaS ) ]` | ✅ | ✅ | ⚠️ | ✅ |
| `owl:oneOf` | 열거 클래스 | 허용 개체 목록을 직접 열거해 클래스 정의 | `ex:Tier owl:oneOf ( ex:Free ex:Pro ex:Enterprise ) .` | ✅ | ⚠️ | — | ⚠️ |
| `owl:members` | 대상 목록 | `AllDisjointClasses` 등의 대상 목록 연결 | `owl:members ( ex:Task ex:Eval ex:Decision )` | ✅ | ✅ | ✅ | ✅ |
| `owl:hasKey` | 식별 키 | 지정 속성 값이 같으면 동일 개체로 추론하는 키 선언 | `ex:Company owl:hasKey ( ex:bizRegNo ) .` | ✅ | ✅ | — | ✅ |
| `owl:ObjectProperty` | 개체 속성 | 개체와 개체를 연결하는 관계 속성 선언 | `ex:competesWith a owl:ObjectProperty .` | ✅ | ✅ | ✅ | ✅ |
| `owl:DatatypeProperty` | 데이터 속성 | 개체와 리터럴 값을 연결하는 속성 선언 | `ex:monthlyPrice a owl:DatatypeProperty .` | ✅ | ✅ | ✅ | ✅ |
| `owl:FunctionalProperty` | 함수적 속성 | 주어당 목적어 값이 최대 1개뿐인 속성 | `ex:hasCEO a owl:FunctionalProperty .` | ✅ | ⚠️ | — | ✅ |
| `owl:InverseFunctionalProperty` | 역함수적 속성 | 목적어 값이 같으면 주어도 동일 개체로 추론 | `ex:hasEmail a owl:InverseFunctionalProperty .` | ✅ | — | — | ✅ |
| `owl:TransitiveProperty` | 전이 속성 | A→B이고 B→C이면 A→C로 이어지는 속성 | `ex:ownedBy a owl:TransitiveProperty .` | ✅ | ✅ | — | ✅ |
| `owl:SymmetricProperty` | 대칭 속성 | A→B이면 B→A도 성립하는 양방향 속성 | `ex:competesWith a owl:SymmetricProperty .` | ✅ | — | ✅ | ✅ |
| `owl:AsymmetricProperty` | 비대칭 속성 | A→B이면 B→A는 성립할 수 없는 단방향 속성 | `ex:parentOf a owl:AsymmetricProperty .` | ✅ | — | ✅ | ✅ |
| `owl:IrreflexiveProperty` | 비반사 속성 | 자기 자신과 맺을 수 없는 관계 | `ex:competesWith a owl:IrreflexiveProperty .` | ✅ | — | ✅ | ✅ |
| `owl:inverseOf` | 역관계 | 두 속성이 서로 반대 방향임을 선언 | `ex:owns owl:inverseOf ex:ownedBy .` | ✅ | — | ✅ | ✅ |
| `owl:equivalentProperty` | 동치 속성 | 두 속성이 동일한 의미임을 선언 | `ex:price owl:equivalentProperty ex:cost .` | ✅ | ✅ | ✅ | ✅ |
| `owl:propertyChainAxiom` | 관계 연쇄 공리 | 여러 속성의 연쇄 경로가 특정 속성으로 함의됨 | `ex:impacts owl:propertyChainAxiom ( ex:feeds ex:generates ) .` | ✅ | ✅ | — | ✅ |
| `owl:NamedIndividual` | 명명 개체 | 이름(IRI)이 부여된 개별 인스턴스 선언 | `ex:companyA a owl:NamedIndividual .` | ✅ | ✅ | ✅ | ✅ |
| `owl:sameAs` | 동일 개체 | 두 IRI가 현실의 완전히 같은 개체임을 선언 | `ex:compA owl:sameAs ex:companyAlpha .` | ✅ | ✅ | — | ✅ |
| `owl:differentFrom` | 상이 개체 | 두 IRI가 서로 다른 개체임을 명시 | `ex:compA owl:differentFrom ex:compB .` | ✅ | ✅ | ✅ | ✅ |
| `owl:AllDifferent` | 다중 상이 개체 | 목록의 모든 개체가 서로 다름을 묶어 선언 | `[ a owl:AllDifferent ; owl:distinctMembers ( ex:A ex:B ex:C ) ] .` | ✅ | ✅ | ✅ | ✅ |
| `owl:distinctMembers` | 상이 개체 목록 | `AllDifferent`에 속한 서로 다른 개체 목록 | `owl:distinctMembers ( ex:A ex:B )` | ✅ | ✅ | ✅ | ✅ |

### 기타 어휘

| 어휘 | 한글명 | 정의 | 예시 | DL | EL | QL | RL |
|---|---|---|---|---|---|---|---|
| `owl:priorVersion` | 이전 버전 | 직전 버전 온톨로지 연결 | `<https://example.org/ont/2.0> owl:priorVersion <https://example.org/ont/1.0> .` | ✅ | ✅ | ✅ | ✅ |
| `owl:backwardCompatibleWith` | 하위 호환 버전 | 하위 호환이 유지되는 이전 버전 명시 | `ex:ont2 owl:backwardCompatibleWith ex:ont1 .` | ✅ | ✅ | ✅ | ✅ |
| `owl:incompatibleWith` | 비호환 버전 | 하위 호환이 깨진 이전 버전 명시 | `ex:ont2 owl:incompatibleWith ex:ont0 .` | ✅ | ✅ | ✅ | ✅ |
| `owl:OntologyProperty` | 온톨로지 속성 | 온톨로지 간 관계를 기술하는 속성 클래스 | `owl:imports a owl:OntologyProperty .` | — | — | — | — |
| `owl:Thing` | 최상위 클래스 | 모든 OWL 개체가 속하는 최상위 클래스 | `ex:Competitor rdfs:subClassOf owl:Thing .` | ✅ | ✅ | ✅ | ✅ |
| `owl:Nothing` | 공집합 클래스 | 인스턴스를 가질 수 없는 빈 클래스(모순 검출 기준) | `ex:InvalidClass owl:equivalentClass owl:Nothing .` | ✅ | ✅ | — | ⚠️ |
| `owl:disjointUnionOf` | 배타 합집합 | 상위 클래스가 배타적 하위 클래스들의 합집합임을 선언 | `ex:Agent owl:disjointUnionOf ( ex:Human ex:Bot ) .` | ✅ | — | — | — |
| `owl:complementOf` | 여집합(NOT) | 특정 클래스에 속하지 않는 대상의 여집합 정의 | `ex:NonCustomer owl:complementOf ex:Customer .` | ✅ | — | ⚠️ | ⚠️ |
| `owl:Restriction` | 속성 제약 클래스 | 특정 속성 조건으로 익명 클래스를 정의하는 블록 | `[ a owl:Restriction ; owl:onProperty ex:hasPlan ]` | ✅ | ✅ | ✅ | ✅ |
| `owl:onProperty` | 제약 대상 속성 | `Restriction`이 적용되는 속성 지정 | `owl:onProperty ex:hasPrice` | ✅ | ✅ | ✅ | ✅ |
| `owl:allValuesFrom` | 전체 값 제한(∀) | 해당 속성의 모든 값이 지정 클래스/자료형이어야 함 | `owl:allValuesFrom ex:VerifiedReport` | ✅ | — | — | ⚠️ |
| `owl:someValuesFrom` | 존재 값 제한(∃) | 지정 클래스/자료형의 값이 최소 1개 존재해야 함 | `owl:someValuesFrom ex:PricePlan` | ✅ | ✅ | ⚠️ | ⚠️ |
| `owl:hasValue` | 특정 값 보유 | 속성이 지정된 특정 개체/리터럴 값을 반드시 가짐 | `owl:hasValue "KRW"` | ✅ | ✅ | — | ✅ |
| `owl:hasSelf` | 자기 참조 제한 | 개체가 자기 자신과 해당 속성으로 연결됨 | `owl:hasSelf true` | ✅ | ✅ | — | — |
| `owl:cardinality` | 정확한 개수 | 속성 값의 정확한 개수 제약 | `owl:cardinality 1` | ✅ | — | — | — |
| `owl:minCardinality` | 최소 개수 | 속성 값의 최소 개수 제약 | `owl:minCardinality 1` | ✅ | — | — | — |
| `owl:maxCardinality` | 최대 개수 | 속성 값의 최대 개수 제약 | `owl:maxCardinality 3` | ✅ | — | — | ⚠️ |
| `owl:qualifiedCardinality` | 타입별 정확한 개수 | 특정 타입 값의 정확한 개수 제약 | `owl:qualifiedCardinality 1 ; owl:onClass ex:Lead` | ✅ | — | — | — |
| `owl:minQualifiedCardinality` | 타입별 최소 개수 | 특정 타입 값의 최소 개수 제약 | `owl:minQualifiedCardinality 1 ; owl:onClass ex:Reviewer` | ✅ | — | — | — |
| `owl:maxQualifiedCardinality` | 타입별 최대 개수 | 특정 타입 값의 최대 개수 제약 | `owl:maxQualifiedCardinality 2 ; owl:onClass ex:Approver` | ✅ | — | — | ⚠️ |
| `owl:onClass` | 제한 대상 클래스 | Qualified 개수 제약의 대상 클래스 지정 | `owl:onClass ex:Approver` | ✅ | — | — | ⚠️ |
| `owl:onDataRange` | 제한 대상 자료형 | Qualified 개수 제약의 대상 자료형 지정 | `owl:onDataRange xsd:decimal` | ✅ | — | — | ⚠️ |
| `owl:ReflexiveProperty` | 반사 속성 | 모든 개체가 자기 자신과 맺는 관계 | `ex:sameGroupAs a owl:ReflexiveProperty .` | ✅ | ✅ | ✅ | — |
| `owl:propertyDisjointWith` | 배타 속성 | 같은 쌍에 두 속성이 동시에 성립할 수 없음 | `ex:partnerOf owl:propertyDisjointWith ex:competitorOf .` | ✅ | — | ✅ | ✅ |
| `owl:AllDisjointProperties` | 다중 배타 속성 | 3개 이상 속성이 쌍마다 배타적임을 묶어 선언 | `[ a owl:AllDisjointProperties ; owl:members ( ex:p1 ex:p2 ex:p3 ) ] .` | ✅ | — | ✅ | ✅ |
| `owl:topObjectProperty` | 최상위 개체 속성 | 모든 개체 쌍을 연결하는 최상위 ObjectProperty | `ex:rel rdfs:subPropertyOf owl:topObjectProperty .` | ✅ | ✅ | ✅ | ✅ |
| `owl:bottomObjectProperty` | 최하위 개체 속성 | 어떤 개체 쌍도 연결하지 않는 공집합 ObjectProperty | `ex:impossibleRel owl:equivalentProperty owl:bottomObjectProperty .` | ✅ | ✅ | ✅ | ✅ |
| `owl:topDataProperty` | 최상위 데이터 속성 | 모든 개체와 리터럴을 연결하는 최상위 DatatypeProperty | `ex:val rdfs:subPropertyOf owl:topDataProperty .` | ✅ | ✅ | ✅ | ✅ |
| `owl:bottomDataProperty` | 최하위 데이터 속성 | 어떤 값도 연결하지 않는 공집합 DatatypeProperty | `ex:noVal owl:equivalentProperty owl:bottomDataProperty .` | ✅ | ✅ | ✅ | ✅ |
| `owl:NegativePropertyAssertion` | 부정 사실 선언 | 특정 개체 쌍/값 사이에 관계가 성립하지 않음을 명시 | `[ a owl:NegativePropertyAssertion ; owl:sourceIndividual ex:A ; ... ] .` | ✅ | ✅ | — | ✅ |
| `owl:sourceIndividual` | 부정 사실 주어 | `NegativePropertyAssertion`의 주어 개체 | `owl:sourceIndividual ex:compA` | ✅ | ✅ | — | ✅ |
| `owl:assertionProperty` | 부정 사실 속성 | `NegativePropertyAssertion`의 대상 속성 | `owl:assertionProperty ex:competesWith` | ✅ | ✅ | — | ✅ |
| `owl:targetIndividual` | 부정 사실 목적어(개체) | `NegativePropertyAssertion`의 목적어 개체 | `owl:targetIndividual ex:compB` | ✅ | ✅ | — | ✅ |
| `owl:targetValue` | 부정 사실 목적어(값) | `NegativePropertyAssertion`의 목적어 리터럴 값 | `owl:targetValue 0` | ✅ | ✅ | — | ✅ |
| `owl:DataRange` | 자료형 범위 | 사용자 정의 자료형 제약 범위 클래스 | `ex:PositivePrice a owl:DataRange .` | ✅ | — | — | — |
| `owl:onDatatype` | 기반 자료형 | 제약을 걸 기반 XSD 자료형 지정 | `owl:onDatatype xsd:decimal` | ✅ | — | — | — |
| `owl:withRestrictions` | 패싯 제약 목록 | 최소/최대값·패턴 등 패싯 제약 목록 연결 | `owl:withRestrictions ( [ xsd:minInclusive 0 ] )` | ✅ | — | — | — |
| `owl:datatypeComplementOf` | 자료형 여집합 | 특정 자료형 범위를 제외한 여집합 자료형 | `[ a rdfs:Datatype ; owl:datatypeComplementOf xsd:string ]` | ✅ | — | — | — |
| `owl:Axiom` | 공리 주석 노드 | 공리(트리플) 자체에 출처·메모를 달기 위한 클래스 | `[ a owl:Axiom ; owl:annotatedSource ex:A ; ... ] .` | ✅ | ✅ | ✅ | ✅ |
| `owl:annotatedSource` | 주석 대상 주어 | 주석을 붙일 공리의 주어 | `owl:annotatedSource ex:compA` | ✅ | ✅ | ✅ | ✅ |
| `owl:annotatedProperty` | 주석 대상 속성 | 주석을 붙일 공리의 술어 | `owl:annotatedProperty ex:competesWith` | ✅ | ✅ | ✅ | ✅ |
| `owl:annotatedTarget` | 주석 대상 목적어 | 주석을 붙일 공리의 목적어 | `owl:annotatedTarget ex:compB` | ✅ | ✅ | ✅ | ✅ |

> 공식 스펙: [W3C OWL 2 Web Ontology Language Quick Reference](https://www.w3.org/TR/owl2-quick-reference/)

---

> **다음 어휘로 이동**: [24-V4-XSD](04-XSD-값의_자료형.md) — 방금 본 `owl:DatatypeProperty`의 값(리터럴)에 어떤 표준 자료형(`xsd:integer`, `xsd:date` 등)을 쓰는지 **XSD**로 정리한다.
