---
title: V0. 표준 어휘 지도 — 8가지 표준은 어떻게 역할을 나누나
module: V0
parent: "../../docs/04-목차.md"
prev: "[출처 재관측과 평가 이력](../01-concepts/07-3-출처_재관측과_평가_이력.md)"
next: "[21-V1-RDF](01-RDF-그래프_데이터_표현.md)"
estimated_time: 5분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 강의, 어휘, V0]
---

# V0. 표준 어휘 지도: 8가지 표준은 어떻게 역할을 나누나

> **소요 시간**: 약 5분 · **목차**: [목차 (README)](../../README.md) · **이전**: [출처 재관측과 평가 이력](../01-concepts/07-3-출처_재관측과_평가_이력.md) · **다음**: [21-V1-RDF](01-RDF-그래프_데이터_표현.md)

Part 1(M0–M7)에서 온톨로지의 원리, 실제 미니 문법(Worked Example), 그리고 도입 판단 기준을 익혔다.
이제 **Part 2는 실무 문서(`.ttl`, 질의문, 검증 파일)를 리뷰할 때 필요한 어휘를 꺼내 보는 표준 어휘 레퍼런스**다. 각 표준에서 **실무에서 80% 이상 반복되는 핵심 어휘 5~8개**와 **자주 틀리는 경계·함정**에 집중한다.

---

## 1. 본 필기노트에서 다루는 표준 어휘 트랙 (V1–V14)

