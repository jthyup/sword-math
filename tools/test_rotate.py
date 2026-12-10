# 태블릿 가로 화면 시험: python tools/test_rotate.py
from testlib import *
import json
U = serve(8853); ok = True
SHOT = os.environ.get('TEMP', HERE)
def check(name, cond):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name)
LOCK = "try{screen.orientation.lock=o=>{window.__lock=o;return Promise.resolve()}}catch(e){}"
with sync_playwright() as p:
    b = browser(p)
    m = json.load(open(os.path.join(ROOT, 'manifest.webmanifest'), encoding='utf-8'))
    check('설치한 앱은 가로로 열려요', m['orientation'] == 'landscape')
    # 세로로 든 태블릿
    ctx = b.new_context(viewport={'width': 820, 'height': 1180}, screen={'width': 820, 'height': 1180}, has_touch=True, is_mobile=True)
    ctx.add_init_script(MOCK); ctx.add_init_script(LOCK)
    pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.goto(U); pg.wait_for_timeout(900)
    check('세로로 들면 「가로로 돌려 주세요」가 떠요', pg.is_visible('#rotTip'))
    pg.screenshot(path=os.path.join(SHOT, 'rotate_tip.png'))
    pg.tap('#rotNo'); pg.wait_for_timeout(300)
    check('「세로로 할게요」를 누르면 사라져요', pg.is_hidden('#rotTip'))
    pg.reload(); pg.wait_for_timeout(800)
    check('한 번 고르면 다시 안 떠요', pg.is_hidden('#rotTip'))
    pg.tap('#liName'); pg.wait_for_timeout(500)
    check('전체화면이 켜지면 가로로 고정해요', pg.evaluate("!!document.fullscreenElement && window.__lock==='landscape'"))
    check('화면 오류 없음(세로)', not pg.errs)
    # 가로로 든 태블릿
    ctx2 = b.new_context(viewport={'width': 1180, 'height': 820}, screen={'width': 1180, 'height': 820}, has_touch=True, is_mobile=True)
    ctx2.add_init_script(MOCK)
    pg2 = ctx2.new_page(); pg2.errs = []; pg2.on('pageerror', lambda e: pg2.errs.append(str(e)))
    pg2.goto(U); pg2.wait_for_timeout(900)
    check('가로로 들면 안내가 안 떠요', pg2.is_hidden('#rotTip'))
    signup(pg2, '김가람', '1', '1111'); pg2.wait_for_timeout(1200)
    pg2.screenshot(path=os.path.join(SHOT, 'rotate_land.png'))
    pg2.evaluate("document.getElementById('stage').scrollIntoView({block:'start'})"); pg2.wait_for_timeout(300)
    pg2.screenshot(path=os.path.join(SHOT, 'rotate_land2.png'))
    check('화면 오류 없음(가로)', not pg2.errs)
    if pg.errs or pg2.errs: print(pg.errs, pg2.errs)
    # 컴퓨터에서는 안내가 안 떠요
    ctx3, pg3 = page(b); pg3.set_viewport_size({'width': 800, 'height': 1100}); pg3.goto(U); pg3.wait_for_timeout(700)
    check('컴퓨터에서는 안내가 안 떠요', pg3.is_hidden('#rotTip'))
print('\n모두 통과!' if ok else '\n실패한 항목이 있어요.')
