---
title: V11. WAC — 리소스 접근제어(ACL) 표준 어휘
module: V11
parent: "../../docs/04-목차.md"
prev: "[30-V10-ODRL](10-ODRL-이용_정책_표현.md)"
next: "[32-V12-표준-어휘-재사용-가이드](12-GUIDE-표준_어휘_재사용.md)"
estimated_time: 7분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 어휘, WAC, ACL, 권한, V11]
---

# V11. WAC (Web Access Control)

> **소요 시간**: 약 7분 · **접두사**: `acl:` · **공식 스펙**: [Solid / W3C WAC](https://solidproject.org/TR/wac) · **이전**: [30-V10-ODRL](10-ODRL-이용_정책_표현.md) · **다음**: [32-V12-표준-어휘-재사용-가이드](12-GUIDE-표준_어휘_재사용.md)

## 한 줄 정의
**WAC**는 특정 문서·폴더·데이터 리소스에 대해 **누가 읽기(`Read`) · 쓰기(`Write`) · 추가(`Append`) · 권한 제어(`Control`)를 할 수 있는지** 가볍게 선언하는 접근제어(ACL) 표준 어휘다.

- **답하는 질문**: "이 파일·폴더에 대해 누구에게 읽기/쓰기/관리자 권한을 줄 것인가?"
- **비유**: 구글 드라이브나 노션의 **공유 권한 설정(뷰어 · 편집자 · 관리자)**.

---

## 1. 자주 만나는 핵심 어휘 7개

| 어휘 | 자연어 뜻 | 실무 사례 예 |
|------|-----------|--------------|
| **`acl:Authorization`** | 하나의 접근권한 규칙 묶음 | `전략팀 리포트 읽기 권한` |
| **`acl:agent`** | 권한을 받는 **특정 개인/계정** | `ex:hong` (홍길동) |
| **`acl:agentGroup`** | 권한을 받는 **그룹/팀** | `ex:strategy-team` |
| **`acl:agentClass`** | 권한을 받는 **대상 부류** (예: 전체 공개 `foaf:Agent`) | `foaf:Agent` (누구나) |
| **`acl:accessTo`** | 권한이 적용되는 **특정 리소스(문서)** | `ex:q4-competitor-report` |
| **`acl:default`** | 폴더 하위 리소스에 **기본 상속**되는 권한 | `ex:competitor-reports-folder/` |
| **`acl:mode`** | 부여할 권한 종류 (`Read`, `Write`, `Append`, `Control`) | `acl:Read`, `acl:Write` |

---

## 2. 짧은 예시 읽기

```turtle
@prefix acl: <http://www.w3.org/ns/auth/acl#> .
@prefix ex:  <https://example.org/copilot#> .

ex:auth-team-read  a               acl:Authorization ;        # [규칙 1] 팀원 읽기 권한
                   acl:accessTo    ex:q4-competitor-report ;  # 대상: Q4 경쟁사 리포트
                   acl:agentGroup  ex:strategy-team ;         # 주체: 전략팀 전체
                   acl:mode        acl:Read .                 # 권한: 읽기(뷰어)

ex:auth-lead-ctrl  a               acl:Authorization ;        # [규칙 2] 팀장 전체 권한
                   acl:accessTo    ex:q4-competitor-report ;  # 대상: Q4 경쟁사 리포트
                   acl:agent       ex:hong ;                  # 주체: 홍길동 (팀장)
                   acl:mode        acl:Read , acl:Write , acl:Control . # 읽기·쓰기·권한관리
```

---

## 3. 헷갈리기 쉬운 경계: ODRL vs WAC, 언제 무엇을 쓰나?

| 비교 항목 | WAC (`acl:`) | ODRL (`odrl:`) |
|-----------|--------------|----------------|
| **초점** | 시스템의 **리소스 접근제어** (뷰어·편집자·관리자) | 비즈니스·법적 **이용 정책과 계약** (금지·의무·조건) |
| **금지·의무 표현** | 불가 (허용 목록만 적는 화이트리스트 방식) | 가능 (`Prohibition`, `Duty`, 기간·지역 제약) |
| **적합한 상황** | 폴더·문서·API 엔드포인트의 단순 읽기/쓰기 권한 | 데이터 라이선스, AI 학습 금지, 외부 반출 금지, 출처 표기 의무 |

---

## 4. 먼저 예측해보기 (Predict)
> 팀 폴더에 새 리서치 문서가 계속 추가된다. 홍길동(팀장)은 `acl:Write` 권한만 받아서 문서를 수정하고 있지만, 새 팀원에게 읽기 권한을 추가하려고 하자 권한이 거부되었다.
>
> **질문**: 홍길동이 다른 사람에게 접근권한을 부여·변경하려면 `acl:mode`에 어떤 권한이 추가로 필요할까?

**확인 및 해설**

- **정답**: **`acl:Control`** 권한이 필요하다.
- **이유**: WAC에서는 문서 내용을 고치는 권한(`acl:Write`)과, **권한 설정 자체를 편집하는 권한(`acl:Control`)**을 엄격히 분리한다. 구글 드라이브에서 "편집자"와 "소유자/공유 관리자"를 나누는 것과 같다.

> [!note] 개발·데이터 관점 짚고 가기: `acl:Append`의 쓰임새
> WAC에는 `Read`/`Write` 외에 **`acl:Append`**(추가 전용)가 있다. 기존 기록을 수정·삭제하지 못하고 새 로그만 쌓아야 하는 **감사 로그(Audit Log)나 수집 파이프라인 에이전트**에 최소 권한을 줄 때 매우 유용하다.


---

## 5. 전체 어휘 한눈에 보기 (참고용)

Solid Web Access Control(`http://www.w3.org/ns/auth/acl#`)의 전체 클래스·속성 20개를 정리했다.

### 자주 사용하는 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `acl:Authorization` | 접근 권한 규칙 | 주체·대상·권한 모드를 묶은 개별 ACL 규칙 | `<#readRule> a acl:Authorization .` |
| `acl:Read` | 읽기 권한 | 리소스 내용을 조회·읽기할 수 있는 권한 | `acl:mode acl:Read` |
| `acl:Write` | 쓰기 권한 | 리소스 내용을 수정·덮어쓰기·삭제할 수 있는 권한 | `acl:mode acl:Write` |
| `acl:Append` | 추가 전용 권한 | 기존 내용 수정·삭제 없이 새 데이터만 덧붙이는 권한 | `acl:mode acl:Append` |
| `acl:Control` | 권한 관리(제어) | 리소스의 ACL 설정 자체를 읽고 수정하는 관리자 권한 | `acl:mode acl:Control` |
| `acl:AuthenticatedAgent` | 인증된 사용자 전체 | 로그인(인증)을 거친 모든 사용자를 가리키는 특수 집단 | `acl:agentClass acl:AuthenticatedAgent` |
| `acl:agent` | 특정 주체 | 권한을 부여할 특정 개인·에이전트 WebID 지정 | `acl:agent <https://example.org/users/kim#me>` |
| `acl:agentClass` | 주체 집단 | 권한을 부여할 집단 클래스 지정 (`foaf:Agent` 등) | `acl:agentClass foaf:Agent` |
| `acl:agentGroup` | 사용자 그룹 | 권한을 부여할 그룹(`vcard:Group`) 지정 | `acl:agentGroup <https://example.org/groups/strategy#this>` |
| `acl:accessTo` | 적용 대상 리소스 | 규칙이 직접 적용되는 파일·폴더 URI 지정 | `acl:accessTo <https://example.org/reports/q4.ttl>` |
| `acl:default` | 하위 기본 상속 권한 | 폴더 하위의 새·기존 리소스에 상속될 기본 권한 지정 | `acl:default <https://example.org/reports/>` |
| `acl:mode` | 부여 권한 모드 | 규칙이 허용하는 접근 모드 연결 | `acl:mode acl:Read, acl:Append` |

### 기타 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `acl:Access` | 접근 모드(상위) | `Read`·`Write`·`Append`·`Control`의 상위 클래스 | `acl:Read rdfs:subClassOf acl:Access .` |
| `acl:Origin` | 웹 앱 출처 | 요청을 보낸 웹 애플리케이션의 Origin(도메인) | `<https://app.example.org> a acl:Origin .` |
| `acl:origin` | 허용 웹 앱 출처 | 접근을 허용할 웹 앱 Origin 제한 | `acl:origin <https://app.example.org>` |
| `acl:owner` | 소유자 *(구버전)* | 리소스 소유자 지정 (현재는 `acl:Control` 권장) | `acl:owner <https://example.org/users/admin#me>` |
| `acl:accessToClass` | 적용 대상 클래스 | 특정 클래스에 속한 리소스들에 일괄 적용 | `acl:accessToClass ex:PublicReport` |
| `acl:defaultForNew` | 신규 상속 *(구버전)* | `acl:default`의 구버전 명칭 (현재 비권장) | `acl:defaultForNew <https://example.org/reports/>` |
| `acl:accessControl` | ACL 문서 연결 | 리소스와 해당 리소스의 ACL 설정 문서 연결 | `ex:doc1 acl:accessControl ex:doc1Acl .` |
| `acl:delegates` | 권한 위임 | 특정 주체가 다른 주체에게 권한 대행을 위임함을 표시 | `ex:kim acl:delegates ex:assistantBot .` |

> 공식 스펙: [Solid Web Access Control (WAC)](https://solidproject.org/TR/wac)

---

> **다음 모듈로 이동**: [32-V12-표준-어휘-재사용-가이드](12-GUIDE-표준_어휘_재사용.md) — Part 2의 마무리로, 이 방대한 표준 어휘들 앞에서 **"참조할지, 확장할지, 새로 정의할지"** 판단하는 실무 기준을 정리한다.
