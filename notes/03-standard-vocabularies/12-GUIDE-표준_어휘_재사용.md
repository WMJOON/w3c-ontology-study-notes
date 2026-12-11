---
title: V12. 표준 어휘 재사용 가이드 — 바퀴를 다시 발명하지 마라
module: V12
parent: "../../docs/04-목차.md"
prev: "[31-V11-WAC](11-WAC-리소스_접근_관리.md)"
next: "[문서의 발행과 변경 기록](13-DCMI-문서의_발행과_변경_기록.md)"
estimated_time: 8분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 어휘, 재사용, 설계기준, V12]
---

# V12. 표준 어휘 재사용 가이드: 바퀴를 다시 발명하지 마라

> **소요 시간**: 약 8분 · **목차**: [목차 (README)](../../README.md) · **이전**: [31-V11-WAC](11-WAC-리소스_접근_관리.md) · **다음**: [문서의 발행과 변경 기록](13-DCMI-문서의_발행과_변경_기록.md)

## 한 줄 정의
온톨로지 설계에서 가장 흔한 실수는 조직(`org:`), 권한(`odrl:`/`acl:`), 출처(`prov:`), 메타데이터(`dcterms:`)처럼 이미 검증된 개념까지 전부 자체 네임스페이스(`ex:`)로 새로 만드는 것이다. 실무에서는 **① 참조 → ② 확장 → ③ 신규 정의** 순서로 판단한다.

- **답하는 질문**: "이 개념을 우리 팀이 새로 정의(`ex:`)해야 할까, 아니면 표준 어휘를 가져다 쓰거나 확장하면 될까?"

---

## 1. 실무 판단 기준: 3단계 의사결정 표

새 도메인을 모델링할 때는 항상 **1번 → 2번 → 3번 순서**로 검토한다.

| 단계 | 전략 | 언제 선택하나 | 경쟁사 사례 예 |
|------|------|---------------|----------------|
| **1** | **그대로 참조 (Reuse)** | 표준 어휘의 정의가 우리 의도와 정확히 일치할 때 | 문서 생성일 → `dcterms:created`<br/>팀 소속 → `org:memberOf`<br/>외부 배포 금지 → `odrl:Prohibition`<br/>폴더 읽기 권한 → `acl:Read` |
| **2** | **하위 확장 (Extend)** | 표준 개념의 일부이면서, 우리 도메인 특화 분류·규칙이 필요할 때 | `ex:DirectCompetitor rdfs:subClassOf org:Organization .`<br/>*(표준 아래에 하위 클래스로 연결)* |
| **3** | **신규 정의 (Mint New)** | 우리 서비스·회사에만 존재하는 고유한 비즈니스 개념·지표일 때 | `ex:threatLevel` (자체 위협도 등급)<br/>`ex:competesWith` (경쟁 관계) |

*(어떤 분야에 어떤 표준 어휘가 이미 있는지 전체 목록은 [V0. 표준 어휘 지도](00-INDEX-표준_어휘_지도.md)의 3절 카탈로그에서 바로 찾아볼 수 있다.)*

---

## 2. 표준 어휘를 레고 블록처럼 조합한 모습

실무 온톨로지는 하나의 거대한 자체 스키마가 아니라, 아래처럼 **여러 표준 어휘를 조합하고 우리 고유 개념(`ex:`)만 최소한으로 얹은 형태**가 가장 건강하다.

```turtle
@prefix org:     <http://www.w3.org/ns/org#> .
@prefix odrl:    <http://www.w3.org/ns/odrl/2/> .
@prefix prov:    <http://www.w3.org/ns/prov#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix ex:      <https://example.org/copilot#> .

# 1) 표준 하위 확장: 직접경쟁사는 W3C ORG의 Organization 하위 개념이다
ex:DirectCompetitor  rdfs:subClassOf  org:Organization .

# 2) 표준 그대로 참조 + 우리 고유 속성(ex:threatLevel)만 추가
ex:q4-report  dcterms:title       "2026 Q4 경쟁사 분석"@ko ; # Dublin Core (제목)
              prov:wasAttributedTo ex:strategy-team ;        # PROV-O (출처) + ORG (조직)
              ex:highlights       ex:competitor-a .          # 우리 고유 관계
```

---

## 3. 먼저 예측해보기 (Predict)
> 사내 경쟁사 리서치 지식 베이스를 새로 설계하면서 기획자가 아래 4가지 항목을 적어 왔다.
> 1. 리포트의 **제목과 작성일**
> 2. 담당자가 속한 **부서(전략팀)와 자회사 계층**
> 3. **"전략팀만 읽기 허용, 외부 공유 금지"** 정책
> 4. 우리 회사 전략실이 자체 기준으로 매기는 **경쟁사 위협도 등급(`high`/`medium`/`low`)**
>
> **질문**: 1~4번을 각각 **① 표준 참조(어떤 어휘?)** vs **② 자체 신규 정의(`ex:`)** 중 어디로 분류하는 것이 좋을까?

**확인 및 해설**

1. **제목과 작성일** → **표준 참조** (`dcterms:title`, `dcterms:created` 또는 `prov:generatedAtTime`)
2. **부서와 자회사 계층** → **표준 참조** (`org:Organization`, `org:OrganizationalUnit`, `org:hasSubOrganization`, `org:memberOf`)
3. **읽기 허용·외부 공유 금지** → **표준 참조** (정책·금지라면 `odrl:Permission`/`odrl:Prohibition`, 단순 폴더 접근제어라면 `acl:Read`)
4. **자체 경쟁사 위협도 등급** → **자체 신규 정의** (`ex:threatLevel` + SHACL `sh:in ("high" "medium" "low")`). 우리 조직 고유의 평가 기준이므로 직접 정의하는 것이 맞다.

> [!note] 개발·데이터 관점 짚고 가기: 외부 어휘 참조 시 주의점
> - **검색처**: [LOV (Linked Open Vocabularies)](https://lov.linkeddata.es/)와 [prefix.cc](https://prefix.cc/)에서 검증된 표준 어휘와 실제 채택 빈도를 먼저 확인한다.
> - **무분별한 `owl:imports` 주의**: 외부 온톨로지를 통째로 `owl:imports`하면 원치 않는 공리까지 따라와 추론이 무거워지거나 모순이 생길 수 있다. 실무에서는 **필요한 클래스·속성 IRI만 선별해 참조**하고, 팀의 프로파일(Profile) 문서에 사용 범위를 명시하는 패턴을 권장한다.

---

> **다음으로:** 이제 기반 표준 8종(RDF · RDFS · OWL · XSD · SPARQL · SHACL · SKOS · PROV-O)과 도메인 표준(ORG · ODRL · WAC), 그리고 표준 재사용 판단 기준까지 모두 마쳤다.
> **다음 문서**: [문서의 발행과 변경 기록](13-DCMI-문서의_발행과_변경_기록.md) — 전체 용어를 한눈에 복습하고 공식 스펙 링크를 확인한다.
