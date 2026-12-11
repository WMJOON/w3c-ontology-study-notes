---
title: V10. ODRL — 정책 · 허용 · 금지 · 의무 표준 어휘
module: V10
parent: "../../docs/04-목차.md"
prev: "[29-V9-ORG](09-ORG-조직과_소속_관리.md)"
next: "[31-V11-WAC](11-WAC-리소스_접근_관리.md)"
estimated_time: 8분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 어휘, ODRL, 권한, V10]
---

# V10. W3C ODRL (Open Digital Rights Language)

> **소요 시간**: 약 8분 · **접두사**: `odrl:` · **공식 스펙**: [W3C ODRL 2.2](https://www.w3.org/TR/odrl-model/) · **이전**: [29-V9-ORG](09-ORG-조직과_소속_관리.md) · **다음**: [31-V11-WAC](11-WAC-리소스_접근_관리.md)

## 한 줄 정의
**ODRL**은 데이터·문서·콘텐츠에 대해 **누가(`assignee`) 무엇을(`target`) 할 수 있는지(`Permission`), 해서는 안 되는지(`Prohibition`), 반드시 지켜야 할 의무(`Duty`)가 무엇인지** 정책을 표현하는 W3C 표준 어휘다.

- **답하는 질문**: "이 데이터·리포트의 이용 권한, 외부 공유 금지, 출처 표기 의무 같은 정책을 어떻게 기계가 읽게 적을까?"
- **비유**: 데이터 거버넌스·라이선스 **정책 계약서**의 표준 포맷.

---

## 1. 자주 만나는 핵심 어휘 7개

| 어휘 | 자연어 뜻 | 경쟁사 리포트 사례 예 |
|------|-----------|------------------------|
| **`odrl:Policy`** (`Set` / `Agreement`) | 정책 규칙 묶음 (일반 정책 / 당사자 합의 계약) | `경쟁사 리포트 열람 정책` |
| **`odrl:Permission`** | **허용** 규칙 ("…해도 된다") | 전략팀은 리포트 읽기 허용 |
| **`odrl:Prohibition`** | **금지** 규칙 ("…하면 안 된다") | 외부 배포 금지 |
| **`odrl:Duty`** | **의무** 규칙 ("…해야 한다", 허용의 조건) | 인용 시 출처 표기 의무 |
| **`odrl:target`** | 정책이 적용되는 대상 자산(문서·데이터셋) | `ex:q4-competitor-report` |
| **`odrl:assignee`** | 권한·금지를 적용받는 주체 (사람·팀·역할) | `ex:strategy-team` (`org:` 연결) |
| **`odrl:action`** | 허용/금지 대상 행위 (`read`, `use`, `distribute`, `modify` 등) | `odrl:read`, `odrl:distribute` |

---

## 2. 짧은 예시 읽기

```turtle
@prefix odrl: <http://www.w3.org/ns/odrl/2/> .
@prefix ex:   <https://example.org/copilot#> .

ex:report-policy  a  odrl:Set ;                          # 정책 규칙 묶음
    odrl:permission [                                    # [허용 규칙]
        odrl:target    ex:q4-competitor-report ;         # 대상: Q4 경쟁사 리포트
        odrl:assignee  ex:strategy-team ;                # 주체: 전략팀 (V9 ORG와 그대로 연결)
        odrl:action    odrl:read ;                       # 행위: 읽기 허용
        odrl:duty [                                      # [부수 의무]
            odrl:action  odrl:attribute ;                # 조건: 인용 시 출처 표기 필수
        ] ;
    ] ;
    odrl:prohibition [                                   # [금지 규칙]
        odrl:target    ex:q4-competitor-report ;         # 대상: Q4 경쟁사 리포트
        odrl:assignee  ex:strategy-team ;                # 주체: 전략팀
        odrl:action    odrl:distribute ;                 # 행위: 외부 배포 금지
    ] .
```

---

## 3. 먼저 예측해보기 (Predict)
> 기획팀이 "AI 에이전트가 사내 경쟁사 리포트를 **요약(`read`)하는 것은 허용**하되, 외부 고객용 챗봇 응답으로 **직접 재배포(`distribute`)하는 것은 금지**하고 싶다"는 정책을 ODRL로 적으려 한다.
>
> **질문**: `odrl:permission`에 `odrl:read`만 적어 두는 것과, `odrl:prohibition`에 `odrl:distribute`를 명시적으로 추가하는 것은 실무 리뷰·감사 관점에서 어떤 차이가 있을까?

**확인 및 해설**

- **차이**: `permission`만 적어 두면 "배포는 아직 정책이 안 정해진 건가, 금지인 건가?"가 모호해진다(열린 세계). `odrl:prohibition`으로 `odrl:distribute`를 명시해 두면 **정책 위반 탐지 엔진이나 리뷰어가 "외부 배포는 명시적 금지"임을 즉시 판정**할 수 있다.
- **실무 포인트**: AI 에이전트 거버넌스처럼 "허용 목록" 못지않게 "명시적 금지(가드레일)"가 중요한 영역에서 `odrl:Prohibition`과 `odrl:Duty`가 빛을 발한다.

> [!note] 개발·데이터 관점 짚고 가기: ODRL의 제약 조건 (`odrl:constraint`)
> ODRL은 `odrl:constraint`를 통해 "2026-12-31까지만 열람 가능(`dateTime`)", "한국 리전 내부에서만 사용(`spatial`)" 같은 조건부 권한도 선언할 수 있다. 단, ODRL은 **정책을 표현하는 표준**이므로, 실제 차단 실행(Enforcement)은 애플리케이션이나 OPA/정책 엔진이 ODRL을 해석해 수행한다.


---

## 4. 전체 어휘 한눈에 보기 (참고용)

W3C ODRL 2.2(`http://www.w3.org/ns/odrl/2/`)의 핵심 클래스·속성·행위·연산자를 정리했다.

### 자주 사용하는 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `odrl:Policy` | 정책(상위) | 허용·금지·의무 규칙을 담는 정책 최상위 클래스 | `ex:policy1 a odrl:Policy .` |
| `odrl:Set` | 일반 정책 | 특정 주체 합의 없이 규칙 모음을 선언하는 정책 | `ex:internalRule a odrl:Set .` |
| `odrl:Offer` | 제안 정책 | 제공자(`assigner`)가 이용 조건을 제시하는 정책 | `ex:apiOffer a odrl:Offer .` |
| `odrl:Agreement` | 계약 정책 | 제공자와 수혜자(`assignee`)가 합의한 계약 정책 | `ex:partnerDeal a odrl:Agreement .` |
| `odrl:Permission` | 허용 규칙 | 특정 행위를 허용하는 규칙 | `[ a odrl:Permission ; odrl:action odrl:read ]` |
| `odrl:Prohibition` | 금지 규칙 | 특정 행위를 명시적으로 금지하는 규칙 | `[ a odrl:Prohibition ; odrl:action odrl:distribute ]` |
| `odrl:Duty` | 의무 규칙 | 반드시 이행해야 하는 의무·조건 규칙 | `[ a odrl:Duty ; odrl:action odrl:attribute ]` |
| `odrl:Asset` | 대상 자산 | 정책이 적용되는 데이터·문서·서비스 자산 | `ex:q4Report a odrl:Asset .` |
| `odrl:Party` | 행위 주체 | 정책에 관여하는 사람·조직·에이전트 | `ex:strategyTeam a odrl:Party .` |
| `odrl:Action` | 행위 | 허용·금지·의무의 대상이 되는 행위 클래스 | `odrl:read a odrl:Action .` |
| `odrl:Constraint` | 제약 조건 | 좌변·연산자·우변으로 이루어진 단일 조건식 | `[ a odrl:Constraint ; odrl:leftOperand odrl:dateTime ; ... ]` |
| `odrl:permission` | 허용 규칙 연결 | 정책에 포함된 `Permission` 규칙 연결 | `ex:policy1 odrl:permission _:perm1 .` |
| `odrl:prohibition` | 금지 규칙 연결 | 정책에 포함된 `Prohibition` 규칙 연결 | `ex:policy1 odrl:prohibition _:proh1 .` |
| `odrl:obligation` | 독립 의무 연결 | 정책 전체에 부과된 독립 `Duty` 연결 | `ex:policy1 odrl:obligation _:duty1 .` |
| `odrl:duty` | 동반 의무 연결 | `Permission` 행사 시 함께 지켜야 하는 `Duty` 연결 | `_:perm1 odrl:duty _:attrDuty .` |
| `odrl:action` | 대상 행위 | 규칙이 허용·금지·강제하는 행위 지정 | `_:perm1 odrl:action odrl:read .` |
| `odrl:target` | 대상 자산 연결 | 규칙이 적용되는 대상 `Asset` 지정 | `_:perm1 odrl:target ex:q4Report .` |
| `odrl:assigner` | 정책 부여자 | 정책을 발행·부여하는 주체 지정 | `_:perm1 odrl:assigner ex:securityTeam .` |
| `odrl:assignee` | 정책 수혜자 | 정책이 적용되는 대상 주체 지정 | `_:perm1 odrl:assignee ex:strategyTeam .` |
| `odrl:constraint` | 제약 조건 연결 | 규칙에 붙는 조건식(`Constraint`) 연결 | `_:perm1 odrl:constraint _:timeLimit .` |
| `odrl:leftOperand` | 좌변 지정 | 조건식의 좌변 항목 지정 | `_:timeLimit odrl:leftOperand odrl:dateTime .` |
| `odrl:operator` | 연산자 지정 | 조건식의 비교 연산자 지정 | `_:timeLimit odrl:operator odrl:lteq .` |
| `odrl:rightOperand` | 우변 값 지정 | 조건식의 우변 기준값 지정 | `_:timeLimit odrl:rightOperand "2026-12-31"^^xsd:date .` |
| `odrl:use` | 일반 이용 | 자산을 일반적인 방식으로 이용하는 행위 | `odrl:action odrl:use` |
| `odrl:read` | 읽기·조회 | 자산의 내용을 열람·조회하는 행위 | `odrl:action odrl:read` |
| `odrl:modify` | 수정·편집 | 자산의 내용을 변경·편집하는 행위 | `odrl:action odrl:modify` |
| `odrl:delete` | 삭제 | 자산을 영구 삭제하는 행위 | `odrl:action odrl:delete` |
| `odrl:distribute` | 외부 배포 | 자산을 외부 또는 제3자에게 배포하는 행위 | `odrl:action odrl:distribute` |
| `odrl:reproduce` | 복제 | 자산의 사본을 만드는 행위 | `odrl:action odrl:reproduce` |
| `odrl:attribute` | 출처 표기 의무 | 원저작자·출처를 명시해야 하는 의무 행위 | `odrl:action odrl:attribute` |
| `odrl:eq` | 같음(`=`) | 좌변과 우변이 같음 | `odrl:operator odrl:eq` |
| `odrl:neq` | 같지 않음(`!=`) | 좌변과 우변이 다름 | `odrl:operator odrl:neq` |
| `odrl:gt` | 초과(`>`) | 좌변이 우변보다 큼 | `odrl:operator odrl:gt` |
| `odrl:gteq` | 이상(`>=`) | 좌변이 우변 이상임 | `odrl:operator odrl:gteq` |
| `odrl:lt` | 미만(` < `) | 좌변이 우변보다 작음 | `odrl:operator odrl:lt` |
| `odrl:lteq` | 이하(`<=`) | 좌변이 우변 이하임 | `odrl:operator odrl:lteq` |

### 기타 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `odrl:Rule` | 규칙(상위) | `Permission`·`Prohibition`·`Duty`의 공통 상위 클래스 | `odrl:Permission rdfs:subClassOf odrl:Rule .` |
| `odrl:ConflictTerm` | 충돌 해결 전략 | 허용과 금지가 충돌할 때 우선순위 전략 (`perm`/`prohibit`/`invalid`) | `ex:policy1 odrl:conflict odrl:prohibit .` |
| `odrl:AssetCollection` | 자산 집합 | 조건(`refinement`)으로 묶인 자산 모음 | `ex:confidentialDocs a odrl:AssetCollection .` |
| `odrl:PartyCollection` | 주체 집합 | 조건으로 묶인 주체 모음 | `ex:externalVendors a odrl:PartyCollection .` |
| `odrl:LogicalConstraint` | 논리 복합 제약 | 여러 `Constraint`를 AND/OR/XOR로 결합한 조건 | `[ a odrl:LogicalConstraint ; odrl:and ( _:c1 _:c2 ) ]` |
| `odrl:LeftOperand` | 조건 좌변 | 조건식에서 비교 대상이 되는 속성(시간·지역·횟수 등) | `odrl:leftOperand odrl:spatial` |
| `odrl:Operator` | 비교 연산자 | 조건식의 좌변과 우변을 비교하는 연산자 | `odrl:operator odrl:eq` |
| `odrl:RightOperand` | 조건 우변 | 조건식의 비교 기준값 | `odrl:rightOperand "KR"` |
| `odrl:uid` | 고유 식별자 | 정책·규칙·자산의 고유 URI 식별자 | `ex:policy1 odrl:uid <https://example.org/p/1> .` |
| `odrl:profile` | 적용 프로필 | 정책이 따르는 도메인 ODRL 프로필 IRI | `ex:policy1 odrl:profile <https://example.org/odrl-profile> .` |
| `odrl:inheritFrom` | 정책 상속 | 상위 정책의 규칙을 그대로 상속받음 | `ex:teamPolicy odrl:inheritFrom ex:corpPolicy .` |
| `odrl:conflict` | 충돌 우선순위 | 허용·금지 충돌 시 적용할 해결 전략 지정 | `ex:policy1 odrl:conflict odrl:prohibit .` |
| `odrl:consequence` | 미이행 제재 | `Duty`를 지키지 않았을 때 발생하는 제재 `Duty` | `_:duty1 odrl:consequence _:penaltyDuty .` |
| `odrl:remedy` | 위반 구제 조치 | `Prohibition` 위반 시 취해야 할 구제 `Duty` | `_:proh1 odrl:remedy _:deleteDuty .` |
| `odrl:function` | 주체 역할(상위) | `assigner`·`assignee` 등 주체 연결 속성의 상위 속성 | `odrl:assignee rdfs:subPropertyOf odrl:function .` |
| `odrl:relation` | 자산 연결(상위) | `target` 등 자산 연결 속성의 상위 속성 | `odrl:target rdfs:subPropertyOf odrl:relation .` |
| `odrl:partOf` | 집합 소속 | 개별 자산·주체가 속한 `Collection` 연결 | `ex:doc1 odrl:partOf ex:confidentialDocs .` |
| `odrl:source` | 집합 원천 | `AssetCollection`/`PartyCollection`의 원천 위치 | `ex:confidentialDocs odrl:source <https://example.org/vault> .` |
| `odrl:refinement` | 세부 범위 한정 | 행위·자산·주체 집합의 범위를 좁히는 조건 | `ex:confidentialDocs odrl:refinement _:c1 .` |
| `odrl:rightOperandReference` | 우변 외부 참조 | 실행 시점에 조회할 외부 기준값 URI | `_:c1 odrl:rightOperandReference <https://example.org/limit> .` |
| `odrl:dataType` | 우변 자료형 | `rightOperand` 값의 자료형 명시 | `_:c1 odrl:dataType xsd:integer .` |
| `odrl:unit` | 우변 측정 단위 | `rightOperand` 값의 단위 지정 | `_:c1 odrl:unit <http://qudt.org/vocab/unit/DAY> .` |
| `odrl:status` | 제약 이행 상태 | 제약 조건의 현재 이행 상태 기록 | `_:c1 odrl:status "active" .` |
| `odrl:and` | 논리곱(AND) | 목록의 모든 제약을 동시에 만족해야 함 | `odrl:and ( _:c1 _:c2 )` |
| `odrl:or` | 논리합(OR) | 목록 중 하나 이상의 제약을 만족해야 함 | `odrl:or ( _:c1 _:c2 )` |
| `odrl:xone` | 배타논리합(XOR) | 목록 중 정확히 하나의 제약만 만족해야 함 | `odrl:xone ( _:c1 _:c2 )` |
| `odrl:andSequence` | 순차 논리곱 | 목록의 제약을 순서대로 모두 만족해야 함 | `odrl:andSequence ( _:step1 _:step2 )` |
| `odrl:transfer` | 권한·소유권 이전 | 자산의 소유권이나 권한을 타인에게 이전 | `odrl:action odrl:transfer` |
| `odrl:derive` | 2차 파생 | 기존 자산을 바탕으로 2차 저작물을 만드는 행위 | `odrl:action odrl:derive` |
| `odrl:archive` | 보관(아카이빙) | 자산을 장기 보존용으로 저장하는 행위 | `odrl:action odrl:archive` |
| `odrl:display` | 화면 표시 | 자산을 화면 등에 시각적으로 노출하는 행위 | `odrl:action odrl:display` |
| `odrl:execute` | 실행 | 소프트웨어·스크립트 자산을 실행하는 행위 | `odrl:action odrl:execute` |
| `odrl:extract` | 데이터 추출 | 자산에서 일부 데이터·정보를 뽑아내는 행위 | `odrl:action odrl:extract` |
| `odrl:index` | 색인화 | 검색·조회를 위해 자산을 색인하는 행위 | `odrl:action odrl:index` |
| `odrl:compensate` | 보상 지급 의무 | 금전적·비금전적 대가를 지급해야 하는 의무 행위 | `odrl:action odrl:compensate` |
| `odrl:inform` | 통지 의무 | 특정 주체에게 이용 사실을 알려야 하는 의무 행위 | `odrl:action odrl:inform` |
| `odrl:obtainConsent` | 동의 획득 의무 | 이용 전 명시적 동의를 받아야 하는 의무 행위 | `odrl:action odrl:obtainConsent` |
| `odrl:isA` | 유형 일치 | 좌변이 우변 클래스의 인스턴스임 | `odrl:operator odrl:isA` |
| `odrl:hasPart` | 원소 포함 | 좌변 집합이 우변 원소를 포함함 | `odrl:operator odrl:hasPart` |
| `odrl:isPartOf` | 집합 소속 | 좌변 원소가 우변 집합에 포함됨 | `odrl:operator odrl:isPartOf` |
| `odrl:isAllOf` | 집합 전체 일치 | 좌변이 우변 집합의 모든 원소와 일치함 | `odrl:operator odrl:isAllOf` |
| `odrl:isAnyOf` | 집합 일부 일치 | 좌변이 우변 집합의 원소 중 하나 이상과 일치함 | `odrl:operator odrl:isAnyOf` |
| `odrl:isNoneOf` | 집합 불일치 | 좌변이 우변 집합의 어떤 원소와도 일치하지 않음 | `odrl:operator odrl:isNoneOf` |

> 공식 스펙: [W3C ODRL Vocabulary & Expression 2.2](https://www.w3.org/TR/odrl-vocab/)

---

> **다음 어휘로 이동**: [31-V11-WAC](11-WAC-리소스_접근_관리.md) — 정책·라이선스 중심의 ODRL과 달리, 파일·리소스의 **읽기/쓰기/제어 접근권한(ACL)**을 가볍게 표현하는 **WAC**를 살펴본다.
