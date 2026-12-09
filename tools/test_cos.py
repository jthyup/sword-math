# 꾸미기 시험: 옷 20개 도트 그림 + 상점 꾸미기 탭(사기·입기·벗기)
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
IDS = [f'{k}_{n}' for k, L in [('hat', 'straw pirate viking knight wizard'), ('body', 'apron chain robe royal lava'), ('shoe', 'leather fur steel wing flame'), ('acc', 'scarf goggle cape halo devil')] for n in L.split()]
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
with sync_playwright() as p:
    b = browser(p); url = serve(8847)
    ctx, pg = page(b); pg.goto(url); pg.wait_for_timeout(1200)
    # 1) 도트 그림 한 장(옷 하나씩 + 다 입은 것)
    pg.evaluate("""ids=>{const cv=document.createElement('canvas');cv.width=6*130;cv.height=4*130;cv.id='sheet';
      const x=cv.getContext('2d');x.fillStyle='#3a3230';x.fillRect(0,0,cv.width,cv.height);x.imageSmoothingEnabled=false;
      ids.forEach((id,i)=>{const w={};w[id.split('_')[0]]=id;const s=smHero(w);x.drawImage(s,(i%5)*130+10,(i/5|0)*130+2,s.width*4,s.height*4)});
      [{hat:'hat_wizard',body:'body_robe',shoe:'shoe_wing',acc:'acc_halo'},{hat:'hat_knight',body:'body_lava',shoe:'shoe_flame',acc:'acc_devil'},{hat:'hat_viking',body:'body_chain',shoe:'shoe_steel',acc:'acc_cape'},{}].forEach((w,i)=>{const s=smHero(w,i%2);x.drawImage(s,5*130+10,i*130+2,s.width*4,s.height*4)});
      cv.style.cssText='position:fixed;left:0;top:0;z-index:99999';document.body.appendChild(cv)}""", IDS)
    pg.locator('#sheet').screenshot(path=os.path.join(OUT, 'cos_sheet.png'))
    assert not pg.errs, pg.errs
    print('도트 OK')
    b.close()

ok = True
def check(nm, c, x=''):
    global ok
    print(('  OK ' if c else '  XX ') + nm, x if not c else ''); ok = ok and bool(c)
with sync_playwright() as p:
    b = browser(p); url = serve(8848)
    ctx, pg = page(b); pg.goto(url); pg.wait_for_timeout(800)
    signup(pg, '김가람', '1', '1111')
    pg.evaluate("__smTest.setGold(20000)")
    pg.evaluate("document.querySelector('[data-tab=\"shop\"]').click()"); pg.wait_for_timeout(400)
    pg.click('[data-stab="cos"]'); pg.wait_for_timeout(300)
    check('꾸미기 탭에 35개(머리 모양 5·염색 6·보스 염색 4 포함)', pg.locator('#cosBox .hcard').count() == 35)
    check('미리 보기 캐릭터', pg.evaluate("document.getElementById('cosCv').width") > 16)
    pg.click('[data-cospv="hat_wizard"]'); pg.wait_for_timeout(200)
    check('미리 보기 표시', '마법사 모자' in pg.inner_text('.coshead'))
    check('2만 골드면 2.5만 모자는 부족', pg.is_disabled('[data-cospv="hat_wizard"] ~ .bt'))
    pg.click('[data-cosbuy="hat_knight"]'); pg.wait_for_timeout(100)
    check('사기는 한 번 더 물어봐요', '정말' in pg.inner_text('[data-cosbuy="hat_knight"]'))
    pg.click('[data-cosbuy="hat_knight"]'); pg.wait_for_timeout(300)
    st = pg.evaluate("__smTest.cosSt()")
    check('사면 골드 빠지고 바로 입어요', st['gold'] == 5000 and st['cos'] == ['hat_knight'] and st['wear'].get('hat') == 'hat_knight', st)
    pg.click('[data-cosbuy="shoe_leather"]'); pg.click('[data-cosbuy="shoe_leather"]'); pg.wait_for_timeout(300)
    pg.locator('#cosBox').screenshot(path=os.path.join(OUT, 'cos_shop.png'))
    pg.click('[data-cosoff="hat"]'); pg.wait_for_timeout(200)
    check('벗기', 'hat' not in pg.evaluate("__smTest.cosSt()")['wear'])
    pg.click('[data-coswear="hat_knight"]'); pg.wait_for_timeout(200)
    check('다시 입기', pg.evaluate("__smTest.cosSt()")['wear'].get('hat') == 'hat_knight')
    pg.evaluate("document.querySelector('[data-tab=\"prof\"]').click()"); pg.wait_for_timeout(600)
    check('내 프로필 미리 보기에 꾸민 캐릭터', pg.locator('.pcch').count() >= 1)
    pg.locator('.pcard').first.screenshot(path=os.path.join(OUT, 'cos_prof.png'))
    pg.evaluate("document.querySelector('[data-tab=\"rank\"]').click()"); pg.wait_for_timeout(800)
    if pg.locator('#nickIn').count():
        pg.fill('#nickIn', '기사짱'); pg.press('#nickIn', 'Enter')
    pg.wait_for_timeout(3500)
    rk = store(pg, 'sm_rank/')
    check('랭킹 공개 프로필에 입은 옷(p.c)', any((v.get('p') or {}).get('c') == 'hat_knight.shoe_leather' for v in rk.values()), [ (v.get('p') or {}).get('c') for v in rk.values()])
    pg.reload(); pg.wait_for_timeout(1500)
    login(pg, '김가람', '1111'); pg.wait_for_timeout(500)
    st = pg.evaluate("__smTest.cosSt()")
    check('다시 들어와도 입은 옷 그대로', st['wear'] == {'hat': 'hat_knight', 'shoe': 'shoe_leather'}, st)
    # 강화 화면 대장장이: 입은 옷으로 서 있고, 강화하면 뛰어올라 망치질
    pg.evaluate("__smTest.hm({tk:3,w:{L:5}})"); pg.wait_for_timeout(300); stage(pg); pg.wait_for_timeout(500)
    check('강화 화면에 대장장이 캐릭터', pg.is_visible('#smith') and pg.evaluate("document.getElementById('stage').classList.contains('hasSmith')"))
    pg.click('#hammer'); pg.wait_for_timeout(150)
    check('강화하면 점프·망치질(hit)', pg.evaluate("document.getElementById('smith').classList.contains('hit')"))
    pg.wait_for_timeout(2500)
    check('강화권 1장 썼어요', pg.evaluate("__smTest.st().tk") == 2, pg.evaluate("__smTest.st().tk"))
    check('오류 없음', not pg.errs, pg.errs)
    b.close()
print('통과' if ok else '실패'); sys.exit(0 if ok else 1)
