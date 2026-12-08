# 요청 목록 학교 표시 시험(v1.8.1): python tools/test_schtag.py
# 버그 신고·특훈 도움 요청 목록에 학생의 학교 이름이 보이는지 봐요.
from testlib import *
import json
U = serve(8850); ok = True
def check(name, cond, extra=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + (f'  {extra}' if extra and not cond else ''))
T = '2026-12-08T03:00:00.000Z'
D = {
 'sm_schools/main': {'name': '삼영초등학교'}, 'sm_schools/kgumi': {'name': '구미인덕초등학교'},
 'sm_bug/s1_1': {'u': 's1', 'n': '김가람', 'sc': 'kgumi', 'g': 3, 'c': 7, 'no': 1, 'cat': 'q', 'tx': '구미 학생 신고', 'v': '1.8.1', 't': T, 'q': [], 'err': [], 'st': 'new'},
 'sm_bug/s2_1': {'u': 's2', 'n': '이나래', 'sc': 'main', 'g': 3, 'c': 2, 'no': 4, 'cat': 'etc', 'tx': '삼영 학생 신고', 'v': '1.8.1', 't': T, 'q': [], 'err': [], 'st': 'new'},
 'sm_bug/s3_1': {'u': 's3', 'n': '박하늘', 'g': 3, 'c': 1, 'no': 2, 'cat': 'etc', 'tx': '학교 값 없는 예전 신고', 'v': '1.7.0', 't': T, 'q': [], 'err': [], 'st': 'new'},
 'sm_sos/s1': {'uid': 's1', 'name': '김가람', 'sc': 'kgumi', 'g': 3, 'c': 7, 'no': 1, 'u': 'a3', 'un': '3-1 나눗셈', 'n': 12, 'ok': 1, 'w': [], 'at': T},
 'sm_sos/s2': {'uid': 's2', 'name': '이나래', 'sc': 'main', 'g': 3, 'c': 2, 'no': 4, 'u': 'a4', 'un': '3-1 곱셈', 'n': 11, 'ok': 0, 'w': [], 'at': T},
}
with sync_playwright() as p:
    b = browser(p); ctx, ad = page(b, 1280, 1000)
    ad.goto(U); ad.wait_for_timeout(500)
    ad.evaluate("d=>{const o=JSON.parse(localStorage.__fbmock_store||'{}');o.docs=Object.assign(o.docs||{},JSON.parse(d));localStorage.__fbmock_store=JSON.stringify(o)}", json.dumps(D))
    ad.reload(); ad.wait_for_timeout(900); admin(ad)
    ad.click('[data-asub="msg"]'); ad.wait_for_timeout(800)
    bug = ad.inner_text('#bugBox'); sos = ad.inner_text('#sosBox') if ad.locator('#sosBox').count() else ''
    def line(txt, nm): return next((l for l in txt.split('\n') if nm in l), '')
    check('버그 신고: 구미인덕초 학생에 학교가 보여요', '구미인덕초등학교' in line(bug, '김가람'), line(bug, '김가람'))
    check('버그 신고: 삼영초 학생에 학교가 보여요', '삼영초등학교' in line(bug, '이나래'), line(bug, '이나래'))
    check('버그 신고: 학교 값 없는 예전 신고는 삼영초로 보여요', '삼영초등학교' in line(bug, '박하늘'), line(bug, '박하늘'))
    check('특훈 요청: 구미인덕초 학생에 학교가 보여요', '구미인덕초등학교' in line(sos, '김가람'), sos[:200])
    check('특훈 요청: 삼영초 학생에 학교가 보여요', '삼영초등학교' in line(sos, '이나래'), sos[:200])
    ad.locator('#sosBox').scroll_into_view_if_needed(); ad.wait_for_timeout(200)
    ad.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'schtag.png'))
    check('화면 오류 없음', not ad.errs, ad.errs[:3])
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요')