| 순서 | 표준 | 접두사 | 한 줄 역할 | 언제 꺼내 쓰나 | 공식 스펙 |
|------|------|--------|------------|----------------|-----------|
| **V1** | [RDF](01-RDF-그래프_데이터_표현.md) | `rdf:` | 모든 사실을 **주어·술어·목적어(트리플)**로 적는 바닥 모델 | 모든 온톨로지 파일의 기본 뼈대 | [W3C RDF 1.1](https://www.w3.org/TR/rdf11-concepts/) |
| **V2** | [RDFS](02-RDFS-분류와_관계_계층.md) | `rdfs:` | **클래스·관계 계층**과 사람이 읽을 이름(`label`) 정의 | 기본 개념 계층과 문서화 | [W3C RDFS 1.1](https://www.w3.org/TR/rdf-schema/) |
| **V3** | [OWL](03-OWL-공리와_추론.md) | `owl:` | `Class`·`ObjectProperty`·`DatatypeProperty`와 **추론 공리** 선언 | 관계 규칙으로 새 사실을 도출할 때 | [W3C OWL 2](https://www.w3.org/TR/owl2-overview/) |
| **V4** | [XSD](04-XSD-값의_자료형.md) | `xsd:` | `DatatypeProperty` 리터럴의 **자료형(숫자·날짜·불리언·URI)** 표준 지정 | 비교·정렬·SHACL 타입 검증의 기준 | [W3C XSD 1.1](https://www.w3.org/TR/xmlschema11-2/) |
| **V5** | [SPARQL](05-SPARQL-정보_조회.md) | *(질의어)* | 그래프에서 조건에 맞는 답을 찾는 **질의 언어** | 역량 질문 실행, 데이터 변환·집계 | [W3C SPARQL 1.1](https://www.w3.org/TR/sparql11-query/) |
| **V6** | [SHACL](06-SHACL-데이터_검증.md) | `sh:` | 저장된 그래프가 필수값·허용값 정책을 지키는지 **검증** | 데이터 품질 게이트, CI 검증 | [W3C SHACL](https://www.w3.org/TR/shacl/) |
| **V7** | [SKOS](07-SKOS-개념과_용어_관리.md) | `skos:` | **분류체계(택소노미)·동의어·용어집**을 표준화해 관리 | 카테고리 트리, 동의어 사전, 태그 체계 | [W3C SKOS](https://www.w3.org/TR/skos-reference/) |
| **V8** | [PROV-O](08-PROV-O-출처와_이력_관리.md) | `prov:` | 데이터가 **어디서, 누가, 어떤 활동으로** 만들었는지 기록 | 리서치 근거 추적, AI/파이프라인 감사 이력 | [W3C PROV-O](https://www.w3.org/TR/prov-o/) |
| **V9** | [ORG](09-ORG-조직과_소속_관리.md) | `org:` | 법인·부서·하위 조직·소속(`Membership`)·역할(`Role`) 표현 | 조직도, 계열사 계층, 담당자 역할 관리 | [W3C ORG](https://www.w3.org/TR/vocab-org/) |
| **V10** | [ODRL](10-ODRL-이용_정책_표현.md) | `odrl:` | 허용(`Permission`)·금지(`Prohibition`)·의무(`Duty`) 정책 표현 | 데이터 거버넌스, 외부 공유 금지, AI 가드레일 | [W3C ODRL](https://www.w3.org/TR/odrl-model/) |
| **V11** | [WAC](11-WAC-리소스_접근_관리.md) | `acl:` | 리소스 단위 `Read`·`Write`·`Append`·`Control` 접근제어 | 폴더·문서·로그의 단순 뷰어/편집자 권한 | [Solid WAC](https://solidproject.org/TR/wac) |
| **V12** | [재사용 가이드](12-GUIDE-표준_어휘_재사용.md) | — | **참조(Reuse) vs 확장(Extend) vs 신규 정의(Mint)** 판단 기준 | "표준을 가져다 쓸까, 새로 만들까?" 결정할 때 | [LOV 디렉토리](https://lov.linkeddata.es/) |
| **V13** | [문서의 발행과 변경 기록](13-DCMI-문서의_발행과_변경_기록.md) | `dcterms:` | 제목·발행일·수정일 등 자료 메타데이터 | 출처 문서의 발행 정보를 기록할 때 | [DCMI Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/) |
| **V14** | [시점과 기간 다루기](14-OWL-Time-시점과_기간_다루기.md) | `time:` | 시점·기간과 시간 관계 | 유효기간과 기간 사이의 관계를 표현할 때 | [W3C OWL-Time](https://www.w3.org/TR/owl-time/) |

---

## 2. 실무에서 자주 참조하는 표준 어휘 전체 지도 (분야별 카탈로그)

온톨로지 생태계에는 W3C·OGC·ISO 등 국제 기구가 검증해 둔 표준 어휘가 분야별로 방대하게 쌓여 있다. **새로운 개념을 자체 네임스페이스(`ex:`)로 만들기 전에, 아래 지도에서 이미 존재하는 표준이 있는지 먼저 확인**하는 습관이 중요하다. *(재사용 vs 신규 정의 판단 기준은 [V12](12-GUIDE-표준_어휘_재사용.md)에서 다룬다.)*

### 2.1 메타데이터 · 출처 · 데이터 거버넌스
| 어휘 (공식 스펙) | 접두사 | 표준/주체 | 주요 용도 |
|------------------|--------|-----------|-----------|
| **[PROV-O](https://www.w3.org/TR/prov-o/)** | `prov:` | W3C | 데이터·문서의 생성 활동, 파생 관계, 책임 주체(출처) 추적 |
| **[Dublin Core Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/)** | `dcterms:` | DCMI | 제목(`title`), 작성자(`creator`), 생성일(`created`), 출처(`source`), 라이선스 등 범용 문서 메타데이터 |
| **[DCAT](https://www.w3.org/TR/vocab-dcat-3/)** | `dcat:` | W3C | 데이터셋(`Dataset`), 배포 파일(`Distribution`), 데이터 카탈로그·API 목록 기술 |
| **[DQV](https://www.w3.org/TR/vocab-dqv/)** | `dqv:` | W3C | 데이터 품질 지표(완전성·신선도·정확도 등)와 측정 결과 표현 |
| **[VoID](https://www.w3.org/TR/void/)** | `void:` | W3C | RDF 데이터셋 자체의 규모, 엔드포인트, 링크셋(Linkset) 기술 |
| **[PAV](https://pav-ontology.github.io/pav/)** | `pav:` | 학계/실무 | PROV-O 경량 확장 — 저작(`authoredBy`), 큐레이션(`curatedBy`), 수집(`retrievedFrom`) 구분 |
| **[P-Plan](../04-community-vocabularies/01-P-Plan-워크플로우와_계획_표현.md)** | `p-plan:` | 학계/커뮤니티 | PROV-O 확장 — 워크플로우 계획(`Plan`)·단계(`Step`)·입출력 변수(`Variable`)와 실행 이력 연결 *(별도 해설: [커뮤니티 어휘 지도](../04-community-vocabularies/00-INDEX-커뮤니티_어휘_지도.md))* |

### 2.2 조직 · 사람 · 권한 · 프라이버시
| 어휘 (공식 스펙) | 접두사 | 표준/주체 | 주요 용도 |
|------------------|--------|-----------|-----------|
| **[W3C ORG](https://www.w3.org/TR/vocab-org/)** | `org:` | W3C | 법인(`Organization`), 부서(`OrganizationalUnit`), 하위 조직, 소속(`Membership`), 역할(`Role`) |
| **[FOAF](http://xmlns.com/foaf/spec/)** | `foaf:` | 커뮤니티 표준 | 사람(`Person`), 에이전트, 이름, 이메일, 지인·소속 네트워크 |
| **[vCard Ontology](https://www.w3.org/TR/vcard-rdf/)** | `vcard:` | W3C | 주소, 전화번호, 이메일, 직함 등 연락처 카드 정보 |
| **[ODRL](https://www.w3.org/TR/odrl-model/)** | `odrl:` | W3C | 허용(`Permission`), 금지(`Prohibition`), 의무(`Duty`) 기반 정책·권한·라이선스 |
| **[Web Access Control (WAC)](https://solidproject.org/TR/wac)** | `acl:` | Solid / W3C | 리소스 단위 `Read` / `Write` / `Control` 접근제어(ACL) |
| **[DPV](https://w3c.github.io/dpv/dpv/)** | `dpv:` | W3C CG | 개인정보 처리 목적, 법적 근거, 동의, 보유 기간 등 **프라이버시·규제 준수** 어휘 |
| **[Creative Commons](https://creativecommons.org/ns)** | `cc:` | Creative Commons | 콘텐츠·데이터 저작권 및 재사용 라이선스 조건 |

### 2.3 분류체계 · 용어집 · 언어
| 어휘 (공식 스펙) | 접두사 | 표준/주체 | 주요 용도 |
|------------------|--------|-----------|-----------|
| **[SKOS](https://www.w3.org/TR/skos-reference/)** | `skos:` | W3C | 택소노미, 카테고리 트리(`broader`/`narrower`), 동의어(`altLabel`), 분류 지침(`scopeNote`) |
| **[SKOS-XL](https://www.w3.org/TR/skos-reference/#xl)** | `skosxl:` | W3C | 라벨(용어) 자체를 별도 개체로 취급해 약어·번역·변경 이력을 붙일 때 |
| **[OntoLex-Lemon](https://www.w3.org/2016/05/ontolex/)** | `ontolex:` | W3C CG | 다국어 사전, 형태소·품사, 자연어 어휘와 온톨로지 개념 매핑 |

### 2.4 시간 · 공간 · 단위 · 센서/IoT
| 어휘 (공식 스펙) | 접두사 | 표준/주체 | 주요 용도 |
|------------------|--------|-----------|-----------|
| **[OWL-Time](https://www.w3.org/TR/owl-time/)** | `time:` | W3C | 시점(`Instant`), 기간(`Interval`), 전후 관계(`before`/`after`), 반복 주기 |
| **[GeoSPARQL](https://www.ogc.org/standard/geosparql/)** | `geo:` | OGC | 위경도·폴리곤 지오메트리와 공간 위상 관계(포함·인접·교차) |
| **[QUDT](https://qudt.org/)** | `qudt:` | QUDT.org | 물리량(길이·무게·전력·통화)과 측정 단위(`unit:`)의 표준화·변환 |
| **[SOSA / SSN](https://www.w3.org/TR/vocab-ssn/)** | `sosa:` / `ssn:` | W3C / OGC | 센서, 관측값(`Observation`), 액추에이터, IoT 디바이스 스트림 |

### 2.5 비즈니스 · 커머스 · 통계 · 산업
| 어휘 (공식 스펙) | 접두사 | 표준/주체 | 주요 용도 |
|------------------|--------|-----------|-----------|
| **[Schema.org](https://schema.org/)** | `schema:` | Google·MS 등 | 상품, 가격, 회사, 리뷰, FAQ, 이벤트 등 웹·비즈니스 전반의 범용 어휘 |
| **[GoodRelations](http://www.heppnetz.de/projects/goodrelations/)** | `gr:` | Hepp / Schema 통합 | 이커머스 오퍼, 가격 조건, 결제·배송 수단, 영업시간 |
| **[RDF Data Cube](https://www.w3.org/TR/vocab-data-cube/)** | `qb:` | W3C | 다차원 통계표, KPI 지표, 시계열 집계 데이터 모델링 |
| **[FIBO](https://spec.edmcouncil.org/fibo/)** | `fibo:` | EDM Council | 금융 상품, 법인 지배구조, 계약, 리스크 등 금융 산업 표준 온톨로지 |
| **[GS1 Web Vocabulary](https://www.gs1.org/voc/)** | `gs1:` | GS1 | 유통·물류·공급망의 상품 식별(GTIN), 배치, 원산지 추적 |

### 2.6 학술 · 의료 · 문화 · 공공
| 어휘 (공식 스펙) | 접두사 | 표준/주체 | 주요 용도 |
|------------------|--------|-----------|-----------|
| **[BIBO](https://www.dublincore.org/specifications/bibo/)** | `bibo:` | 커뮤니티 표준 | 논문, 보고서, 책, 인용 등 서지(Bibliography) 정보 |
| **[CIDOC-CRM](https://cidoc-crm.org/)** | `crm:` | ISO 21127 | 박물관·도서관·문화유산·역사 사건과 산출물 모델링 |
| **[FHIR RDF](https://hl7.org/fhir/rdf.html)** / SNOMED CT | `fhir:` / `sct:` | HL7 / SNOMED | 전자의무기록(EMR), 진단·처방·임상 용어 체계 |
| **[ELI](https://op.europa.eu/en/web/eu-vocabularies/eli)** | `eli:` | EU | 법령·조항·개정 이력 식별 및 구조화 |

### 2.7 상위(기초) 온톨로지 (Upper Ontologies)
여러 부서·도메인의 온톨로지를 하나의 큰 틀 아래 정렬할 때 쓰는 최상위 개념 뼈대다.

| 온톨로지 | 특징 | 언제 참고하나 |
|----------|------|---------------|
| **[BFO](https://basic-formal-ontology.org/)** *(ISO/IEC 21838-2)* | 사물(Continuant)과 과정/사건(Occurrent)을 엄격히 구분 | 과학·의료·제조·국방 등 대규모 정밀 도메인 통합 |
| **[DOLCE](http://www.loa.istc.cnr.it/dolce/overview.html)** | 인지·언어적 직관과 사회적 실체(역할·계약) 모델링에 강함 | 서비스·사회·법률·기획 도메인 |
| **[gist](https://www.semanticarts.com/gist/)** *(Semantic Arts)* | 기업(Enterprise) 실무에 불필요한 철학을 덜어낸 경량 상위 온톨로지 | 전사 엔터프라이즈 지식 그래프 구축 시 실무 참고 |

### 2.8 표준 어휘 찾아보는 곳
- **LOV (Linked Open Vocabularies)** — https://lov.linkeddata.es/ (키워드로 검증된 표준 어휘 검색)
- **prefix.cc** — https://prefix.cc/ (`dcterms:`, `org:` 같은 접두사의 공식 네임스페이스 URI 조회)
- **Schema.org** — https://schema.org/ (일반 비즈니스·웹 개념 확인)

---

## 3. XSD 자료형 목록

### 3.1 자주 쓰는 자료형 한눈에 보기

XSD에는 앞의 세 가지보다 많은 자료형이 있다. 아래는 시장조사와 데이터 검토에서 먼저 만날 수 있는 것들이다. 예시는 표기법을 설명하기 위한 가상의 값이다. [W3C XSD 자료형 명세](https://www.w3.org/TR/xmlschema11-2/)

| 자료형 | 한글명 | 예시 | 사용할 수 있는 값 |
|---|---|---|---|
| `xsd:string` | 문자열 | `"서울특별시 예시구 1"^^xsd:string` | 우편 주소, 제품명처럼 글자로 표현하는 값 |
| `xsd:boolean` | 불리언 | `"true"^^xsd:boolean` | 참·거짓으로 표현할 수 있는 값 |
| `xsd:integer` | 정수 | `"1250"^^xsd:integer` | 구독자 수처럼 정수로 표현하는 값 |
| `xsd:nonNegativeInteger` | 음이 아닌 정수 | `"1250"^^xsd:nonNegativeInteger` | 0 이상인 정수 |
| `xsd:decimal` | 십진수 | `"10000.50"^^xsd:decimal` | 가격이나 비율처럼 십진수로 표현하는 값 |
| `xsd:float` | 단정밀도 부동소수점 | `"1.5E2"^^xsd:float` | 부동소수점으로 표현하는 근삿값 |
| `xsd:double` | 배정밀도 부동소수점 | `"1.5E2"^^xsd:double` | 부동소수점으로 표현하는 근삿값 |
| `xsd:date` | 날짜 | `"2026-12-09"^^xsd:date` | 조사일이나 시행일 |
| `xsd:time` | 시각 | `"14:30:00+09:00"^^xsd:time` | 날짜 없이 나타낸 시각 |
| `xsd:dateTime` | 날짜와 시각 | `"2026-12-09T14:30:00+09:00"^^xsd:dateTime` | 수집 또는 변경 시각. 시간대는 생략 가능하다. |
| `xsd:dateTimeStamp` | 시간대가 있는 날짜와 시각 | `"2026-12-09T14:30:00+09:00"^^xsd:dateTimeStamp` | 시간대 표시가 필요한 시각. 도구 지원을 확인한다. |
| `xsd:duration` | 기간 | `"P1Y2M"^^xsd:duration` | 1년 2개월 같은 기간 |
| `xsd:anyURI` | URI 자료형 | `"https://example.org/product"^^xsd:anyURI` | 웹 주소 등을 값으로 적은 리터럴 |

**웹 주소는 두 방식으로 표현할 수 있다.** 주소를 문자열처럼 값으로 기록한다면 `"https://example.org/product"^^xsd:anyURI`처럼 적을 수 있고, 그래프에서 식별할 대상을 연결한다면 `<https://example.org/product>`처럼 IRI로 적을 수 있다. 전자는 `리터럴`, 후자는 `IRI`이므로 같은 RDF 용어가 아니다. 예시 주소는 표기 설명용이다. [W3C RDF 개념 명세](https://www.w3.org/TR/rdf11-concepts/)

### 3.2 그 밖의 XSD 자료형

다음도 XSD에서 정의한다. 이름을 외우기보다 필요할 때 찾아보고, 사용하는 RDF·OWL 도구가 해당 자료형을 지원하는지 확인하자.

| 자료형 | 한글명 | 예시 | 사용할 수 있는 값 |
|---|---|---|---|
| `xsd:long` | 64비트 정수 | `"9000000000"^^xsd:long` | 부호 있는 64비트 정수 |
| `xsd:int` | 32비트 정수 | `"42000"^^xsd:int` | 부호 있는 32비트 정수 |
| `xsd:short` | 16비트 정수 | `"32000"^^xsd:short` | 부호 있는 16비트 정수 |
| `xsd:byte` | 8비트 정수 | `"120"^^xsd:byte` | `-128`부터 `127`까지의 정수 |
| `xsd:nonPositiveInteger` | 0 이하 정수 | `"-5"^^xsd:nonPositiveInteger` | 0 이하(`≤ 0`)의 정수 |
| `xsd:negativeInteger` | 음의 정수 | `"-1"^^xsd:negativeInteger` | 0보다 작은(`< 0`) 정수 |
| `xsd:positiveInteger` | 양의 정수 | `"10"^^xsd:positiveInteger` | 1 이상(`> 0`)의 정수 |
| `xsd:unsignedLong` | 부호 없는 64비트 정수 | `"18000000000"^^xsd:unsignedLong` | 0 이상의 64비트 정수 |
| `xsd:unsignedInt` | 부호 없는 32비트 정수 | `"65536"^^xsd:unsignedInt` | 0 이상의 32비트 정수 |
| `xsd:unsignedShort` | 부호 없는 16비트 정수 | `"8080"^^xsd:unsignedShort` | 0 이상의 16비트 정수 |
| `xsd:unsignedByte` | 부호 없는 8비트 정수 | `"255"^^xsd:unsignedByte` | `0`부터 `255`까지의 정수 |
| `xsd:gYearMonth` | 연월 | `"2026-12"^^xsd:gYearMonth` | 연도와 월만 나타내는 값 |
| `xsd:gYear` | 연도 | `"2026"^^xsd:gYear` | 연도만 나타내는 값 |
| `xsd:gMonthDay` | 월일 | `"--12-25"^^xsd:gMonthDay` | 매년 반복되는 월과 일 |
| `xsd:gDay` | 일 | `"---15"^^xsd:gDay` | 매월 반복되는 일자 |
| `xsd:gMonth` | 월 | `"--12"^^xsd:gMonth` | 매년 반복되는 월 |
| `xsd:yearMonthDuration` | 연월 기간 | `"P1Y6M"^^xsd:yearMonthDuration` | 연·월 단위의 기간 (대소 비교 가능) |
| `xsd:dayTimeDuration` | 일시 기간 | `"P3DT12H"^^xsd:dayTimeDuration` | 일·시·분·초 단위의 기간 (대소 비교 가능) |
| `xsd:hexBinary` | 16진수 이진 데이터 | `"0FB7"^^xsd:hexBinary` | 16진수로 인코딩된 바이너리 값 |
| `xsd:base64Binary` | Base64 이진 데이터 | `"SGVsbG8="^^xsd:base64Binary` | Base64로 인코딩된 바이너리 값 |
| `xsd:normalizedString` | 정규화 문자열 | `"서울시 강남구"^^xsd:normalizedString` | 줄바꿈·탭을 공백으로 바꾼 문자열 |
| `xsd:token` | 토큰 문자열 | `"PLAN-A"^^xsd:token` | 앞뒤 공백 제거 및 연속 공백을 하나로 줄인 문자열 |
| `xsd:language` | 언어 코드 | `"ko-KR"^^xsd:language` | BCP 47 형식의 언어 태그 문자열 |
| `xsd:Name` | XML 이름 | `"ex:Plan"^^xsd:Name` | XML 이름 규칙을 따르는 문자열 |
| `xsd:NCName` | 비콜론 XML 이름 | `"BasicPlan"^^xsd:NCName` | 콜론(`:`)을 포함하지 않는 XML 이름 |
| `xsd:NMTOKEN` | 이름 토큰 | `"v1.2"^^xsd:NMTOKEN` | XML 이름 토큰 문자열 |
| `xsd:NMTOKENS` | 이름 토큰 목록 | `"v1.2 v1.3"^^xsd:NMTOKENS` | 공백으로 구분된 `NMTOKEN` 목록 |
| `xsd:ID` | XML 식별자 | `"doc-001"^^xsd:ID` | XML 문서 내 고유 식별자 문자열 |
| `xsd:IDREF` | XML 식별자 참조 | `"doc-001"^^xsd:IDREF` | `xsd:ID` 값을 참조하는 문자열 |
| `xsd:IDREFS` | XML 식별자 참조 목록 | `"doc-001 doc-002"^^xsd:IDREFS` | 공백으로 구분된 `IDREF` 목록 |
| `xsd:ENTITY` | XML 엔티티 | `"logoImg"^^xsd:ENTITY` | XML에서 선언된 엔티티 이름 |
| `xsd:ENTITIES` | XML 엔티티 목록 | `"logoImg iconImg"^^xsd:ENTITIES` | 공백으로 구분된 `ENTITY` 목록 |
| `xsd:QName` | 적격 이름 | `"ex:price"^^xsd:QName` | 접두사를 포함한 XML 적격 이름 |
| `xsd:NOTATION` | 표기법 이름 | `"ex:jpeg"^^xsd:NOTATION` | XML 표기법 선언을 참조하는 이름 |

이 표는 읽기용 안내이며 XSD의 모든 특수·추상 자료형과 제약을 망라한 정의표는 아니다. 정확한 범위와 사용 조건은 [W3C XSD 자료형 명세](https://www.w3.org/TR/xmlschema11-2/)를 확인한다. RDF 도구의 지원은 별도로 확인해야 한다.

---

> **읽는 순서 안내**: 바닥 모델인 [V1. RDF](01-RDF-그래프_데이터_표현.md)부터 차례대로 읽어도 되고, 지금 실무에서 바로 마주친 표준(예: 분류표라면 [SKOS](07-SKOS-개념과_용어_관리.md), 출처 추적이라면 [PROV-O](08-PROV-O-출처와_이력_관리.md), 조직이라면 [ORG](09-ORG-조직과_소속_관리.md), 권한이라면 [ODRL](10-ODRL-이용_정책_표현.md)·[WAC](11-WAC-리소스_접근_관리.md))부터 골라 읽어도 된다.

---

## 4. 한눈에 보는 8가지 표준 스택

아래 8가지는 경쟁하는 기술이 아니라 **서로 다른 층위에서 역할을 나누는 표준 블록**이다. *(리터럴 값의 자료형은 [XSD](04-XSD-값의_자료형.md)가 담당한다.)*

```drawio
<mxfile>
  <diagram id="43-j-SRwqNH2Tsiwr5Fm" name="페이지-1">
    <mxGraphModel dx="2" dy="1" grid="0" gridSize="10" guides="1" tooltips="0" connect="0" arrows="0" fold="0" page="0" pageScale="1" pageWidth="827" pageHeight="1169" math="0" shadow="0">
      <root>
        <mxCell id="MiUDbvNjpa55F8P47Pix-0" />
        <mxCell id="MiUDbvNjpa55F8P47Pix-1" parent="MiUDbvNjpa55F8P47Pix-0" />
        <UserObject label="" mermaidData="{&#xa;  &quot;data&quot;: &quot;flowchart TB\n    subgraph L3[\&quot;활용 · 품질 · 출처 (목적별 표준)\&quot;]\n        direction LR\n        SPARQL[\&quot;SPARQL&lt;br/&gt;질의 언어\&quot;]\n        SHACL[\&quot;SHACL&lt;br/&gt;데이터 검증\&quot;]\n        SKOS[\&quot;SKOS&lt;br/&gt;분류·용어집\&quot;]\n        PROVO[\&quot;PROV-O&lt;br/&gt;출처·이력\&quot;]\n    end\n    subgraph L2[\&quot;의미 · 공리 (추론의 재료)\&quot;]\n        direction LR\n        RDFS[\&quot;RDFS&lt;br/&gt;기본 계층·라벨\&quot;] --&gt; OWL[\&quot;OWL&lt;br/&gt;대칭·전이·제약 공리\&quot;]\n    end\n    subgraph L1[\&quot;바닥 데이터 모델\&quot;]\n        RDF[\&quot;RDF&lt;br/&gt;트리플(주어·술어·목적어) · IRI\&quot;]\n    end\n\n    L3 --&gt; L2 --&gt; L1&quot;,&#xa;  &quot;config&quot;: null&#xa;}" id="_smoSJD2IG0WRZncpnmu-0">
          <mxCell connectable="0" parent="MiUDbvNjpa55F8P47Pix-1" style="group;transparentBounds=1;editIcon=1;lockedGroup=0;groupPadding=10;" vertex="1">
            <mxGeometry as="geometry" />
          </mxCell>
        </UserObject>
        <UserObject label="활용 · 품질 · 출처 (목적별 표준)" mermaidId="n:L3" mermaidBaseStyle="html=1;whiteSpace=wrap;strokeWidth=1;verticalAlign=top;fillColor=light-dark(#ffffde,#1f2020);strokeColor=light-dark(#aaaa33,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" mermaidBaseValue="활용 · 품질 · 출처 (목적별 표준)" id="MiUDbvNjpa55F8P47Pix-2">
          <mxCell parent="_smoSJD2IG0WRZncpnmu-0" style="html=1;whiteSpace=wrap;strokeWidth=1;verticalAlign=top;fillColor=light-dark(#ffffde,#1f2020);strokeColor=light-dark(#aaaa33,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" vertex="1">
            <mxGeometry height="507" width="205" x="178" y="10" as="geometry" />
          </mxCell>
        </UserObject>
        <UserObject label="SPARQL&#xa;질의 언어" mermaidId="n:SPARQL" mermaidBaseStyle="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" mermaidBaseValue="SPARQL&#xa;질의 언어" id="MiUDbvNjpa55F8P47Pix-3">
          <mxCell parent="MiUDbvNjpa55F8P47Pix-2" style="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" vertex="1">
            <mxGeometry height="73" width="120" x="43" y="45" as="geometry" />
          </mxCell>
        </UserObject>
        <UserObject label="SHACL&#xa;데이터 검증" mermaidId="n:SHACL" mermaidBaseStyle="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" mermaidBaseValue="SHACL&#xa;데이터 검증" id="MiUDbvNjpa55F8P47Pix-4">
          <mxCell parent="MiUDbvNjpa55F8P47Pix-2" style="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" vertex="1">
            <mxGeometry height="73" width="134" x="36" y="168" as="geometry" />
          </mxCell>
        </UserObject>
        <UserObject label="SKOS&#xa;분류·용어집" mermaidId="n:SKOS" mermaidBaseStyle="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" mermaidBaseValue="SKOS&#xa;분류·용어집" id="MiUDbvNjpa55F8P47Pix-5">
          <mxCell parent="MiUDbvNjpa55F8P47Pix-2" style="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" vertex="1">
            <mxGeometry height="73" width="135" x="35" y="291" as="geometry" />
          </mxCell>
        </UserObject>
        <UserObject label="PROV-O&#xa;출처·이력" mermaidId="n:PROVO" mermaidBaseStyle="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" mermaidBaseValue="PROV-O&#xa;출처·이력" id="MiUDbvNjpa55F8P47Pix-6">
          <mxCell parent="MiUDbvNjpa55F8P47Pix-2" style="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" vertex="1">
            <mxGeometry height="73" width="121" x="42" y="414" as="geometry" />
          </mxCell>
        </UserObject>
        <UserObject label="의미 · 공리 (추론의 재료)" mermaidId="n:L2" mermaidBaseStyle="html=1;whiteSpace=wrap;strokeWidth=1;verticalAlign=top;fillColor=light-dark(#ffffde,#1f2020);strokeColor=light-dark(#aaaa33,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" mermaidBaseValue="의미 · 공리 (추론의 재료)" id="MiUDbvNjpa55F8P47Pix-7">
          <mxCell parent="_smoSJD2IG0WRZncpnmu-0" style="html=1;whiteSpace=wrap;strokeWidth=1;verticalAlign=top;fillColor=light-dark(#ffffde,#1f2020);strokeColor=light-dark(#aaaa33,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" vertex="1">
            <mxGeometry height="138" width="541" x="10" y="567" as="geometry" />
          </mxCell>
        </UserObject>
        <UserObject label="RDFS&#xa;기본 계층·라벨" mermaidId="n:RDFS" mermaidBaseStyle="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" mermaidBaseValue="RDFS&#xa;기본 계층·라벨" id="MiUDbvNjpa55F8P47Pix-8">
          <mxCell parent="MiUDbvNjpa55F8P47Pix-7" style="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" vertex="1">
            <mxGeometry height="73" width="154" x="35" y="45" as="geometry" />
          </mxCell>
        </UserObject>
        <UserObject label="OWL&#xa;대칭·전이·제약 공리" mermaidId="n:OWL" mermaidBaseStyle="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" mermaidBaseValue="OWL&#xa;대칭·전이·제약 공리" id="MiUDbvNjpa55F8P47Pix-9">
          <mxCell parent="MiUDbvNjpa55F8P47Pix-7" style="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" vertex="1">
            <mxGeometry height="73" width="187" x="319" y="45" as="geometry" />
          </mxCell>
        </UserObject>
        <UserObject label="" mermaidId="e:RDFS-&gt;OWL#0" mermaidBaseStyle="curved=1;startArrow=none;endArrow=block;endSize=7;strokeColor=light-dark(#333333,#cccccc);exitX=1;exitY=0.51;entryX=0;entryY=0.51;" mermaidBaseValue="" id="MiUDbvNjpa55F8P47Pix-14">
          <mxCell edge="1" parent="MiUDbvNjpa55F8P47Pix-7" source="MiUDbvNjpa55F8P47Pix-8" style="curved=1;startArrow=none;endArrow=block;endSize=7;strokeColor=light-dark(#333333,#cccccc);exitX=1;exitY=0.51;entryX=0;entryY=0.51;" target="MiUDbvNjpa55F8P47Pix-9">
            <mxGeometry relative="1" as="geometry">
              <Array as="points" />
            </mxGeometry>
          </mxCell>
        </UserObject>
        <UserObject label="바닥 데이터 모델" mermaidId="n:L1" mermaidBaseStyle="html=1;whiteSpace=wrap;strokeWidth=1;verticalAlign=top;fillColor=light-dark(#ffffde,#1f2020);strokeColor=light-dark(#aaaa33,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" mermaidBaseValue="바닥 데이터 모델" id="MiUDbvNjpa55F8P47Pix-10">
          <mxCell parent="_smoSJD2IG0WRZncpnmu-0" style="html=1;whiteSpace=wrap;strokeWidth=1;verticalAlign=top;fillColor=light-dark(#ffffde,#1f2020);strokeColor=light-dark(#aaaa33,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" vertex="1">
            <mxGeometry height="138" width="326" x="118" y="755" as="geometry" />
          </mxCell>
        </UserObject>
        <UserObject label="RDF&#xa;트리플(주어·술어·목적어) · IRI" mermaidId="n:RDF" mermaidBaseStyle="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" mermaidBaseValue="RDF&#xa;트리플(주어·술어·목적어) · IRI" id="MiUDbvNjpa55F8P47Pix-11">
          <mxCell parent="MiUDbvNjpa55F8P47Pix-10" style="html=1;whiteSpace=wrap;strokeWidth=1;fillColor=light-dark(#ECECFF,#1f2020);strokeColor=light-dark(#9370DB,#cccccc);fontColor=light-dark(#333333,#cccccc);fontFamily=Trebuchet MS,Verdana,Arial,sans-serif;fontSize=16;" vertex="1">
            <mxGeometry height="73" width="256" x="35" y="45" as="geometry" />
          </mxCell>
        </UserObject>
        <UserObject label="" mermaidId="e:L3-&gt;L2#0" mermaidBaseStyle="curved=1;startArrow=none;endArrow=block;endSize=7;curved=1;strokeColor=light-dark(#333333,#cccccc);exitX=0.5;exitY=1;entryX=0.5;entryY=0;" mermaidBaseValue="" id="MiUDbvNjpa55F8P47Pix-12">
          <mxCell edge="1" parent="_smoSJD2IG0WRZncpnmu-0" source="MiUDbvNjpa55F8P47Pix-2" style="curved=1;startArrow=none;endArrow=block;endSize=7;strokeColor=light-dark(#333333,#cccccc);exitX=0.5;exitY=1;entryX=0.5;entryY=0;" target="MiUDbvNjpa55F8P47Pix-7">
            <mxGeometry relative="1" as="geometry">
              <Array as="points" />
            </mxGeometry>
          </mxCell>
        </UserObject>
        <UserObject label="" mermaidId="e:L2-&gt;L1#0" mermaidBaseStyle="curved=1;startArrow=none;endArrow=block;endSize=7;curved=1;strokeColor=light-dark(#333333,#cccccc);exitX=0.5;exitY=1;entryX=0.5;entryY=0;" mermaidBaseValue="" id="MiUDbvNjpa55F8P47Pix-13">
          <mxCell edge="1" parent="_smoSJD2IG0WRZncpnmu-0" source="MiUDbvNjpa55F8P47Pix-7" style="curved=1;startArrow=none;endArrow=block;endSize=7;strokeColor=light-dark(#333333,#cccccc);exitX=0.5;exitY=1;entryX=0.5;entryY=0;" target="MiUDbvNjpa55F8P47Pix-10">
            <mxGeometry relative="1" as="geometry">
              <Array as="points" />
            </mxGeometry>
          </mxCell>
        </UserObject>
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>

```
