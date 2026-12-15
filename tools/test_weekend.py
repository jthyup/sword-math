# 이용 시간 시험(v1.10.9): python tools/test_weekend.py
# 학생은 한국 시간 아침 7시~저녁 8시에만 들어와요(주말도 같아요). 하던 중 8시가 되면 나가져요. 선생님은 언제나 들어와요.
from testlib import *
U = serve(8869); ok = True
def check(name, cond, extra=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + (f'  {extra}' if extra and not cond else ''))
T = lambda s: f"Date.parse('{s}+09:00')"
MON = T('2026-12-21T10:00:00'); SAT = T('2026-12-19T10:00:00'); NIGHT = T('2026-12-21T20:00:00')
CASES = [('2026-12-21T06:59:00', True), ('2026-12-21T07:00:00', False), ('2026-12-21T19:59:00', False), ('2026-12-21T20:00:00', True),
         ('2026-12-19T07:00:00', False), ('2026-12-20T19:59:00', False), ('2026-12-20T20:30:00', True), ('2026-12-19T03:00:00', True)]
with sync_playwright() as p:
    b = browser(p)
    ctx = b.new_context(viewport={'width': 1100, 'height': 800}); ctx.add_init_script(f'window.__wkOn=1;window.__wkNow={SAT};' + MOCK)
    pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.goto(U); pg.wait_for_timeout(900); signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(500)
    check('토요일 낮에도 들어와요', pg.is_hidden('#gate'))
    got = pg.evaluate("C=>C.map(s=>{window.__wkNow=Date.parse(s+'+09:00');return playClosed()})", [c[0] for c in CASES])
    check('시간 판단: 6:59 닫힘 · 7:00 열림 · 19:59 열림 · 20:00 닫힘 (주말도 같음)', got == [c[1] for c in CASES], got)
    # 하던 중 저녁 8시가 되면 나가져요
    pg.evaluate(f"window.__wkNow={NIGHT}"); pg.wait_for_timeout(31500)
    check('하던 중 저녁 8시가 되면 안내와 함께 나가져요', pg.is_visible('#gate') and '7시' in pg.inner_text('#gate'))
    login(pg, '김가람', '1111'); pg.wait_for_timeout(1200)
    check('밤에 로그인하면 못 들어오고 안내가 떠요', pg.is_visible('#gate') and '7시' in pg.inner_text('#gate'))
    pg.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'weekend.png'))
    pg.click('#tryLocal'); pg.wait_for_timeout(400)
    check('밤에는 「로그인 없이 체험하기」도 닫혀요', pg.is_visible('#gate') and '7시' in pg.inner_text('#gate'))
    admin(pg)
    check('선생님은 밤에도 들어와요', pg.is_hidden('#gate') and pg.locator('#tabAdmin').is_visible())
    # 다음 날 아침이면 다시 들어와요
    c2 = b.new_context(viewport={'width': 1100, 'height': 800}); c2.add_init_script(f'window.__wkOn=1;window.__wkNow={MON};' + MOCK)
    p2 = c2.new_page(); p2.goto(U); p2.wait_for_timeout(500)
    data = pg.evaluate("localStorage.__fbmock_store")
    p2.evaluate("d=>{const s=JSON.parse(d);const o=JSON.parse(localStorage.__fbmock_store||'{}');o.docs=s.docs;o.users=s.users;localStorage.__fbmock_store=JSON.stringify(o)}", data)
    p2.reload(); p2.wait_for_timeout(900); login(p2, '김가람', '1111'); p2.wait_for_timeout(1200)
    check('아침이면 다시 들어와요', p2.is_hidden('#gate'))
    check('화면 오류 없음', not pg.errs, pg.errs[:3])
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요')
