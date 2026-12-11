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

W3C SKOS Core(`http://www.w3.org/2004/02/skos/core#`)는 용어집과 분류체계에 특화된 간결한 어휘로, 아래 표가 전체 클래스·속성을 모두 포괄한다.

| 범주 | 어휘 목록 | 요약 역할 |
|------|-----------|-----------|
| **핵심 클래스** | `skos:Concept`, `skos:ConceptScheme`, `skos:Collection`, `skos:OrderedCollection` | 개별 개념, 용어집(체계) 전체, 비순서/순서 개념 묶음 |
| **체계 소속·최상위** | `skos:inScheme`, `skos:hasTopConcept`, `skos:topConceptOf` | 개념이 속한 용어집 지정 및 최상위 진입 개념 표시 |
| **어휘 라벨·코드** | `skos:prefLabel`, `skos:altLabel`, `skos:hiddenLabel`, `skos:notation` | 대표어(언어당 1개), 동의어·약어, 오탈자 검색용 숨김 라벨, 분류 코드 |
| **문서화 노트** | `skos:note`, `skos:definition`, `skos:scopeNote`, `skos:example`, `skos:editorialNote`, `skos:historyNote`, `skos:changeNote` | 정의, 적용 범위 지침, 예시, 편집자 메모, 역사·변경 기록 |
| **의미 관계 (같은 체계 내)** | `skos:semanticRelation`, `skos:broader`, `skos:narrower`, `skos:related`, `skos:broaderTransitive`, `skos:narrowerTransitive` | 상위·하위·연관 개념 관계 및 전이 상하위 추론 속성 |
| **컬렉션 구성** | `skos:member`, `skos:memberList` | 개념 묶음(`Collection`/`OrderedCollection`)에 포함된 항목 연결 |
| **매핑 관계 (다른 체계 간)** | `skos:mappingRelation`, `skos:exactMatch`, `skos:closeMatch`, `skos:broadMatch`, `skos:narrowMatch`, `skos:relatedMatch` | 서로 다른 용어집(예: 사내 분류표 ↔ 산업 표준 코드) 간 개념 대응 |

> 공식 스펙: [W3C SKOS Simple Knowledge Organization System Reference](https://www.w3.org/TR/skos-reference/)
---

> **다음 어휘로 이동**: [28-V8-PROV-O](08-PROV-O-출처와_이력_관리.md) — 마지막 표준 어휘로, **"이 사실이 어디서, 언제, 누가 만들었는가"** 출처와 이력을 기록하는 **PROV-O**를 살펴본다.
