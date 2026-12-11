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

W3C ODRL 2.2(`http://www.w3.org/ns/odrl/2/`)의 핵심 모델과 어휘 전체를 범주별로 정리했다.

| 범주 | 어휘 목록 | 요약 역할 |
|------|-----------|-----------|
| **정책·규칙 클래스** | `odrl:Policy`, `odrl:Set`, `odrl:Offer`, `odrl:Agreement`, `odrl:Rule`, `odrl:Permission`, `odrl:Prohibition`, `odrl:Duty`, `odrl:ConflictTerm` (`odrl:perm`, `odrl:prohibit`, `odrl:invalid`) | 정책 유형(일반/제안/계약), 허용·금지·의무 규칙, 충돌 해결 전략 |
| **자산·주체·행위·제약 클래스** | `odrl:Asset`, `odrl:AssetCollection`, `odrl:Party`, `odrl:PartyCollection`, `odrl:Action`, `odrl:Constraint`, `odrl:LogicalConstraint`, `odrl:LeftOperand`, `odrl:Operator`, `odrl:RightOperand` | 대상 자원, 행위 주체, 행위, 조건식 및 논리 복합 제약 |
| **정책·규칙 연결 속성** | `odrl:uid`, `odrl:profile`, `odrl:inheritFrom`, `odrl:conflict`, `odrl:permission`, `odrl:prohibition`, `odrl:obligation`, `odrl:duty`, `odrl:consequence`, `odrl:remedy`, `odrl:action`, `odrl:target`, `odrl:assigner`, `odrl:assignee`, `odrl:function`, `odrl:relation`, `odrl:partOf`, `odrl:source`, `odrl:refinement` | 정책 구조, 위반 시 제재(`consequence`)·구제(`remedy`), 대상·주체·하위 정제 연결 |
| **제약 조건 속성** | `odrl:constraint`, `odrl:leftOperand`, `odrl:operator`, `odrl:rightOperand`, `odrl:rightOperandReference`, `odrl:dataType`, `odrl:unit`, `odrl:status`, `odrl:and`, `odrl:or`, `odrl:xone`, `odrl:andSequence` | "기간·지역·횟수" 조건식과 논리 결합(`and`/`or`/`xone`) |
| **대표 행위 (Action)** | `odrl:use`, `odrl:transfer`, `odrl:read`, `odrl:modify`, `odrl:distribute`, `odrl:reproduce`, `odrl:derive`, `odrl:archive`, `odrl:delete`, `odrl:display`, `odrl:execute`, `odrl:extract`, `odrl:index`, `odrl:present`, `odrl:attribute`, `odrl:compensate`, `odrl:inform`, `odrl:obtainConsent` | 허용·금지·의무 대상이 되는 표준 행위 어휘 |
| **비교 연산자 (Operator)** | `odrl:eq`, `odrl:neq`, `odrl:gt`, `odrl:gteq`, `odrl:lt`, `odrl:lteq`, `odrl:isA`, `odrl:hasPart`, `odrl:isPartOf`, `odrl:isAllOf`, `odrl:isAnyOf`, `odrl:isNoneOf` | 제약 조건의 좌변과 우변을 비교하는 표준 연산자 |

> 공식 스펙: [W3C ODRL Vocabulary & Expression 2.2](https://www.w3.org/TR/odrl-vocab/)
---

> **다음 어휘로 이동**: [31-V11-WAC](11-WAC-리소스_접근_관리.md) — 정책·라이선스 중심의 ODRL과 달리, 파일·리소스의 **읽기/쓰기/제어 접근권한(ACL)**을 가볍게 표현하는 **WAC**를 살펴본다.
