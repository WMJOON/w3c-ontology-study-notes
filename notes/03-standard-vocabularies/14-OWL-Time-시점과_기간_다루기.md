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

단순히 자료의 발행일을 적는 것을 넘어, **한 요금제의 유효기간은 언제부터 언제까지인가? 프로모션 기간과 어떤 관계인가?**를 표현하려면 시점과 기간을 각각 다룰 필요가 있다. `OWL-Time`은 시점·기간 및 그 사이의 시간 관계를 표현하는 어휘를 제공한다. [W3C OWL-Time 명세](https://www.w3.org/TR/owl-time/)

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

W3C OWL-Time(`http://www.w3.org/2006/time#`)의 전체 클래스·속성·Allen 기간 관계를 항목별로 정리했다.

| 어휘 | 구분 | 설명 |
|---|---|---|
| `time:TemporalEntity` | 핵심 클래스 | `Instant`와 `Interval`의 공통 상위 클래스 |
| `time:Instant` | 핵심 클래스 | 길이가 0인 하나의 시점 |
| `time:Interval` | 핵심 클래스 | 시작과 끝이 있는 시간 구간(기간) |
| `time:ProperInterval` | 핵심 클래스 | 시작과 끝이 서로 다른(길이 > 0) 진정한 기간 |
| `time:TemporalPosition` | 좌표 클래스 | 시간축 위의 위치 표현 상위 클래스 |
| `time:TimePosition` | 좌표 클래스 | 숫자 또는 명목 좌표로 표현한 시간 위치 |
| `time:GeneralDateTimeDescription` | 달력 클래스 | 임의 달력 체계(TRS)의 구조화된 날짜·시각 설명 |
| `time:DateTimeDescription` | 달력 클래스 | 그레고리력 기준의 구조화된 날짜·시각 설명 |
| `time:DateTimeInterval` | 달력 클래스 | 연·월·일 단위(예: 2026년 12월)에 딱 떨어지는 기간 |
| `time:TemporalDuration` | 길이 클래스 | 시간의 길이 표현 상위 클래스 |
| `time:Duration` | 길이 클래스 | 단일 단위와 숫자로 표현한 기간 길이 (예: 30일) |
| `time:GeneralDurationDescription` | 길이 클래스 | 임의 시간 체계(TRS)의 연·월·일·시·분·초 분해 기간 길이 |
| `time:DurationDescription` | 길이 클래스 | 그레고리력 기준의 연·월·일·시·분·초 분해 기간 길이 |
| `time:TRS` | 기준 클래스 | 시간 참조 체계 (그레고리력, Unix 시간, 지질 시대 등) |
| `time:TemporalUnit` | 단위 클래스 | 시간 측정 단위 클래스 (`unitYear`~`unitSecond`) |
| `time:DayOfWeek` | 보조 클래스 | 요일 클래스 (`time:Monday`~`time:Sunday`) |
| `time:MonthOfYear` | 보조 클래스 | 월 클래스 |
| `time:TimeZone` | 보조 클래스 | 표준 시간대(Timezone) 클래스 |
| `time:hasTime` | 연결 속성 | 임의의 개체에 시간 개체(`TemporalEntity`) 연결 |
| `time:hasBeginning` | 연결 속성 | 시간 개체의 시작 시점(`Instant`) 연결 |
| `time:hasEnd` | 연결 속성 | 시간 개체의 종료 시점(`Instant`) 연결 |
| `time:before` | 순서 속성 | 시간 개체 A가 B보다 앞서 일어남 |
| `time:after` | 순서 속성 | 시간 개체 A가 B보다 뒤에 일어남 (`before`의 역관계) |
| `time:inside` | 포함 속성 | 특정 시점(`Instant`)이 기간(`Interval`) 내부에 포함됨 |
| `time:hasTemporalDuration` | 길이 속성 | 시간 개체에 길이(`TemporalDuration`) 연결 |
| `time:hasDuration` | 길이 속성 | 단일 단위 길이(`Duration`) 연결 |
| `time:hasDurationDescription` | 길이 속성 | 구조화된 길이(`GeneralDurationDescription`) 연결 |
| `time:hasXSDDuration` | 길이 속성 | XSD 기간 리터럴(`xsd:duration`) 직접 연결 |
| `time:inTemporalPosition` | 시점 값 | `Instant`를 일반 `TemporalPosition` 노드로 연결 |
| `time:inTimePosition` | 시점 값 | `Instant`를 숫자/명목 좌표(`TimePosition`) 노드로 연결 |
| `time:inDateTime` | 시점 값 | `Instant`를 구조화된 `DateTimeDescription`으로 연결 |
| `time:inXSDDate` | 시점 값 | `Instant`를 `xsd:date` 리터럴로 직접 연결 |
| `time:inXSDDateTime` | 시점 값 | `Instant`를 `xsd:dateTime` 리터럴로 연결 *(구버전, 타임존 선택)* |
| `time:inXSDDateTimeStamp` | 시점 값 | `Instant`를 타임존 필수 `xsd:dateTimeStamp`로 연결 *(권장)* |
| `time:inXSDgYear` | 시점 값 | `Instant`를 연도 리터럴(`xsd:gYear`)로 연결 |
| `time:inXSDgYearMonth` | 시점 값 | `Instant`를 연월 리터럴(`xsd:gYearMonth`)로 연결 |
| `time:intervalBefore` | Allen 관계 | 기간 A가 기간 B 시작 전에 완전히 끝남 |
| `time:intervalAfter` | Allen 관계 | 기간 A가 기간 B 종료 후에 시작함 (`intervalBefore` 역관계) |
| `time:intervalMeets` | Allen 관계 | 기간 A의 끝이 기간 B의 시작과 정확히 맞닿음 |
| `time:intervalMetBy` | Allen 관계 | 기간 A의 시작이 기간 B의 끝과 정확히 맞닿음 |
| `time:intervalOverlaps` | Allen 관계 | 기간 A가 먼저 시작해 B와 일부 겹치고 B보다 먼저 끝남 |
| `time:intervalOverlappedBy` | Allen 관계 | `intervalOverlaps`의 역관계 |
| `time:intervalStarts` | Allen 관계 | 기간 A와 B가 같은 시점에 시작하고 A가 먼저 끝남 |
| `time:intervalStartedBy` | Allen 관계 | `intervalStarts`의 역관계 |
| `time:intervalDuring` | Allen 관계 | 기간 A가 기간 B의 내부에 완전히 포함됨 (시작·끝 모두 안쪽) |
| `time:intervalContains` | Allen 관계 | 기간 A가 기간 B를 완전히 포함함 (`intervalDuring` 역관계) |
| `time:intervalFinishes` | Allen 관계 | 기간 A가 B보다 늦게 시작해 같은 시점에 끝남 |
| `time:intervalFinishedBy` | Allen 관계 | `intervalFinishes`의 역관계 |
| `time:intervalEquals` | Allen 관계 | 기간 A와 B의 시작 시점과 종료 시점이 모두 동일함 |
| `time:intervalDisjoint` | Allen 관계 | 기간 A와 B가 전혀 겹치지 않음 (`Before` 또는 `After`) |
| `time:intervalIn` | Allen 관계 | 기간 A가 B 안에 속함 (`During`·`Starts`·`Finishes` 통합) |
| `time:hasTRS` | 달력·좌표 | 시간 위치/설명이 사용하는 시간 참조 체계(TRS) 지정 |
| `time:numericPosition` | 달력·좌표 | 시간 좌표의 숫자 값(예: Unix 타임스탬프) |
| `time:nominalPosition` | 달력·좌표 | 시간 좌표의 명목 이름(예: 지질 시대명) |
| `time:numericDuration` | 달력·좌표 | `Duration`의 수치 값 |
| `time:unitType` | 달력·좌표 | `Duration` 또는 `DateTimeDescription`의 시간 단위 지정 |
| `time:year` | 달력 필드 | 시점 설명의 연(Year) 필드 |
| `time:month` | 달력 필드 | 시점 설명의 월(Month) 필드 |
| `time:week` | 달력 필드 | 시점 설명의 연중 주차(Week) 필드 |
| `time:day` | 달력 필드 | 시점 설명의 일(Day) 필드 |
| `time:hour` | 달력 필드 | 시점 설명의 시(Hour) 필드 |
| `time:minute` | 달력 필드 | 시점 설명의 분(Minute) 필드 |
| `time:second` | 달력 필드 | 시점 설명의 초(Second) 필드 |
| `time:monthOfYear` | 달력 필드 | 시점 설명의 월 개체(`MonthOfYear`) 연결 |
| `time:dayOfWeek` | 달력 필드 | 시점 설명의 요일 개체(`DayOfWeek`) 연결 |
| `time:dayOfYear` | 달력 필드 | 연중 몇 번째 날인지(1~366) 지정 |
| `time:timeZone` | 달력 필드 | 시점 설명의 시간대(`TimeZone`) 연결 |
| `time:years` | 길이 필드 | 기간 길이의 연(Years) 수량 |
| `time:months` | 길이 필드 | 기간 길이의 월(Months) 수량 |
| `time:weeks` | 길이 필드 | 기간 길이의 주(Weeks) 수량 |
| `time:days` | 길이 필드 | 기간 길이의 일(Days) 수량 |
| `time:hours` | 길이 필드 | 기간 길이의 시(Hours) 수량 |
| `time:minutes` | 길이 필드 | 기간 길이의 분(Minutes) 수량 |
| `time:seconds` | 길이 필드 | 기간 길이의 초(Seconds) 수량 |
| `time:unitMillennium` | 단위 개체 | 1,000년 단위 |
| `time:unitCentury` | 단위 개체 | 100년 단위 |
| `time:unitDecade` | 단위 개체 | 10년 단위 |
| `time:unitYear` | 단위 개체 | 1년 단위 |
| `time:unitMonth` | 단위 개체 | 1개월 단위 |
| `time:unitWeek` | 단위 개체 | 1주 단위 |
| `time:unitDay` | 단위 개체 | 1일 단위 |
| `time:unitHour` | 단위 개체 | 1시간 단위 |
| `time:unitMinute` | 단위 개체 | 1분 단위 |
| `time:unitSecond` | 단위 개체 | 1초 단위 |
| `time:Monday` | 요일 개체 | 월요일 |
| `time:Tuesday` | 요일 개체 | 화요일 |
| `time:Wednesday` | 요일 개체 | 수요일 |
| `time:Thursday` | 요일 개체 | 목요일 |
| `time:Friday` | 요일 개체 | 금요일 |
| `time:Saturday` | 요일 개체 | 토요일 |
| `time:Sunday` | 요일 개체 | 일요일 |

> 공식 스펙: [W3C Time Ontology in OWL (OWL-Time)](https://www.w3.org/TR/owl-time/)
---
[다음: 커뮤니티 어휘 지도](../04-community-vocabularies/00-INDEX-커뮤니티_어휘_지도.md)
