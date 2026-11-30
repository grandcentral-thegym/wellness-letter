# The Gym 웰니스 레터

그랜드센트럴 The Gym 회원용 월간 웰니스 레터 웹사이트입니다. GitHub Pages로 배포하고 QR 코드로 접속합니다.

## 구조

- `index.html` — 전체 호 목록 (QR 코드가 가리키는 첫 화면)
- `2027-01/`, `2027-02/`, `2027-03/` — 월별 레터
- `assets/` — 공통 디자인(`letter.css`)과 동작(`letter.js`)
- `tools/build.py` — 페이지 생성기. 월별 문구는 이 파일의 `ISSUES`에 있습니다.

## 내용 고치기

1. `tools/build.py`에서 문구를 수정합니다.
2. `python3 tools/build.py`를 실행해 페이지를 다시 만듭니다.
3. 변경 사항을 커밋하고 올리면 몇 분 안에 사이트에 반영됩니다.

인증 사진 업로드 링크는 `tools/build.py`의 `CERT_URL`에 넣습니다.
