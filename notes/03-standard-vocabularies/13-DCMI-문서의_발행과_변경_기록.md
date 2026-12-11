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

DCMI Metadata Terms(`http://purl.org/dc/terms/`)의 전체 속성 55개와 주요 클래스를 항목별로 정리했다.

| 어휘 | 구분 | 설명 |
|---|---|---|
| `dcterms:identifier` | 식별·설명 | 문서·리소스의 고유 식별자 (ISBN, DOI, 문서 번호 등) |
| `dcterms:title` | 식별·설명 | 리소스의 공식 제목 |
| `dcterms:alternative` | 식별·설명 | 부제·약칭 등 대체 제목 |
| `dcterms:description` | 식별·설명 | 리소스 내용에 대한 전반적 설명 |
| `dcterms:abstract` | 식별·설명 | 리소스의 핵심 요약문(초록) |
| `dcterms:tableOfContents` | 식별·설명 | 리소스의 목차 목록 |
| `dcterms:subject` | 식별·설명 | 리소스가 다루는 주제·키워드·분류 개념 |
| `dcterms:type` | 식별·설명 | 리소스의 장르·성격(데이터셋, 보고서, 이미지 등) |
| `dcterms:format` | 식별·설명 | 파일 형식·MIME 타입 또는 물리적 규격 |
| `dcterms:medium` | 식별·설명 | 리소스가 담긴 매체(종이, 웹, PDF 등) |
| `dcterms:extent` | 식별·설명 | 리소스의 크기·분량·재생 시간 |
| `dcterms:language` | 식별·설명 | 리소스 작성 언어 (예: `ko`, `en`) |
| `dcterms:creator` | 주체·권리 | 리소스를 만든 주 저자·작성자 |
| `dcterms:contributor` | 주체·권리 | 편집·번역·검토 등 기여자 |
| `dcterms:publisher` | 주체·권리 | 리소스를 공식 발행·배포한 기관 또는 주체 |
| `dcterms:rights` | 주체·권리 | 저작권·이용 조건에 관한 권리 진술 |
| `dcterms:rightsHolder` | 주체·권리 | 리소스의 권리를 보유한 개인·기관 |
| `dcterms:license` | 주체·권리 | 공식 라이선스 문서(예: CC-BY, MIT) 연결 |
| `dcterms:accessRights` | 주체·권리 | 공개 범위·보안 등급 등 접근 권한 안내 |
| `dcterms:audience` | 주체·권리 | 리소스의 대상 독자층 |
| `dcterms:mediator` | 주체·권리 | 대상 독자에게 리소스 접근을 중개하는 주체 |
| `dcterms:educationLevel` | 주체·권리 | 대상 독자의 교육·숙련 수준 |
| `dcterms:source` | 출처 | 현재 리소스가 파생된 원본 리소스 |
| `dcterms:provenance` | 출처 | 소유권·관리 이력에 관한 출처 진술 |
| `dcterms:bibliographicCitation` | 출처 | 서지 인용 표기 문자열 |
| `dcterms:date` | 날짜·범위 | 리소스 생애주기와 관련된 일반 날짜 |
| `dcterms:created` | 날짜·범위 | 리소스가 처음 생성된 날짜 |
| `dcterms:issued` | 날짜·범위 | 리소스가 공식 발행·공표된 날짜 |
| `dcterms:modified` | 날짜·범위 | 리소스가 마지막으로 수정된 날짜 |
| `dcterms:valid` | 날짜·범위 | 리소스가 유효한 날짜 또는 유효기간 |
| `dcterms:available` | 날짜·범위 | 리소스가 이용 가능해진(또는 될) 날짜 |
| `dcterms:dateAccepted` | 날짜·범위 | 논문·문서가 승인/채택된 날짜 |
| `dcterms:dateCopyrighted` | 날짜·범위 | 저작권이 등록·발생한 날짜 |
| `dcterms:dateSubmitted` | 날짜·범위 | 리소스가 제출된 날짜 |
| `dcterms:coverage` | 날짜·범위 | 리소스가 다루는 시공간적·관할 범위 |
| `dcterms:temporal` | 날짜·범위 | 리소스 내용이 다루는 시대·기간 범위 |
| `dcterms:spatial` | 날짜·범위 | 리소스 내용이 다루는 지리적 위치·지역 |
| `dcterms:relation` | 리소스 관계 | 관련된 다른 리소스와의 일반 연결 |
| `dcterms:isVersionOf` | 리소스 관계 | 이 리소스가 원본의 특정 버전·개정판임 |
| `dcterms:hasVersion` | 리소스 관계 | 이 리소스의 파생 버전·개정판 연결 |
| `dcterms:isReplacedBy` | 리소스 관계 | 이 리소스를 대체하는 새 리소스 연결 |
| `dcterms:replaces` | 리소스 관계 | 이 리소스가 대체하는 구 리소스 연결 |
| `dcterms:isRequiredBy` | 리소스 관계 | 이 리소스를 필요로 하는 다른 리소스 |
| `dcterms:requires` | 리소스 관계 | 이 리소스가 의존하는 선행 리소스 |
| `dcterms:isPartOf` | 리소스 관계 | 이 리소스가 포함된 상위 리소스 |
| `dcterms:hasPart` | 리소스 관계 | 이 리소스에 포함된 하위 리소스 |
| `dcterms:isReferencedBy` | 리소스 관계 | 이 리소스를 인용·참조하는 다른 리소스 |
| `dcterms:references` | 리소스 관계 | 이 리소스가 인용·참조하는 다른 리소스 |
| `dcterms:isFormatOf` | 리소스 관계 | 같은 내용을 다른 형식으로 표현한 원본 |
| `dcterms:hasFormat` | 리소스 관계 | 같은 내용의 다른 형식 변환본 |
| `dcterms:conformsTo` | 리소스 관계 | 이 리소스가 준수하는 표준·규격 연결 |
| `dcterms:accrualMethod` | 컬렉션 관리 | 컬렉션에 항목을 수집·추가하는 방식 |
| `dcterms:accrualPeriodicity` | 컬렉션 관리 | 컬렉션 갱신 주기(일간·월간 등) |
| `dcterms:accrualPolicy` | 컬렉션 관리 | 컬렉션 항목 추가 정책 |
| `dcterms:instructionalMethod` | 컬렉션 관리 | 교육 자료의 교수·학습 방법 |
| `dcterms:Agent` | 주요 클래스 | 작성·기여·발행 등 행위 주체 클래스 |
| `dcterms:AgentClass` | 주요 클래스 | 주체들의 집단·유형 클래스 |
| `dcterms:BibliographicResource` | 주요 클래스 | 책·논문·보고서 등 서지 자료 클래스 |
| `dcterms:Standard` | 주요 클래스 | 비교·준수 기준이 되는 표준·규격 클래스 |
| `dcterms:LicenseDocument` | 주요 클래스 | 공식 이용 허락(라이선스) 문서 클래스 |
| `dcterms:RightsStatement` | 주요 클래스 | 저작권·접근권 등 권리 진술 클래스 |
| `dcterms:Policy` | 주요 클래스 | 관리·수집·접근 정책 클래스 |
| `dcterms:Location` | 주요 클래스 | 지리적 공간·지역 클래스 |
| `dcterms:PeriodOfTime` | 주요 클래스 | 시작과 끝이 있는 시간 구간 클래스 |
| `dcterms:Jurisdiction` | 주요 클래스 | 법적·행정적 관할 구역 클래스 |
| `dcterms:MediaType` | 주요 클래스 | MIME 타입 등 미디어 유형 클래스 |
| `dcterms:FileFormat` | 주요 클래스 | 디지털 파일 포맷 클래스 |
| `dcterms:Frequency` | 주요 클래스 | 발행·갱신 주기(일간·월간 등) 클래스 |
| `dcterms:ProvenanceStatement` | 주요 클래스 | 소유권·관리 이력 진술 클래스 |
| `dcterms:SizeOrDuration` | 주요 클래스 | 파일 크기·페이지 수·재생 시간 클래스 |

> 공식 스펙: [DCMI Metadata Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/)
---
[다음: 시점과 기간 다루기](14-OWL-Time-시점과_기간_다루기.md)
