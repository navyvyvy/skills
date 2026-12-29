# Agent Skills by navyvyvy

[English](README.md) · [스킬 함께 받기](https://github.com/navyvyvy/skills/releases/latest)

제품이나 문서, 작업 방식을 바꿀 때 쓰는 Codex·Claude용 스킬 다섯 가지입니다. 지금 확인하려는 질문에 맞춰 하나만 골라 쓸 수 있습니다.

| 스킬 | 이런 상황에서 | 확인하는 질문 |
| --- | --- | --- |
| [`$verify`](skills/verify/SKILL.md) | 어떤 주장이나 원인, 결과물을 믿고 움직이기 전에 | 다른 이유로도 설명되지 않을까? 어떤 결과가 나오면 그 추정을 버려야 할까? |
| [`$reuse`](skills/reuse/SKILL.md) | 공용 규칙을 바꿀 때 | 어디까지 함께 바꾸고 어떤 예외를 유지해야 할까? |
| [`$fresh-eyes`](skills/fresh-eyes/SKILL.md) | 처음 쓰는 사람의 관점이 필요할 때 | 설명을 듣기 전에 다음에 일어날 일을 예상할 수 있을까? |
| [`$preserve`](skills/preserve/SKILL.md) | 수정 중에 이전 결정이 뒤집혔을 때 | 승인한 내용 중 무엇을 지키고 어디까지 바꿔도 될까? |
| [`$fit`](skills/fit/SKILL.md) | 화면에서 규격이 어긋나거나 이상해 보이는 곳을 한 번에 찾을 때 | 같은 역할끼리 규격이 같고, 글자가 잘 들어가고, 이상해 보이는 곳은 없을까? |

Verify는 [문서, 숫자, 계획, 디자인, 코드](skills/verify/references/everyday.md)에 두루 쓸 수 있습니다. 아래 도구는 [코드 작업에서 필요할 때만](skills/verify/references/code.md) 쓰면 됩니다.

[과거 수정 전후와 현재 커밋](skills/verify/references/restore.md)에 같은 검사를 실행해 고쳤던 문제가 다시 나타났는지 확인할 수 있습니다. [독립적으로 지켜야 할 값](skills/verify/references/recurrence.md)을 지정하면 일부만 재발한 경우와 새 규칙 위반을 구분합니다.

[기존 테스트와 공용 상수](skills/verify/references/rules.md)에서 필수값을 추출하고 근거가 된 파일과 줄을 확인할 수 있습니다. [변경 파일을 참조하는 테스트와 사용처](skills/verify/references/trace.md)를 찾고 공용 규격의 근거를 확인할 수 있습니다.

같은 값의 기준이 동작 전후로 달라지면 [기록한 동작 순서](skills/verify/references/rules.md#match-an-action-sequence)로 검사 시점을 구분합니다. [테스트 실행을 기록](skills/verify/references/record.md)해 실제 호출과 상태 변화, 비동기 작업의 완료 신호를 확인할 수 있습니다.

저장이나 내보내기 후 [기존 판독 코드를 찾고 새 파일을 다시 열어](skills/verify/references/outcome.md) 요청한 값과 유지할 값을 확인합니다. 외부 판독기는 직접 승인한 목록에서만 선택합니다.

## 사용 예시

기본값을 6에서 8로 바꿨더니 예전에 8을 직접 선택한 사용자의 설정에서 ‘사용자 지정’ 표시가 사라졌다고 해 볼게요.

- **Verify** — “저장한 값이 바뀐 건지 표시만 사라진 건지 설정을 다시 열어서 확인해 줘.”
- **Reuse** — “새 기본값이 적용되는 곳을 찾아 줘. 기존 사용자가 직접 저장한 값은 유지해야 해.”
- **Fresh Eyes** — “처음 쓰는 사람이 초기화 버튼을 누르기 전에 결과를 예상하는지 어떻게 확인할까?”
- **Preserve** — “새 기본값에 맞춰 도움말을 고쳐 줘. 승인한 경고문과 모바일 문구는 그대로 둬.”
- **Fit** — “설정 화면의 버튼과 행이 한국어와 영어에서 같은 크기와 간격인지 확인해 줘.”

읽기만 해서는 놓치기 쉬운 것을 찾는 작은 도구도 네 스킬에 들어 있습니다. 모두 사본에서 돌리거나 읽기만 합니다.

- **Verify**: [고친 곳을 하나씩 되돌려](skills/verify/references/code.md#prove-that-a-check-can-fail) 테스트가 알아채지 못하는 부분을 보여 줍니다.
- **Preserve**: [적어 둔 결정이 지켜졌는지, 정리하다 사라진 것이 있는지](skills/preserve/references/tools.md) 찾습니다.
- **Reuse**: [공용값을 바꿔 보고](skills/reuse/references/guide.md#move-a-shared-value) 따라오지 않는 곳을 찾습니다.
- **Fit**: [한 화면의 여러 상태를 비교해](skills/fit/references/measure.md) 자리가 움직이는 부분을 찾습니다. 웹 페이지와 LÖVE 게임에서 쓸 수 있습니다.

로컬 웹 앱에서는 Verify가 기존 테스트와 화면 요소를 읽고 [대화상자·탭·언어 전환을 찾아 검사](skills/verify/references/local-web.md)합니다. 버튼 이름과 언어를 지정해 검사 범위를 좁힐 수 있습니다.

## 설치

아래 문장에서 원하는 스킬만 남기고 Codex에 입력하세요.

```text
$skill-installer로 navyvyvy/skills에서 skills/verify, skills/reuse, skills/fresh-eyes, skills/preserve, skills/fit를 설치해 줘.
```

Claude Code에서는 원하는 스킬 폴더를 `~/.claude/skills`에 복사하세요.

Codex나 Claude Code를 다시 시작하면 상황에 맞을 때 알아서 쓰입니다. 꼭 써야 할 때는 요청 앞에 스킬 이름을 붙이세요. 각 스킬은 독립적으로 작동하며 [공통 작업 원칙](PRINCIPLES.md)을 포함합니다.

[개별 다운로드](https://github.com/navyvyvy/skills/releases/latest) · [예제와 테스트](tests/README.md)

참고한 작업 원칙 · [pstack](https://github.com/backnotprop/pstack/tree/main/skills/in-your-own-words) · [Karpathy Guidelines](https://github.com/forrestchang/andrej-karpathy-skills)
