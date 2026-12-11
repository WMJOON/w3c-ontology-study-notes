---
title: V4. XSD — 리터럴 값의 자료형 표준
module: V4
parent: "../../docs/04-목차.md"
prev: "[23-V3-OWL](03-OWL-공리와_추론.md)"
next: "[25-V5-SPARQL](05-SPARQL-정보_조회.md)"
estimated_time: 8분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 어휘, XSD, V4]
---

# V4. XSD (XML Schema Datatypes)

> **소요 시간**: 약 8분 · **접두사**: `xsd:` · **이전**: [23-V3-OWL](03-OWL-공리와_추론.md) · **다음**: [25-V5-SPARQL](05-SPARQL-정보_조회.md)

## 한 줄 정의
**XSD**는 [V3. OWL](03-OWL-공리와_추론.md)에서 정의한 `owl:DatatypeProperty`의 값(리터럴)이 **문자열인지, 정수인지, 소수인지, 참/거짓인지, 날짜·시각인지** 자료형을 표준으로 지정하는 어휘다.

- **답하는 질문**: "이 값은 글자인가, 숫자인가, 날짜인가 — 기계가 어떻게 비교·정렬·검증해야 하는가?"
- **역할**: 리터럴이 정수·날짜·참/거짓 등 어떤 값인지 구분한다.

Turtle, RDFS, OWL, SPARQL, SHACL, PROV-O 어디서나 값의 타입을 붙일 때 `xsd:`가 기본으로 쓰인다.

---

## 1. 자주 만나는 핵심 자료형 8개

| 어휘 | 자연어 뜻 | 표기 예시 (경쟁사 사례) | 주의할 점 |
|------|-----------|-------------------------|-----------|
| **`xsd:string`** | 일반 문자열 | `"high"` *(따옴표만 쓰면 기본값)* | 언어 태그(`@ko`)가 붙으면 `rdf:langString`이 된다 |
| **`xsd:integer`** | 정수 | `"2018"^^xsd:integer` *(단축: `2018`)* | 소수점 없는 개수·연도·인원수 |
| **`xsd:decimal`** | 정확한 십진 소수 | `"0.85"^^xsd:decimal` *(단축: `0.85`)* | 금액·비율·점수 (부동소수점 오차 없음) |
| **`xsd:double`** | 부동소수점 실수 | `"1.5e6"^^xsd:double` | 과학 계산·근사치 (금액에는 비권장) |
| **`xsd:boolean`** | 참 / 거짓 | `"true"^^xsd:boolean` *(단축: `true`)* | 소문자 `true` / `false`만 허용 |
| **`xsd:date`** | 날짜 (ISO 8601) | `"2026-12-08"^^xsd:date` | 반드시 `YYYY-MM-DD` 형식 |
| **`xsd:dateTime`** | 날짜 + 시각 + 시간대 | `"2026-12-08T10:00:00Z"^^xsd:dateTime` | PROV-O 타임스탬프의 표준 형식 |
| **`xsd:anyURI`** | 값으로 적는 웹 주소(URL) | `"https://comp-a.example"^^xsd:anyURI` | 단순 참고 URL (개체 식별자 IRI와 구분) |

---

## 2. 짧은 예시 읽기

```turtle
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix ex:  <https://example.org/copilot#> .

# 자연어: 경쟁사 A는 2018년에 설립되었고, 월 가격은 99000.00원이며,
#         상장 기업이 아니고, 조사 기준일은 2026-12-08, 공식 홈페이지는 comp-a.example 이다.
ex:competitor-a  ex:foundedYear   2018 ;                                   # xsd:integer (단축 표기)
                 ex:monthlyPrice  99000.00 ;                               # xsd:decimal (단축 표기)
                 ex:isListed      false ;                                  # xsd:boolean (단축 표기)
                 ex:surveyedOn    "2026-12-08"^^xsd:date ;                 # 날짜
                 ex:homepage      "https://comp-a.example"^^xsd:anyURI .   # 참고 URL
```

- Turtle에서는 정수(`2018`), 소수(`99000.00`), 불리언(`false`)을 따옴표 없이 쓰면 자동으로 각각 `xsd:integer`, `xsd:decimal`, `xsd:boolean`으로 해석된다.
- 반대로 날짜(`xsd:date`), 시각(`xsd:dateTime`), URL(`xsd:anyURI`)은 반드시 `"값"^^xsd:타입` 형태로 명시해야 한다.

---

## 3. 실무에서 자주 하는 실수: `xsd:anyURI` vs 개체 IRI

- **개체 식별자(IRI)**: `<https://example.org/copilot#competitor-a>` (`ex:competitor-a`) — 그래프 안에서 **주어가 되어 속성과 관계를 가질 대상**.
- **URL 리터럴(`xsd:anyURI`)**: `"https://comp-a.example"^^xsd:anyURI` — 개체에 붙는 **단순 참고 웹 링크 값** (홈페이지, 기사 원문 링크).

