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

W3C Organization Ontology(`http://www.w3.org/ns/org#`)의 전체 클래스·속성 44개를 정리했다.

### 자주 사용하는 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `org:Organization` | 조직 | 법인·기관·모임 등 모든 조직의 상위 클래스 | `ex:acme a org:Organization .` |
| `org:FormalOrganization` | 공식 법인 | 법적 인격(법인격)을 갖춘 공식 조직 | `ex:acmeCorp a org:FormalOrganization .` |
| `org:OrganizationalUnit` | 부서·팀 | 상위 조직 내부의 본부·부서·팀 | `ex:strategyTeam a org:OrganizationalUnit .` |
| `org:Site` | 사업장(거점) | 본사·지점·연구소 등 물리적 사업장 | `ex:seoulHQ a org:Site .` |
| `org:Membership` | 소속 관계 | 구성원–조직–역할–기간을 묶는 n항 소속 노드 | `ex:memKim2026 a org:Membership .` |
| `org:Role` | 역할(직무) | 조직 내 직무·역할 (예: 팀장, 검토자) | `ex:roleLead a org:Role .` |
| `org:Post` | 공식 직위 | 특정 사람과 독립된 공식 직위/자리 (예: CEO) | `ex:postCEO a org:Post .` |
| `org:subOrganizationOf` | 하위 조직 소속 | 하위 조직(자회사) → 상위 조직(모회사) 연결 | `ex:subCo org:subOrganizationOf ex:parentCo .` |
| `org:hasSubOrganization` | 하위 조직 보유 | `subOrganizationOf`의 역관계 (상위 → 하위) | `ex:parentCo org:hasSubOrganization ex:subCo .` |
| `org:unitOf` | 소속 조직(부서) | 내부 부서(`OrganizationalUnit`) → 소속 조직 연결 | `ex:strategyTeam org:unitOf ex:acmeCorp .` |
| `org:hasUnit` | 부서 보유 | `unitOf`의 역관계 (조직 → 내부 부서) | `ex:acmeCorp org:hasUnit ex:strategyTeam .` |
| `org:classification` | 조직 분류 | 업종·기관 유형 분류 코드(`skos:Concept`) 연결 | `ex:acmeCorp org:classification ex:SaaSIndustry .` |
| `org:identifier` | 공식 식별 번호 | 사업자등록번호·법인번호 등 공식 식별 코드 | `ex:acmeCorp org:identifier "123-45-67890" .` |
| `org:hasSite` | 사업장 보유 | 조직이 운영하는 사업장(`Site`) 연결 | `ex:acmeCorp org:hasSite ex:seoulHQ .` |
| `org:hasPrimarySite` | 주 사업장(본사) | 조직의 대표 본사 사업장 연결 | `ex:acmeCorp org:hasPrimarySite ex:seoulHQ .` |
| `org:memberOf` | 조직 소속(단순) | 사람/에이전트 → 소속 조직 단순 연결 | `ex:kim org:memberOf ex:strategyTeam .` |
| `org:hasMember` | 구성원 보유 | `memberOf`의 역관계 (조직 → 구성원) | `ex:strategyTeam org:hasMember ex:kim .` |
| `org:hasMembership` | 소속 관계 보유 | 사람/에이전트 → `org:Membership` 노드 연결 | `ex:kim org:hasMembership ex:memKim2026 .` |
| `org:member` | 소속 구성원 | `org:Membership` → 구성원 연결 | `ex:memKim2026 org:member ex:kim .` |
| `org:organization` | 소속 대상 조직 | `org:Membership` → 조직 연결 | `ex:memKim2026 org:organization ex:strategyTeam .` |
| `org:role` | 담당 역할 | `org:Membership` 또는 `Post` → `org:Role` 연결 | `ex:memKim2026 org:role ex:roleLead .` |
| `org:memberDuring` | 소속 기간 | `org:Membership`의 소속 기간(`time:Interval`) 연결 | `ex:memKim2026 org:memberDuring ex:period2026 .` |
| `org:headOf` | 조직 책임자 | 구성원이 특정 조직/부서의 장(책임자)임을 표시 | `ex:kim org:headOf ex:strategyTeam .` |
| `org:reportsTo` | 보고 대상 | 구성원 또는 직위의 보고 라인(상사) 연결 | `ex:park org:reportsTo ex:kim .` |

