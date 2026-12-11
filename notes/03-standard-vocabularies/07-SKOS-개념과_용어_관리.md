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
> **질문**: 이 VOC 분류표를 **OWL 클래스**(`rdfs:subClassOf`)로 만드는 것과 **SKOS**(`skos:Concept` + `skos:broader`)로 만드는 것 중 어느 쪽이 더 적합할까? 이유는?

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

W3C SKOS Core(`http://www.w3.org/2004/02/skos/core#`)의 전체 클래스·속성 32개를 정리했다.

### 자주 사용하는 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `skos:Concept` | 개념 | 용어집·분류체계의 개별 개념 단위 | `ex:DirectCompetitorConcept a skos:Concept .` |
| `skos:ConceptScheme` | 개념 체계(용어집) | 개념들이 모인 하나의 용어집·분류체계 전체 | `ex:MarketTaxonomy a skos:ConceptScheme .` |
| `skos:inScheme` | 소속 체계 | 개념이 어느 `ConceptScheme`에 속하는지 연결 | `ex:SaaS skos:inScheme ex:MarketTaxonomy .` |
| `skos:hasTopConcept` | 최상위 개념 | `ConceptScheme`의 최상위(루트) 진입 개념 지정 | `ex:MarketTaxonomy skos:hasTopConcept ex:Software .` |
| `skos:topConceptOf` | 최상위 소속 체계 | `hasTopConcept`의 역관계 (개념 → 체계) | `ex:Software skos:topConceptOf ex:MarketTaxonomy .` |
| `skos:prefLabel` | 대표 용어 | 언어별 공식 대표 용어 (언어당 1개 원칙) | `ex:SaaS skos:prefLabel "클라우드 구독형"@ko .` |
| `skos:altLabel` | 동의어·약어 | 동의어·약어·구 명칭 (여러 개 가능) | `ex:SaaS skos:altLabel "사스"@ko, "SaaS"@en .` |
| `skos:hiddenLabel` | 숨김 라벨 | 오탈자·검색 보정용 비노출 라벨 | `ex:SaaS skos:hiddenLabel "싸스"@ko .` |
| `skos:notation` | 분류 코드 | 기계·업무용 분류 기호·코드 | `ex:SaaS skos:notation "SW-01" .` |
| `skos:definition` | 정의 | 개념의 공식 정의문 | `ex:SaaS skos:definition "월/연 구독형 클라우드 소프트웨어"@ko .` |
| `skos:scopeNote` | 적용 범위 지침 | 실무 분류 시 포함·제외 경계 안내 | `ex:SaaS skos:scopeNote "설치형 온프레미스는 제외"@ko .` |
| `skos:example` | 예시 | 개념이 실제로 쓰이는 구체적 사례 | `ex:SaaS skos:example "Slack, Notion"@en .` |
| `skos:broader` | 상위 개념 | 더 넓은 직접 상위 개념 연결 | `ex:SaaS skos:broader ex:Software .` |
| `skos:narrower` | 하위 개념 | 더 좁은 직접 하위 개념 연결 (`broader` 역관계) | `ex:Software skos:narrower ex:SaaS .` |
| `skos:related` | 연관 개념 | 상하위는 아니지만 밀접한 개념 연결 (대칭) | `ex:SaaS skos:related ex:CloudInfra .` |
| `skos:exactMatch` | 정확 일치 매핑 | 두 체계의 개념이 동일하게 치환 가능 (전이·대칭) | `ex:SaaS skos:exactMatch ext:CloudSoftware .` |
| `skos:closeMatch` | 유사 일치 매핑 | 거의 유사하나 완전 치환은 어려운 대응 (대칭) | `ex:SME skos:closeMatch ext:SmallBusiness .` |

### 기타 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `skos:Collection` | 개념 묶음 | 공통 기준으로 묶은 순서 없는 개념 그룹 | `ex:CoreTerms a skos:Collection .` |
| `skos:OrderedCollection` | 순서 개념 묶음 | 표시·분류 순서가 의미 있는 개념 그룹 | `ex:PriorityStages a skos:OrderedCollection .` |
| `skos:note` | 일반 노트 | 모든 SKOS 설명 노트의 상위 속성 | `ex:SaaS skos:note "내부 분류 기준"@ko .` |
| `skos:editorialNote` | 편집 메모 | 편집자·관리자 내부 작업 메모 | `ex:SaaS skos:editorialNote "Q4 용어 정비 시 재검토"@ko .` |
| `skos:historyNote` | 변천 이력 | 과거 명칭·의미 변경 이력 | `ex:SaaS skos:historyNote "2024년까지 ASP로 표기"@ko .` |
| `skos:changeNote` | 변경 기록 | 최근 수정 내역·변경 사유 | `ex:SaaS skos:changeNote "2026-12-10 약어 추가"@ko .` |
| `skos:semanticRelation` | 의미 관계(상위) | 같은 체계 내 모든 개념 관계의 상위 속성 | `skos:broader rdfs:subPropertyOf skos:semanticRelation .` |
| `skos:broaderTransitive` | 전이 상위 개념 | `broader`의 전이 폐포 (모든 조상 개념 추론용) | `ex:SaaS skos:broaderTransitive ex:ITProduct .` |
| `skos:narrowerTransitive` | 전이 하위 개념 | `narrower`의 전이 폐포 (모든 자손 개념 추론용) | `ex:ITProduct skos:narrowerTransitive ex:SaaS .` |
| `skos:member` | 컬렉션 구성원 | `Collection`에 속한 개별 개념 또는 하위 컬렉션 | `ex:CoreTerms skos:member ex:SaaS .` |
| `skos:memberList` | 순서 구성원 목록 | `OrderedCollection`의 순서 있는 `rdf:List` | `ex:PriorityStages skos:memberList ( ex:S1 ex:S2 ) .` |
| `skos:mappingRelation` | 체계 간 매핑(상위) | 서로 다른 용어집 간 개념 대응의 상위 속성 | `skos:exactMatch rdfs:subPropertyOf skos:mappingRelation .` |
| `skos:broadMatch` | 타 체계 상위 매핑 | 다른 체계의 더 넓은 개념에 대응 | `ex:B2BSaaS skos:broadMatch ext:Software .` |
| `skos:narrowMatch` | 타 체계 하위 매핑 | 다른 체계의 더 좁은 개념에 대응 | `ex:Software skos:narrowMatch ext:B2BSaaS .` |
| `skos:relatedMatch` | 타 체계 연관 매핑 | 다른 체계의 연관 개념에 대응 | `ex:SaaS skos:relatedMatch ext:Subscription .` |

> 공식 스펙: [W3C SKOS Simple Knowledge Organization System Reference](https://www.w3.org/TR/skos-reference/)

---

> **다음 어휘로 이동**: [28-V8-PROV-O](08-PROV-O-출처와_이력_관리.md) — 마지막 표준 어휘로, **"이 사실이 어디서, 언제, 누가 만들었는가"** 출처와 이력을 기록하는 **PROV-O**를 살펴본다.
