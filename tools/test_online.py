# 🟢 접속 현황(예시): 담임·창조주가 반 학생의 접속 여부를 한눈에: python tools/test_online.py [스크린샷 폴더]
import sys, os, time, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
ok = True
def check(nm, c, x=''):
    global ok
    print(('  OK ' if c else '  XX ') + nm, x if not c else ''); ok = ok and bool(c)
EM = 'kim.teacher@gmail.com'
now = dt.datetime.now(dt.timezone.utc)
KST = dt.timezone(dt.timedelta(hours=9))
mid = now.astimezone(KST).replace(hour=0, minute=0, second=0, microsecond=0)
names = ['김가람','이나래','박다온','최라온','정마루','강바다','조사랑','윤아린','장자람','임차오','한카이','오태양','서파랑','신하늘','권가온','황나비','안다솜','송라희','류마음','전보람','홍새봄','고아라']
def iso(t): return t.astimezone(dt.timezone.utc).isoformat().replace('+00:00', 'Z')
lasts = []
for i in range(len(names)):
    if i % 4 == 0: lasts.append(iso(now - dt.timedelta(minutes=i % 3 + 1)))           # 지금
    elif i % 4 == 1: lasts.append(iso(max(mid + dt.timedelta(minutes=5), now - dt.timedelta(minutes=40 + i * 9))))  # 오늘
    elif i % 4 == 2: lasts.append(iso(now - dt.timedelta(days=1 + i % 3, hours=2)))   # 어제 이전
    else: lasts.append('')                                                             # 기록 없음
docs = {f'sm_students/s{i}': {'name': n, 'school': 'main', 'grade': 3, 'cls': 2, 'no': i + 1, 'last': lasts[i], 'def': {}} for i, n in enumerate(names)}
docs.update({f'sm_students/t{i}': {'name': n, 'school': 'main', 'grade': 5, 'cls': 1, 'no': i + 1, 'last': lasts[(i + 1) % len(lasts)], 'def': {}} for i, n in enumerate(names[:8])})
docs[f'sm_teachers/g_{EM}'] = {'status': 'approved', 'school': 'main', 'grade': 3, 'cls': 2, 'name': '김선생', 'email': EM}
docs['sm_settings/c3_2'] = {'units': ['a1', 'a2'], 'bsSeen': True, 'signup': True}
want_now = sum(1 for i in range(len(names)) if i % 4 == 0)
def go(b, U, email):
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); ctx.add_init_script('window.__roomOn=1'); ctx.add_init_script(MOCK)
    pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.goto(U); pg.wait_for_timeout(600)
    pg.evaluate("d=>{const o=JSON.parse(localStorage.__fbmock_store||'{\"users\":{},\"docs\":{}}');Object.assign(o.docs,d);localStorage.__fbmock_store=JSON.stringify(o)}", docs)
    pg.reload(); pg.wait_for_timeout(1000)
    pg.evaluate(f"window.__googleEmail='{email}'"); pg.click('#teacherLogin'); pg.wait_for_timeout(2500)
    if pg.is_visible('#hHome'): pg.click('#hHome'); pg.wait_for_timeout(800)
    pg.wait_for_timeout(5500); return pg
with sync_playwright() as p:
    b = browser(p); U = serve(8875)
    pg = go(b, U, EM)
    B = '#hOnl' if pg.is_visible('#hOnl') else '#onlTop'
    check('[담임] 「접속 현황」 버튼(게임 상태창 또는 맨 위 줄)', pg.is_visible(B))
    pg.screenshot(path=os.path.join(OUT, 'onl_hud.png'), clip={'x': 0, 'y': 0, 'width': 1280, 'height': 60})
    pg.click(B); pg.wait_for_timeout(500)
    t = pg.inner_text('#onlSum')
    check('[담임] 창에 우리 반만, 지금 접속 수가 맞아요', pg.is_visible('#onlModal') and f'지금 {want_now}명' in t and f'전체 {len(names)}명' in t and '3-2반' in pg.inner_text('#onlT'), t)
    check('[담임] 반 고르기는 안 보여요', not pg.is_visible('#onlCls'))
    pg.screenshot(path=os.path.join(OUT, 'onl_teacher.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300); check('[담임] Esc로 닫혀요', not pg.is_visible('#onlModal'))
    check('[담임] 오류 없음', not pg.errs, pg.errs[:2])
    pg = go(b, U, 'donnie05124@gmail.com')
    B = '#hOnl' if pg.is_visible('#hOnl') else '#onlTop'
    check('[창조주] 「접속 현황」 버튼', pg.is_visible(B))
    pg.click(B); pg.wait_for_timeout(500)
    check('[창조주] 반 고르기가 보여요', pg.is_visible('#onlCls') and pg.locator('#onlCls option').count() == 2)
    pg.select_option('#onlCls', 'main|5|1'); pg.wait_for_timeout(300)
    check('[창조주] 5-1반으로 바꾸면 8명', '전체 8명' in pg.inner_text('#onlSum') and '5-1반' in pg.inner_text('#onlT'), pg.inner_text('#onlSum'))
    pg.select_option('#onlCls', 'main|3|2'); pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'onl_admin.png'))
    check('[창조주] 오류 없음', not pg.errs, pg.errs[:2])
print('통과' if ok else '실패'); sys.exit(0 if ok else 1)
