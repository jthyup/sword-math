# 머리 모양·염색 + 남/여를 학생 기록에 저장하는 시험
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
ok = True
def check(nm, c, x=''):
    global ok
    print(('  OK ' if c else '  XX ') + nm, x if not c else ''); ok = ok and bool(c)
with sync_playwright() as p:
    b = browser(p); url = serve(8849)
    ctx, pg = page(b); pg.goto(url); pg.wait_for_timeout(800)
    signup(pg, '김가람', '1', '1111')
    check('처음엔 남/여 기록 없음(남자로 보임)', pg.evaluate("__smTest.cosSt().sex") == '')
    pg.evaluate("__smTest.setGold(60000)")
    pg.evaluate("document.querySelector('[data-tab=\"shop\"]').click()"); pg.wait_for_timeout(400)
    pg.click('[data-stab="cos"]'); pg.wait_for_timeout(300)
    check('남자·여자 버튼', pg.locator('[data-cossex]').count() == 2)
    check('머리 그림 15개(직접 그림)', pg.evaluate("[...document.querySelectorAll('img.cohead')].filter(i=>i.src.startsWith('data:')).length") >= 15, pg.evaluate("[...document.querySelectorAll('img.cohead')].map(i=>i.src.slice(0,12))"))
    pg.click('[data-cossex="f"]'); pg.wait_for_timeout(300)
    check('여자 누르면 기록에 f', pg.evaluate("__smTest.cosSt().sex") == 'f')
    for id in ('hair_long', 'dye_pink'):
        pg.click(f'[data-cosbuy="{id}"]'); pg.click(f'[data-cosbuy="{id}"]'); pg.wait_for_timeout(300)
    st = pg.evaluate("__smTest.cosSt()")
    check('긴 생머리·분홍 머리 입음', st['wear'].get('hair') == 'hair_long' and st['wear'].get('dye') == 'dye_pink', st)
    px = pg.evaluate("""(()=>{const c=window.__hero.sheet(),x=document.createElement('canvas');x.width=c.width;x.height=c.height;const g=x.getContext('2d');g.drawImage(c,0,0);
      const d=g.getImageData(0,0,48,30).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i+3]&&d[i]>200&&d[i+1]<170&&d[i+2]>150)n++;return n})()""")
    check('캐릭터 그림 머리가 분홍', px > 30, px)
    pg.locator('#cosBox').screenshot(path=os.path.join(OUT, 'hair_shop.png'))
    pg.evaluate("localStorage.removeItem('sm-hero')")
    pg.reload(); pg.wait_for_timeout(1500)
    login(pg, '김가람', '1111'); pg.wait_for_timeout(500)
    st = pg.evaluate("__smTest.cosSt()")
    check('기기 저장을 지워도 기록에서 여자·머리 그대로', st['sex'] == 'f' and st['wear'].get('hair') == 'hair_long', st)
    check('그림도 여자', pg.evaluate("window.__hero.sex()") == 'f')
    check('오류 없음', not pg.errs, pg.errs)
    b.close()
print('통과' if ok else '실패'); sys.exit(0 if ok else 1)
