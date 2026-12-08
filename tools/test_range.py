# 학생 범위 고르기 시험(v1.8.5): python tools/test_range.py
# 학생은 선생님이 연 범위에서 1개 단원만 뺄 수 있어요. 켜진 단원을 누르면 그 단원만 빠지고, 꺼진 단원·학년·전체를 누르면 다시 켜져요.
from testlib import *
U = serve(8860); ok = True
def check(name, cond, extra=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + (f'  {extra}' if extra and not cond else ''))
with sync_playwright() as p:
    b = browser(p); ctx, pg = page(b, 900, 1000)
    pg.goto(U); pg.wait_for_timeout(900)
    signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(600)
    if pg.is_hidden('#urModal'): pg.evaluate("document.getElementById('openRange').click()"); pg.wait_for_timeout(300)
    on = lambda: pg.evaluate("[...document.querySelectorAll('#ops .rp-units [data-unit]')].filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.unit)")
    allu = pg.evaluate("[...document.querySelectorAll('#ops .rp-units [data-unit]')].map(b=>b.dataset.unit)")
    g3 = [u for u in allu if pg.evaluate(f"__smTest.units().find(x=>x.id==='{u}')?.sem?.[0]") == '3'] or [u for u in allu if u[0] in 'ab']
    s0 = on()
    check('처음엔 모든 단원이 켜져 있어요', set(s0) == set(allu), (len(s0), len(allu)))
    u1, u2 = g3[0], g3[1]
    pg.click(f'#ops [data-unit="{u1}"]'); pg.wait_for_timeout(150)
    check('켜진 단원을 누르면 그 단원만 빠져요', u1 not in on() and len(on()) == len(allu) - 1)
    pg.click(f'#ops [data-unit="{u2}"]'); pg.wait_for_timeout(150)
    check('다른 단원을 또 빼면 먼저 뺀 단원은 다시 켜져요 (1개만)', u1 in on() and u2 not in on() and len(on()) == len(allu) - 1, on())
    check('1개만 뺄 수 있다고 안내해요', '1개 단원만' in pg.inner_text('#fb'))
    pg.click(f'#ops [data-unit="{u2}"]'); pg.wait_for_timeout(150)
    check('꺼진 단원을 누르면 다시 모두 켜져요', set(on()) == set(allu))
    pg.click(f'#ops [data-unit="{u1}"]'); pg.wait_for_timeout(150)
    pg.click('#ops [data-unit="g3"]'); pg.wait_for_timeout(150)
    check('학년 버튼은 다시 모두 켜요', set(on()) == set(allu))
    pg.click(f'#ops [data-unit="{u1}"]'); pg.wait_for_timeout(150)
    pg.click('#ops [data-unit="all"]'); pg.wait_for_timeout(150)
    check('전체 버튼도 다시 모두 켜요', set(on()) == set(allu))
    # 예전(v1.8.4)에 여러 개 골라 둔 값은 전체로 처리
    pg.evaluate(f"__smTest.hm({{units:{g3[:2]!r}}})"); pg.wait_for_timeout(150)
    us = {pg.evaluate("__smTest.gq()")[2] for _ in range(150)}
    check('여러 개만 골라 둔 옛 값은 전체로 풀려요', len(us) > 2, us)
    pg.evaluate("__smTest.hm({units:[]})"); pg.wait_for_timeout(150)
    if pg.is_hidden('#urModal'): pg.evaluate("document.getElementById('openRange').click()"); pg.wait_for_timeout(300)
    pg.click(f'#ops [data-unit="{u1}"]'); pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'range.png'))
    pg.click('#urDone'); pg.wait_for_timeout(200)
    check('고르고 누르면 닫혀요', pg.is_hidden('#urModal'))
    us = {pg.evaluate("__smTest.gq()")[2] for _ in range(150)}
    check('뺀 단원은 문제에 안 나와요', u1 not in us and len(us) >= 2, us)
    pg.wait_for_timeout(3200); pg.reload(); pg.wait_for_timeout(1200); login(pg, '김가람', '1111'); pg.wait_for_timeout(1200)
    us = {pg.evaluate("__smTest.gq()")[2] for _ in range(100)}
    check('다시 로그인해도 뺀 단원은 그대로 빠져 있어요', u1 not in us and len(us) >= 2, us)
    check('화면 오류 없음', not pg.errs, pg.errs[:3])
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요')
