---
title: V2. RDFS — 최소한의 개념 체계와 계층
module: V2
parent: "../../docs/04-목차.md"
prev: "[21-V1-RDF](01-RDF-그래프_데이터_표현.md)"
next: "[23-V3-OWL](03-OWL-공리와_추론.md)"
estimated_time: 10분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 어휘, RDFS, V2]
---

# V2. RDFS (RDF Schema)

> **소요 시간**: 약 10분 · **접두사**: `rdfs:` · **이전**: [21-V1-RDF](01-RDF-그래프_데이터_표현.md) · **다음**: [23-V3-OWL](03-OWL-공리와_추론.md)

## 한 줄 정의
**RDFS**는 RDF 위에 **클래스 계층, 관계 계층, 사람이 읽는 라벨·설명**을 정의하는 가장 가벼운 스키마 어휘다.

- **답하는 질문**: "어떤 개념이 어떤 개념의 하위이며, 이 관계의 양끝에는 어떤 종류가 오는가?"
- **비유**: 온톨로지의 **기본 뼈대(가벼운 TBox)**.

---

## 1. 자주 만나는 핵심 어휘 6개

| 어휘 | 자연어 뜻 | 경쟁사 사례 예 |
|------|-----------|----------------|
| **`rdfs:Class`** | "이것은 개념(종류)이다" | `ex:Competitor a rdfs:Class .` |
| **`rdfs:subClassOf`** | 하위 클래스 ⊂ 상위 클래스 (계층 전파) | `ex:DirectCompetitor rdfs:subClassOf ex:Competitor .` |
| **`rdfs:subPropertyOf`** | 하위 관계 ⊂ 상위 관계 | `ex:directCompetesWith rdfs:subPropertyOf ex:competesWith .` |
| **`rdfs:domain`** | 이 관계의 **주어**(출발점)는 이 클래스다 | `ex:threatLevel rdfs:domain ex:Competitor .` |
| **`rdfs:range`** | 이 관계의 **목적어**(도착점)는 이 클래스/자료형이다 | `ex:ownedBy rdfs:range ex:Company .` |
| **`rdfs:label` / `rdfs:comment`** | 사람이 읽는 표시 이름 / 정의 설명 | `ex:Competitor rdfs:label "경쟁사"@ko ; rdfs:comment "..." .` |

---

## 2. 짧은 예시 읽기

```turtle
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix ex:   <https://example.org/copilot#> .

# 1) 클래스 계층과 한글 라벨
ex:MarketPlayer     a rdfs:Class ; rdfs:label "시장 참여자"@ko .                # 최상위 개념
ex:Competitor       rdfs:subClassOf ex:MarketPlayer ; rdfs:label "경쟁사"@ko .  # 경쟁사 ⊂ 시장 참여자
ex:DirectCompetitor rdfs:subClassOf ex:Competitor ;   rdfs:label "직접경쟁사"@ko . # 직접경쟁사 ⊂ 경쟁사

# 2) 관계의 출발점(domain)과 도착점(range) 선언
ex:ownedBy  rdfs:domain  ex:Company ;   # 이 관계의 주어(소유당하는 쪽)는 Company
            rdfs:range   ex:Company ;   # 이 관계의 목적어(소유하는 쪽)도 Company
            rdfs:comment "특정 기업이 다른 기업에 지분으로 소유되어 있음을 나타낸다."@ko .
```

---

## 3. 가장 많이 틀리는 오해: `domain`/`range`는 "에러 검증"이 아니다!

RDFS를 처음 볼 때 **혼동하기 쉬운 지점**이다.

- **착각**: `ex:ownedBy rdfs:domain ex:Company`를 적어 두면, `Company`가 아닌 개체에 `ownedBy`를 썼을 때 **에러가 날 것**이라고 생각한다.
- **실제 동작 (추론!)**: RDFS는 에러를 내지 않는다. 대신 **"아, `ownedBy`의 주어로 쓰였으니 이 개체도 `Company`겠구나!"라고 새 타입을 자동으로 추론해 붙인다.**
- 만약 "잘못된 타입이 들어오면 거부(에러)"하고 싶다면 RDFS가 아니라 **SHACL**([26-V6-SHACL](06-SHACL-데이터_검증.md))을 써야 한다.

---

## 4. 먼저 예측해보기 (Predict)
> 모델에 아래 두 줄이 선언되어 있다.
> ```turtle
> ex:ownedBy  rdfs:domain ex:Company ;
>             rdfs:range  ex:Company .
> ```
> 그리고 누군가 타입(`rdf:type`)을 적지 않은 채 사실 한 줄만 추가했다.
> ```turtle
> ex:mystery-corp  ex:ownedBy  ex:parent-x .
> ```
> **질문**: RDFS 추론을 돌리면 `ex:mystery-corp`에 대해 어떤 일이 벌어질까? (① 에러가 난다 / ② `ex:Company` 타입이 자동으로 붙는다 / ③ 무시된다)

