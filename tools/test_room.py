# 걸어 다니는 대장간 방 시험: python tools/test_room.py
from testlib import *
U = serve(8852); ok = True
SHOT = os.environ.get('TEMP', HERE)
def check(name, cond):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name)
def tap_logical(pg, x, y):
    b = pg.evaluate("(()=>{const r=document.getElementById('roomCv').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
    R = pg.evaluate("window.__smTest.room()")
    pg.mouse.click(b[0] + x / R['W'] * b[2], b[1] + y / R['H'] * b[3])
with sync_playwright() as p:
    b = browser(p)
    for name, vp in (('pc', {'width': 1280, 'height': 900}), ('tab', {'width': 820, 'height': 1180})):
        ctx = b.new_context(viewport=vp); ctx.add_init_script('window.__roomOn=1;try{localStorage.removeItem("sm-room")}catch(e){}'); ctx.add_init_script(MOCK)
        pg = ctx.new_page()
        pg.errs = []; pg.on('pageerror', lambda e, pg=pg: pg.errs.append(str(e)))
        pg.goto(U); pg.wait_for_timeout(800)
        signup(pg, '김가람' if name == 'pc' else '이나래', '1', '1111' if name == 'pc' else '2222')
        pg.wait_for_timeout(900)
        check(f'[{name}] 강화 탭에 대장간 방이 보여요', pg.is_visible('#room'))
        check(f'[{name}] 게임 화면이 화면 전체를 덮어요(위쪽 메뉴 안 보임)', pg.evaluate("(()=>{const r=document.querySelector('section.game').getBoundingClientRect();return r.top===0&&r.left===0&&Math.abs(r.width-innerWidth)<2&&Math.abs(r.height-innerHeight)<2})()"))
        pg.screenshot(path=os.path.join(SHOT, f'room_{name}_screen.png'))
        check(f'[{name}] 처음엔 「강화하기」가 안 보여요', pg.is_hidden('#roomGo'))
        pg.locator('#stage').screenshot(path=os.path.join(SHOT, f'room_{name}_1.png'))
        R = pg.evaluate("window.__smTest.room()")
        tap_logical(pg, R['A']['x'] - 18, R['A']['y'] + 2); pg.wait_for_timeout(300)
        mid = pg.evaluate("window.__smTest.room()")['me']
        check(f'[{name}] 바닥을 누르면 걸어가요', abs(mid['x'] - R['me']['x']) > 1)
        pg.locator('#stage').screenshot(path=os.path.join(SHOT, f'room_{name}_walk.png'))
        pg.wait_for_timeout(2500)
        check(f'[{name}] 모루 앞에 가면 「강화하기」가 떠요', pg.is_visible('#roomGo'))
        pg.locator('#stage').screenshot(path=os.path.join(SHOT, f'room_{name}_2.png'))
        pg.click('#roomGo', force=True); pg.wait_for_timeout(400)
        check(f'[{name}] 누르면 원래 강화 화면이 나와요', pg.is_hidden('#room') and pg.is_visible('#hammer') and pg.is_visible('#roomBack'))
        pg.locator('#stage').screenshot(path=os.path.join(SHOT, f'room_{name}_3.png'))
        pg.click('#roomBack'); pg.wait_for_timeout(400)
        check(f'[{name}] 「◀ 대장간」으로 방에 돌아와요', pg.is_visible('#room') and pg.is_hidden('#roomBack'))
        check(f'[{name}] 문제 카드는 그대로 보여요', pg.is_visible('#q'))
        R = pg.evaluate("window.__smTest.room()")
        check(f'[{name}] 내 대표 검·망치가 벽에 걸려 있어요', R['sw'] and R['hm'])
        for sid, word in (('shop', '상점'), ('sword', '대표 검'), ('ham', '망치'), ('rank', '랭킹')):
            sp = [s for s in R['spots'] if s['id'] == sid][0]
            tap_logical(pg, sp['x'], sp['y']); pg.wait_for_timeout(3200)
            check(f'[{name}] {word} 앞에 가면 「{word}」 버튼이 떠요', pg.is_visible('#roomGo') and word in pg.inner_text('#roomGo'))
            if sid == 'shop': pg.locator('#stage').screenshot(path=os.path.join(SHOT, f'room_{name}_shop.png'))
            if sid == 'rank': pg.locator('#stage').screenshot(path=os.path.join(SHOT, f'room_{name}_rank.png'))
        pg.click('#roomMenu'); pg.wait_for_timeout(300)
        check(f'[{name}] 「☰ 메뉴」를 누르면 원래 화면(탭)이 나와요', pg.is_visible('#tabs') and pg.is_visible('#tabGame'))
        pg.click('#tabGame'); pg.wait_for_timeout(400)
        check(f'[{name}] 「🎮 게임 화면」으로 다시 들어가요', pg.evaluate("document.body.classList.contains('roomMode')") and pg.is_visible('#room'))
        pg.click('#roomMenu'); pg.wait_for_timeout(200); pg.click('[data-tab=rank]') if pg.is_visible('[data-tab=rank]') else None
        check(f'[{name}] 화면 오류 없음', not pg.errs)
        if pg.errs: print(pg.errs)
print('\n모두 통과!' if ok else '\n실패한 항목이 있어요.')
