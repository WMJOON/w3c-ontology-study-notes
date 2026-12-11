---
title: V7. SKOS — 분류체계(택소노미)와 용어집 표준
module: V7
parent: "../../docs/04-목차.md"
prev: "[26-V6-SHACL](06-SHACL-데이터_검증.md)"
next: "[28-V8-PROV-O](08-PROV-O-출처와_이력_관리.md)"
estimated_time: 10분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 어휘, SKOS, V7]
---

# V7. SKOS (Simple Knowledge Organization System)

> **소요 시간**: 약 10분 · **접두사**: `skos:` · **이전**: [26-V6-SHACL](06-SHACL-데이터_검증.md) · **다음**: [28-V8-PROV-O](08-PROV-O-출처와_이력_관리.md)

## 한 줄 정의
**SKOS**는 엄격한 논리 클래스 대신 **카테고리 분류표(택소노미), 동의어 사전(시소러스), 태그·주제어 체계**를 표준화된 그래프로 관리하기 위한 어휘다.

- **답하는 질문**: "우리 서비스의 주제·카테고리 트리와 동의어·유사어 사전을 어떻게 표준화해서 관리할까?"
- **비유**: 기획자·운영팀이 사랑하는 **표준 분류표 + 동의어 사전**.

---

## 1. 자주 만나는 핵심 어휘 8개

| 어휘 | 자연어 뜻 | 실무 사례 예 |
|------|-----------|--------------|
| **`skos:ConceptScheme`** | 하나의 분류체계(사전) 전체 묶음 | `ex:IndustryTaxonomy a skos:ConceptScheme .` |
| **`skos:Concept`** | 분류체계 안의 개별 개념(항목) | `ex:ai-chatbot a skos:Concept .` |
| **`skos:prefLabel`** | **대표 명칭** (언어별 1개 권장) | `"AI 챗봇"@ko` |
| **`skos:altLabel`** | **동의어·약어·별칭** (검색·매칭용, 여러 개 가능) | `"대화형 AI"@ko`, `"컨택봇"@ko`, `"Chatbot"@en` |
| **`skos:broader` / `skos:narrower`** | 상위 개념 / 하위 개념 | `ai-chatbot skos:broader customer-support` |
| **`skos:related`** | 상하 관계는 아니지만 연관된 개념 | `ai-chatbot skos:related knowledge-base` |
| **`skos:definition` / `skos:scopeNote`** | 개념 정의 / "어디까지 포함하고 제외하는가" 분류 지침 | `"상담원 없이 자동 응대하는 채널에 적용"` |
| **`skos:exactMatch` / `skos:closeMatch`** | 외부 분류체계와의 정확 일치 / 유사 매핑 | 외부 산업분류 코드와 연결 |

---

## 2. 짧은 예시 읽기

```turtle
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix ex:   <https://example.org/copilot#> .

ex:SolutionTaxonomy  a               skos:ConceptScheme ;    # 분류체계(사전) 전체 묶음
                     skos:prefLabel  "솔루션 분류체계"@ko .

ex:customer-support  a               skos:Concept ;          # 상위 개념: 고객지원
                     skos:inScheme   ex:SolutionTaxonomy ;   # 소속 분류체계 지정
                     skos:prefLabel  "고객지원"@ko .

ex:ai-chatbot        a               skos:Concept ;          # 하위 개념: AI 챗봇
                     skos:inScheme   ex:SolutionTaxonomy ;
                     skos:prefLabel  "AI 챗봇"@ko ;          # 대표 명칭
                     skos:altLabel   "대화형 AI"@ko , "컨택봇"@ko ; # 동의어·별칭 (검색 매칭용)
                     skos:broader    ex:customer-support ;   # 상위 개념 연결
                     skos:scopeNote  "단순 FAQ 검색창은 제외하고 대화형 응대 솔루션만 포함한다."@ko . # 분류 지침
```

---

## 3. 가장 중요한 경계: `rdfs:subClassOf` vs `skos:broader`

기획자와 개발자가 가장 자주 헷갈리는 설계 선택이다. **"이 분류를 OWL 클래스(`subClassOf`)로 만들까, SKOS 개념(`broader`)으로 만들까?"**

| 기준 | `rdfs:subClassOf` (OWL 클래스) | `skos:broader` (SKOS 개념) |
|------|-------------------------------|----------------------------|
| **논리적 의미** | 엄격한 집합 포함 (**모든 A는 반드시 B다**, `is-a`) | 느슨한 주제/범주 상하 관계 ("B 영역 아래 A 주제가 있다") |
| **적합한 예** | `직접경쟁사 ⊂ 경쟁사 ⊂ 시장 참여자` | `AI 챗봇 → 고객지원`, `결제 오류 → 주문/배송` |
| **동의어·분류 지침** | 별도 표준 어휘 약함 | `prefLabel`, `altLabel`, `scopeNote` 기본 제공 |
| **언제 쓰나** | **추론 규칙과 SHACL 대상**이 달라지는 핵심 도메인 구조 | 자주 바뀌는 **카테고리, 태그, 상담 유형(VOC), 산업 분류** |

---

## 4. 먼저 예측해보기 (Predict)
> 고객 상담 VOC 분류표에 **"배송 지연" → 상위 카테고리 "주문/배송"** 항목이 있다.
> 또 현장에서는 "배송 지연"을 `"택배 늦음"`, `"배달 지연"` 같은 동의어로도 부른다.
>
> **질문**: 이 VOC 분류표를 **OWL 클래스(`rdfs:subClassOf`)**로 만드는 것과 **SKOS(`skos:Concept` + `skos:broader`)**로 만드는 것 중 어느 쪽이 더 적합할까? 이유는?

