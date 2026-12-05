# tools/ — 시험 도구

- `fbmock.js` : 진짜 Firebase 대신 브라우저 저장소에 저장하는 **가짜 서버**. 보안 규칙(firestore.rules)을 흉내 내요. 규칙을 바꾸면 여기도 같이 고쳐야 해요.
- `testlib.py` : 시험 도우미 (가짜 서버 붙이기, 가입·로그인·관리자 로그인·문제 풀기).
- `smoke.py` : 핵심 기능 한 번에 시험.
- `test_hammer.py` : 망치 강화 시험(+1~+5, 골드·조각, 효과, 파괴 감소 60% 상한, 저장).
- `test_bug.py` : 버그 신고 시험(학생 보내기 → 창조주 목록·해결·복사).
- `test_diag.py` : 보스전 진단 화면 시험(이름 가리기, 글자·빈칸 값, 기기 시계).

준비(처음 한 번):
```
pip install playwright
python -m playwright install chromium
```
실행: 저장소 폴더에서 `python tools/smoke.py`

게임 안의 시험용 함수는 `window.__smTest` (st, tk, bt, setBest, ans, choices, tw, twg, rq …).
