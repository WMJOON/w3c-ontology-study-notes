# Part 2. 표준 어휘 레퍼런스 (`notes/03-standard-vocabularies/`)

> **상위 목차:** [루트 README.md](../../README.md) · [notes/README.md](../README.md) · **이전:** [실습 예제](../02-examples/README.md) · **다음:** [Part 2b. 커뮤니티 어휘](../04-community-vocabularies/README.md)

실무 `.ttl`·질의문·검증 문서를 리뷰할 때 자주 반복되는 W3C · DCMI 핵심 표준 어휘와 경계·함정을 정리한 레퍼런스입니다.

| 번호 | 모듈 | 제목 | 다루는 내용 |
|---|---|---|---|
| **지도** | V0 | [표준 어휘 지도](00-INDEX-표준_어휘_지도.md) | 표준 어휘 스택 전체 지도와 역할 분담 한눈에 보기 |
| **01** | V1 | [RDF — 그래프 데이터 표현](01-RDF-그래프_데이터_표현.md) | 트리플·IRI·리터럴·`rdf:type` 등 바닥 데이터 모델 핵심 어휘 |
| **02** | V2 | [RDFS — 분류와 관계 계층](02-RDFS-분류와_관계_계층.md) | `subClassOf`·`subPropertyOf`·`domain`/`range`·라벨과 설명 |
| **03** | V3 | [OWL — 공리와 추론](03-OWL-공리와_추론.md) | 클래스·속성 공리(대칭·전이·역관계·배타·연쇄)와 추론 경계 |
| **04** | V4 | [XSD — 값의 자료형](04-XSD-값의_자료형.md) | 숫자·문자열·날짜·불리언 등 리터럴 자료형과 표기 주의점 |
| **05** | V5 | [SPARQL — 정보 조회](05-SPARQL-정보_조회.md) | `SELECT`·`OPTIONAL`·`FILTER`·집계 등 그래프 조회 핵심 패턴 |
| **06** | V6 | [SHACL — 데이터 검증](06-SHACL-데이터_검증.md) | `NodeShape`·`PropertyShape`·필수값/자료형/허용값 품질 게이트 |
| **07** | V7 | [SKOS — 개념과 용어 관리](07-SKOS-개념과_용어_관리.md) | `Concept`·`prefLabel`/`altLabel`·`broader`/`narrower` 용어집 설계 |
| **08** | V8 | [PROV-O — 출처와 이력 관리](08-PROV-O-출처와_이력_관리.md) | `Entity`·`Activity`·`Agent`로 조사 출처·담당자·생성 이력 남기기 |
| **09** | V9 | [ORG — 조직과 소속 관리](09-ORG-조직과_소속_관리.md) | 조직·부서·구성원·역할·소속 기간 표현 표준 어휘 |
| **10** | V10 | [ODRL — 이용 정책 표현](10-ODRL-이용_정책_표현.md) | 허용(`Permission`)·금지(`Prohibition`)·의무(`Duty`) 정책 모델링 |
| **11** | V11 | [WAC — 리소스 접근 관리](11-WAC-리소스_접근_관리.md) | 읽기·쓰기·제어 권한(`Authorization`)과 접근 제어 규칙 |
| **12** | V12 | [GUIDE — 표준 어휘 재사용](12-GUIDE-표준_어휘_재사용.md) | 기존 표준 어휘 탐색·재사용 기준과 자체 어휘와의 조합 원칙 |
| **13** | V13 | [DCMI — 문서의 발행과 변경 기록](13-DCMI-문서의_발행과_변경_기록.md) | `dcterms:created`·`issued`·`modified`·`publisher` 등 문서 메타데이터 |
| **14** | V14 | [OWL-Time — 시점과 기간 다루기](14-OWL-Time-시점과_기간_다루기.md) | 시점(`Instant`)·기간(`Interval`)과 시간 전후 관계 표현 |
