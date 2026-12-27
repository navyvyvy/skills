# Agent Skills by navyvyvy

[English](README.md) · [네 스킬 함께 받기](https://github.com/navyvyvy/skills/releases/download/v0.5.0/agent-skills-v0.5.0.zip) · [릴리스](https://github.com/navyvyvy/skills/releases)

문제의 원인을 찾고, 변경이 어디까지 영향을 미치는지 추적하고, 처음 쓰는 사람이 결과를 예상할 수 있는지 검토합니다. 여러 차례 수정하는 동안 이전에 승인한 결정도 추적합니다. 필요한 스킬 하나만 골라 쓸 수 있습니다.

| 스킬 | 이런 질문에 씁니다 | 얻을 수 있는 결과 |
| --- | --- | --- |
| [`$verify`](skills/verify/SKILL.md) | 설정이 정말 초기화됐을까? | 다른 원인과 대조한 진단과 검증 결과 |
| [`$reuse`](skills/reuse/SKILL.md) | 기본값을 바꾸면 어디까지 따라 바뀌어야 할까? | 함께 바꿀 곳과 독립적으로 유지할 예외 |
| [`$fresh-eyes`](skills/fresh-eyes/SKILL.md) | 처음 쓰는 사람이 ‘초기화’를 누르기 전에 무엇이 사라지는지 알 수 있을까? | 사용자 관점의 검토와 답을 유도하지 않는 확인 방법 |
| [`$preserve`](skills/preserve/SKILL.md) | 이전 결정 중 이번 수정에도 지켜야 하는 건 뭘까? | 유지할 결정, 변경 범위와 미확정 사항 |

## 공통 작업 원칙

네 스킬은 [공통 원칙](PRINCIPLES.md)을 각각 포함합니다. 중요한 작업에서는 목표를 한 번 짚고, 전제를 확인하며, 기존 방식을 활용해 필요한 범위만 바꿉니다. 변경 후에는 실제 사용 경로에서 의도한 결과와 유지해야 할 동작을 함께 확인합니다.

하나만 설치해도 해당 스킬을 사용할 때 원칙이 적용됩니다. 여러 스킬을 함께 쓸 때도 같은 설명을 반복하지 않습니다. 프로젝트 지침이나 스킬을 호출하지 않은 대화에는 영향을 주지 않습니다. 기존 사용자는 바뀐 스킬 폴더를 업데이트해야 합니다.

원칙의 출발점은 [pstack의 목표 재진술](https://github.com/backnotprop/pstack/tree/main/skills/in-your-own-words)과 [Karpathy Guidelines](https://github.com/forrestchang/andrej-karpathy-skills)입니다. 여러 프로젝트의 비교 검토에서 나온 변경 범위와 기존 동작 보존 기준을 더했습니다.

## Verify

원인이 뻔해 보이거나 같은 문제가 반복될 때 씁니다. 현재 설명을 뒤집을 수 있는 사례를 찾고 평소 사용 경로에서 결과를 확인합니다. 누군가 도와줬거나 우연히 조건이 맞아 작업이 성공한 경우도 구분합니다.

> $verify 업데이트하고 나서 사용자 설정 표시가 사라졌어. 내가 저장한 값이 바뀌었는지 검토만 해 줘.

저장한 값이 새 기본값과 같아져서 표시만 사라졌을 수 있습니다. 다시 열기 전후로 저장값, 화면에 보이는 표시, 실제 적용 결과를 비교합니다.

## Reuse

여러 화면이나 문서, 보고서에서 하나의 기준을 공유할 때 씁니다. 기준에서 결과로, 결과에서 기준으로 양방향으로 추적해 누락된 복사본과 의도하지 않은 연결을 찾습니다.

> $reuse 기본값을 6에서 8로 올릴 때 설정과 경고, 기존 기록 중 어디까지 함께 바뀌어야 할지 추적해 줘.

새 사용자는 8로 시작해도 기존에 선택한 6은 여전히 유효할 수 있습니다. [판단 사례](skills/reuse/references/decisions.md)를 참고하세요. 선택 사항인 Python 검사기는 직접 기록한 관측값을 비교합니다. [예제 CSV](skills/reuse/references/sample.csv)는 일부러 불일치를 담아 종료 코드 1을 반환합니다.

## Fresh Eyes

첫 사용 화면, 설명서, 인수인계, 사용성 검토에 씁니다. 작업에 성공했는지, 결과를 이해했는지, 문구를 바꾼 덕분에 나아졌는지를 각각 따집니다. 답을 유도하지 않는 질문과 예상이 갈리는 조건, 답이 불완전할 때의 판정 기준을 제시합니다.

> $fresh-eyes 다들 초기화를 누르고 설정을 마쳤어. 어떤 설정이 남는지 알고 눌렀는지는 어떻게 확인할까?

미리 설정을 바꿔 둔 계정에서 결과를 보여주기 전에 다시 열면 무엇이 보일지 묻습니다. 이미 답을 들은 사람에게는 배운 규칙을 새 상황에 적용할 수 있는지 확인합니다. 첫인상을 비교할 때는 사전 설명을 듣지 않은 사람이 필요합니다. [진행자용 기록지](skills/fresh-eyes/references/session.md)에는 참여자 질문과 평가자용 정답을 분리했습니다.

## Preserve

수정을 거듭하다가 예전에 확정했던 내용이 사라지거나 폐기한 안이 다시 들어올 때 씁니다. 제목과 본문, 언어별 예외, 임시 변경의 종료 시점을 따로 확인합니다. 과거에 승인한 내용과 지금 수정해도 되는 범위도 구분합니다.

> $preserve 모바일 제목만 바꾸기로 했는데 본문도 예전 버전으로 돌아갔어. 최근 오탈자 수정과 웹 제목을 보존하면서 승인한 부분만 반영해 줘.

[적용 사례와 실행 예시](skills/preserve/references/cases.md)를 참고하세요. 두 JSON 파일과 별도로 승인한 변경 목록이 있으면 [읽기 전용 검사기](skills/preserve/scripts/check_revision.py)로 빠진 수정과 범위 밖의 변경을 확인할 수 있습니다. 대화나 일반 문서 검토에는 파일을 만들 필요가 없습니다.

## 설치와 업데이트

필요한 스킬만 골라 Codex에 요청하세요.

```text
$skill-installer 로 navyvyvy/skills 저장소 v0.5.0 태그의 skills/verify, skills/reuse, skills/fresh-eyes, skills/preserve를 설치해 줘.
```

[릴리스 페이지](https://github.com/navyvyvy/skills/releases/tag/v0.5.0)에서 개별 ZIP과 묶음 ZIP을 받을 수 있습니다. 각 폴더는 독립적으로 작동합니다. 설치 후 Codex를 재시작하세요. Verify, Fresh Eyes, Preserve는 직접 호출합니다. Reuse는 설명에 따라 자동으로 선택될 수도 있습니다.

**v0.4.1에서 바뀐 이름** — `firsthand → verify`, `reuse-trace → reuse`, `outside-in → fresh-eyes`, `carry-forward → preserve`. 로컬 수정분을 백업하고 같은 이름의 다른 스킬이 있는지 확인하세요. 새 폴더를 설치하고 프로젝트 지침을 갱신한 뒤 이전 설치본만 정리합니다. 예전 이름은 별칭으로 남지 않습니다. 이전 릴리스도 계속 받을 수 있습니다.

## 선택해서 쓰는 검사 도구

이미 수집한 로컬 자료가 있을 때 각 스킬 폴더에서 Python 3.10 이상으로 실행합니다. 종료 코드 0은 제공한 항목 통과, 1은 검토 필요, 2는 입력 또는 사용법 오류입니다.

| 스킬 | 명령 | 확인하는 내용 |
| --- | --- | --- |
| [Reuse](skills/reuse/references/guide.md) | `python scripts/check_change.py --summary --folder exports` | CSV 열 이름으로 자료를 찾습니다. 별도 계획표가 있으면 행 전체가 빠져도 찾습니다. 후보가 여럿이면 멈춥니다. |
| [Fresh Eyes](skills/fresh-eyes/references/view.md) | `python scripts/check_view.py rules.json views.json` | 같은 언어와 상태에서 고정 버튼과 안내를 함께 읽고 필수 문구 누락이나 같은 역할의 중복을 표시합니다. |
| [Preserve](skills/preserve/references/guide.md) | `python scripts/check_revision.py before.json current.json approved.json --previous attempt.json` | 최초 승인 기준을 유지한 채 새로 깨진 항목, 해결되지 않은 항목과 복구된 항목을 구분합니다. |

## 검증과 한계

저장소에서 `python tests/checks.py`로 [회귀 시험](tests/README.md)을 실행합니다. 일부 예제는 오류를 찾아내는지 확인하기 위해 의도적으로 틀린 값을 넣었습니다. 검사표만으로 모든 사용처를 찾았는지 알 수 없고 문구만으로 실제 이해도를 측정할 수 없습니다. 승인 목록의 진위도 별도로 확인해야 합니다. 검사기는 앱을 실행하지 않으며 수정이나 배포 권한을 부여하지 않습니다.

소규모 로컬 비교에서 짧은 지시와 검사 내역을 함께 제공했을 때 긴 지침만 제공한 경우보다 판단이 나았습니다. 그래서 처음 읽는 절차를 줄이고 상세 기준은 각 폴더에 남겼습니다. 제공된 근거를 해석하는 시험으로, 모델이 스스로 자료를 찾는 능력이나 다른 모델의 성능까지 입증하지는 않습니다.

공통 원칙은 [PRINCIPLES.md](PRINCIPLES.md)를 수정한 뒤 `python tools/sync_principles.py --write`로 반영하고 `python tools/sync_principles.py`로 확인합니다.
