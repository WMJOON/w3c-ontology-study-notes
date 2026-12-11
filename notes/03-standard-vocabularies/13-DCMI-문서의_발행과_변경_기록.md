---
title: V13. 문서의 발행과 변경 기록 — DCMI
module: V13
parent: "../../docs/04-목차.md"
prev: "12-GUIDE-표준_어휘_재사용.md"
next: "14-OWL-Time-시점과_기간_다루기.md"
estimated_time: 8분
status: draft
updated: 2026-12-09
---

# V13. 문서의 발행과 변경 기록

> **소요 시간:** 약 8분 · [이전: 표준 어휘 재사용](12-GUIDE-표준_어휘_재사용.md) · [다음: 시점과 기간 다루기](14-OWL-Time-시점과_기간_다루기.md)

## 언제 필요할까?

시장조사에서 보고서를 확인했다고 하자. 이때 보고서 **자체가 언제 발행되고 변경됐는지** 기록하고 싶을 수 있다. `DCMI`의 `Dublin Core Metadata Terms`는 자료를 설명하는 데 쓸 수 있는 어휘를 제공한다. [DCMI Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/)

| 표기 | 영문명 | 한글 설명 | 살펴볼 질문 |
|---|---|---|---|
| `dcterms:created` | Date Created | 생성일 | 자료는 언제 만들어졌는가? |
| `dcterms:issued` | Date Issued | 발행일 | 자료는 언제 공식 발행됐는가? |
| `dcterms:modified` | Date Modified | 수정일 | 자료는 언제 변경됐는가? |
| `dcterms:title` | Title | 제목 | 자료의 이름은 무엇인가? |
| `dcterms:creator` | Creator | 작성자 | 자료 작성에 주된 책임이 있는 주체는 누구인가? |

생성일·발행일·수정일은 서로 다를 수 있다. 실제로 확인한 시점만 기록하고, 발행일이 없다고 생성일로 대신하지 않는다.

## 가상의 자료에 발행일 적기

```turtle
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix source: <https://example.org/source/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

source:Report1 dcterms:title "제품 출시 보고서"@ko ;
    dcterms:issued "2026-01-12"^^xsd:date ;
    dcterms:modified "2026-01-15"^^xsd:date .
```

보고서의 발행일과 수정일을 각각 기록했다. `source:` IRI와 날짜는 설명을 위한 가상 예시다. 실제 자료의 공개 출처로 사용하려면 주소에 접근해 발행일과 내용을 직접 확인해야 한다.

## PROV-O, OWL-Time과 무엇이 다를까?

| 질문 | 우선 살펴볼 어휘 | 관점 |
|---|---|---|
| 보고서는 언제 발행됐나? | `dcterms:issued` | 자료 자체의 메타데이터 |
| 우리 조사는 언제 시작하고 끝났나? | `prov:startedAtTime`, `prov:endedAtTime` | 조사 활동의 이력 |
| 요금제 유효기간과 프로모션 기간은 어떻게 연결되는가? | `time:Interval`, 기간 관계 어휘 | 시점·기간과 그 관계 |

