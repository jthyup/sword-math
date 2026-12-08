# 학생 범위 고르기 시험(v1.8.4): python tools/test_range.py
# 켜진 단원·학년·전체를 한 번 더 누르면 꺼지고, 고른 단원에서만 문제가 나오는지 봐요.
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
    check('처음엔 3학년 단원이 켜져 있어요', set(s0) == set(g3), (len(s0), len(g3)))
    u1 = g3[0]
    pg.click(f'#ops [data-unit="{u1}"]'); pg.wait_for_timeout(150)
    check('켜진 단원을 누르면 꺼져요', u1 not in on())
    pg.click(f'#ops [data-unit="{g3[1]}"]'); pg.wait_for_timeout(150)
    check('2개도 뺄 수 있어요 (예전엔 1개만)', u1 not in on() and g3[1] not in on() and len(on()) == len(g3) - 2, len(on()))
    pg.click(f'#ops [data-unit="{u1}"]'); pg.wait_for_timeout(150)
    check('꺼진 단원을 누르면 다시 켜져요', u1 in on())
    pg.click('#ops [data-unit="g3"]'); pg.wait_for_timeout(150)
    check('일부만 켜진 학년을 누르면 그 학년이 다 켜져요', set(g3) <= set(on()))
    pg.click('#ops [data-unit="g3"]'); pg.wait_for_timeout(150)
    check('다 켜진 학년을 누르면 그 학년이 다 꺼져요', not (set(g3) & set(on())), on())
    pg.click('#ops [data-unit="all"]'); pg.wait_for_timeout(150)
    check('전체를 누르면 모두 켜져요', set(on()) == set(allu))
    pg.click('#ops [data-unit="all"]'); pg.wait_for_timeout(150)
    check('다 켜진 전체를 누르면 모두 꺼져요', on() == [])
    pg.click('#urDone'); pg.wait_for_timeout(150)
    check('하나도 안 고르면 닫히지 않고 안내해요', pg.is_visible('#urModal') and '하나 이상' in pg.inner_text('#urErr'))
    pick = g3[:2]
    for u in pick: pg.click(f'#ops [data-unit="{u}"]'); pg.wait_for_timeout(100)
    pg.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'range.png'))
    pg.click('#urDone'); pg.wait_for_timeout(200)
    check('고르고 누르면 닫혀요', pg.is_hidden('#urModal'))
    us = {pg.evaluate("__smTest.gq()")[2] for _ in range(150)}
    check('고른 2개 단원에서만 문제가 나와요', us <= set(pick) and len(us) == 2, us)
    # 다시 들어와도 고른 대로 남아요
    pg.wait_for_timeout(3200); pg.reload(); pg.wait_for_timeout(1200); login(pg, '김가람', '1111'); pg.wait_for_timeout(1200)
    us = {pg.evaluate("__smTest.gq()")[2] for _ in range(80)}
    check('다시 로그인해도 고른 범위 그대로', us <= set(pick), us)
    check('화면 오류 없음', not pg.errs, pg.errs[:3])
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요')
