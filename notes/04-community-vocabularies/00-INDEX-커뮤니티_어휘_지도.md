---
title: C0. 커뮤니티 어휘 지도 — 공식 표준의 빈자리를 메우는 확장 어휘
module: C0
parent: "../../docs/04-목차.md"
prev: "[V14. OWL-Time](../03-standard-vocabularies/14-OWL-Time-시점과_기간_다루기.md)"
next: "[C1. P-Plan](01-P-Plan-워크플로우와_계획_표현.md)"
estimated_time: 5분
status: draft
updated: 2026-12-11
tags: [학습자료, 온톨로지, 어휘, 커뮤니티어휘, C0]
---

# C0. 커뮤니티 어휘 지도: 공식 표준의 빈자리를 메우는 확장 어휘

> **소요 시간**: 약 5분 · **목차**: [목차 (README)](../../README.md) · **이전**: [V14. OWL-Time](../03-standard-vocabularies/14-OWL-Time-시점과_기간_다루기.md) · **다음**: [C1. P-Plan](01-P-Plan-워크플로우와_계획_표현.md)

[표준 어휘 레퍼런스](../03-standard-vocabularies/00-INDEX-표준_어휘_지도.md)에서는 W3C·DCMI 등 국제 표준화 기구가 공식 권고(Recommendation)한 어휘를 다뤘다.
하지만 실무에서 온톨로지를 설계하다 보면 **공식 표준이 의도적으로 비워 둔 세부 영역**(예: `prov:Plan` 내부의 워크플로우 단계와 입출력 변수, 저작·수집의 세밀한 구분 등)을 표현해야 하는 순간이 자주 온다.

이 폴더(`04-community-vocabularies/`)는 **공식 표준은 아니지만, W3C 표준을 확장하거나 학계·실무 커뮤니티에서 사실상(de facto) 어휘로 널리 재사용되는 어휘**를 별도로 구분해 정리한다.

---

## 1. 왜 표준 어휘와 폴더를 나누어 관리하나

| 구분 | 표준 어휘 (`03-standard-vocabularies/`) | 커뮤니티 어휘 (`04-community-vocabularies/`) |
|------|--------------------------------------|-------------------------------------------|
| **제정 주체** | W3C, DCMI, OGC, ISO 등 국제 표준화 기구 | 대학 연구실, 커뮤니티 그룹, 오픈소스 프로젝트 등 |
| **안정성·수명** | 공식 권고안(Recommendation)으로 장기 유지 | 널리 쓰이지만 유지보수·버전 관리 정책이 제각각 |
| **도입 시 주의** | 그대로 참조(Reuse)해도 상호운용성 높음 | **어떤 클래스·속성만 쓸지 팀 프로파일에 명시** 권장 |
| **예시** | `RDF`, `RDFS`, `OWL`, `SHACL`, `SKOS`, `PROV-O`, `ORG`, `ODRL`, `OWL-Time` | **`P-Plan`**, `PAV`, `FOAF`, `BIBO`, `OPMW` |

> [!note] 표기 원칙
> 커뮤니티 어휘를 문서나 설계서에 적을 때는 "W3C 표준"이라고 통칭하지 않고, **"W3C PROV-O의 커뮤니티 확장 어휘(P-Plan)"**처럼 공식 표준과의 관계와 출처를 구분해 표기한다.

---

## 2. 본 필기노트에서 다루는 커뮤니티 어휘 트랙

| 순서 | 어휘 | 접두사 | 기반 표준 | 한 줄 역할 | 언제 꺼내 쓰나 | 공식 문서 |
|------|------|--------|-----------|------------|----------------|-----------|
| **C1** | [P-Plan](01-P-Plan-워크플로우와_계획_표현.md) | `p-plan:` | W3C [PROV-O](../03-standard-vocabularies/08-PROV-O-출처와_이력_관리.md) | 워크플로우 **계획(`Plan`)·단계(`Step`)·입출력 변수(`Variable`)**와 실제 실행 이력 연결 | 에이전틱 워크플로우, 데이터 파이프라인, 재현 가능한 실험 절차 설계 | [P-Plan Spec](https://vocab.linkeddata.es/p-plan/) |

---

## 3. 실무에서 자주 마주치는 주요 커뮤니티 어휘 참고 목록

아래 어휘들은 공식 표준은 아니지만 시맨틱 웹·지식 그래프 생태계에서 자주 인용된다. *(전체 분야별 카탈로그는 [V0. 표준 어휘 지도](../03-standard-vocabularies/00-INDEX-표준_어휘_지도.md) 2절을 함께 참고한다.)*

| 어휘 | 접두사 | 기반/주체 | 주요 용도 |
|------|--------|-----------|-----------|
| **[P-Plan](https://vocab.linkeddata.es/p-plan/)** | `p-plan:` | OEG / USC ISI (PROV-O 확장) | 사전 계획(워크플로우 단계·입출력 변수)과 사후 실행 이력(`prov:Activity`) 연결 |
| **[PAV](https://pav-ontology.github.io/pav/)** | `pav:` | 학계/실무 (PROV-O 확장) | 저작(`authoredBy`), 큐레이션(`curatedBy`), 수집(`retrievedFrom`)의 세밀한 구분 |
| **[FOAF](http://xmlns.com/foaf/spec/)** | `foaf:` | 커뮤니티 | 사람(`Person`), 에이전트, 이름, 이메일, 소속·지인 관계 표현 |
| **[BIBO](https://www.dublincore.org/specifications/bibo/)** | `bibo:` | 커뮤니티 | 논문, 보고서, 책, 인용 등 서지(Bibliography) 정보 |
| **[OPMW](https://www.opmw.org/ontology/)** | `opmw:` | OEG / USC ISI (P-Plan 확장) | 과학 워크플로우 템플릿과 실행 계보의 상세 모델링 |

---

> **다음 어휘로 이동**: [C1. P-Plan](01-P-Plan-워크플로우와_계획_표현.md) — W3C `PROV-O`의 빈자리인 **사전 계획(워크플로우 단계와 입출력 슬롯)**을 표현하는 확장 어휘를 살펴본다.