**확인 및 해설**

- **정답**: **② `ex:mystery-corp a ex:Company` 타입이 자동으로 붙는다.**
- **이유**: `rdfs:domain`은 입력을 막는 제약 조건이 아니라, "**이 관계를 주어로 쓰면 그 주어는 `Company`로 간주한다**"는 추론 규칙이기 때문이다.
- **설계 주의점**: `domain`/`range`를 너무 좁은 클래스에 걸어 두면, 의도치 않은 개체들에 엉뚱한 클래스 타입이 대량으로 붙는 부작용이 생긴다.

> [!note] 개발·데이터 관점 짚고 가기
> RDFS 추론만으로는 M4에서 본 **대칭**(`Symmetric`)이나 **전이(`Transitive`)** 관계를 표현할 수 없다. RDFS는 클래스·관계의 상하 계층과 `domain`/`range` 타입 추론까지만 담당하며, 더 풍부한 관계 공리는 다음 모듈인 **OWL**이 맡는다.


---

## 5. 전체 어휘 한눈에 보기 (참고용)

W3C RDFS 네임스페이스(`http://www.w3.org/2000/01/rdf-schema#`)의 전체 어휘 15개를 정리했다.

### 자주 사용하는 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `rdfs:Class` | 클래스 | 분류(클래스) 자체를 선언하는 메타 클래스 | `ex:Company a rdfs:Class .` |
| `rdfs:subClassOf` | 하위 클래스 | 하위 클래스 → 상위 클래스 계층 선언 | `ex:DirectCompetitor rdfs:subClassOf ex:Competitor .` |
| `rdfs:subPropertyOf` | 하위 속성 | 하위 속성 → 상위 속성 계층 선언 | `ex:directCompetes rdfs:subPropertyOf ex:competesWith .` |
| `rdfs:domain` | 정의역(주어 타입) | 이 속성의 주어가 속할 클래스를 선언 (추론용) | `ex:hasPrice rdfs:domain ex:Plan .` |
| `rdfs:range` | 치역(목적어 타입) | 이 속성의 목적어가 속할 클래스·자료형 선언 (추론용) | `ex:hasPrice rdfs:range xsd:decimal .` |
| `rdfs:label` | 이름(라벨) | 사람이 읽기 쉬운 이름 지정 | `ex:Plan rdfs:label "요금제"@ko .` |
| `rdfs:comment` | 설명(주석) | 클래스·속성·개체에 대한 자연어 설명 | `ex:Plan rdfs:comment "월 구독 상품"@ko .` |
| `rdfs:seeAlso` | 참고 링크 | 추가 설명이나 관련 리소스 연결 | `ex:Plan rdfs:seeAlso <https://example.org/docs> .` |
| `rdfs:isDefinedBy` | 정의 출처 | 이 용어가 정의된 온톨로지·명세 URI 연결 | `ex:Plan rdfs:isDefinedBy <https://example.org/ont> .` |

### 기타 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `rdfs:Resource` | 자원(최상위) | RDF에서 표현할 수 있는 모든 대상의 최상위 클래스 | `ex:item1 a rdfs:Resource .` |
| `rdfs:Literal` | 리터럴 | 문자열·숫자·날짜 등 모든 리터럴 값의 클래스 | `ex:note rdfs:range rdfs:Literal .` |
| `rdfs:Datatype` | 자료형 | XSD 등 리터럴 자료형 자체를 나타내는 클래스 | `xsd:integer a rdfs:Datatype .` |
| `rdfs:Container` | 컨테이너 | `rdf:Bag`·`Seq`·`Alt`의 공통 상위 클래스 | `rdf:Bag rdfs:subClassOf rdfs:Container .` |
| `rdfs:ContainerMembershipProperty` | 컨테이너 멤버 속성 | `rdf:_1`, `rdf:_2` 같은 순번 속성의 클래스 | `rdf:_1 a rdfs:ContainerMembershipProperty .` |
| `rdfs:member` | 구성원 | 컨테이너와 그 구성원을 연결하는 범용 상위 속성 | `ex:steps rdfs:member ex:stepA .` |

> 공식 스펙: [W3C RDF Schema 1.1](https://www.w3.org/TR/rdf-schema/)

---

> **다음 어휘로 이동**: [23-V3-OWL](03-OWL-공리와_추론.md) — `owl:Class`·`owl:ObjectProperty`·`owl:DatatypeProperty`와 대칭·전이·역관계 등 본격적인 **추론 공리**를 선언하는 **OWL**을 살펴본다.
