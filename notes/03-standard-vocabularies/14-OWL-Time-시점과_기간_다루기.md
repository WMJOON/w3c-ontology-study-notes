---
title: V14. 시점과 기간 다루기 — OWL-Time
module: V14
parent: "../../docs/04-목차.md"
prev: "13-DCMI-문서의_발행과_변경_기록.md"
next: "../04-community-vocabularies/00-INDEX-커뮤니티_어휘_지도.md"
estimated_time: 10분
status: draft
updated: 2026-12-09
---

# V14. 시점과 기간 다루기

> **소요 시간:** 약 10분 · [이전: 문서의 발행과 변경 기록](13-DCMI-문서의_발행과_변경_기록.md) · [다음: 커뮤니티 어휘 지도](../04-community-vocabularies/00-INDEX-커뮤니티_어휘_지도.md)

## 언제 필요할까?

단순히 자료의 발행일을 적는 것을 넘어, **한 요금제의 유효기간은 언제부터 언제까지인가? 프로모션 기간과 어떤 관계인가**?를 표현하려면 시점과 기간을 각각 다룰 필요가 있다. `OWL-Time`은 시점·기간 및 그 사이의 시간 관계를 표현하는 어휘를 제공한다. [W3C OWL-Time 명세](https://www.w3.org/TR/owl-time/)

| 표기 | 영문명 | 한글 설명 | 역할 |
|---|---|---|---|
| `time:Instant` | instant | 시점 | 하나의 시점을 나타낸다. |
| `time:Interval` | interval | 기간 | 시간의 구간을 나타낸다. |
| `time:hasBeginning` | has beginning | 시작 시점 | 시간 대상과 그 시작 시점을 연결한다. |
| `time:hasEnd` | has end | 종료 시점 | 시간 대상과 그 종료 시점을 연결한다. |
| `time:inXSDDateTimeStamp` | in XSD date-time stamp | 날짜·시간 값 | 시점을 시간대가 있는 날짜·시간 값으로 나타낸다. |
| `time:intervalOverlaps` | interval overlaps | 기간 중첩 관계 | OWL-Time이 정의한 특정한 방향의 기간 중첩 관계를 표현한다. |

## 가상의 요금제 유효기간

```turtle
@prefix time: <http://www.w3.org/2006/time#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix ex: <https://example.org/market#> .

ex:BasicPlan ex:validPeriod ex:BasicPlanPeriod .

ex:BasicPlanPeriod a time:Interval ;
    time:hasBeginning ex:PeriodStart ;
    time:hasEnd ex:PeriodEnd .

ex:PeriodStart a time:Instant ;
    time:inXSDDateTimeStamp "2026-01-01T00:00:00+09:00"^^xsd:dateTimeStamp .

ex:PeriodEnd a time:Instant ;
    time:inXSDDateTimeStamp "2026-03-01T00:00:00+09:00"^^xsd:dateTimeStamp .
```

`ex:validPeriod`는 이 예시에서 직접 만든 속성이다. 예시 IRI와 날짜는 가상이다. **종료 시각이 포함되는지** 같은 업무상 경계 규칙은 별도로 정해야 한다. `xsd:dateTimeStamp`를 지원하는지도 도구에서 확인한다.

## 단순 날짜와 기간 관계의 차이

| 질문 | 가능한 표현 |
|---|---|
| 보고서의 발행일은? | `dcterms:issued`와 날짜 리터럴 |
| 조사는 언제 시작·종료됐나? | 활동에 `prov:startedAtTime`, `prov:endedAtTime` 연결 |
| 요금제의 유효기간은? | 기간 개체와 그 시작·종료 시점 연결 |
| 두 기간은 어떤 관계인가? | OWL-Time의 기간 관계를 정의에 맞게 기록하거나 별도 처리로 판단 |

두 기간의 날짜를 적었다고 해서 모든 도구가 중첩 여부를 자동 계산하거나 `time:intervalOverlaps`를 자동 생성하는 것은 아니다. 또한 일상적인 “겹친다”는 말과 특정 기간 관계의 정식 정의가 일치하는지 확인해야 한다. [W3C OWL-Time 명세](https://www.w3.org/TR/owl-time/)

**확인해 보기:** 보고서의 발행일만 보관하려는데 반드시 별도의 기간 개체를 만들어야 할까?

**답 확인:** 아니다. 자료의 공식 발행일을 표현하는 데 의미가 맞으면 `dcterms:issued`와 날짜 값을 사용하는 방식으로 충분할 수 있다. 기간 자체와 그 관계가 필요한 경우 OWL-Time 모델링을 검토한다.


---

## 전체 어휘 한눈에 보기 (참고용)

W3C OWL-Time(`http://www.w3.org/2006/time#`)의 전체 클래스·속성·Allen 기간 관계를 정리했다.

### 자주 사용하는 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `time:Instant` | 시점 | 길이가 0인 하나의 시점 | `ex:tStart a time:Instant .` |
| `time:Interval` | 기간 | 시작과 끝이 있는 시간 구간 | `ex:promoPeriod a time:Interval .` |
| `time:ProperInterval` | 진정한 기간 | 시작과 끝이 서로 다른(길이 > 0) 기간 | `ex:q4Interval a time:ProperInterval .` |
| `time:Duration` | 단일 단위 길이 | 숫자 1개와 단위 1개로 표현한 기간 길이 | `[ a time:Duration ; time:numericDuration 30 ; time:unitType time:unitDay ]` |
| `time:hasTime` | 시간 연결 | 임의의 개체에 `TemporalEntity` 연결 | `ex:event1 time:hasTime ex:promoPeriod .` |
| `time:hasBeginning` | 시작 시점 | 시간 개체의 시작 `Instant` 연결 | `ex:promoPeriod time:hasBeginning ex:tStart .` |
| `time:hasEnd` | 종료 시점 | 시간 개체의 종료 `Instant` 연결 | `ex:promoPeriod time:hasEnd ex:tEnd .` |
| `time:before` | 이전(선행) | 시간 개체 A가 B보다 앞서 일어남 | `ex:tStart time:before ex:tEnd .` |
| `time:after` | 이후(후행) | 시간 개체 A가 B보다 뒤에 일어남 (`before` 역관계) | `ex:tEnd time:after ex:tStart .` |
| `time:inside` | 내부 시점 | 특정 `Instant`가 `Interval` 내부에 포함됨 | `ex:promoPeriod time:inside ex:launchDay .` |
| `time:hasDuration` | 단일 길이 연결 | 단일 단위 길이(`Duration`) 연결 | `ex:promoPeriod time:hasDuration ex:dur30d .` |
| `time:hasXSDDuration` | XSD 기간 값 | XSD 기간 리터럴(`xsd:duration`) 직접 연결 | `ex:promoPeriod time:hasXSDDuration "P30D"^^xsd:duration .` |
| `time:inXSDDate` | XSD 날짜 값 | `Instant`를 `xsd:date` 리터럴로 직접 연결 | `ex:tStart time:inXSDDate "2026-01-01"^^xsd:date .` |
| `time:inXSDDateTimeStamp` | 타임존 필수 날짜·시각 | `Instant`를 `xsd:dateTimeStamp`로 연결 *(권장)* | `ex:tStart time:inXSDDateTimeStamp "2026-01-01T00:00:00+09:00"^^xsd:dateTimeStamp .` |
| `time:intervalBefore` | 기간 선행 | 기간 A가 기간 B 시작 전에 완전히 끝남 | `ex:q1 time:intervalBefore ex:q3 .` |
| `time:intervalAfter` | 기간 후행 | 기간 A가 기간 B 종료 후에 시작함 | `ex:q3 time:intervalAfter ex:q1 .` |
| `time:intervalMeets` | 기간 맞닿음(앞) | 기간 A의 끝이 기간 B의 시작과 정확히 일치 | `ex:q1 time:intervalMeets ex:q2 .` |
| `time:intervalOverlaps` | 기간 중첩(앞) | A가 먼저 시작해 B와 일부 겹치고 B보다 먼저 끝남 | `ex:promoA time:intervalOverlaps ex:promoB .` |
| `time:intervalDuring` | 기간 내부 포함 | A가 B의 내부에 완전히 포함됨 (시작·끝 모두 안쪽) | `ex:feb2026 time:intervalDuring ex:q1_2026 .` |
| `time:intervalContains` | 기간 포함함 | A가 B를 내부에 완전히 포함함 (`intervalDuring` 역관계) | `ex:q1_2026 time:intervalContains ex:feb2026 .` |
| `time:intervalEquals` | 기간 일치 | A와 B의 시작 시점과 종료 시점이 모두 동일 | `ex:planPeriod time:intervalEquals ex:contractPeriod .` |
| `time:intervalDisjoint` | 기간 분리 | A와 B가 전혀 겹치지 않음 (`Before` 또는 `After`) | `ex:q1 time:intervalDisjoint ex:q3 .` |
| `time:numericDuration` | 길이 수치 | `Duration`의 숫자 크기 | `ex:dur30d time:numericDuration 30 .` |
| `time:unitType` | 단위 지정 | `Duration`·`DateTimeDescription`의 시간 단위 | `ex:dur30d time:unitType time:unitDay .` |
| `time:unitYear` | 년 단위 | 1년 표준 시간 단위 | `time:unitType time:unitYear` |
| `time:unitMonth` | 월 단위 | 1개월 표준 시간 단위 | `time:unitType time:unitMonth` |
| `time:unitWeek` | 주 단위 | 1주 표준 시간 단위 | `time:unitType time:unitWeek` |
| `time:unitDay` | 일 단위 | 1일 표준 시간 단위 | `time:unitType time:unitDay` |
| `time:unitHour` | 시간 단위 | 1시간 표준 시간 단위 | `time:unitType time:unitHour` |
| `time:unitMinute` | 분 단위 | 1분 표준 시간 단위 | `time:unitType time:unitMinute` |
| `time:unitSecond` | 초 단위 | 1초 표준 시간 단위 | `time:unitType time:unitSecond` |

### 기타 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `time:TemporalEntity` | 시간 개체(상위) | `Instant`와 `Interval`의 공통 상위 클래스 | `time:Instant rdfs:subClassOf time:TemporalEntity .` |
| `time:TemporalPosition` | 시간 위치(상위) | 시간축 위의 위치 표현 상위 클래스 | `ex:pos1 a time:TemporalPosition .` |
| `time:TimePosition` | 좌표 시간 위치 | 숫자 또는 명목 좌표로 표현한 시간 위치 | `[ a time:TimePosition ; time:numericPosition 1733875200 ]` |
| `time:GeneralDateTimeDescription` | 일반 달력 시점 | 임의 달력 체계(TRS)의 구조화된 날짜·시각 | `_:dt a time:GeneralDateTimeDescription .` |
| `time:DateTimeDescription` | 그레고리력 시점 | 그레고리력 기준의 구조화된 날짜·시각 | `[ a time:DateTimeDescription ; time:year "2026"^^xsd:gYear ]` |
| `time:DateTimeInterval` | 달력 단위 기간 | 연·월·일 등 달력 단위에 딱 떨어지는 기간 | `ex:dec2026 a time:DateTimeInterval .` |
| `time:TemporalDuration` | 시간 길이(상위) | 시간의 길이 표현 상위 클래스 | `ex:dur1 a time:TemporalDuration .` |
| `time:GeneralDurationDescription` | 일반 분해 길이 | 임의 시간 체계의 연·월·일·시·분·초 분해 길이 | `_:gd a time:GeneralDurationDescription .` |
| `time:DurationDescription` | 그레고리력 분해 길이 | 그레고리력 기준의 연·월·일·시·분·초 분해 길이 | `[ a time:DurationDescription ; time:months 3 ]` |
| `time:TRS` | 시간 참조 체계 | 그레고리력·Unix 시간 등 시간 기준 체계 | `<http://www.opengis.net/def/uom/ISO-8601/0/Gregorian> a time:TRS .` |
| `time:TemporalUnit` | 시간 단위 클래스 | `unitYear`~`unitSecond`의 상위 클래스 | `time:unitDay a time:TemporalUnit .` |
| `time:DayOfWeek` | 요일 클래스 | `time:Monday`~`time:Sunday`의 클래스 | `time:Friday a time:DayOfWeek .` |
| `time:MonthOfYear` | 월 클래스 | 연중 1~12월을 나타내는 클래스 | `ex:December a time:MonthOfYear .` |
| `time:TimeZone` | 시간대 클래스 | 표준 시간대(예: KST, UTC) 클래스 | `ex:KST a time:TimeZone .` |
| `time:hasTemporalDuration` | 길이 연결(상위) | 시간 개체에 `TemporalDuration` 연결 | `ex:promoPeriod time:hasTemporalDuration ex:dur30d .` |
| `time:hasDurationDescription` | 분해 길이 연결 | 분해 길이(`GeneralDurationDescription`) 연결 | `ex:promoPeriod time:hasDurationDescription ex:durDesc .` |
| `time:inTemporalPosition` | 시간 위치 연결 | `Instant`를 일반 `TemporalPosition`으로 연결 | `ex:tStart time:inTemporalPosition ex:pos1 .` |
| `time:inTimePosition` | 좌표 위치 연결 | `Instant`를 숫자/명목 좌표(`TimePosition`)로 연결 | `ex:tStart time:inTimePosition ex:unixPos .` |
| `time:inDateTime` | 달력 시점 연결 | `Instant`를 구조화된 `DateTimeDescription`으로 연결 | `ex:tStart time:inDateTime ex:dtDesc1 .` |
| `time:inXSDDateTime` | XSD 날짜·시각 *(구버전)* | `Instant`를 `xsd:dateTime`으로 연결 (타임존 선택) | `ex:tStart time:inXSDDateTime "2026-01-01T00:00:00"^^xsd:dateTime .` |
| `time:inXSDgYear` | XSD 연도 값 | `Instant`를 `xsd:gYear` 리터럴로 연결 | `ex:tStart time:inXSDgYear "2026"^^xsd:gYear .` |
| `time:inXSDgYearMonth` | XSD 연월 값 | `Instant`를 `xsd:gYearMonth` 리터럴로 연결 | `ex:tStart time:inXSDgYearMonth "2026-01"^^xsd:gYearMonth .` |
| `time:intervalMetBy` | 기간 맞닿음(뒤) | 기간 A의 시작이 기간 B의 끝과 정확히 일치 | `ex:q2 time:intervalMetBy ex:q1 .` |
| `time:intervalOverlappedBy` | 기간 중첩(뒤) | `intervalOverlaps`의 역관계 | `ex:promoB time:intervalOverlappedBy ex:promoA .` |
| `time:intervalStarts` | 같은 시작(짧음) | A와 B가 동시에 시작하고 A가 먼저 끝남 | `ex:jan2026 time:intervalStarts ex:q1_2026 .` |
| `time:intervalStartedBy` | 같은 시작(김) | `intervalStarts`의 역관계 | `ex:q1_2026 time:intervalStartedBy ex:jan2026 .` |
| `time:intervalFinishes` | 같은 종료(짧음) | A가 B보다 늦게 시작해 같은 시점에 끝남 | `ex:mar2026 time:intervalFinishes ex:q1_2026 .` |
| `time:intervalFinishedBy` | 같은 종료(김) | `intervalFinishes`의 역관계 | `ex:q1_2026 time:intervalFinishedBy ex:mar2026 .` |
| `time:intervalIn` | 기간 소속 | A가 B 안에 속함 (`During`·`Starts`·`Finishes` 통합) | `ex:jan2026 time:intervalIn ex:q1_2026 .` |
| `time:hasTRS` | 참조 체계 지정 | 시간 위치/설명이 사용하는 TRS 지정 | `ex:pos1 time:hasTRS <http://www.opengis.net/def/uom/ISO-8601/0/Gregorian> .` |
| `time:numericPosition` | 숫자 좌표 | 시간 좌표의 숫자 값(예: Unix 시간) | `ex:unixPos time:numericPosition 1733875200 .` |
| `time:nominalPosition` | 명목 좌표 | 시간 좌표의 명목 이름(예: 지질 시대명) | `ex:eraPos time:nominalPosition "Holocene" .` |
| `time:year` | 연 필드 | 시점 설명의 연(Year) | `ex:dtDesc1 time:year "2026"^^xsd:gYear .` |
| `time:month` | 월 필드 | 시점 설명의 월(Month) | `ex:dtDesc1 time:month "--12"^^xsd:gMonth .` |
| `time:week` | 주차 필드 | 시점 설명의 연중 주차(1~53) | `ex:dtDesc1 time:week 50 .` |
| `time:day` | 일 필드 | 시점 설명의 일(Day) | `ex:dtDesc1 time:day "---11"^^xsd:gDay .` |
| `time:hour` | 시 필드 | 시점 설명의 시(0~23) | `ex:dtDesc1 time:hour 9 .` |
| `time:minute` | 분 필드 | 시점 설명의 분(0~59) | `ex:dtDesc1 time:minute 30 .` |
| `time:second` | 초 필드 | 시점 설명의 초(0~60) | `ex:dtDesc1 time:second 0 .` |
| `time:monthOfYear` | 월 개체 연결 | 시점 설명의 `MonthOfYear` 개체 연결 | `ex:dtDesc1 time:monthOfYear ex:December .` |
| `time:dayOfWeek` | 요일 개체 연결 | 시점 설명의 `DayOfWeek` 개체 연결 | `ex:dtDesc1 time:dayOfWeek time:Friday .` |
| `time:dayOfYear` | 연중 일수 | 해당 연도의 몇 번째 날인지(1~366) | `ex:dtDesc1 time:dayOfYear 345 .` |
| `time:timeZone` | 시간대 연결 | 시점 설명의 `TimeZone` 개체 연결 | `ex:dtDesc1 time:timeZone ex:KST .` |
| `time:years` | 연 수량(길이) | 기간 길이의 연 수량 | `ex:durDesc time:years 1 .` |
| `time:months` | 월 수량(길이) | 기간 길이의 월 수량 | `ex:durDesc time:months 6 .` |
| `time:weeks` | 주 수량(길이) | 기간 길이의 주 수량 | `ex:durDesc time:weeks 2 .` |
| `time:days` | 일 수량(길이) | 기간 길이의 일 수량 | `ex:durDesc time:days 15 .` |
| `time:hours` | 시간 수량(길이) | 기간 길이의 시간 수량 | `ex:durDesc time:hours 4 .` |
| `time:minutes` | 분 수량(길이) | 기간 길이의 분 수량 | `ex:durDesc time:minutes 30 .` |
| `time:seconds` | 초 수량(길이) | 기간 길이의 초 수량 | `ex:durDesc time:seconds 0 .` |
| `time:unitMillennium` | 천년 단위 | 1,000년 표준 시간 단위 | `time:unitType time:unitMillennium` |
| `time:unitCentury` | 세기 단위 | 100년 표준 시간 단위 | `time:unitType time:unitCentury` |
| `time:unitDecade` | 10년 단위 | 10년 표준 시간 단위 | `time:unitType time:unitDecade` |
| `time:Monday` | 월요일 | 월요일 표준 개체 | `time:dayOfWeek time:Monday` |
| `time:Tuesday` | 화요일 | 화요일 표준 개체 | `time:dayOfWeek time:Tuesday` |
| `time:Wednesday` | 수요일 | 수요일 표준 개체 | `time:dayOfWeek time:Wednesday` |
| `time:Thursday` | 목요일 | 목요일 표준 개체 | `time:dayOfWeek time:Thursday` |
| `time:Friday` | 금요일 | 금요일 표준 개체 | `time:dayOfWeek time:Friday` |
| `time:Saturday` | 토요일 | 토요일 표준 개체 | `time:dayOfWeek time:Saturday` |
| `time:Sunday` | 일요일 | 일요일 표준 개체 | `time:dayOfWeek time:Sunday` |

> 공식 스펙: [W3C Time Ontology in OWL (OWL-Time)](https://www.w3.org/TR/owl-time/)

---
[다음: 커뮤니티 어휘 지도](../04-community-vocabularies/00-INDEX-커뮤니티_어휘_지도.md)
