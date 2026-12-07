# 방 명패·망치 걸이·등 망치, 교사 문제 범위 풀기 시험: python tools/test_room2.py
from testlib import *
U = serve(8860); ok = True
SHOT = os.environ.get('TEMP', HERE)
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + ('' if cond or not info else ' → ' + info))
with sync_playwright() as p:
    b = browser(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 860}); ctx.add_init_script('window.__roomOn=1'); ctx.add_init_script(MOCK); pg = ctx.new_page()
    pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.goto(U); pg.wait_for_timeout(800); signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(1200)
    pg.evaluate("__smTest.hm({hams:['stone','iron','dwarf'],ham:'dwarf',ham2:'dwarf'})")
    pg.evaluate("__smTest.hm({ham:'iron',ham2:'dwarf'})"); pg.wait_for_timeout(1500)
    for pid, txt in (('plFrS', '대표 검'), ('plFrH', '주 망치'), ('plAnv', '강화대'), ('plShop', '상점')):
        check(f'명패 「{txt}」', pg.inner_text('#' + pid) == txt and pg.is_visible('#' + pid))
    pg.locator('#stage').screenshot(path=os.path.join(SHOT, 'room2_1.png'))
    pg.evaluate("__smTest.warp('boss')"); pg.wait_for_timeout(900)
    check('명패 「보스 던전」·「랭킹」(오른쪽 끝)', pg.is_visible('#plBoss') and pg.is_visible('#plRank'))
    pg.locator('#stage').screenshot(path=os.path.join(SHOT, 'room2_2.png'))
    check('화면 오류 없음', not pg.errs, '; '.join(pg.errs))
    ctx.close()
    # 교사: 흰 버튼으로 선택 풀기
    ctx, pg = page(b); pg.goto(U); pg.wait_for_timeout(800); admin(pg); pg.wait_for_timeout(800)
    pg.evaluate("document.getElementById('openRange').click()"); pg.wait_for_timeout(400)
    n = lambda: pg.evaluate("document.querySelectorAll('#ops [data-unit][aria-pressed=true]:not(.rp-grade)').length")
    a0 = n(); pg.click('#ops [data-unit="all"]'); pg.wait_for_timeout(200); a1 = n()
    check('교사: 전체(흰 버튼)를 누르면 선택이 다 풀려요', a0 > 0 and a1 == 0, f'{a0}->{a1}')
    pg.click('#ops [data-unit="g3"]'); pg.wait_for_timeout(200); a2 = n()
    check('교사: 학년 버튼을 누르면 그 학년만 골라져요', a2 > 0 and pg.get_attribute('#ops [data-unit="g3"]', 'aria-pressed') == 'true', str(a2))
    pg.click('#ops [data-unit="g3"]'); pg.wait_for_timeout(200)
    check('교사: 학년 버튼을 한 번 더 누르면 풀려요', n() == 0)
    pg.click('#urDone'); pg.wait_for_timeout(200)
    check('하나도 안 고르면 닫히지 않고 알려 줘요', not pg.is_hidden('#urModal') and '하나 이상' in pg.inner_text('#urErr'))
    pg.click('#ops [data-unit="all"]'); pg.wait_for_timeout(200)
    check('전체를 다시 누르면 모두 골라져요', n() == a0)
    pg.screenshot(path=os.path.join(SHOT, 'range_t.png'))
    check('화면 오류 없음(교사)', not pg.errs, '; '.join(pg.errs))
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요'); sys.exit(0 if ok else 1)
