# Agent Skills by navyvyvy

[English](README.md) · [세 스킬 함께 받기](https://github.com/navyvyvy/firsthand/releases/download/v0.3.0/firsthand-skills-v0.3.0.zip) · [릴리스](https://github.com/navyvyvy/firsthand/releases)

문제의 원인을 찾고, 변경이 어디까지 영향을 미치는지 추적하고, 처음 쓰는 사람이 결과를 예상할 수 있는지 검토하는 스킬 모음입니다. 필요한 스킬 하나만 골라 쓸 수 있습니다.

| 스킬 | 이런 질문에 씁니다 | 얻을 수 있는 결과 |
| --- | --- | --- |
| [Firsthand](skills/firsthand/SKILL.md) | 설정이 정말 초기화됐을까? | 다른 원인과 대조한 진단과 검증 결과 |
| [Reuse Trace](skills/reuse-trace/SKILL.md) | 기본값을 바꾸면 어디까지 따라 바뀌어야 할까? | 함께 바꿀 곳과 독립적으로 유지할 예외 |
| [Outside In](skills/outside-in/SKILL.md) | 처음 쓰는 사람이 ‘초기화’를 누르기 전에 무엇이 사라지는지 알 수 있을까? | 사용자 관점의 검토와 답을 유도하지 않는 확인 방법 |

## Firsthand

원인이 뻔해 보이거나 같은 문제가 반복될 때 씁니다. 현재 설명을 뒤집을 수 있는 사례를 찾고 평소 사용 경로에서 결과를 확인합니다. 누군가 도와줬거나 우연히 조건이 맞아 작업이 성공한 경우도 구분합니다.

> $firsthand 업데이트하고 나서 사용자 설정 표시가 사라졌어. 내가 저장한 값이 바뀌었는지 검토만 해 줘.

저장한 값이 새 기본값과 같아져서 표시만 사라졌을 수 있습니다. 다시 열기 전후로 저장값, 화면에 보이는 표시, 실제 적용 결과를 비교합니다.

## Reuse Trace

여러 화면이나 문서, 보고서에서 하나의 기준을 공유할 때 씁니다. 기준에서 결과로, 결과에서 기준으로 양방향으로 추적해 누락된 복사본과 의도하지 않은 연결을 찾습니다.

> $reuse-trace 기본값을 6에서 8로 올릴 때 설정과 경고, 기존 기록 중 어디까지 함께 바뀌어야 할지 추적해 줘.

새 사용자는 8로 시작해도 기존에 선택한 6은 여전히 유효할 수 있습니다. [판단 사례](skills/reuse-trace/references/decisions.md)를 참고하세요. 선택 사항인 Python 검사기는 직접 기록한 관측값을 비교합니다. [예제 CSV](skills/reuse-trace/references/sample.csv)는 일부러 불일치를 담아 종료 코드 1을 반환합니다.

## Outside In

첫 사용 화면, 설명서, 인수인계, 사용성 검토에 씁니다. 작업에 성공했는지, 결과를 이해했는지, 문구를 바꾼 덕분에 나아졌는지를 각각 따집니다. 답을 유도하지 않는 질문과 예상이 갈리는 조건, 답이 불완전할 때의 판정 기준을 제시합니다.

> $outside-in 다들 초기화를 누르고 설정을 마쳤어. 어떤 설정이 남는지 알고 눌렀는지는 어떻게 확인할까?

미리 설정을 바꿔 둔 계정에서 결과를 보여주기 전에 다시 열면 무엇이 보일지 묻습니다. 이미 답을 들은 사람에게는 배운 규칙을 새 상황에 적용할 수 있는지 확인합니다. 첫인상을 비교할 때는 사전 설명을 듣지 않은 사람이 필요합니다. [진행자용 기록지](skills/outside-in/references/session.md)에는 참여자 질문과 평가자용 정답을 분리했습니다.

## 설치

원하는 경로만 골라 Codex에 요청한 뒤 재시작합니다.

```text
$skill-installer 로 navyvyvy/firsthand 저장소 v0.3.0 태그의 skills/firsthand, skills/reuse-trace, skills/outside-in을 설치해 줘.
```

[묶음 ZIP](https://github.com/navyvyvy/firsthand/releases/download/v0.3.0/firsthand-skills-v0.3.0.zip)에는 스킬별 폴더가 들어 있습니다. [릴리스 페이지](https://github.com/navyvyvy/firsthand/releases/tag/v0.3.0)에서 개별 ZIP도 받을 수 있습니다. 기존 폴더를 교체할 때는 직접 수정한 내용을 먼저 백업하세요. 저장소 주소와 기존 설치 경로는 유지됩니다. Firsthand와 Outside In은 직접 호출하고 Reuse Trace는 설명에 따라 자동 선택될 수도 있습니다.

## 검증과 한계

모의 검토에서는 잘 쓴 한 줄 지시로도 Outside In과 같은 결론에 이른 경우가 많았습니다. 이 스킬은 같은 절차로 검토를 반복할 수 있도록 기록지와 판단 기준을 제공합니다. 모의 검토만으로 실제 사용자가 어떻게 이해했는지 확정할 수 없습니다. 검토 요청에는 수정이나 배포, 실제 거래가 포함되지 않습니다.