### 기타 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `org:OrganizationalCollaboration` | 조직 간 협업 | 둘 이상 조직이 함께 구성한 합작·컨소시엄 | `ex:aiConsortium a org:OrganizationalCollaboration .` |
| `org:ChangeEvent` | 조직 변동 사건 | 합병·분할·명칭 변경 등 조직 개편 사건 | `ex:merger2026 a org:ChangeEvent .` |
| `org:transitiveSubOrganizationOf` | 전이 하위 조직 | 손자회사까지 이어지는 전이 소속 관계 | `ex:grandSub org:transitiveSubOrganizationOf ex:parentCo .` |
| `org:linkedTo` | 조직 간 연결 | 상하위 외의 파트너십·제휴 등 일반 연결 | `ex:acmeCorp org:linkedTo ex:partnerCo .` |
| `org:purpose` | 설립 목적 | 조직의 설립 목적이나 주요 사업 영역 | `ex:strategyTeam org:purpose "시장 조사 및 전략 수립"@ko .` |
| `org:siteOf` | 사업장 소속 조직 | `hasSite`의 역관계 (`Site` → 조직) | `ex:seoulHQ org:siteOf ex:acmeCorp .` |
| `org:hasRegisteredSite` | 등기 소재지 | 법인의 공식 등기 주소 사업장 연결 | `ex:acmeCorp org:hasRegisteredSite ex:seoulHQ .` |
| `org:siteAddress` | 사업장 주소 | `Site`의 주소(`vCard` 등) 연결 | `ex:seoulHQ org:siteAddress ex:addrSeoul .` |
| `org:basedAt` | 근무 사업장 | 구성원이 상주·근무하는 `Site` 연결 | `ex:kim org:basedAt ex:seoulHQ .` |
| `org:location` | 세부 근무 위치 | 사무실 층·호실 등 단순 위치 문자열 | `ex:kim org:location "본관 12층"@ko .` |
| `org:roleProperty` | 역할 단축 속성 | `org:Role`에 대응하는 단축 속성 연결 | `ex:roleLead org:roleProperty ex:leads .` |
| `org:remuneration` | 보상·급여 | 소속·직위에 따른 보상·급여 정보 연결 | `ex:memKim2026 org:remuneration ex:compBandA .` |
| `org:hasPost` | 직위 보유(조직) | 조직이 보유한 공식 직위(`org:Post`) 연결 | `ex:acmeCorp org:hasPost ex:postCEO .` |
| `org:postIn` | 직위 소속 조직 | `hasPost`의 역관계 (`Post` → 조직) | `ex:postCEO org:postIn ex:acmeCorp .` |
| `org:holds` | 직위 재임 | 사람/에이전트가 현재 맡고 있는 `org:Post` 연결 | `ex:lee org:holds ex:postCEO .` |
| `org:heldBy` | 직위 재임자 | `holds`의 역관계 (`Post` → 사람/에이전트) | `ex:postCEO org:heldBy ex:lee .` |
| `org:changedBy` | 변동 원인 사건 | 기존 조직 → 변경 사건(`ChangeEvent`) 연결 | `ex:oldCo org:changedBy ex:merger2026 .` |
| `org:originalOrganization` | 변경 전 조직 | `ChangeEvent` → 변경 전 기존 조직 연결 | `ex:merger2026 org:originalOrganization ex:oldCo .` |
| `org:resultedFrom` | 생성 원인 사건 | 새 조직 → 원인 사건(`ChangeEvent`) 연결 | `ex:newCo org:resultedFrom ex:merger2026 .` |
| `org:resultingOrganization` | 변경 후 조직 | `ChangeEvent` → 변경 후 결과 조직 연결 | `ex:merger2026 org:resultingOrganization ex:newCo .` |

> 공식 스펙: [W3C The Organization Ontology](https://www.w3.org/TR/vocab-org/)

---

> **다음 어휘로 이동**: [30-V10-ODRL](10-ODRL-이용_정책_표현.md) — 조직(`org:`)에 이어, **"누가 어떤 문서에 무엇을 허용/금지받는가"** 정책과 권한을 표현하는 **ODRL**을 살펴본다.