세 어휘는 함께 사용할 수 있다. 자료의 발행일을 조사 활동의 시각이나 사건 발생일과 자동으로 동일하게 보지는 않는다. [W3C PROV-O](https://www.w3.org/TR/prov-o/), [W3C OWL-Time](https://www.w3.org/TR/owl-time/)

**확인해 보기:** 1월 10일 발생한 제품 출시를 1월 12일 발행된 보고서에서 2월 1일 읽었다면 `dcterms:issued`로 적을 날짜는?

**답 확인:** 보고서의 공식 발행일인 **1월 12일**이다. 사건 발생일과 우리 관측일은 각각 별도로 기록한다.


---

## 전체 어휘 한눈에 보기 (참고용)

DCMI Metadata Terms(`http://purl.org/dc/terms/`)의 전체 속성 55개와 주요 클래스를 정리했다.

### 자주 사용하는 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `dcterms:identifier` | 식별자 | 문서·리소스의 고유 식별 번호 (DOI, ISBN 등) | `ex:doc1 dcterms:identifier "RPT-2026-Q4" .` |
| `dcterms:title` | 제목 | 리소스의 공식 제목 | `ex:doc1 dcterms:title "2026 Q4 시장 보고서"@ko .` |
| `dcterms:description` | 설명 | 리소스 내용에 대한 전반적 설명 | `ex:doc1 dcterms:description "주요 3사 요금제 비교"@ko .` |
| `dcterms:abstract` | 요약(초록) | 리소스의 핵심 내용을 압축한 요약문 | `ex:doc1 dcterms:abstract "구독료가 평균 8% 상승했다."@ko .` |
| `dcterms:subject` | 주제 | 리소스가 다루는 주제·키워드·분류 개념 | `ex:doc1 dcterms:subject ex:SaaSPricingConcept .` |
| `dcterms:type` | 자료 유형 | 리소스의 장르·성격 (보고서, 데이터셋 등) | `ex:doc1 dcterms:type <http://purl.org/dc/dcmitype/Text> .` |
| `dcterms:format` | 파일 형식 | MIME 타입 또는 물리적 규격 | `ex:doc1 dcterms:format "text/turtle" .` |
| `dcterms:language` | 언어 | 리소스 작성 언어 | `ex:doc1 dcterms:language "ko" .` |
| `dcterms:creator` | 작성자 | 리소스를 만든 주 저자·작성자 | `ex:doc1 dcterms:creator ex:strategyTeam .` |
| `dcterms:contributor` | 기여자 | 편집·번역·검토 등에 참여한 기여자 | `ex:doc1 dcterms:contributor ex:kim .` |
| `dcterms:publisher` | 발행처 | 리소스를 공식 발행·배포한 기관 또는 주체 | `ex:doc1 dcterms:publisher ex:acmeCorp .` |
| `dcterms:rights` | 권리 진술 | 저작권·이용 조건에 관한 권리 안내 | `ex:doc1 dcterms:rights "사내 한정 배포"@ko .` |
| `dcterms:license` | 라이선스 | 공식 라이선스 문서(CC-BY, MIT 등) 연결 | `ex:doc1 dcterms:license <https://creativecommons.org/licenses/by/4.0/> .` |
| `dcterms:accessRights` | 접근 권한 | 공개 범위·보안 등급 등 접근 조건 안내 | `ex:doc1 dcterms:accessRights "대외비(Internal Only)"@ko .` |
| `dcterms:source` | 원본 출처 | 현재 리소스가 파생된 원본 리소스 | `ex:doc1 dcterms:source ex:rawFiling2026 .` |
| `dcterms:created` | 생성일 | 리소스가 처음 만들어진 날짜 | `ex:doc1 dcterms:created "2026-12-08"^^xsd:date .` |
| `dcterms:issued` | 발행일 | 리소스가 공식 발행·공표된 날짜 | `ex:doc1 dcterms:issued "2026-12-10"^^xsd:date .` |
| `dcterms:modified` | 수정일 | 리소스가 마지막으로 수정된 날짜 | `ex:doc1 dcterms:modified "2026-12-11"^^xsd:date .` |
| `dcterms:valid` | 유효 기간 | 리소스가 유효한 날짜 또는 기간 | `ex:doc1 dcterms:valid "2026-12-31"^^xsd:date .` |
| `dcterms:isVersionOf` | 원본 버전 | 이 리소스가 원본의 특정 개정판임을 표시 | `ex:docV2 dcterms:isVersionOf ex:docV1 .` |
| `dcterms:hasVersion` | 파생 버전 | 이 리소스의 후속·파생 버전 연결 | `ex:docV1 dcterms:hasVersion ex:docV2 .` |
| `dcterms:isPartOf` | 상위 포함 | 이 리소스가 속한 상위 리소스 | `ex:ch1 dcterms:isPartOf ex:book1 .` |
| `dcterms:hasPart` | 하위 포함 | 이 리소스에 포함된 하위 리소스 | `ex:book1 dcterms:hasPart ex:ch1 .` |
| `dcterms:references` | 참조 | 이 리소스가 인용·참조하는 다른 리소스 | `ex:summaryDoc dcterms:references ex:rawDoc .` |
| `dcterms:conformsTo` | 준수 규격 | 이 리소스가 따르는 표준·스펙 연결 | `ex:data1 dcterms:conformsTo <https://www.w3.org/TR/shacl/> .` |

### 기타 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `dcterms:alternative` | 대체 제목(부제) | 부제·약칭 등 보조 제목 | `ex:doc1 dcterms:alternative "경쟁사 가격 비교"@ko .` |
| `dcterms:tableOfContents` | 목차 | 리소스의 하위 구성 목차 목록 | `ex:doc1 dcterms:tableOfContents "1. 개요 2. 가격 비교"@ko .` |
| `dcterms:medium` | 매체 | 리소스가 담긴 물리·디지털 매체 | `ex:doc1 dcterms:medium "PDF" .` |
| `dcterms:extent` | 분량·크기 | 페이지 수·파일 크기·재생 시간 | `ex:doc1 dcterms:extent "24 pages" .` |
| `dcterms:rightsHolder` | 권리 보유자 | 리소스의 저작권·권리를 보유한 주체 | `ex:doc1 dcterms:rightsHolder ex:acmeCorp .` |
| `dcterms:audience` | 대상 독자 | 리소스를 읽을 대상 독자층 | `ex:doc1 dcterms:audience "기획·PM 직군"@ko .` |
| `dcterms:mediator` | 중개자 | 대상 독자에게 리소스 접근을 중개하는 주체 | `ex:doc1 dcterms:mediator ex:knowledgeTeam .` |
| `dcterms:educationLevel` | 숙련·교육 수준 | 대상 독자의 요구 숙련도 수준 | `ex:doc1 dcterms:educationLevel "입문"@ko .` |
| `dcterms:provenance` | 관리 이력 | 소유권·보관·관리 변경 이력 진술 | `ex:doc1 dcterms:provenance "2026-12 법무 검토 완료"@ko .` |
| `dcterms:bibliographicCitation` | 서지 인용 표기 | 문헌 인용 시 사용할 공식 인용 문자열 | `ex:doc1 dcterms:bibliographicCitation "Acme (2026), Q4 Report." .` |
| `dcterms:date` | 일반 날짜 | 리소스 생애주기와 관련된 일반 날짜 | `ex:doc1 dcterms:date "2026-12-10"^^xsd:date .` |
| `dcterms:available` | 이용 가능일 | 리소스가 공개·이용 가능해진 날짜 | `ex:doc1 dcterms:available "2026-12-11"^^xsd:date .` |
| `dcterms:dateAccepted` | 승인·채택일 | 문서·논문이 공식 승인된 날짜 | `ex:doc1 dcterms:dateAccepted "2026-12-09"^^xsd:date .` |
| `dcterms:dateCopyrighted` | 저작권 등록일 | 저작권이 발생·등록된 날짜 | `ex:doc1 dcterms:dateCopyrighted "2026"^^xsd:gYear .` |
| `dcterms:dateSubmitted` | 제출일 | 리소스가 검토·발행을 위해 제출된 날짜 | `ex:doc1 dcterms:dateSubmitted "2026-12-07"^^xsd:date .` |
| `dcterms:coverage` | 적용 범위 | 리소스가 다루는 시공간적·관할 범위 | `ex:doc1 dcterms:coverage "대한민국 2026년"@ko .` |
| `dcterms:temporal` | 시간 범위 | 리소스 내용이 다루는 대상 기간 | `ex:doc1 dcterms:temporal "2026 Q4" .` |
| `dcterms:spatial` | 공간·지역 범위 | 리소스 내용이 다루는 지리적 영역 | `ex:doc1 dcterms:spatial "Korea" .` |
| `dcterms:relation` | 관련 리소스 | 관련된 다른 리소스와의 일반 연결 | `ex:doc1 dcterms:relation ex:doc2 .` |
| `dcterms:isReplacedBy` | 대체됨 | 이 리소스를 대체하는 새 리소스 연결 | `ex:oldGuide dcterms:isReplacedBy ex:newGuide .` |
| `dcterms:replaces` | 대체함 | 이 리소스가 대체하는 구 리소스 연결 | `ex:newGuide dcterms:replaces ex:oldGuide .` |
| `dcterms:isRequiredBy` | 필수 참조됨 | 이 리소스를 필요로 하는 다른 리소스 | `ex:schema1 dcterms:isRequiredBy ex:app1 .` |
| `dcterms:requires` | 필수 의존 | 이 리소스가 동작·이해에 필요로 하는 리소스 | `ex:app1 dcterms:requires ex:schema1 .` |
| `dcterms:isReferencedBy` | 피참조 | 이 리소스를 인용·참조하는 다른 리소스 | `ex:rawDoc dcterms:isReferencedBy ex:summaryDoc .` |
| `dcterms:isFormatOf` | 원본 형식 | 같은 내용을 다른 형식으로 표현한 원본 | `ex:docPdf dcterms:isFormatOf ex:docMd .` |
| `dcterms:hasFormat` | 변환 형식 | 같은 내용의 다른 형식 변환본 | `ex:docMd dcterms:hasFormat ex:docPdf .` |
| `dcterms:accrualMethod` | 수집 방식 | 컬렉션에 항목을 추가하는 방법 | `ex:kb dcterms:accrualMethod "자동 크롤링"@ko .` |
| `dcterms:accrualPeriodicity` | 갱신 주기 | 컬렉션에 항목이 갱신되는 빈도 | `ex:kb dcterms:accrualPeriodicity "주간"@ko .` |
| `dcterms:accrualPolicy` | 수집 정책 | 컬렉션 항목 추가 기준 정책 | `ex:kb dcterms:accrualPolicy "검증 통과 항목만 적재"@ko .` |
| `dcterms:instructionalMethod` | 교수·학습 방법 | 교육 자료의 전달·학습 방식 | `ex:notes dcterms:instructionalMethod "자기주도 읽기"@ko .` |
| `dcterms:Agent` | 주체 클래스 | 작성·기여·발행 행위 주체 클래스 | `ex:strategyTeam a dcterms:Agent .` |
| `dcterms:AgentClass` | 주체 집단 클래스 | 주체들의 유형·집단 클래스 | `ex:PMGroup a dcterms:AgentClass .` |
| `dcterms:BibliographicResource` | 서지 자료 클래스 | 책·논문·보고서 등 서지 자료 클래스 | `ex:doc1 a dcterms:BibliographicResource .` |
| `dcterms:Standard` | 표준 규격 클래스 | 비교·준수 기준이 되는 표준 클래스 | `ex:iso27001 a dcterms:Standard .` |
| `dcterms:LicenseDocument` | 라이선스 문서 클래스 | 공식 이용 허락 문서 클래스 | `ex:ccBy a dcterms:LicenseDocument .` |
| `dcterms:RightsStatement` | 권리 진술 클래스 | 저작권·접근권 진술 클래스 | `ex:internalRights a dcterms:RightsStatement .` |
| `dcterms:Policy` | 정책 클래스 | 관리·수집·접근 정책 클래스 | `ex:retentionPolicy a dcterms:Policy .` |
| `dcterms:Location` | 위치 클래스 | 지리적 공간·지역 클래스 | `ex:korea a dcterms:Location .` |
| `dcterms:PeriodOfTime` | 기간 클래스 | 시작과 끝이 있는 시간 구간 클래스 | `ex:q4Period a dcterms:PeriodOfTime .` |
| `dcterms:Jurisdiction` | 관할권 클래스 | 법적·행정적 관할 구역 클래스 | `ex:krLaw a dcterms:Jurisdiction .` |
| `dcterms:MediaType` | 미디어 유형 클래스 | MIME 타입 등 미디어 형식 클래스 | `ex:turtleMime a dcterms:MediaType .` |
| `dcterms:FileFormat` | 파일 포맷 클래스 | 디지털 파일 포맷 클래스 | `ex:pdfFormat a dcterms:FileFormat .` |
| `dcterms:Frequency` | 빈도·주기 클래스 | 발행·갱신 주기 클래스 | `ex:weekly a dcterms:Frequency .` |
| `dcterms:ProvenanceStatement` | 출처 진술 클래스 | 소유권·관리 이력 진술 클래스 | `ex:provStmt1 a dcterms:ProvenanceStatement .` |
| `dcterms:SizeOrDuration` | 크기·기간 클래스 | 파일 크기·페이지 수·재생 시간 클래스 | `ex:len24p a dcterms:SizeOrDuration .` |

> 공식 스펙: [DCMI Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/)

---
[다음: 시점과 기간 다루기](14-OWL-Time-시점과_기간_다루기.md)
