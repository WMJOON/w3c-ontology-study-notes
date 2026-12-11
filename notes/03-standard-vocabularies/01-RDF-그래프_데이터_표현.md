---
title: V1. RDF — 모든 온톨로지의 바닥 모델
module: V1
parent: "../../docs/04-목차.md"
prev: "[20-V0-표준-어휘-지도](00-INDEX-표준_어휘_지도.md)"
next: "[22-V2-RDFS](02-RDFS-분류와_관계_계층.md)"
estimated_time: 10분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 어휘, RDF, V1]
---

# V1. RDF (Resource Description Framework)

> **소요 시간**: 약 10분 · **접두사**: `rdf:` · **이전**: [20-V0-표준-어휘-지도](00-INDEX-표준_어휘_지도.md) · **다음**: [22-V2-RDFS](02-RDFS-분류와_관계_계층.md)

## 한 줄 정의
**RDF**는 세상의 모든 사실을 **`주어(Subject) – 술어(Predicate) – 목적어(Object)`** 세 조각(**트리플**)의 그래프로 표현하는 가장 바닥의 데이터 모델이다.

- **답하는 질문**: "개별 사실을 전역적으로 겹치지 않게 어떻게 표현하고 연결할까?"
- **역할**: 주어·술어·목적어로 이뤄진 트리플을 통해 그래프를 표현한다.

---

## 1. 자주 만나는 핵심 개념과 어휘

| 요소 / 어휘 | 자연어 뜻 | 경쟁사 사례 예 |
|-------------|-----------|----------------|
| **IRI** | 전 세계에서 유일한 개체 식별자 (URL 모양) | `https://example.org/copilot#competitor-a` (`ex:competitor-a`) |
| **리터럴 (Literal)** | 문자열·숫자·날짜 같은 실제 값 (자료형·언어 태그 포함) | `"경쟁사 A"@ko`, `"high"`, `2026-12-08` |
| **블랭크 노드 (Blank Node)** | 고유 ID를 붙일 필요 없는 익명 묶음 (`[ ... ]`) | SHACL 속성 블록, 임시 주소 묶음 |
| **`rdf:type` (줄임: `a`)** | "이 개체는 어떤 클래스에 속한다" | `ex:competitor-a a ex:DirectCompetitor .` |
| **`rdf:langString`** | 언어 태그가 붙은 문자열 (`@ko`, `@en`) | `"경쟁사 A"@ko`, `"Competitor A"@en` |

---

## 2. 짧은 예시 읽기 (Turtle 표기)

```turtle
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> . # rdf: 접두사 약속
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .           # xsd: 자료형 접두사
@prefix ex:  <https://example.org/copilot#> .                # 우리 도메인 접두사

ex:competitor-a  rdf:type         ex:DirectCompetitor ;      # 종류(타입): 직접경쟁사
                 ex:foundedYear   "2018"^^xsd:integer ;      # 값(리터럴): 정수 2018
                 ex:competesWith  ex:competitor-b .          # 관계(IRI): 경쟁사 B와 연결
```

- `@prefix`는 긴 URL(`https://example.org/copilot#`)을 `ex:`로 줄여 쓰겠다는 약속이다.
- `"2018"^^xsd:integer`에서 `^^` 뒤는 **자료형(Datatype)**이다. 문자열 `"2018"`과 숫자 `2018`을 기계가 혼동하지 않게 구분한다. *(자주 쓰는 자료형 목록은 [V4. XSD](04-XSD-값의_자료형.md)에서 정리한다.)*

---

## 3. 헷갈리기 쉬운 경계: RDF ≠ Turtle ≠ 온톨로지

- **RDF**는 **데이터 모델**(그래프 구조)이고, **Turtle(.ttl)** · JSON-LD · RDF/XML은 같은 RDF 그래프를 파일로 적는 **표기법(직렬화 형식)**이다. 같은 내용을 Turtle로 적든 JSON-LD로 적든 의미는 100% 같다.
- RDF만으로는 "계층"이나 "대칭·전이 추론"이 일어나지 않는다. RDF는 **사실을 담는 그릇**이고, 그 위에 계층과 공리를 얹는 것이 다음 모듈의 **RDFS**와 **OWL**이다.

---

## 4. 먼저 예측해보기 (Predict)
> 두 팀이 경쟁사 데이터를 합치려 한다.
> - A팀 파일: `ex:competitor-a  ex:competesWith  "경쟁사 B" .`
> - B팀 파일: `ex:competitor-a  ex:competesWith  ex:competitor-b .`
>
> **질문**: 두 문장의 목적어가 하나는 `"경쟁사 B"`(리터럴), 하나는 `ex:competitor-b`(IRI)다. 데이터 병합 시 어떤 차이가 생길까?

