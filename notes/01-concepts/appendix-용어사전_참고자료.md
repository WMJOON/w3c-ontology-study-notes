---
title: 부록 — 공통 용어 사전 & 참고 자료
module: Appendix
parent: "../../docs/04-목차.md"
prev: "[시점과 기간 다루기](../03-standard-vocabularies/14-OWL-Time-시점과_기간_다루기.md)"
status: draft
updated: 2026-12-15
tags: [학습자료, 온톨로지, 강의, 부록, 용어사전]
---

# 부록: 공통 용어 사전 & 참고 자료

> **목차**: [목차 (README)](../../README.md) · **이전**: [시점과 기간 다루기](../03-standard-vocabularies/14-OWL-Time-시점과_기간_다루기.md)

---

## A.1 공통 용어 사전 (기획자 표현 ↔ 정통 용어)

회의나 문서 리뷰 중 낯선 용어가 나왔을 때 바로 대조해 볼 수 있는 1줄 사전이다.

| 정통 용어 | 실무/기획 표현 | 한 줄 설명 |
|-----------|----------------|------------|
| **선언 (Statement)** | 참이라고 적어 둔 문장 | 온톨로지에 적는 모든 문장. 개별 대상(`ABox`)·분류(`TBox`)·관계(`RBox`)에 대해 선언할 수 있다. 선언하지 않았지만 따라오는 문장은 `함의`다. OWL의 좁은 용어 `Declaration`(이름의 종류를 알리는 문장), 문장 자체를 대상으로 삼는 RDF의 `rdf:Statement`(재현)와는 구분한다 |
| **TBox** | 개념 체계 / 분류 틀 | 어떤 클래스(종류)가 있고 서로 어떻게 포함·배타되는지 정의하는 층 (`직접경쟁사 ⊂ 경쟁사`) |
| **RBox** | 관계 규칙 / 속성 성질 | 관계 자체의 계층과 성질(대칭·전이·역관계·연쇄 등)을 정의하는 층 (`경쟁 관계는 대칭이다`) |
| **ABox** | 개별 사실 / 데이터 건 | 특정 개체(Individual)의 구체적 사실 (`경쟁사 A는 직접경쟁사다`) |
| **Class (클래스)** | 개체의 종류 | 같은 종류의 개체를 묶는 설계도 (`경쟁사`, `일반 기업`) |
| **subClassOf / subPropertyOf** | 상위·하위 계층 | 클래스 계층(`직접경쟁사 ⊂ 경쟁사`)과 관계 계층(`직접경쟁 ⊂ 경쟁`) |
| **Individual (개체)** | 개별 대상 | 구체적인 개별 대상 (`경쟁사 A`, `자회사A`). 여러 클래스에 동시 소속 가능 |
| **공리 (Axiom)** | 도메인 관계 규칙 | 관계의 성질(대칭, 전이 등)을 모델에 한 번 선언해 두는 규칙 |
| **함의 (Entailment)** | 추론으로 따라 나온 사실 | 직접 입력하지 않았지만 공리로부터 논리적으로 도출된 새 트리플 |
| **트리플 (Triple)** | 주어·술어·목적어 1문장 | 온톨로지에서 사실을 기록하는 최소 단위 (`경쟁사A – 경쟁한다 – 경쟁사B`) |
| **IRI** | 전역 고유 식별자 | 한글 이름이 바뀌어도 개체를 유일하게 가리키는 영문 ID (`ex:competitor-a`) |
| **Turtle (.ttl)** | 온톨로지 표기 형식 | 트리플을 사람이 읽기 쉽게 적는 표준 텍스트 포맷 |
| **SPARQL** | 그래프 질의 언어 | RDF 그래프에서 조건에 맞는 답을 꺼내는 질의 언어 |
| **SHACL** | 데이터 품질 검증 규칙 | 저장된 그래프가 필수값·허용값 등 정책 제약을 지키는지 검사하는 표준 |
| **닫힌 세계 가정 (CWA)** | 없으면 "거짓/없음" | 완결성을 가정한 범위에서 명시되지 않은 사실을 거짓으로 취급 |
| **열린 세계 가정 (OWA)** | 없으면 "아직 모름" | OWL 추론 방식. 명시되지 않은 사실은 미확인 상태로 둠 |
| **정방향 추론 (Materialization)** | 미리 계산해 저장 | 데이터 변경 시 추론 결과를 미리 저장해 두어 질의를 단순·빠르게 만듦 |
| **역방향 추론** | 질의할 때 실시간 계산 | 원본만 저장하고 질의 시점에 필요한 규칙만 계산 |
| **역량 질문 (CQ)** | 모델이 답해야 할 핵심 질문 | 온톨로지 설계의 출발점이자 완성도를 검증하는 실무 질문 목록 |

---

## A.2 참고 자료 (심화 학습)

필기노트의 범위를 넘어 형식 논리, 표준 문법, 실무 구현을 더 깊이 보고 싶다면 아래 공식 문서와 고전 문헌을 참고한다.

### 핵심 문헌
- Gruber, T. R. (1993). A translation approach to portable ontology specifications. *Knowledge Acquisition*, 5(2), 199–220.
- Baader, F. et al. (2003). *The Description Logic Handbook: Theory, Implementation, and Applications*. Cambridge University Press.

### W3C 공식 표준 입문서 (Primer)
- **RDF 1.1 Primer** — https://www.w3.org/TR/rdf11-primer/ (트리플과 Turtle 기초)
- **RDF Schema 1.1** — https://www.w3.org/TR/rdf-schema/ (클래스·속성 계층)
- **OWL 2 Primer** — https://www.w3.org/TR/owl2-primer/ (공리와 추론 규칙)
- **SPARQL 1.1 Query Language** — https://www.w3.org/TR/sparql11-query/ (질의 문법)
- **SHACL Specification** — https://www.w3.org/TR/shacl/ (그래프 검증 규칙)
- **SKOS Reference** — https://www.w3.org/TR/skos-reference/ (분류체계·시소러스 표현 표준)
- **PROV-O (The PROV Ontology)** — https://www.w3.org/TR/prov-o/ (출처·이력 기록 표준)
- **XML Schema Definition Language (XSD) 1.1 Part 2: Datatypes** — https://www.w3.org/TR/xmlschema11-2/ (리터럴 자료형 표준)
- **The Organization Ontology (ORG)** — https://www.w3.org/TR/vocab-org/ (조직·부서·소속·역할 표준)
- **ODRL Information Model 2.2** — https://www.w3.org/TR/odrl-model/ (정책·허용·금지·의무 표준)
- **Web Access Control (WAC)** — https://solidproject.org/TR/wac (리소스 접근제어 표준)
- **LOV (Linked Open Vocabularies)** — https://lov.linkeddata.es/ (기존 표준 어휘 검색 디렉토리)
