# Agent Skills by navyvyvy

[English](README.md) · [스킬 함께 받기](https://github.com/navyvyvy/skills/releases/latest)

제품이나 문서, 작업 방식을 바꿀 때 쓰는 Codex·Claude용 스킬 여섯 가지입니다. 지금 확인하려는 질문에 맞춰 하나만 골라 쓸 수 있습니다.

| 스킬 | 이런 상황에서 | 하는 일 |
| --- | --- | --- |
| [`$aim`](skills/aim/SKILL.md) | 새 구상, 첫 기획서, 크거나 애매한 일을 시작할 때 | 원하는 것, 짐작한 것, 끝난 걸 확인할 방법을 먼저 말하고 가장 단순하게 합니다. |
| [`$verify`](skills/verify/SKILL.md) | “문제 없지?”라고 묻고 싶을 때 | 결과를 직접 깨 보고, 된다 안 된다부터 본 것과 함께 답합니다. |
| [`$reuse`](skills/reuse/SKILL.md) | 같은 것이 여러 군데 있을 때 | 있는 것을 쓰고, 중복을 하나로 합치고, 모두 따라오는지 보여 줍니다. |
| [`$fresh-eyes`](skills/fresh-eyes/SKILL.md) | 처음 쓰는 사람의 관점이 필요할 때 | 설명을 듣기 전에 다음에 일어날 일을 예상할 수 있을까? |
| [`$preserve`](skills/preserve/SKILL.md) | 전에 정한 것이 또 바뀌었을 때 | 지난 대화에서 정한 내용을 찾아 어긋난 것만 되돌립니다. |
| [`$fit`](skills/fit/SKILL.md) | 화면에서 규격이 어긋나거나 이상해 보이는 곳을 한 번에 찾을 때 | 같은 역할끼리 규격이 같고, 글자가 잘 들어가고, 이상해 보이는 곳은 없을까? |

Verify는 [문서, 숫자, 계획, 디자인, 코드](skills/verify/references/everyday.md)에 두루 쓸 수 있습니다. 아래 도구는 [코드 작업에서 필요할 때만](skills/verify/references/code.md) 쓰면 됩니다.

[과거 수정 전후와 현재 커밋](skills/verify/references/restore.md)에 같은 검사를 실행해 고쳤던 문제가 다시 나타났는지 확인할 수 있습니다. [독립적으로 지켜야 할 값](skills/verify/references/recurrence.md)을 지정하면 일부만 재발한 경우와 새 규칙 위반을 구분합니다.

[기존 테스트와 공용 상수](skills/verify/references/rules.md)에서 필수값을 추출하고 근거가 된 파일과 줄을 확인할 수 있습니다. [변경 파일을 참조하는 테스트와 사용처](skills/verify/references/trace.md)를 찾고 공용 규격의 근거를 확인할 수 있습니다.

같은 값의 기준이 동작 전후로 달라지면 [기록한 동작 순서](skills/verify/references/rules.md#match-an-action-sequence)로 검사 시점을 구분합니다. [테스트 실행을 기록](skills/verify/references/record.md)해 실제 호출과 상태 변화, 비동기 작업의 완료 신호를 확인할 수 있습니다.

저장이나 내보내기 후 [기존 판독 코드를 찾고 새 파일을 다시 열어](skills/verify/references/outcome.md) 요청한 값과 유지할 값을 확인합니다. 외부 판독기는 직접 승인한 목록에서만 선택합니다.

필요할 때 [공용값과 독립 예외의 변화](skills/reuse/references/guide.md#test-one-shared-value), [필수 요소와 화면 가장자리 여백](skills/fit/references/measure.md#check-a-required-role-or-edge), [파일이 실제로 저장된 시점](skills/verify/references/outcome.md#separate-call-timing-from-file-contents)을 검사할 수 있습니다.

## 사용 예시

기본값을 6에서 8로 바꿨더니 예전에 8을 직접 선택한 사용자의 설정에서 ‘사용자 지정’ 표시가 사라졌다고 해 볼게요.

- **Aim** — “직접 고른 값이라는 걸 사용자가 알 수 있게 해 줘.”
- **Verify** — “저장한 값은 그대로고 표시만 사라진 거 맞지?”
- **Reuse** — “화면마다 기본값을 따로 계산하고 있어. 하나로 같이 쓰게 해 줘.”
- **Fresh Eyes** — “처음 쓰는 사람이 초기화 버튼을 누르기 전에 결과를 예상하는지 어떻게 확인할까?”
- **Preserve** — “도움말 문구가 또 바뀌었네. 전에 정한 대로 돌려줘.”
- **Fit** — “설정 화면의 버튼과 행이 한국어와 영어에서 같은 크기와 간격인지 확인해 줘.”

로컬 웹 앱에서는 Verify가 기존 테스트와 화면 요소를 읽고 [대화상자·탭·언어 전환을 찾아 검사](skills/verify/references/local-web.md)합니다. 버튼 이름과 언어를 지정해 검사 범위를 좁힐 수 있습니다.

## 설치

아래 문장에서 원하는 스킬만 남기고 Codex에 입력하세요.

```text
$skill-installer로 navyvyvy/skills에서 skills/aim, skills/verify, skills/reuse, skills/fresh-eyes, skills/preserve, skills/fit를 설치해 줘.
```

Claude Code에서는 원하는 스킬 폴더를 `~/.claude/skills`에 복사하세요.

Codex나 Claude Code를 다시 시작하면 상황에 맞을 때 알아서 쓰입니다. 꼭 써야 할 때는 요청 앞에 스킬 이름을 붙이세요. 각 스킬은 독립적으로 작동합니다. Fit과 Fresh Eyes에는 [공통 작업 원칙](PRINCIPLES.md)도 들어 있습니다.

[개별 다운로드](https://github.com/navyvyvy/skills/releases/latest) · [예제와 테스트](tests/README.md)

참고한 작업 원칙 · [pstack](https://github.com/backnotprop/pstack/tree/main/skills/in-your-own-words) · [Karpathy Guidelines](https://github.com/forrestchang/andrej-karpathy-skills)
