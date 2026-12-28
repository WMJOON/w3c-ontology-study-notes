# W3C 온톨로지 기초 필기노트 (`v0.5.3`)

**비개발 직군**(기획·PM·리서치·운영·도메인 담당자)이 코드를 직접 작성하지 않더라도, **W3C 표준 기반 온톨로지**(RDF · RDFS · OWL · SHACL · SPARQL)의 핵심 원리를 이해하고 개발팀·AI 에이전트와 같은 언어로 소통·검토할 수 있도록 정리한 공개 학습 노트(`w3c-ontology-study-notes`)입니다.

> **안내 (`v0.5.3`):** 직접 공부하며 정리하고 공유하기 위해 작성한 노트여서 아직 부족하거나 보완이 필요한 부분이 많습니다. 오탈자·표현 개선·오류 제보나 의견이 있다면 편하게 알려 주세요.
>
> **작성자 LinkedIn:** [무준 우 (LinkedIn)](https://www.linkedin.com/in/%EB%AC%B4%EC%A4%80-%EC%9A%B0-b5737a239/) · **변경 이력:** [CHANGELOG](docs/CHANGELOG.md)

---

## 이 노트에서 얻을 것

온톨로지를 이야기할 때 누군가는 도메인 용어와 분류표를 떠올리고, 누군가는 데이터의 관계와 추론 규칙을 떠올립니다. 이 노트는 **비개발 직군이 문법을 암기하지 않고도** “어떤 사실과 규칙이 어떤 결론으로 이어지는지”를 스스로 읽고 판단할 수 있도록 돕습니다.

읽고 나면 다음 질문을 실무에서 검토할 수 있는 것을 목표로 합니다.

- 분류·관계·개별 사실·공리는 각각 어떤 역할을 하며, 왜 구분해야 하는가?
- 주어진 사실과 규칙에서 어떤 결론이 따라오며, 무엇은 “없다”가 아니라 “아직 모른다”인가?
- 데이터 검증(SHACL)과 추론(OWL)은 어떻게 다르며, 언제 각각 필요한가?
- 개발자나 AI 에이전트가 만든 모델·쿼리·검증 결과를 어떤 기준으로 검토해야 하는가?
- 내 업무에 온톨로지를 도입할 이유와 고려해야 할 한계는 무엇인가?

## 읽는 방법

1. **코드보다 예시와 설명을 먼저 읽습니다.** Turtle·SPARQL·SHACL 문법을 외우기보다, 예시가 무엇을 표현하고 확인하려는 것인지 흐름 위주로 살펴봅니다.
2. **해설을 읽기 전에 먼저 예측해 봅니다.** `먼저 예측해 보기`나 `스스로 확인하기` 질문이 나오면 잠시 멈춰 자신의 답을 생각한 뒤 해설과 비교합니다.
3. **각 장 끝에서 자신의 말로 정리해 봅니다.** 무엇인지(What), 어떻게 읽고 검토하는지(How), 언제 쓰고 어떤 한계가 있는지(When/Why/Limit)를 점검합니다.
4. **익숙한 내 업무에 대입해 봅니다.** 본문의 시장조사·서비스 정책 대신 자신이 담당하는 업무를 떠올리고, 어떤 문장이 사실이고 어떤 문장이 규칙인지 나눠 봅니다.

---

## 목차

> **Part 1**(`notes/01-concepts/`)에서 온톨로지의 핵심 원리와 실무 설계 기준을 익히고, **실습 예제**(`notes/02-examples/`)에서 시장조사(OWA)·에이전틱 워크플로우(CWA + Provenance) 데이터와 쿼리를 직접 확인한 뒤, **Part 2**(`notes/03-standard-vocabularies/`)에서 실무 문서 검토에 필요한 W3C 표준 어휘를 레퍼런스로 꺼내 볼 수 있습니다.

### Part 1. 온톨로지 기초 (`notes/01-concepts/`)

| 장 | 모듈 | 제목 | 다루는 내용 |
|---|---|---|---|
| **1장** | M1 | [문제에서 출발하기](notes/01-concepts/01-문제에서_출발하기.md) | 사실과 의미의 구분, 경쟁사 시장조사 실무 질문 |
| **2장** | M2 | [온톨로지의 뼈대](notes/01-concepts/02-0-온톨로지의_뼈대.md) | 주어·술어·목적어(트리플), Turtle 읽기 기초, 분류와 개체 |
| | M2a | [빠진 가격 정보 확인](notes/01-concepts/02-1-빠진_가격정보_확인.md) | 필수값 누락 검사(SHACL)와 “미확인” vs “무료” 구분 |
| | M2b | [값의 종류 구분하기](notes/01-concepts/02-2-값의_종류_구분하기.md) | 가격·인원·주소·날짜 등 값의 자료형(XSD) 이해 |
| **3장** | M3 | [공통 의미와 개별 사실 나누기](notes/01-concepts/03-0-공통_의미와_개별_사실.md) | 공통 분류(`TBox`)·관계 규칙(`RBox`)·개별 사실(`ABox`), 폴더 구성, 정본 관리 팁 |
| | M3a | [정본 TTL과 테이블(CSV·XLSX) 변환](notes/01-concepts/03-1-정본_TTL과_테이블_변환.md) | 검증된 그래프 데이터를 엑셀·CSV 표로 펼치는 원리와 오차 방지 |
| | M3b | [실무에서 사용하는 도구와 라이브러리](notes/01-concepts/03-2-실무_도구와_라이브러리.md) | 검증·추론·조회·그래프 DB(Neo4j 등) 도구 지도 한눈에 보기 |
| **4장** | M4 | [관계형 추론의 동작](notes/01-concepts/04-0-관계형_추론의_동작.md) | 계층·대칭·전이·역관계·배타·관계 연쇄 규칙에서 결론이 따라오는 원리 |
| | M4a | [정보가 없을 때: CWA와 OWA](notes/01-concepts/04-1-정보가_없을_때.md) | 기록이 없을 때의 두 가지 해석(닫힌 세계 vs 열린 세계) |
| | M4b | [예시 ①: 서비스 정책 검토 (CWA)](notes/01-concepts/04-2-ex_1-서비스_정책_검토.md) | 권한·정책 시스템에서 분류와 개별 대상 구분하기 |
| | M4c | [예시 ②: 경쟁사 시장조사 (OWA)](notes/01-concepts/04-2-ex_2-경쟁사_시장조사.md) | 불완전한 시장조사 자료에서 분류와 개별 대상 구분하기 |
| **5장** | M5 | [필요한 정보 찾기](notes/01-concepts/05-0-필요한_정보_찾기.md) | AI·개발자가 만든 조회 쿼리를 기획 관점에서 검토하는 기준 |
| | M5a | [자주 묻는 질문 예시](notes/01-concepts/05-1-자주_묻는_질문_예시.md) | 가격·자료형·미확인·평균·경쟁 밀도 조회 사례 리뷰 |
| **6장** | M6 | [실무 판단과 설계](notes/01-concepts/06-0-실무_판단과_설계.md) | 도입 여부 판단, 운영 기준, 용어·분류·출처 관점 분리 |
| | M6a | [개념과 용어 정리하기](notes/01-concepts/06-1-개념과_용어_정리하기.md) | 팀 용어집·분류체계(SKOS)와 도메인 분류의 차이 |
| | M6b | [조사 출처와 이력 관리하기](notes/01-concepts/06-2-조사_출처와_이력_관리하기.md) | 조사 자료의 출처·담당자·신뢰도 이력(PROV-O) 관리 |
| **7장** | M7 | [직접 만드는 이름과 관계](notes/01-concepts/07-0-직접_만드는_이름과_관계.md) | 표준 어휘 재사용 vs 직접 정의 기준, 식별자(IRI) 관리 |
| | M7a | [관계 이름과 IRI 설계](notes/01-concepts/07-1-관계_이름과_IRI_설계.md) | 읽기 쉬운 속성 이름 패턴과 관계 방향 정하기 |
| | M7b | [발행·관측·사건 시점 구분하기](notes/01-concepts/07-2-발행_관측_사건_시점_구분.md) | 자료 발행일·조사 시점·사건 발생일 구분하기 |
| | M7c | [출처 재관측과 평가 이력](notes/01-concepts/07-3-출처_재관측과_평가_이력.md) | 같은 출처를 다시 조사할 때의 평가 이력 남기기 |
| **부록** | — | [용어 사전 및 참고 자료](notes/01-concepts/appendix-용어사전_참고자료.md) | 실무 표현 ↔ 온톨로지 용어 대조표, W3C 참고 문서 |

### 실습 예제 (`notes/02-examples/`)

Part 1의 가상 시장조사(OWA) 사례와, `P-Plan` + W3C `PROV-O`로 에이전틱 워크플로우의 오류 전파·총 리스크를 계산하는 실전 사례(CWA + Provenance) 모음입니다. ([전체 안내](notes/02-examples/README.md))

| 번호 | 예제 | 다루는 내용 |
|---|---|---|
| **1** | [시장조사 예제 (`01-market-research/`)](notes/02-examples/01-market-research/README.md) | 가상 경쟁사 요금제·경쟁 관계 `ABox` 데이터와 `SPARQL` 쿼리 5종 (OWA) |
| **2** | [에이전틱 워크플로우 예제 (`02-agentic-workflow/`)](notes/02-examples/02-agentic-workflow/README.md) | `P-Plan` + W3C `PROV-O` 4종 세트, 오류 전파·총 리스크·SPOF/CausalRCA 분석 `docs/` 5편 (CWA + Provenance) |
| **3** | [에이전트 작업 기억 예제 (`03-agent-memory/`)](notes/02-examples/03-agent-memory/README.md) | 결정·이슈·조치·회고·패턴·원칙 개체(Individual) 선언 및 실패 기억 `SHACL`·`SPARQL`·베이즈 분석 |
| **4** | [Work Memory 기반 워크플로 최적화 예제 (`04-trust-calibration-kpi/`)](notes/02-examples/04-trust-calibration-kpi/README.md) | 실행 이력 온톨로지(`p-plan`·`PROV-O`)·조건부 실패 확률·실행 그래프 `SPARQL`·`SHACL` 승인 게이트로 워크플로를 개선하고 효과 검증. 신뢰 보정 KPI 해석(이전 판) 포함 |
| **5** | [Agent System 골든셋 온톨로지 예제 (`05-agent-golden-set/`, 작업 중)](notes/02-examples/05-agent-golden-set/README.md) | 데이터 없는 골든셋 초본(`policy-draft`) TTL 선언 → 의도 후보 명확화(Disambiguation)·운영 `confidence` 분포 변화·`CandidateIntent` 감지 → 근거(Evidence) 출처 적합성·권한·Write 안전장치로 정답 계산 → `SHACL` 음성 테스트(41종), `SPARQL` 추출 및 6축 실행 기록 채점 실습 |

### Part 2. 표준 어휘 레퍼런스 (`notes/03-standard-vocabularies/`)

실무 `.ttl`·질의문·검증 문서를 리뷰할 때 자주 반복되는 핵심 표준 어휘와 경계·함정을 정리한 레퍼런스입니다.

| 번호 | 모듈 | 제목 | 다루는 내용 |
|---|---|---|---|
| **지도** | V0 | [표준 어휘 지도](notes/03-standard-vocabularies/00-INDEX-표준_어휘_지도.md) | 표준 어휘 스택 전체 지도와 역할 분담 한눈에 보기 |
| **01** | V1 | [RDF — 그래프 데이터 표현](notes/03-standard-vocabularies/01-RDF-그래프_데이터_표현.md) | 트리플·IRI·리터럴·`rdf:type` 등 바닥 데이터 모델 핵심 어휘 |
| **02** | V2 | [RDFS — 분류와 관계 계층](notes/03-standard-vocabularies/02-RDFS-분류와_관계_계층.md) | `subClassOf`·`subPropertyOf`·`domain`/`range`·라벨과 설명 |
| **03** | V3 | [OWL — 공리와 추론](notes/03-standard-vocabularies/03-OWL-공리와_추론.md) | 클래스·속성 공리(대칭·전이·역관계·배타·연쇄)와 추론 경계 |
| **04** | V4 | [XSD — 값의 자료형](notes/03-standard-vocabularies/04-XSD-값의_자료형.md) | 숫자·문자열·날짜·불리언 등 리터럴 자료형과 표기 주의점 |
| **05** | V5 | [SPARQL — 정보 조회](notes/03-standard-vocabularies/05-SPARQL-정보_조회.md) | `SELECT`·`OPTIONAL`·`FILTER`·집계 등 그래프 조회 핵심 패턴 |
| **06** | V6 | [SHACL — 데이터 검증](notes/03-standard-vocabularies/06-SHACL-데이터_검증.md) | `NodeShape`·`PropertyShape`·필수값/자료형/허용값 품질 게이트 |
| **07** | V7 | [SKOS — 개념과 용어 관리](notes/03-standard-vocabularies/07-SKOS-개념과_용어_관리.md) | `Concept`·`prefLabel`/`altLabel`·`broader`/`narrower` 용어집 설계 |
| **08** | V8 | [PROV-O — 출처와 이력 관리](notes/03-standard-vocabularies/08-PROV-O-출처와_이력_관리.md) | `Entity`·`Activity`·`Agent`로 조사 출처·담당자·생성 이력 남기기 |
| **09** | V9 | [ORG — 조직과 소속 관리](notes/03-standard-vocabularies/09-ORG-조직과_소속_관리.md) | 조직·부서·구성원·역할·소속 기간 표현 표준 어휘 |
| **10** | V10 | [ODRL — 이용 정책 표현](notes/03-standard-vocabularies/10-ODRL-이용_정책_표현.md) | 허용(`Permission`)·금지(`Prohibition`)·의무(`Duty`) 정책 모델링 |
| **11** | V11 | [WAC — 리소스 접근 관리](notes/03-standard-vocabularies/11-WAC-리소스_접근_관리.md) | 읽기·쓰기·제어 권한(`Authorization`)과 접근 제어 규칙 |
| **12** | V12 | [GUIDE — 표준 어휘 재사용](notes/03-standard-vocabularies/12-GUIDE-표준_어휘_재사용.md) | 기존 표준 어휘 탐색·재사용 기준과 자체 어휘와의 조합 원칙 |
| **13** | V13 | [DCMI — 문서의 발행과 변경 기록](notes/03-standard-vocabularies/13-DCMI-문서의_발행과_변경_기록.md) | `dcterms:created`·`issued`·`modified`·`publisher` 등 문서 메타데이터 |
| **14** | V14 | [OWL-Time — 시점과 기간 다루기](notes/03-standard-vocabularies/14-OWL-Time-시점과_기간_다루기.md) | 시점(`Instant`)·기간(`Interval`)과 시간 전후 관계 표현 |

### Part 2b. 커뮤니티 · 확장 어휘 (`notes/04-community-vocabularies/`)

W3C·DCMI 등 국제 표준화 기구의 공식 권고안은 아니지만, 표준 어휘의 빈자리를 메우기 위해 학계·실무 커뮤니티에서 널리 재사용되는 확장 어휘를 별도로 구분해 정리합니다.

| 번호 | 모듈 | 제목 | 다루는 내용 |
|---|---|---|---|
| **지도** | C0 | [커뮤니티 어휘 지도](notes/04-community-vocabularies/00-INDEX-커뮤니티_어휘_지도.md) | 공식 표준과 커뮤니티 확장 어휘의 구분 기준 및 주요 목록 |
| **01** | C1 | [P-Plan — 워크플로우와 계획 표현](notes/04-community-vocabularies/01-P-Plan-워크플로우와_계획_표현.md) | `PROV-O` 확장 — 워크플로우 계획(`Plan`)·단계(`Step`)·입출력 변수(`Variable`)와 실행 이력 연결 |

---

[**시작하기: M1. 문제에서 출발하기**](notes/01-concepts/01-문제에서_출발하기.md) — 사례의 사실과 관계를 살펴보며, 질문에 답하려면 어떤 전제가 필요한지 생각해 봅니다.
