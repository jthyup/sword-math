# 틀리면 해설 창 5초 시험: python tools/test_exlock.py
from testlib import *
U = serve(8849); ok = True
def check(name, cond, extra=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + (f'  {extra}' if extra and not cond else ''))
def wrong(pg):
    a = pg.evaluate("String(__smTest.ans())"); ch = pg.evaluate("__smTest.choices()")
    if ch:
        L = [str(c) for c in ch]; pg.click(f'[data-ch="{[i for i, c in enumerate(L) if c != a][0]}"]')
    else:
        pg.fill('#ans', str(int(float(a)) + 1) if a.replace('.', '', 1).isdigit() else '1'); pg.press('#ans', 'Enter')
    pg.wait_for_timeout(200)
with sync_playwright() as p:
    b = browser(p); ctx, pg = page(b)
    pg.goto(U); pg.wait_for_timeout(900)
    signup(pg, '김가람', '1', '1111')
    solve(pg); pg.wait_for_timeout(200)
    check('맞히면 해설 창이 안 떠요', pg.is_hidden('#exModal'))
    s0 = pg.evaluate("__smTest.st().solved")
    wrong(pg)
    check('틀리면 해설 창이 떠요', pg.is_visible('#exModal'))
    check('해설 창에 「이렇게 풀어요」/해설이 있어요', '정답' in pg.inner_text('#exlBody'))
    check('처음엔 닫기 버튼이 잠겨 있어요', pg.is_disabled('#exlOk'), pg.inner_text('#exlOk'))
    pg.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'exlock.png'))
    s1 = pg.evaluate("__smTest.st().solved")
    # 잠긴 동안: 키보드(1~4, Enter, Esc)와 화면 뒤 버튼으로 못 넘어가요
    for k in ['1', '2', 'Enter', 'Escape']: pg.keyboard.press(k)
    pg.mouse.click(5, 5); pg.wait_for_timeout(300)
    check('5초 전에는 키보드·바깥 클릭으로 못 닫아요', pg.is_visible('#exModal'))
    check('5초 전에는 다음 문제를 못 풀어요', pg.evaluate("__smTest.st().solved") == s1 == s0 + 1)
    pg.wait_for_timeout(3000)
    check('3초쯤엔 아직 잠겨 있어요', pg.is_disabled('#exlOk'), pg.inner_text('#exlOk'))
    pg.wait_for_timeout(2200)
    check('5초가 지나면 닫기 버튼이 풀려요', pg.is_enabled('#exlOk'), pg.inner_text('#exlOk'))
    pg.click('#exlOk'); pg.wait_for_timeout(300)
    check('버튼을 누르면 닫히고 다시 풀 수 있어요', pg.is_hidden('#exModal'))
    solve(pg); pg.wait_for_timeout(200)
    check('닫은 뒤 다음 문제를 풀 수 있어요', pg.evaluate("__smTest.st().solved") == s1 + 1)
    wrong(pg); pg.wait_for_timeout(5300); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    check('5초 뒤에는 Enter로도 닫혀요', pg.is_hidden('#exModal'))
    check('화면 오류 없음', not pg.errs, pg.errs[:3])
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요')
