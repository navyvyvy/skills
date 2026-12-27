# Regression checks · 회귀 시험

Run `python tests/checks.py` from the repository root with Python 3.10+. The suite creates synthetic inputs in a temporary folder and exercises the three public CLIs. It checks missing and ambiguous exports, independent exceptions, reversions during retries and repeated cues across languages. It does not call a model, connect to a service or read a project checkout.

저장소 루트에서 `python tests/checks.py`를 실행하세요. 임시 폴더에 만든 예제로 파일 선택, 누락된 행, 독립 예외, 재수정 중 되돌림, 한영 안내 중복을 검사합니다. 일부 입력은 오류를 검출해야 통과합니다. 실제 앱 화면이나 모델의 자동 선택 성능을 재는 시험은 아닙니다.
