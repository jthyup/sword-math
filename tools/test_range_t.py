# 교사 문제 범위(v1.8.6): 교사는 단원을 누를 때마다 빼고 넣어요. 학생은 그대로 1개만 빼기 → python tools/test_range.py
from testlib import *
U = serve(8861); ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + ('' if cond or not info else ' → ' + info))
with sync_playwright() as p:
    b = browser(p); ctx, pg = page(b); pg.goto(U); pg.wait_for_timeout(800); admin(pg); pg.wait_for_timeout(800)
    pg.evaluate("document.getElementById('openRange').click()"); pg.wait_for_timeout(400)
    on = lambda: pg.evaluate("[...document.querySelectorAll('#ops [data-unit][aria-pressed=true]:not(.rp-grade)')].map(b=>b.dataset.unit)")
    a0 = on(); u1, u2 = a0[0], a0[3]
    pg.click(f'#ops [data-unit="{u1}"]'); pg.wait_for_timeout(200); a1 = on()
    check('단원을 누르면 그 단원이 빠져요', len(a1) == len(a0) - 1 and u1 not in a1, f'{len(a0)}->{len(a1)}')
    pg.click(f'#ops [data-unit="{u2}"]'); pg.wait_for_timeout(200); a2 = on()
    check('다른 단원도 또 뺄 수 있어요(2개 이상)', len(a2) == len(a0) - 2 and u1 not in a2 and u2 not in a2, str(len(a2)))
    pg.click(f'#ops [data-unit="{u1}"]'); pg.wait_for_timeout(200); a3 = on()
    check('뺀 단원을 다시 누르면 들어와요', u1 in a3 and u2 not in a3)
    check('지금 문제는 고른 단원에서 나와요', pg.evaluate("__smTest&&__smTest.unit?__smTest.unit():null") in (None, *a3))
    pg.click('#ops [data-unit="all"]'); pg.wait_for_timeout(200)
    pg.click('#ops [data-unit="all"]'); pg.wait_for_timeout(200)
    check('전체를 두 번 누르면(모두 켜기 → 모두 끄기) 하나도 안 골라져요', len(on()) == 0)
    pg.click('#urDone'); pg.wait_for_timeout(200)
    check('하나도 안 고르면 닫히지 않고 알려 줘요', not pg.is_hidden('#urModal') and '하나 이상' in pg.inner_text('#urErr'))
    pg.click('#ops [data-unit="g3"]'); pg.wait_for_timeout(200)
    check('학년 버튼을 누르면 그 학년이 들어와요', len(on()) > 0 and pg.get_attribute('#ops [data-unit="g3"]', 'aria-pressed') == 'true')
    check('선생님 안내 문구', '빼고 넣을 수 있어요' in pg.inner_text('#rangeNote'))
    pg.click('#urDone'); pg.wait_for_timeout(200)
    check('고르면 닫혀요', pg.is_hidden('#urModal'))
    check('화면 오류 없음', not pg.errs, '; '.join(pg.errs))
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요'); sys.exit(0 if ok else 1)
