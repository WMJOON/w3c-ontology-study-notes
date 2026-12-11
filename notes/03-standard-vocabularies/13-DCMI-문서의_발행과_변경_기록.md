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

DCMI Metadata Terms(`http://purl.org/dc/terms/`)의 전체 속성과 주요 클래스를 범주별로 정리했다.

| 범주 | 어휘 목록 | 요약 역할 |
|------|-----------|-----------|
| **식별·제목·내용** | `dcterms:identifier`, `dcterms:title`, `dcterms:alternative`, `dcterms:description`, `dcterms:abstract`, `dcterms:tableOfContents`, `dcterms:subject`, `dcterms:type`, `dcterms:format`, `dcterms:medium`, `dcterms:extent`, `dcterms:language` | 식별자, 제목·부제, 요약·목차, 주제, 자료 유형·형식·분량·언어 |
| **주체·권리·출처** | `dcterms:creator`, `dcterms:contributor`, `dcterms:publisher`, `dcterms:rights`, `dcterms:rightsHolder`, `dcterms:license`, `dcterms:accessRights`, `dcterms:audience`, `dcterms:mediator`, `dcterms:educationLevel`, `dcterms:source`, `dcterms:provenance`, `dcterms:bibliographicCitation` | 작성자·기여자·발행처, 저작권·라이선스·접근권, 대상 독자, 원본 출처·인용 |
| **날짜·시공간 범위** | `dcterms:date`, `dcterms:created`, `dcterms:issued`, `dcterms:modified`, `dcterms:valid`, `dcterms:available`, `dcterms:dateAccepted`, `dcterms:dateCopyrighted`, `dcterms:dateSubmitted`, `dcterms:temporal`, `dcterms:spatial`, `dcterms:coverage` | 생성·발행·수정·유효·공개·접수일 및 시간적·공간적 적용 범위 |
| **리소스 간 관계** | `dcterms:relation`, `dcterms:isVersionOf`, `dcterms:hasVersion`, `dcterms:isReplacedBy`, `dcterms:replaces`, `dcterms:isRequiredBy`, `dcterms:requires`, `dcterms:isPartOf`, `dcterms:hasPart`, `dcterms:isReferencedBy`, `dcterms:references`, `dcterms:isFormatOf`, `dcterms:hasFormat`, `dcterms:conformsTo` | 버전, 대체, 의존, 포함, 참조, 형식 변환, 규격 준수 관계 |
| **컬렉션 관리** | `dcterms:accrualMethod`, `dcterms:accrualPeriodicity`, `dcterms:accrualPolicy`, `dcterms:instructionalMethod` | 자료 수집 방식·주기·정책 및 교육 방법 |
| **주요 클래스** | `dcterms:Agent`, `dcterms:AgentClass`, `dcterms:BibliographicResource`, `dcterms:FileFormat`, `dcterms:Frequency`, `dcterms:Jurisdiction`, `dcterms:LicenseDocument`, `dcterms:LinguisticSystem`, `dcterms:Location`, `dcterms:MediaType`, `dcterms:PeriodOfTime`, `dcterms:PhysicalMedium`, `dcterms:Policy`, `dcterms:ProvenanceStatement`, `dcterms:RightsStatement`, `dcterms:SizeOrDuration`, `dcterms:Standard` | 위 속성들의 값(Range)으로 쓰이는 표준 메타데이터 클래스 |

> 공식 스펙: [DCMI Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/)

---
[다음: 시점과 기간 다루기](14-OWL-Time-시점과_기간_다루기.md)
