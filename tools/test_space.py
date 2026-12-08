# 방에서 버튼이 떠 있을 때 스페이스바(Enter)로 누르기
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
ok = True
def check(nm, c, x=''):
    global ok
    print(('✅ ' if c else '❌ ') + nm, '' if c else x); ok = ok and bool(c)
with sync_playwright() as p:
    b = browser(p); url = serve(8852)
    ctx, pg = page(b, 1280, 800); pg.add_init_script("window.__roomOn=1")
    pg.goto(url); pg.wait_for_timeout(800); signup(pg, '김가람', '1', '1111')
    pg.evaluate("window.smRoom&&smRoom(1)"); pg.wait_for_timeout(700)
    pg.evaluate("__smTest.warp('shop')"); pg.wait_for_timeout(500)
    check('상점 문 앞에서 버튼이 떠요', pg.is_visible('#roomGo') and '상점' in pg.inner_text('#roomGo'))
    pg.keyboard.press('Space'); pg.wait_for_timeout(2500)
    check('스페이스바로 상점 방에 들어가요', pg.evaluate("__smTest.room().scene") == 'shop', pg.evaluate("__smTest.room().scene"))
    pg.keyboard.down('ArrowLeft'); pg.wait_for_timeout(2500); pg.keyboard.up('ArrowLeft')
    check('상점 방에서 왼쪽으로 가면 문 앞(48)에서 멈춰요', pg.evaluate("__smTest.room().me.x") >= 47.9, pg.evaluate("__smTest.room().me.x"))
    pg.evaluate("__smTest.warp('exit')"); pg.wait_for_timeout(500)
    pg.keyboard.press('Enter'); pg.wait_for_timeout(2500)
    check('Enter로 대장간으로 나가요', pg.evaluate("__smTest.room().scene") == 'forge')
    pg.evaluate("__smTest.warp('shelf')"); pg.wait_for_timeout(500)
    pg.keyboard.press('Space'); pg.wait_for_timeout(800)
    sh = pg.evaluate("document.getElementById('shelfCard').classList.contains('pepop')")
    check('보관함 버튼도 스페이스바로 열려요(팝업창)', sh)
    n0 = pg.evaluate("document.querySelectorAll('.rpop,.room-pop').length")
    pg.evaluate("document.activeElement&&document.activeElement.blur()"); pg.keyboard.press('Space'); pg.wait_for_timeout(400)
    check('보관함 창이 덮고 있으면 스페이스바는 무시', pg.evaluate("document.getElementById('shelfCard').classList.contains('pepop')"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    check('Esc로 닫으면 대장간 방 그대로', not pg.evaluate("document.getElementById('shelfCard').classList.contains('pepop')") and pg.evaluate("document.body.classList.contains('roomMode')"))
    check('오류 없음', not pg.errs, pg.errs)
    b.close()
print('\n모두 통과!' if ok else '\n실패'); sys.exit(0 if ok else 1)
