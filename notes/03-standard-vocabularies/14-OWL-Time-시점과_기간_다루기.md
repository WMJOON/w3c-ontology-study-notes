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

W3C OWL-Time(`http://www.w3.org/2006/time#`)의 시점·기간·달력·Allen 기간 관계 전체 어휘를 범주별로 정리했다.

| 범주 | 어휘 목록 | 요약 역할 |
|------|-----------|-----------|
| **시간 개체·좌표 클래스** | `time:TemporalEntity`, `time:Instant`, `time:Interval`, `time:ProperInterval`, `time:TemporalPosition`, `time:TimePosition`, `time:GeneralDateTimeDescription`, `time:DateTimeDescription`, `time:DateTimeInterval`, `time:TemporalDuration`, `time:Duration`, `time:GeneralDurationDescription`, `time:DurationDescription`, `time:TRS`, `time:TemporalUnit`, `time:DayOfWeek`, `time:MonthOfYear`, `time:TimeZone` | 시점·기간·길이, 시간 참조 체계(TRS), 달력 구조화 표현, 단위·요일·월·시간대 |
| **시점·기간 연결 속성** | `time:hasTime`, `time:hasBeginning`, `time:hasEnd`, `time:before`, `time:after`, `time:inside`, `time:hasTemporalDuration`, `time:hasDuration`, `time:hasDurationDescription`, `time:hasXSDDuration`, `time:inTemporalPosition`, `time:inTimePosition`, `time:inDateTime`, `time:inXSDDate`, `time:inXSDDateTime`, `time:inXSDDateTimeStamp`, `time:inXSDgYear`, `time:inXSDgYearMonth` | 대상에 시점/기간·시작/종료·전후 관계 및 XSD 리터럴 값 연결 |
| **Allen 기간 관계 (13종+)** | `time:intervalBefore`, `time:intervalAfter`, `time:intervalMeets`, `time:intervalMetBy`, `time:intervalOverlaps`, `time:intervalOverlappedBy`, `time:intervalStarts`, `time:intervalStartedBy`, `time:intervalDuring`, `time:intervalContains`, `time:intervalFinishes`, `time:intervalFinishedBy`, `time:intervalEquals`, `time:intervalDisjoint`, `time:intervalIn` | 두 기간(`ProperInterval`) 사이의 선후·맞닿음·중첩·포함·일치 위상 관계 |
| **달력·단위·좌표 속성** | `time:hasTRS`, `time:numericPosition`, `time:nominalPosition`, `time:numericDuration`, `time:unitType`, `time:year`, `time:month`, `time:monthOfYear`, `time:week`, `time:day`, `time:dayOfWeek`, `time:dayOfYear`, `time:hour`, `time:minute`, `time:second`, `time:timeZone`, `time:years`, `time:months`, `time:weeks`, `time:days`, `time:hours`, `time:minutes`, `time:seconds` | 연·월·주·일·시·분·초 단위의 구조화된 시점 및 기간 길이 표현 |
| **주요 단위·요일 개체** | `time:unitMillennium`, `time:unitCentury`, `time:unitDecade`, `time:unitYear`, `time:unitMonth`, `time:unitWeek`, `time:unitDay`, `time:unitHour`, `time:unitMinute`, `time:unitSecond`, `time:Monday`, `time:Tuesday`, `time:Wednesday`, `time:Thursday`, `time:Friday`, `time:Saturday`, `time:Sunday` | 표준 시간 단위 및 요일 개체 |

> 공식 스펙: [W3C Time Ontology in OWL (OWL-Time)](https://www.w3.org/TR/owl-time/)

---
[다음: 커뮤니티 어휘 지도](../04-community-vocabularies/00-INDEX-커뮤니티_어휘_지도.md)