둘을 섞어 쓰면 SHACL 검증(`sh:nodeKind sh:IRI` vs `sh:datatype xsd:anyURI`)에서 오류가 나거나 그래프 연결이 끊어진다.

---

## 4. 먼저 예측해보기 (Predict)
> 어떤 담당자가 가격을 숫자(`xsd:integer`)로 넣지 않고 따옴표를 붙여 **문자열(`xsd:string`)**로 저장했다.
> ```turtle
> ex:competitor-a  ex:monthlyPrice  "90000" .
> ex:competitor-b  ex:monthlyPrice  "120000" .
> ```
> 그리고 SPARQL에서 "월 가격이 10만 원보다 비싼 경쟁사"를 찾으려고 `FILTER(?price > "100000")`를 실행했다.
>
> **질문**: 이 질의는 **경쟁사 A(9만 원)**와 **경쟁사 B(12만 원)** 중 누구를 돌려줄까?

**확인 및 해설**

- **결과**: 12만 원인 경쟁사 B도 나오지만, **9만 원인 경쟁사 A까지 함께 나온다!** (문자열 비교에서는 첫 글자 `'9'`가 `'1'`보다 사전순으로 크므로 `"90000" > "100000"`이 참이 된다.)
- **이유**: `xsd:integer`나 `xsd:decimal`을 지정하지 않으면 기계는 숫자가 아니라 글자 순서로 비교한다.
- **리뷰 포인트**: 금액·점수·날짜처럼 **크기 비교나 기간 필터가 필요한 필드**에는 반드시 SHACL에서 `sh:datatype xsd:integer` / `xsd:decimal` / `xsd:date`를 강제해야 한다.

> [!note] 개발·데이터 관점 짚고 가기: 타임존과 `xsd:decimal`
> - **`xsd:dateTime` 타임존**: `"2026-12-08T10:00:00"`처럼 타임존이 빠지면 서로 다른 서버·에이전트가 남긴 시각을 정확히 정렬할 수 없다. 항상 UTC(`Z`) 또는 오프셋(`+09:00`)을 붙인다.
> - **`xsd:decimal` vs `xsd:double`**: 금액·할인율·비율 등 정확한 수치가 필요한 비즈니스 데이터는 이진 부동소수점 오차가 생기는 `xsd:double` 대신 **`xsd:decimal`**을 쓰는 것이 안전하다.


---

## 5. 전체 자료형 한눈에 보기 (참고용)

W3C XML Schema 1.1(`http://www.w3.org/2001/XMLSchema#`)의 내장 자료형 전체를 정리했다.

### 자주 사용하는 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `xsd:string` | 문자열 | 일반 유니코드 문자열 | `"엔터프라이즈 요금제"^^xsd:string` |
| `xsd:boolean` | 불리언(참/거짓) | 참(`true`) 또는 거짓(`false`) 논리값 | `"true"^^xsd:boolean` |
| `xsd:anyURI` | URI 리터럴 | 웹 주소·URI를 리터럴 값으로 표현 (개체 IRI와 구분) | `"https://example.org"^^xsd:anyURI` |
| `xsd:decimal` | 십진수 | 오차 없는 임의 정밀도 10진수 (금액·비율 권장) | `"29900.50"^^xsd:decimal` |
| `xsd:float` | 단정밀도 부동소수점 | IEEE 32비트 근사 실수 | `"1.5E2"^^xsd:float` |
| `xsd:double` | 배정밀도 부동소수점 | IEEE 64비트 근사 실수 | `"3.14159265"^^xsd:double` |
| `xsd:integer` | 정수 | 임의 크기의 정수 (음수·0·양수 모두 가능) | `"1250"^^xsd:integer` |
| `xsd:nonNegativeInteger` | 음이 아닌 정수 | 0 이상의 정수 (`≥ 0`, 인원·개수에 권장) | `"0"^^xsd:nonNegativeInteger` |
| `xsd:positiveInteger` | 양의 정수 | 1 이상의 정수 (`> 0`) | `"10"^^xsd:positiveInteger` |
| `xsd:dateTime` | 날짜와 시각 | 날짜와 시각 (타임존 선택) | `"2026-12-11T09:00:00+09:00"^^xsd:dateTime` |
| `xsd:dateTimeStamp` | 타임존 필수 날짜·시각 | 타임존 표기가 필수인 날짜와 시각 (XSD 1.1) | `"2026-12-11T09:00:00+09:00"^^xsd:dateTimeStamp` |
| `xsd:date` | 날짜 | 연-월-일 날짜 단독 표현 | `"2026-12-11"^^xsd:date` |
| `xsd:time` | 시각 | 시:분:초 시각 단독 표현 | `"09:30:00+09:00"^^xsd:time` |
| `xsd:gYearMonth` | 연월 | 연도와 월만 표현 | `"2026-12"^^xsd:gYearMonth` |
| `xsd:gYear` | 연도 | 연도만 표현 | `"2026"^^xsd:gYear` |
| `xsd:duration` | 기간 | ISO 8601 일반 기간 표현 | `"P1Y2M3DT4H"^^xsd:duration` |

