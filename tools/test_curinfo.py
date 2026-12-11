# 재화 안내: 강화권·골드·조각·정수·메달·입장권을 누르면 「얻는 곳/쓰는 곳」 창
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
ok = True
def check(nm, c, x=''):
    global ok
    print(('  OK ' if c else '  XX ') + nm, x if not c else ''); ok = ok and bool(c)
def body(pg): return pg.inner_text('#curModal')
with sync_playwright() as p:
    b = browser(p); url = serve(8862)
    for nm, w, h, room in [('pc', 1280, 800, 1), ('phone', 844, 390, 1), ('old', 1280, 800, 0)]:
        ctx = b.new_context(viewport={'width': w, 'height': h})
        if room: ctx.add_init_script('window.__roomOn=1')
        ctx.add_init_script(MOCK); pg = ctx.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(800); signup(pg, '김가람' + nm, '1', '1111'); pg.wait_for_timeout(800)
        pg.evaluate("__smTest.hm({tk:7,gold:1234,frag:56,ess:3,best:40,w:{L:12}})"); pg.wait_for_timeout(1500)
        if room:
            pg.click('#gHud [data-cur="frag"]'); pg.wait_for_timeout(300)
            t = body(pg)
            check(f'[{nm}] 조각 누르면 창', pg.is_visible('#curModal') and '얻는 곳' in t and '쓰는 곳' in t and '56' in t, t[:200])
            check(f'[{nm}] 조각: 부서질 때·복구', '부서질 때' in t and '되살리기' in t)
            check(f'[{nm}] 조각 상점 가기 버튼', pg.is_visible('#curGo') and '조각' in pg.inner_text('#curGo'))
            pg.screenshot(path=os.path.join(OUT, f'cur_frag_{nm}.png'))
            bx = pg.locator('#curModal .gbox').bounding_box()
            check(f'[{nm}] 창이 화면 안', bx and bx['x'] >= 0 and bx['x'] + bx['width'] <= w, bx)
            pg.click('[data-curk="ess"]'); pg.wait_for_timeout(200); t = body(pg)
            check(f'[{nm}] 위 칸으로 정수로 바꾸기', '보스 정수' in t and '정수 상점' in t and '3' in t)
            pg.click('[data-curk="ttk"]'); pg.wait_for_timeout(200); t = body(pg)
            check(f'[{nm}] 탑 입장권 설명', '10개 맞힐 때마다' in t and '+30' in t)
            pg.screenshot(path=os.path.join(OUT, f'cur_ttk_{nm}.png'))
            pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
            check(f'[{nm}] Esc로 닫힘', not pg.is_visible('#curModal'))
            pg.click('#gHud [data-cur="tk"]'); pg.wait_for_timeout(200); t = body(pg)
            check(f'[{nm}] 강화권 설명', '문제 맞히기' in t and '7' in t)
            pg.click('#curOk'); pg.wait_for_timeout(200)
            pg.click('#gHud [data-cur="gold"]'); pg.wait_for_timeout(200); t = body(pg)
            check(f'[{nm}] 골드 설명·개수', '1,234' in t and '검 팔기' in t)
            pg.click('#curGo'); pg.wait_for_timeout(500)
            check(f'[{nm}] 상점 가기 → 창 닫힘', not pg.is_visible('#curModal'))
        else:
            pg.click('.goldbar .gl small'); pg.wait_for_timeout(200)
            check(f'[{nm}] 원래 화면 골드 누르면 창', pg.is_visible('#curModal') and '골드' in body(pg))
            pg.click('#curOk'); pg.wait_for_timeout(200)
            pg.click('.goldbar .frg'); pg.wait_for_timeout(200)
            check(f'[{nm}] 원래 화면 조각 누르면 조각 창', '검 조각' in pg.locator('#curBody h2').inner_text())
            pg.click('#curOk'); pg.wait_for_timeout(200)
            if pg.evaluate("!document.getElementById('tabTower').hidden"):
                pg.click('#tabTower'); pg.wait_for_timeout(800)
                if pg.locator('[data-cur="med"]').count():
                    pg.locator('[data-cur="med"]').first.click(); pg.wait_for_timeout(200)
                    check(f'[{nm}] 탑 메달 누르면 메달 창', '탑 메달' in pg.locator('#curBody h2').inner_text())
                    pg.screenshot(path=os.path.join(OUT, f'cur_med_{nm}.png'))
        check(f'[{nm}] 오류 없음', not errs, errs)
        ctx.close()
    b.close()
print('통과' if ok else '실패'); sys.exit(0 if ok else 1)
