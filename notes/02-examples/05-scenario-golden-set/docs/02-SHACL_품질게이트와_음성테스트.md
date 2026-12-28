# 02. SHACL 품질 게이트와 음성 테스트

> **상위 문서:** [5. 시나리오 기반 골든셋 온톨로지 예제](../README.md) · **이전:** [01. 시나리오 분기와 정답 구조](01-시나리오_분기와_정답_구조.md)

---

## 1. 정상 데이터가 PASS해도 검증기가 진짜 작동하는지 모른다

SHACL shapes와 SPARQL 점검 쿼리를 작성하고 정상 데이터(`scenarios.ttl`)에 돌리면 `위반 0건(PASS)`이 나온다. 하지만 **검증 규칙 자체에 버그가 있어서 아무것도 못 잡는 상태**여도 정상 데이터에서는 똑같이 `PASS`가 뜬다.

따라서 온톨로지 품질 게이트를 만들 때는 반드시 **의도적으로 망가뜨린 위반 ABox(`violations.ttl`)를 넣고 기대한 위반이 정확히 걸리는지 확인하는 음성 테스트(Negative Test)** 를 함께 돌려야 한다.

---

## 2. 실전 함정: `@ko` 언어 태그 vs `xsd:string` 불일치

`02-중복_발화_탐지.rq`는 같은 고객 발화가 두 테스트케이스에 중복 등록되었는지 검사한다.

```sparql
?tc1 gs:utterance ?utterance .
?tc2 gs:utterance ?utterance .
FILTER(STR(?tc1) < STR(?tc2))
```

여기서 치명적인 실전 함정이 발생한다.
- `TC-001`의 발화는 `"주문 취소는 언제까지 가능한가요?"^^xsd:string`
- `TC-BAD-LANG`(`V1`)의 발화는 `"주문 취소는 언제까지 가능한가요?"@ko`

사람 눈에는 완전히 똑같은 문장이지만, **SPARQL과 RDF는 언어 태그가 붙은 리터럴(`rdf:langString`)과 `xsd:string`을 서로 다른 값으로 취급한다.** 실제로 `build_and_validate_golden.py`를 실행해 보면 `V1`은 SPARQL 중복 발화 쿼리에 **걸리지 않는다**.

### 해법: 자료형을 `xsd:string` 하나로 통일하고 SHACL로 입구 차단
`golden-shapes.ttl`에 다음 제약을 두면 `@ko`가 섞여 들어오는 순간 SHACL 단계에서 즉시 차단된다.

```turtle
sh:property [
    sh:path gs:utterance ;
    sh:datatype xsd:string ;
    sh:minCount 1 ;
    sh:maxCount 1 ;
    sh:message "TestCase의 utterance는 @ko 언어 태그가 아닌 xsd:string으로 통일해야 합니다."@ko ;
] ;
```

이처럼 **SHACL(자료형·필수 구조 강제) + SPARQL(그래프 전역 중복·순서 점검)** 을 역할 분담해 결합해야 사각지대가 사라진다.

---

## 3. 음성 테스트가 실제로 잡아낸 검증기 버그 2건

이 예제를 구현하면서 `violations.ttl` 음성 테스트를 돌린 결과, 정상 데이터에서는 보이지 않던 검증기 자체의 미묘한 문제 2건이 즉시 드러났다.

1. **`sh:in` 열거형 리터럴 자료형 매칭:** `scenarios.ttl`은 `"without_api"^^xsd:string`으로 명시했는데, `golden-shapes.ttl`의 `sh:in` 목록에 자료형 없이 적은 `"without_api"`와 `pyshacl` 내부 리터럴 비교가 어긋났다. → `sh:in ( "without_api"^^xsd:string "with_api"^^xsd:string )`으로 명시해 해결.
2. **SHACL-SPARQL 규칙 B의 문자열 비교 누락:** 규칙 B에서 `$this gs:apiMode "without_api" .`로 적었더니 `violations.ttl`의 `V3`(`BR-BAD-PREAPI`)가 잡히지 않았다. → `gs:apiMode ?mode . FILTER(STR(?mode) = "without_api")`로 바꿔 `V3`가 정확히 탐지되도록 수정했다.

---

## 4. 품질 게이트 설계 체크리스트

| 점검 항목 | 권장 계층 | 이 예제의 구현 |
|---|---|---|
| 필수 속성 누락·자료형(`xsd:string` 강제) | **SHACL Core** | `TestCaseShape`, `ScenarioBranchShape` (`V1`, `V5` 탐지) |
| 같은 노드의 조건부 불변식 (`Red → handoff true`, `without_api → 조회 금지`) | **SHACL-SPARQL** | `ScenarioBranchShape` 규칙 A·B·C (`V3`, `V4` 탐지) |
| 서로 다른 노드 간 중복·다단계 선행 의존성 | **SPARQL 검증 쿼리** | `02-중복_발화_탐지.rq` (`V2` 탐지), `03-조회순서_선행의존_점검.rq` |
| 검증기 자체의 신뢰성 확인 | **음성 테스트 ABox** | `data/violations.ttl` + `build_and_validate_golden.py` 자동 검증 |
