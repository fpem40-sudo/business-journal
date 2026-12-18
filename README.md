# Business Journal

H그룹 사업자를 위한 개인 사업 다이어리 웹앱이에요. 구글 계정으로 로그인하면 각자의 기록이 따로 저장돼요.

- 웹앱 주소: https://fpem40-sudo.github.io/business-journal/
- 저장소: Firebase(구글) `business-journal-85728` 프로젝트, 보안 규칙은 `firestore.rules`

## 고치는 방법
1. `tools/app-source.html`(화면과 기능 전체)을 고쳐요.
2. `tools/build.py`의 `SRC` 경로가 이 파일을 가리키게 하고 `python3 tools/build.py`를 실행하면 웹앱 파일이 만들어져요.
