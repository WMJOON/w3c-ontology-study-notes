---
title: V9. ORG — 조직 · 부서 · 소속 · 역할 표준 어휘
module: V9
parent: "../../docs/04-목차.md"
prev: "[28-V8-PROV-O](08-PROV-O-출처와_이력_관리.md)"
next: "[30-V10-ODRL](10-ODRL-이용_정책_표현.md)"
estimated_time: 8분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 어휘, ORG, V9]
---

# V9. W3C ORG (The Organization Ontology)

> **소요 시간**: 약 8분 · **접두사**: `org:` · **공식 스펙**: [W3C ORG](https://www.w3.org/TR/vocab-org/) · **이전**: [28-V8-PROV-O](08-PROV-O-출처와_이력_관리.md) · **다음**: [30-V10-ODRL](10-ODRL-이용_정책_표현.md)

## 한 줄 정의
**ORG**는 기업(법인), 내부 부서(팀), 자회사 계층, 구성원 소속, 직책(역할) 등 **조직 구조 전반을 표현하는 W3C 표준 어휘**다.

- **답하는 질문**: "어느 조직 아래 어떤 부서·자회사가 있고, 누가 어떤 역할로 소속되어 있는가?"
- **비유**: 전사 **조직도 + 인사 소속 이력 테이블**의 표준 모델.

---

## 1. 자주 만나는 핵심 어휘 7개

| 어휘 | 자연어 뜻 | 경쟁사·계열사 사례 예 |
|------|-----------|------------------------|
| **`org:Organization`** | 독립된 법인·기업·기관 | `모회사X`, `자회사B`, `경쟁사 A` |
| **`org:OrganizationalUnit`** | 독립 법인이 아닌 내부 부서·팀 | `전략팀`, `AI기획팀` |
| **`org:hasSubOrganization`** | 상위 조직 → 하위 조직(자회사 등) 연결 | `모회사X → 자회사B` |
| **`org:hasUnit`** | 조직 → 내부 부서 연결 | `자회사B → 전략팀` |
| **`org:memberOf`** | 사람(Agent)이 어느 조직·팀에 속하는가 | `홍길동 → 전략팀` |
| **`org:Role`** | 조직 내 직책·역할 (사람과 분리해 관리) | `팀장`, `리서치 담당자`, `검토자` |
| **`org:Membership`** | "누가 · 어느 조직에서 · 어떤 역할로" 소속 관계 묶음 | 홍길동의 전략팀 팀장 소속 정보 |

---

## 2. 짧은 예시 읽기

```turtle
@prefix org:  <http://www.w3.org/ns/org#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix ex:   <https://example.org/copilot#> .

ex:parent-x       a                       org:Organization ;       # 모회사X는 독립 조직(법인)
                  rdfs:label              "모회사X"@ko ;
                  org:hasSubOrganization  ex:sub-b .               # 하위 조직으로 자회사B 보유

ex:sub-b          a                       org:Organization ;       # 자회사B도 독립 법인
                  rdfs:label              "자회사B"@ko ;
                  org:hasUnit             ex:strategy-team .       # 내부 부서로 전략팀 보유

ex:strategy-team  a                       org:OrganizationalUnit ; # 독립 법인이 아닌 내부 팀
                  rdfs:label              "전략팀"@ko .

ex:role-lead      a                       org:Role ;               # 직책(역할) 정의
                  rdfs:label              "팀장"@ko .

ex:hong-lead-2026 a                       org:Membership ;         # 소속 이력 묶음
                  org:member              ex:hong ;                # 누구: 홍길동
                  org:organization        ex:strategy-team ;       # 어디: 전략팀
                  org:role                ex:role-lead .           # 역할: 팀장
```

---

## 3. 먼저 예측해보기 (Predict)
> `ex:hong org:memberOf ex:strategy-team .`처럼 단순히 `memberOf`만 쓰면 간단한데, 위 예시에서는 굳이 **`org:Membership` 개체**를 하나 더 만들어 `member`, `organization`, `role`을 묶었다.
>
> **질문**: 홍길동이 **"2025년에는 리서치 담당자였다가, 2026년부터 팀장이 되었고, 동시에 TF 팀원도 겸직"**하는 상황을 표현하려면 왜 `org:memberOf`만으로는 부족할까?

**확인 및 해설**

- **이유**: `memberOf`는 "홍길동 ↔ 전략팀" 두 개체만 직접 잇는 1:1 화살표라서, 그 관계에 **"어떤 역할(팀장)로, 언제부터 언제까지"**라는 부가 정보를 붙일 자리가 없다.
- **`org:Membership`의 가치**: 소속 관계 자체를 하나의 개체(노드)로 승격시켜 두면, 같은 사람이 여러 팀에 다른 역할로 겸직하거나 연도별로 직책이 바뀌는 이력을 충돌 없이 정확하게 기록할 수 있다.

> [!note] 개발·데이터 관점 짚고 가기
> `org:Organization`은 `foaf:Agent` 및 `prov:Organization`의 하위 개념과 자연스럽게 호환된다. 따라서 [PROV-O](08-PROV-O-출처와_이력_관리.md)에서 `prov:wasAttributedTo ex:strategy-team`처럼 조직 개체를 그대로 출처 주체로 재사용할 수 있다.


---

## 4. 전체 어휘 한눈에 보기 (참고용)

W3C Organization Ontology(`http://www.w3.org/ns/org#`)의 전체 클래스·속성 44개를 항목별로 정리했다.

| 어휘 | 구분 | 설명 |
|---|---|---|
| `org:Organization` | 조직 · 클래스 | 법인·기관·모임 등 모든 조직의 상위 클래스 |
| `org:FormalOrganization` | 조직 · 클래스 | 법적 인격(법인격)을 갖춘 공식 조직 |
| `org:OrganizationalUnit` | 조직 · 클래스 | 상위 조직 내부의 부서·본부·팀 |
| `org:OrganizationalCollaboration` | 조직 · 클래스 | 둘 이상의 조직이 함께 구성한 합작·컨소시엄·프로젝트 |
| `org:Site` | 거점 · 클래스 | 본사·지점·연구소 등 조직의 물리적 사업장 |
| `org:Membership` | 소속 · 클래스 | 구성원–조직–역할–기간을 묶는 n항 소속 관계 노드 |
| `org:Role` | 소속 · 클래스 | 조직 내 직무·역할 (예: 팀장, 검토자) |
| `org:Post` | 소속 · 클래스 | 특정 사람과 독립적으로 존재하는 공식 직위/자리 (예: CEO) |
| `org:ChangeEvent` | 변동 · 클래스 | 합병·분할·명칭 변경 등 조직 구조 변경 사건 |
| `org:subOrganizationOf` | 조직 계층 | 하위 조직(자회사 등) → 상위 조직(모회사) 연결 |
| `org:hasSubOrganization` | 조직 계층 | `subOrganizationOf`의 역관계 (상위 → 하위 조직) |
| `org:transitiveSubOrganizationOf` | 조직 계층 | `subOrganizationOf`의 전이 확장 (손자회사까지 탐색) |
| `org:unitOf` | 조직 계층 | 내부 부서(`OrganizationalUnit`) → 소속 조직 연결 |
| `org:hasUnit` | 조직 계층 | `unitOf`의 역관계 (조직 → 내부 부서) |
| `org:linkedTo` | 조직 관계 | 상하위 외의 파트너십·제휴 등 일반 조직 간 연결 |
| `org:classification` | 조직 메타 | 업종·기관 유형 분류 코드(`skos:Concept`) 연결 |
| `org:identifier` | 조직 메타 | 사업자등록번호·법인번호 등 공식 식별 코드 |
| `org:purpose` | 조직 메타 | 조직의 설립 목적이나 주요 사업 영역 |
| `org:hasSite` | 거점 | 조직이 운영하는 사업장(`Site`) 연결 |
| `org:siteOf` | 거점 | `hasSite`의 역관계 (`Site` → 조직) |
| `org:hasPrimarySite` | 거점 | 조직의 주된 사업장(본사) 연결 |
| `org:hasRegisteredSite` | 거점 | 법인의 공식 등기 소재지 연결 |
| `org:siteAddress` | 거점 | `Site`의 주소(`vCard` 등) 연결 |
| `org:basedAt` | 거점 | 구성원이 상주·근무하는 `Site` 연결 |
| `org:location` | 거점 | 구성원의 사무실 위치·호실 등 단순 문자열 위치 |
| `org:memberOf` | 소속 | 사람/에이전트 → 소속 조직 단순 연결 |
| `org:hasMember` | 소속 | `memberOf`의 역관계 (조직 → 구성원) |
| `org:hasMembership` | 소속 | 사람/에이전트 → `org:Membership` 노드 연결 |
| `org:member` | 소속 | `org:Membership` → 구성원 연결 |
| `org:organization` | 소속 | `org:Membership` → 조직 연결 |
| `org:role` | 소속 | `org:Membership` 또는 `Post` → `org:Role` 연결 |
| `org:memberDuring` | 소속 | `org:Membership`의 소속 기간(`time:Interval`) 연결 |
| `org:roleProperty` | 소속 | `org:Role`에 대응하는 단축 속성 연결 |
| `org:headOf` | 소속 | 구성원이 특정 조직/부서의 책임자(장)임을 표시 |
| `org:reportsTo` | 소속 | 구성원 또는 직위의 보고 대상(상사) 연결 |
| `org:remuneration` | 소속 | 소속·직위에 따른 보상·급여 정보 |
| `org:hasPost` | 직위 | 조직이 보유한 공식 직위(`org:Post`) 연결 |
| `org:postIn` | 직위 | `hasPost`의 역관계 (`Post` → 조직) |
| `org:holds` | 직위 | 사람/에이전트가 현재 맡고 있는 `org:Post` 연결 |
| `org:heldBy` | 직위 | `holds`의 역관계 (`Post` → 사람/에이전트) |
| `org:changedBy` | 변동 이력 | 기존 조직 → 변경 사건(`ChangeEvent`) 연결 |
| `org:originalOrganization` | 변동 이력 | `ChangeEvent` → 변경 전 기존 조직 연결 |
| `org:resultedFrom` | 변동 이력 | 새로 생긴 조직 → 원인 사건(`ChangeEvent`) 연결 |
| `org:resultingOrganization` | 변동 이력 | `ChangeEvent` → 변경 후 결과 조직 연결 |

> 공식 스펙: [W3C The Organization Ontology](https://www.w3.org/TR/vocab-org/)
---

> **다음 어휘로 이동**: [30-V10-ODRL](10-ODRL-이용_정책_표현.md) — 조직(`org:`)에 이어, **"누가 어떤 문서에 무엇을 허용/금지받는가"** 정책과 권한을 표현하는 **ODRL**을 살펴본다.
