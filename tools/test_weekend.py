# 주말 닫기 시험(v1.9.5): python tools/test_weekend.py
# 토·일(한국 시간)에는 학생이 못 들어오고, 하던 중 토요일이 되면 나가져요. 선생님은 주말에도 들어와요.
from testlib import *
U = serve(8869); ok = True
def check(name, cond, extra=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + (f'  {extra}' if extra and not cond else ''))
MON = "Date.parse('2026-12-21T10:00:00+09:00')"; SAT = "Date.parse('2026-12-19T10:00:00+09:00')"; SUNNIGHT = "Date.parse('2026-12-20T23:59:00+09:00')"; FRI = "Date.parse('2026-12-18T23:59:00+09:00')"
with sync_playwright() as p:
    b = browser(p)
    ctx = b.new_context(viewport={'width': 1100, 'height': 800}); ctx.add_init_script(f'window.__wkOn=1;window.__wkNow={MON};' + MOCK)
    pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.goto(U); pg.wait_for_timeout(900); signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(500)
    check('월요일에는 들어와요', pg.is_hidden('#gate'))
    check('주말 판단: 금 23:59 열림 · 토 닫힘 · 일 23:59 닫힘 · 월 열림',
          pg.evaluate(f"[{FRI},{SAT},{SUNNIGHT},{MON}].map(t=>{{window.__wkNow=t;return weekendClosed()}})") == [False, True, True, False])
    pg.evaluate(f"window.__wkNow={MON}")
    # 하던 중 토요일이 되면 나가져요
    pg.evaluate(f"window.__wkNow={SAT}"); pg.wait_for_timeout(31500)
    check('하던 중 토요일이 되면 안내와 함께 나가져요', pg.is_visible('#gate') and '쉬어요' in pg.inner_text('#gate'))
    # 토요일에 로그인하면 못 들어와요
    login(pg, '김가람', '1111'); pg.wait_for_timeout(1200)
    check('토요일에 로그인하면 못 들어오고 안내가 떠요', pg.is_visible('#gate') and '쉬어요' in pg.inner_text('#gate'))
    pg.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'weekend.png'))
    pg.click('#tryLocal'); pg.wait_for_timeout(400)
    check('토요일에는 「로그인 없이 체험하기」도 닫혀요', pg.is_visible('#gate') and '쉬어요' in pg.inner_text('#gate'))
    # 선생님(창조주)은 토요일에도 들어와요
    pg.evaluate(f"window.__wkNow={SAT}"); admin(pg)
    check('선생님은 주말에도 들어와요', pg.is_hidden('#gate') and pg.locator('#tabAdmin').is_visible())
    # 월요일이면 다시 들어와요
    c2 = b.new_context(viewport={'width': 1100, 'height': 800}); c2.add_init_script(f'window.__wkOn=1;window.__wkNow={MON};' + MOCK)
    p2 = c2.new_page(); p2.goto(U); p2.wait_for_timeout(500)
    data = pg.evaluate("localStorage.__fbmock_store")
    p2.evaluate("d=>{const s=JSON.parse(d);const o=JSON.parse(localStorage.__fbmock_store||'{}');o.docs=s.docs;o.users=s.users;localStorage.__fbmock_store=JSON.stringify(o)}", data)
    p2.reload(); p2.wait_for_timeout(900); login(p2, '김가람', '1111'); p2.wait_for_timeout(1200)
    check('월요일이면 다시 들어와요', p2.is_hidden('#gate'))
    check('화면 오류 없음', not pg.errs, pg.errs[:3])
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요')