**확인 및 해설**

- **정답**: **SKOS**가 훨씬 적합하다.
- **이유**:
  1. "배송 지연"은 "주문/배송" 영역에 속하는 주제이지, 엄격한 개체 집합의 하위 타입(`is-a`)으로 추론 규칙이 갈리는 구조가 아니다.
  2. VOC·카테고리는 현업에서 수시로 추가·통합되고, `"택배 늦음"` 같은 동의어(`altLabel`)와 분류 기준 메모(`scopeNote`) 관리가 핵심이기 때문이다.
- **실무 패턴**: 핵심 도메인 뼈대(기업, 상품, 상담 건)는 **OWL 클래스**로 두고, 그 개체에 붙는 카테고리·산업군·VOC 유형은 **SKOS 개념**으로 연결하는 조합이 가장 깔끔하다.

> [!note] 개발·데이터 관점 짚고 가기
> `skos:broader`는 기본적으로 전이(Transitive) 속성이 아니며, 다단계 상위 개념을 탐색할 때는 표준 확장 속성인 `skos:broaderTransitive` 또는 SPARQL `skos:broader+`를 사용한다. 또한 검색·RAG 파이프라인에서 `skos:prefLabel`과 `skos:altLabel`을 동의어 확장(Query Expansion) 사전에 바로 공급할 수 있다.


---

## 5. 전체 어휘 한눈에 보기 (참고용)

W3C SKOS Core(`http://www.w3.org/2004/02/skos/core#`)의 전체 클래스·속성 32개를 항목별로 정리했다.

| 어휘 | 구분 | 설명 |
|---|---|---|
| `skos:Concept` | 클래스 | 용어집·분류체계의 개별 개념 단위 |
| `skos:ConceptScheme` | 클래스 | 개념들이 모인 하나의 용어집·분류체계 전체 |
| `skos:Collection` | 클래스 | 공통 기준으로 묶은 순서 없는 개념 그룹 |
| `skos:OrderedCollection` | 클래스 | 표시·분류 순서가 의미 있는 개념 그룹 |
| `skos:inScheme` | 체계 소속 | 개념이 어느 `ConceptScheme`에 속하는지 연결 |
| `skos:hasTopConcept` | 체계 소속 | `ConceptScheme`의 최상위(루트) 진입 개념 지정 |
| `skos:topConceptOf` | 체계 소속 | `hasTopConcept`의 역관계 (개념 → 체계) |
| `skos:prefLabel` | 라벨 | 언어별 공식 대표 용어 (언어당 1개 원칙) |
| `skos:altLabel` | 라벨 | 동의어·약어·구 명칭 (여러 개 가능) |
| `skos:hiddenLabel` | 라벨 | 오탈자·검색 보정용 숨김 라벨 (화면 노출 안 함) |
| `skos:notation` | 라벨 | 분류 코드·기호 (예: `"CAT-01"^^ex:code`) |
| `skos:note` | 문서화 | 모든 SKOS 설명 노트의 상위 속성 |
| `skos:definition` | 문서화 | 개념의 공식 정의문 |
| `skos:scopeNote` | 문서화 | 실무 분류 시 포함/제외 경계 지침 |
| `skos:example` | 문서화 | 개념이 실제로 쓰이는 구체적 예시 |
| `skos:editorialNote` | 문서화 | 편집자·관리자 내부 작업 메모 |
| `skos:historyNote` | 문서화 | 과거 명칭·의미 변천 이력 |
| `skos:changeNote` | 문서화 | 최근 수정 내역·변경 사유 기록 |
| `skos:semanticRelation` | 의미 관계 | 같은 체계 내 모든 개념 관계의 상위 속성 |
| `skos:broader` | 의미 관계 | 더 넓은 상위 개념 연결 (직접 부모) |
| `skos:narrower` | 의미 관계 | 더 좁은 하위 개념 연결 (`broader`의 역관계) |
| `skos:related` | 의미 관계 | 상하위는 아니지만 연관된 개념 연결 (대칭) |
| `skos:broaderTransitive` | 의미 관계 | `broader`의 전이 폐포 (모든 조상 개념 추론용) |
| `skos:narrowerTransitive` | 의미 관계 | `narrower`의 전이 폐포 (모든 자손 개념 추론용) |
| `skos:member` | 컬렉션 | `Collection`에 속한 개별 개념 또는 하위 컬렉션 |
| `skos:memberList` | 컬렉션 | `OrderedCollection`의 순서 있는 멤버 `rdf:List` |
| `skos:mappingRelation` | 체계 간 매핑 | 서로 다른 용어집 간 개념 대응 관계의 상위 속성 |
| `skos:exactMatch` | 체계 간 매핑 | 두 체계의 개념이 사실상 동일하게 치환 가능함 (전이·대칭) |
| `skos:closeMatch` | 체계 간 매핑 | 거의 유사하지만 완전히 동일하지는 않은 대응 (대칭) |
| `skos:broadMatch` | 체계 간 매핑 | 다른 체계의 더 넓은 개념에 대응 |
| `skos:narrowMatch` | 체계 간 매핑 | 다른 체계의 더 좁은 개념에 대응 |
| `skos:relatedMatch` | 체계 간 매핑 | 다른 체계의 연관 개념에 대응 |

> 공식 스펙: [W3C SKOS Simple Knowledge Organization System Reference](https://www.w3.org/TR/skos-reference/)
---

> **다음 어휘로 이동**: [28-V8-PROV-O](08-PROV-O-출처와_이력_관리.md) — 마지막 표준 어휘로, **"이 사실이 어디서, 언제, 누가 만들었는가"** 출처와 이력을 기록하는 **PROV-O**를 살펴본다.