### 기타 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `xsd:normalizedString` | 정규화 문자열 | 줄바꿈·탭을 공백으로 정규화한 문자열 | `"서울시 강남구"^^xsd:normalizedString` |
| `xsd:token` | 토큰 문자열 | 앞뒤 공백 제거 및 연속 공백을 하나로 줄인 문자열 | `"PLAN-A"^^xsd:token` |
| `xsd:language` | 언어 코드 | BCP 47 표준 언어 태그 문자열 | `"ko-KR"^^xsd:language` |
| `xsd:Name` | XML 이름 | XML 이름 규칙을 따르는 문자열 | `"ex:Plan"^^xsd:Name` |
| `xsd:NCName` | 비콜론 XML 이름 | 콜론(`:`)을 포함하지 않는 XML 이름 | `"BasicPlan"^^xsd:NCName` |
| `xsd:NMTOKEN` | 이름 토큰 | XML 이름 토큰 문자열 | `"v1.2"^^xsd:NMTOKEN` |
| `xsd:ID` | XML 식별자 | XML 문서 내 고유 식별자 문자열 | `"doc-001"^^xsd:ID` |
| `xsd:IDREF` | XML 식별자 참조 | `xsd:ID` 값을 참조하는 문자열 | `"doc-001"^^xsd:IDREF` |
| `xsd:ENTITY` | XML 엔티티 | XML에서 선언된 엔티티 이름 | `"logoImg"^^xsd:ENTITY` |
| `xsd:hexBinary` | 16진수 이진 데이터 | 16진수로 인코딩된 바이너리 데이터 | `"0FB7"^^xsd:hexBinary` |
| `xsd:base64Binary` | Base64 이진 데이터 | Base64로 인코딩된 바이너리 데이터 | `"SGVsbG8="^^xsd:base64Binary` |
| `xsd:QName` | 적격 이름 | 접두사를 포함한 XML 적격 이름 | `"ex:price"^^xsd:QName` |
| `xsd:NOTATION` | 표기법 이름 | XML 표기법 선언 참조 | `"ex:jpeg"^^xsd:NOTATION` |
| `xsd:nonPositiveInteger` | 0 이하 정수 | 0 이하의 정수 (`≤ 0`) | `"-5"^^xsd:nonPositiveInteger` |
| `xsd:negativeInteger` | 음의 정수 | 0보다 작은 정수 (`< 0`) | `"-1"^^xsd:negativeInteger` |
| `xsd:long` | 64비트 정수 | 부호 있는 64비트 정수 | `"9000000000"^^xsd:long` |
| `xsd:int` | 32비트 정수 | 부호 있는 32비트 정수 | `"42000"^^xsd:int` |
| `xsd:short` | 16비트 정수 | 부호 있는 16비트 정수 | `"32000"^^xsd:short` |
| `xsd:byte` | 8비트 정수 | 부호 있는 8비트 정수 (`-128`~`127`) | `"120"^^xsd:byte` |
| `xsd:unsignedLong` | 부호 없는 64비트 정수 | 0 이상 64비트 정수 | `"18000000000"^^xsd:unsignedLong` |
| `xsd:unsignedInt` | 부호 없는 32비트 정수 | 0 이상 32비트 정수 | `"65536"^^xsd:unsignedInt` |
| `xsd:unsignedShort` | 부호 없는 16비트 정수 | 0 이상 16비트 정수 | `"8080"^^xsd:unsignedShort` |
| `xsd:unsignedByte` | 부호 없는 8비트 정수 | 0~255 범위 정수 | `"255"^^xsd:unsignedByte` |
| `xsd:gMonthDay` | 월일 | 매년 반복되는 월과 일 표현 | `"--12-25"^^xsd:gMonthDay` |
| `xsd:gDay` | 일 | 매월 반복되는 일자 표현 | `"---15"^^xsd:gDay` |
| `xsd:gMonth` | 월 | 매년 반복되는 월 표현 | `"--12"^^xsd:gMonth` |
| `xsd:yearMonthDuration` | 연월 기간 | 연·월 단위 기간 (대소 비교 가능) | `"P1Y6M"^^xsd:yearMonthDuration` |
| `xsd:dayTimeDuration` | 일시 기간 | 일·시·분·초 단위 기간 (대소 비교 가능) | `"P3DT12H"^^xsd:dayTimeDuration` |

> 공식 스펙: [W3C XML Schema Definition Language (XSD) 1.1 Part 2: Datatypes](https://www.w3.org/TR/xmlschema11-2/)

---

> **다음 어휘로 이동**: [25-V5-SPARQL](05-SPARQL-정보_조회.md) — 이제 이렇게 모델링하고 자료형까지 갖춘 그래프에서 원하는 답을 꺼내는 질의 언어 **SPARQL**을 살펴본다.