**확인 및 해설**

- **A팀 방식(`"경쟁사 B"`)**: 단순 문자열(리터럴)이므로, 다른 파일에 있는 `ex:competitor-b`의 정보(모회사, 위협도, 설립연도 등)와 **자동으로 연결되지 않는다.** 띄어쓰기 하나만 달라도(`"경쟁사B"`) 다른 값으로 취급된다.
- **B팀 방식(`ex:competitor-b`)**: 고유 식별자(IRI)로 연결했기 때문에, 다른 팀이 `ex:competitor-b`에 대해 적어 둔 모든 트리플이 **별도 매핑 없이 한 노드로 합쳐진다.**

> [!note] 개발·데이터 관점 짚고 가기: 쿼드(Quad)와 Named Graph
> 실무 트리플 스토어(예: `pyoxigraph`, Fuseki)에서는 트리플 3요소에 **네 번째 요소(그래프 이름, Named Graph)**를 붙여 **쿼드(Quad)**로 관리한다. 이를 통해 "어느 파일·어느 시점에서 적재된 트리플인가"를 그래프 단위로 분리해 갱신하거나 삭제할 수 있다.


---

## 5. 전체 어휘 한눈에 보기 (참고용)

W3C RDF 네임스페이스(`http://www.w3.org/1999/02/22-rdf-syntax-ns#`)의 전체 어휘를 항목별로 정리했다.

| 어휘 | 구분 | 설명 |
|---|---|---|
| `rdf:type` | 속성 | 개체가 어떤 클래스의 인스턴스임을 선언 (`a`로 축약 가능) |
| `rdf:Property` | 클래스 | RDF 속성(술어) 자체의 클래스 |
| `rdf:langString` | 자료형 | 언어 태그가 붙은 문자열 리터럴(예: `"경쟁사"@ko`)의 자료형 |
| `rdf:HTML` | 자료형 | HTML 마크업 조각을 담는 리터럴 자료형 |
| `rdf:XMLLiteral` | 자료형 | XML 콘텐츠를 담는 리터럴 자료형 |
| `rdf:JSON` | 자료형 | JSON 값을 담는 리터럴 자료형 (JSON-LD 1.1) |
| `rdf:PlainLiteral` | 자료형 | 언어 태그 문자열과 일반 문자열을 통합 표현하는 구형 호환 자료형 |
| `rdf:CompoundLiteral` | 클래스 | 언어와 텍스트 방향(`ltr`/`rtl`)을 함께 표현하는 복합 리터럴 노드 |
| `rdf:language` | 속성 | `rdf:CompoundLiteral`의 언어 태그 지정 |
| `rdf:direction` | 속성 | `rdf:CompoundLiteral`의 텍스트 방향(`ltr`/`rtl`) 지정 |
| `rdf:List` | 클래스 | 닫힌 순서 목록(Turtle `(...)` 축약의 내부 구조) |
| `rdf:first` | 속성 | `rdf:List`의 첫 번째 원소 지정 |
| `rdf:rest` | 속성 | `rdf:List`의 첫 번째 원소를 제외한 나머지 목록 연결 |
| `rdf:nil` | 개체 | 빈 리스트(리스트의 끝)를 나타내는 특수 개체 |
| `rdf:Bag` | 클래스 | 순서가 중요하지 않은 열린 묶음 컨테이너 |
| `rdf:Seq` | 클래스 | 순서가 중요한 열린 목록 컨테이너 |
| `rdf:Alt` | 클래스 | 여러 대안 중 하나를 선택하는 컨테이너 |
| `rdf:_1`, `rdf:_2`, ... | 속성 | 컨테이너(`Bag`/`Seq`/`Alt`)의 1번, 2번, ... 멤버를 가리키는 순번 속성 |
| `rdf:Statement` | 클래스 | 트리플 문장 자체를 하나의 리소스로 가리키는 재구체화(Reification) 클래스 |
| `rdf:subject` | 속성 | `rdf:Statement`의 주어 지정 |
| `rdf:predicate` | 속성 | `rdf:Statement`의 술어 지정 |
| `rdf:object` | 속성 | `rdf:Statement`의 목적어 지정 |
| `rdf:value` | 속성 | 구조화된 복합 값에서 대표값(주된 값)을 가리킬 때 사용 |

> 공식 스펙: [W3C RDF 1.1 Concepts](https://www.w3.org/TR/rdf11-concepts/) · [RDF Schema 1.1](https://www.w3.org/TR/rdf-schema/)
---

> **다음 어휘로 이동**: [22-V2-RDFS](02-RDFS-분류와_관계_계층.md) — RDF 트리플 위에 **클래스·관계 계층**과 **사람이 읽을 이름**을 얹는 RDFS를 살펴본다.
