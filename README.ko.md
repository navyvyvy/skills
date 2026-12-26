# Firsthand Skills

[English](README.md) · [두 스킬 함께 받기](https://github.com/navyvyvy/firsthand/releases/download/v0.2.0/firsthand-skills-v0.2.0.zip) · [릴리스](https://github.com/navyvyvy/firsthand/releases)

원인을 성급하게 단정하거나 공용 기준을 잘못 적용하기 쉬운 작업에 쓰는 스킬 모음입니다.

| 스킬 | 판단할 질문 | 예시 |
| --- | --- | --- |
| [Firsthand](skills/firsthand/SKILL.md) | 어떤 증거가 나오면 진단을 바꿔야 할까? | 표시가 사라졌을 때 저장값도 초기화됐을까? |
| [Reuse Trace](skills/reuse-trace/SKILL.md) | 어느 결과가 함께 바뀌어야 할까? | 요율이 바뀌면 지난달에 발행한 청구서도 바뀌어야 할까? |

[Outside In 시험판](https://github.com/navyvyvy/firsthand/blob/preview/outside-in/OUTSIDE-IN.md)은 사용자가 작업에 성공했을 때 무엇까지 이해했다고 볼 수 있는지 검토합니다. 정식 다운로드에는 포함되지 않습니다.

### 함께 쓰는 방법

저장값 초기화가 의심되면 Firsthand로 표시와 실제 결과를 비교합니다. 표시와 저장값이 우연히 같은 규칙에 묶여 있다면 Reuse Trace로 변경 전에 영향을 받는 곳을 추적합니다. 하나만 따로 써도 됩니다.

```text
$firsthand 설정이 초기화됐다고 판단했는데 다시 열어도 저장값이 바뀌었는지 확인해 줘. 검토만 해 줘.
$reuse-trace 현재 요율이 대시보드와 발행된 청구서에 어떻게 반영되는지 추적해 줘. 내일 요율을 바꾸면 어디까지 바뀌어야 해?
```

### 설치

원하는 경로만 골라 아래와 같이 Codex에 요청한 뒤 재시작합니다. 같은 이름의 폴더가 있으면 로컬 수정분을 비교하고 백업한 뒤 해당 스킬만 교체하세요. v0.1.0에서 쓰던 폴더 이름은 그대로 유지합니다.

```text
$skill-installer 로 navyvyvy/firsthand 저장소의 v0.2.0 태그에서 skills/firsthand와 skills/reuse-trace를 설치해 줘.
```

묶음 ZIP 최상위에 각 스킬 폴더가 들어 있습니다. [Firsthand 단독 ZIP](https://github.com/navyvyvy/firsthand/releases/download/v0.2.0/firsthand-v0.2.0.zip)은 이전 구조를 유지합니다. Firsthand는 직접 호출하며 Reuse Trace는 설명에 따라 자동 선택될 수도 있습니다. Reuse Trace의 선택 사항인 Python 검사기는 직접 기록한 관측값을 비교합니다. [예제 CSV](skills/reuse-trace/references/sample.csv)는 일부러 불일치를 담아 종료 코드 1을 반환합니다. [판단 사례](skills/reuse-trace/references/decisions.md)도 참고하세요.

### Firsthand v0.2.0 변경점

What Changes의 반증 절차를 통합했습니다. 증상과 추정 원인을 나눠 가까운 반례를 확인하고, 새로운 근거가 나오면 자신의 이전 판단도 수정합니다. 기존 설명이 틀렸다는 이유만으로 다른 원인을 확정하지 않습니다.

## 어떤 차이를 만들까요?

| 요청 | 확인할 만한 지점 |
| --- | --- |
| 기본값 변경 | 예전 기본값과 같은 값을 직접 저장한 사용자에게도 새 값이 적용되는가? |
| 탭 아래 간격 조정 | 시험 사본에서 공용 함수의 반환값을 바꾸면 해당 행도 함께 움직이는가? |
| 경력 설명 정정 | 한영 경력 요약만 따로 읽어도 담당 범위를 정확히 알 수 있는가? |
| 전투 중 규칙 설명 | 짧은 안내가 화면 안에 들어가는가? 계산법과 예외는 상세 화면에서 확인할 수 있는가? |
| 반복되는 저장 공간 부족 | 생성 위치가 정리 대상에 포함되는가? 다음 실행에서도 같은 용량이 늘어나는가? |

여러 동작이 연결된 변경에 적합합니다. 단순한 질문이나 독립적인 문구 수정에서는 생략해도 됩니다.

## 검증과 한계

소규모 비교에서 세 구현 모두 같은 간격을 표시했지만, 공용 함수의 반환값을 바꾸자 한 구현에서만 해당 행이 따라 움직였습니다. 다른 비교에서는 화면 코드를 함께 제공하자 세 조건 모두 짧은 안내를 작성했습니다. 이런 관찰을 지침에 반영했습니다. 모든 작업에서 성능이 개선된다고 볼 수는 없습니다.

검토만 요청하면 검토 범위를 지킵니다. 실제 배포는 별도 승인이 있을 때만 진행합니다.
