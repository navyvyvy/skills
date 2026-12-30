# Regression checks · 회귀 시험

Run `python tests/checks.py` from the repository root with Python 3.10+. The suite creates synthetic inputs in a temporary folder and exercises the three public CLIs. It checks missing and ambiguous exports, independent exceptions, reversions during retries and repeated cues across languages. It does not call a model, connect to a service or read a project checkout.

저장소 루트에서 `python tests/checks.py`를 실행하세요. 임시 폴더에 만든 예제로 파일 선택, 누락된 행, 독립 예외, 재수정 중 되돌림, 한영 안내 중복을 검사합니다. 일부 입력은 오류를 검출해야 통과합니다. 실제 앱 화면이나 모델의 자동 선택 성능을 재는 시험은 아닙니다.

## Optional browser checks · 선택 브라우저 검사

Run node tests/verify-web.cjs with Node.js, Playwright, Chromium and Python. It uses temporary local fixtures. See the [workflow guide](../skills/verify/references/local-web.md) for setup and limits.

브라우저 검사는 임시 예제로 대화상자와 탭 전환, 패딩 변화, 누락된 상태, 지원하지 않는 동작을 확인합니다.

Run `node tests/routes.cjs` to check route selection without a browser. 같은 명령으로 브라우저 없이 경로 선택과 모호한 요청 처리를 검사합니다.

Run `python -B tests/history.py` to check project isolation and regression evidence in temporary Git repositories. 임시 저장소에서 프로젝트 구분, 메시지 중복 제거와 재발 판정을 검사합니다.

Run `python -B tests/restore.py` to check Git snapshots, unchanged controls, unstable probes and opt-in storage in a temporary repository.

Run python -B tests/partial.py to check independent field requirements, mixed evidence and saved probe identity.

Run python -B tests/rules_test.py for rule extraction. Set VERIFY_TYPESCRIPT to an absolute trusted typescript/lib/typescript.js file to include JS and TS checks.

Run python -B tests/trace_test.py to check changed-file discovery and evidence selection. Set VERIFY_TYPESCRIPT as above for JS and TS coverage.

Run python -B tests/checkpoints.py for ordered actions and ambiguous checkpoints. Set VERIFY_TYPESCRIPT as above for the JS checks.

Run python -B tests/record_test.py to test runtime recording. Set VERIFY_TYPESCRIPT as above and use Node.js 24 to include JS execution and promise timing.

Run python -B tests/outcome_test.py to check JSON and ZIP evidence. Set VERIFY_TYPESCRIPT as above for the fresh output and reader tests.

Run python -B tests/readers_test.py to check discovery and ambiguous reader selection.

Run python -B tests/fit_test.py to check Fit with synthetic screens. Run node tests/fit-web.cjs with Playwright and Chromium to capture a small local page with planted faults. Set VERIFY_CHROME if needed.

`tests/trial.py` and `tests/oneline.py` build small projects for comparing an agent with and without a skill. Keep the answers away from the agent. 스킬이 있을 때와 없을 때를 비교할 작은 프로젝트를 만듭니다. 정답은 에이전트가 볼 수 없는 곳에 두세요.

Run `python -B tests/evidence_test.py` for shared trials, missing roles, edge insets and file timing. Set `VERIFY_TYPESCRIPT` as above to exercise an actual writer. Run `node tests/evidence-web.cjs` to test CSS restoration after a failed read, nested selectors and root dimensions.

같은 명령으로 계획 밖의 변경과 고정값, 화면별 측정 누락, 저장 시점과 실제 내용의 차이를 확인합니다. 브라우저 검사는 CSS 측정 도중 오류가 발생해도 원래 속성이 복원되는지 검사합니다.
