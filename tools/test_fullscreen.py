# 전체화면·당겨서 새로고침 막기 시험(v1.7.4): python tools/test_fullscreen.py
from testlib import *
import json
U = serve(8850); ok = True
SHOT = os.environ.get('TEMP', HERE)
def check(name, cond):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name)
with sync_playwright() as p:
    b = browser(p)
    # 태블릿처럼 터치되는 화면
    ctx = b.new_context(viewport={'width': 820, 'height': 1180}, has_touch=True, is_mobile=True); ctx.add_init_script(MOCK)
    pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.goto(U); pg.wait_for_timeout(900)
    check('당겨서 새로고침 막기(overscroll-behavior)', pg.evaluate("getComputedStyle(document.documentElement).overscrollBehaviorY") == 'none')
    check('앱 설치 설정 파일이 연결돼 있어요', pg.evaluate("!!document.querySelector('link[rel=manifest]')"))
    m = json.load(open(os.path.join(ROOT, 'manifest.webmanifest'), encoding='utf-8'))
    check('설치하면 전체화면 앱으로 열려요', m['display'] == 'fullscreen' and all(os.path.exists(os.path.join(ROOT, i['src'])) for i in m['icons']))
    check('처음에는 전체화면이 아니에요', not pg.evaluate("!!document.fullscreenElement"))
    pg.tap('#liName'); pg.wait_for_timeout(500)
    check('첫 터치에 전체화면이 켜져요', pg.evaluate("!!document.fullscreenElement"))
    signup(pg, '김가람', '1', '1111')
    check('전체화면 버튼이 보이고 「창 모드」라고 써 있어요', pg.is_visible('#fsBtn') and '창 모드' in pg.inner_text('#fsBtn'))
    pg.screenshot(path=os.path.join(SHOT, 'fullscreen_top.png'), clip={'x': 0, 'y': 0, 'width': 820, 'height': 260})
    pg.tap('#fsBtn'); pg.wait_for_timeout(500)
    check('「창 모드」를 누르면 전체화면이 꺼져요', not pg.evaluate("!!document.fullscreenElement") and '전체화면' in pg.inner_text('#fsBtn'))
    pg.tap('h1'); pg.wait_for_timeout(400)
    check('창 모드를 고르면 다시 저절로 켜지지 않아요', not pg.evaluate("!!document.fullscreenElement"))
    pg.tap('#fsBtn'); pg.wait_for_timeout(500)
    check('버튼으로 다시 켤 수 있어요', pg.evaluate("!!document.fullscreenElement"))
    check('화면 오류 없음', not pg.errs)
    if pg.errs: print(pg.errs)
    # 컴퓨터(마우스)에서는 저절로 켜지지 않아요
    ctx2, pg2 = page(b); pg2.goto(U); pg2.wait_for_timeout(800); pg2.click('#liName'); pg2.wait_for_timeout(400)
    check('컴퓨터 마우스 클릭으로는 저절로 켜지지 않아요', not pg2.evaluate("!!document.fullscreenElement"))
print('\n모두 통과!' if ok else '\n실패한 항목이 있어요.')
