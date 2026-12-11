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

W3C ODRL 2.2(`http://www.w3.org/ns/odrl/2/`)의 핵심 클래스·속성·행위·연산자를 항목별로 정리했다.

| 어휘 | 구분 | 설명 |
|---|---|---|
| `odrl:Policy` | 정책 · 클래스 | 허용·금지·의무 규칙을 담는 정책 최상위 클래스 |
| `odrl:Set` | 정책 · 클래스 | 주체 미지정 일반 규칙 모음 정책 |
| `odrl:Offer` | 정책 · 클래스 | 제공자(`assigner`)가 조건을 제시하는 제안 정책 |
| `odrl:Agreement` | 정책 · 클래스 | 제공자와 수혜자(`assignee`)가 합의한 계약 정책 |
| `odrl:Rule` | 규칙 · 클래스 | `Permission`·`Prohibition`·`Duty`의 공통 상위 클래스 |
| `odrl:Permission` | 규칙 · 클래스 | 특정 행위를 **허용**하는 규칙 |
| `odrl:Prohibition` | 규칙 · 클래스 | 특정 행위를 **금지**하는 규칙 |
| `odrl:Duty` | 규칙 · 클래스 | 반드시 수행해야 하는 **의무** 규칙 |
| `odrl:ConflictTerm` | 정책 · 클래스 | 허용과 금지가 충돌할 때 우선순위 전략 (`odrl:perm`, `odrl:prohibit`, `odrl:invalid`) |
| `odrl:Asset` | 대상 · 클래스 | 정책이 적용되는 데이터·문서·서비스 자산 |
| `odrl:AssetCollection` | 대상 · 클래스 | 조건(`refinement`)으로 묶인 자산 집합 |
| `odrl:Party` | 주체 · 클래스 | 정책에 관여하는 사람·조직·에이전트 |
| `odrl:PartyCollection` | 주체 · 클래스 | 조건으로 묶인 주체 집합 |
| `odrl:Action` | 행위 · 클래스 | 허용·금지·의무의 대상이 되는 행위 |
| `odrl:Constraint` | 제약 · 클래스 | 좌변·연산자·우변으로 이루어진 조건식 |
| `odrl:LogicalConstraint` | 제약 · 클래스 | 여러 `Constraint`를 논리 연산자로 결합한 복합 조건 |
| `odrl:LeftOperand` | 제약 · 클래스 | 조건식의 좌변(예: `dateTime`, `spatial`, `count`) |
| `odrl:Operator` | 제약 · 클래스 | 조건식의 비교 연산자 |
| `odrl:RightOperand` | 제약 · 클래스 | 조건식의 우변 기준값 |
| `odrl:uid` | 정책 속성 | 정책·규칙·자산의 고유 식별자 |
| `odrl:profile` | 정책 속성 | 정책이 따르는 도메인 ODRL 프로필 IRI |
| `odrl:inheritFrom` | 정책 속성 | 상위 정책의 규칙을 상속받음 |
| `odrl:conflict` | 정책 속성 | 규칙 충돌 시 해결 전략(`ConflictTerm`) 지정 |
| `odrl:permission` | 정책 속성 | 정책에 포함된 `Permission` 규칙 연결 |
| `odrl:prohibition` | 정책 속성 | 정책에 포함된 `Prohibition` 규칙 연결 |
| `odrl:obligation` | 정책 속성 | 정책 전체에 부과된 독립 의무(`Duty`) 연결 |
| `odrl:duty` | 규칙 속성 | `Permission`을 행사하기 위해 선행/동반해야 하는 `Duty` 연결 |
| `odrl:consequence` | 규칙 속성 | `Duty` 미이행 시 발생하는 제재 `Duty` 연결 |
| `odrl:remedy` | 규칙 속성 | `Prohibition` 위반 시 취해야 할 구제 조치 `Duty` 연결 |
| `odrl:action` | 규칙 속성 | 규칙이 허용·금지·강제하는 행위 지정 |
| `odrl:target` | 규칙 속성 | 규칙이 적용되는 대상 `Asset` 지정 |
| `odrl:assigner` | 규칙 속성 | 정책을 발행·부여하는 주체 |
| `odrl:assignee` | 규칙 속성 | 정책의 적용을 받는 대상 주체 |
| `odrl:function` | 규칙 속성 | `assigner`·`assignee` 등 주체 역할 속성의 상위 속성 |
| `odrl:relation` | 규칙 속성 | `target` 등 자산 관계 속성의 상위 속성 |
| `odrl:partOf` | 집합 속성 | 개별 자산/주체가 속한 `Collection` 연결 |
| `odrl:source` | 집합 속성 | `AssetCollection`/`PartyCollection`의 원천 위치 |
| `odrl:refinement` | 제약 속성 | 행위·자산·주체 집합의 범위를 좁히는 세부 제약 |
| `odrl:constraint` | 제약 속성 | 규칙에 붙는 조건식(`Constraint`) 연결 |
| `odrl:leftOperand` | 제약 속성 | 조건식의 좌변 지정 |
| `odrl:operator` | 제약 속성 | 조건식의 비교 연산자 지정 |
| `odrl:rightOperand` | 제약 속성 | 조건식의 우변 리터럴/개체 값 지정 |
| `odrl:rightOperandReference` | 제약 속성 | 실행 시점에 조회할 외부 우변 값 URI 참조 |
| `odrl:dataType` | 제약 속성 | `rightOperand` 값의 자료형 지정 |
| `odrl:unit` | 제약 속성 | `rightOperand` 값의 측정 단위 지정 |
| `odrl:status` | 제약 속성 | 제약 조건의 현재 이행 상태 표시 |
| `odrl:and` | 논리 연산 | 목록의 모든 제약 조건을 동시에 만족해야 함 (AND) |
| `odrl:or` | 논리 연산 | 목록 중 하나 이상의 제약 조건을 만족해야 함 (OR) |
| `odrl:xone` | 논리 연산 | 목록 중 정확히 하나만 만족해야 함 (XOR) |
| `odrl:andSequence` | 논리 연산 | 목록의 제약 조건을 순서대로 모두 만족해야 함 |
| `odrl:use` | 대표 Action | 자산을 일반적인 방식으로 이용 |
| `odrl:transfer` | 대표 Action | 자산의 소유권 또는 권한을 타인에게 이전 |
| `odrl:read` | 대표 Action | 자산 내용을 읽기·조회 |
| `odrl:modify` | 대표 Action | 자산 내용을 변경·편집 |
| `odrl:delete` | 대표 Action | 자산을 영구 삭제 |
| `odrl:distribute` | 대표 Action | 자산을 외부 또는 제3자에게 배포 |
| `odrl:reproduce` | 대표 Action | 자산의 사본을 복제 |
| `odrl:derive` | 대표 Action | 기존 자산을 바탕으로 2차 파생물 생성 |
| `odrl:archive` | 대표 Action | 자산을 장기 보존용으로 아카이빙 |
| `odrl:display` | 대표 Action | 자산을 화면 등에 시각적으로 표시 |
| `odrl:execute` | 대표 Action | 소프트웨어·스크립트 자산을 실행 |
| `odrl:extract` | 대표 Action | 자산에서 일부 정보·데이터를 추출 |
| `odrl:index` | 대표 Action | 검색·조회를 위해 자산을 색인화 |
| `odrl:attribute` | 의무 Action | 원저작자·출처를 명시할 의무 |
| `odrl:compensate` | 의무 Action | 금전적·비금전적 대가를 지급할 의무 |
| `odrl:inform` | 의무 Action | 특정 주체에게 이용 사실을 통지할 의무 |
| `odrl:obtainConsent` | 의무 Action | 이용 전 명시적 동의를 획득할 의무 |
| `odrl:eq` | Operator | 좌변과 우변이 같음 (`=`) |
| `odrl:neq` | Operator | 좌변과 우변이 같지 않음 (`!=`) |
| `odrl:gt` | Operator | 좌변이 우변보다 큼 (`>`) |
| `odrl:gteq` | Operator | 좌변이 우변 이상임 (`>=`) |
| `odrl:lt` | Operator | 좌변이 우변보다 작음 (`<`) |
| `odrl:lteq` | Operator | 좌변이 우변 이하임 (`<=`) |
| `odrl:isA` | Operator | 좌변이 우변 클래스의 인스턴스임 |
| `odrl:hasPart` | Operator | 좌변 집합이 우변 원소를 포함함 |
| `odrl:isPartOf` | Operator | 좌변 원소가 우변 집합에 포함됨 |
| `odrl:isAllOf` | Operator | 좌변이 우변 집합의 모든 원소와 일치함 |
| `odrl:isAnyOf` | Operator | 좌변이 우변 집합의 원소 중 하나 이상과 일치함 |
| `odrl:isNoneOf` | Operator | 좌변이 우변 집합의 어떤 원소와도 일치하지 않음 |

> 공식 스펙: [W3C ODRL Vocabulary & Expression 2.2](https://www.w3.org/TR/odrl-vocab/)
---

> **다음 어휘로 이동**: [31-V11-WAC](11-WAC-리소스_접근_관리.md) — 정책·라이선스 중심의 ODRL과 달리, 파일·리소스의 **읽기/쓰기/제어 접근권한(ACL)**을 가볍게 표현하는 **WAC**를 살펴본다.
