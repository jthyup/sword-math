from testlib import *

with sync_playwright() as p:
    b=browser(p)
    ctx,pg=page(b)
    pg.set_default_timeout(6000)
    pg.goto(serve(18975))
    pg.wait_for_timeout(900)
    signup(pg,'골드교환','1','1111')
    def shop():
        pg.evaluate("setTab('shop');document.querySelector('[data-stab=frag]').click()")
    def check(gold,frag,left):
        s=pg.evaluate('__smTest.hm()')
        assert (s['gold'],s['frag'])==(gold,frag),s
        assert f'{left}/3회 남음' in pg.inner_text('#fragBox'),pg.inner_text('#fragBox')
        assert buy.is_disabled()==(gold<5000 or not left)
    buy=pg.locator('[data-goldtrade]')
    pg.evaluate('__smTest.hm({gold:4999,frag:0,fragTotal:90})')
    shop()
    check(4999,0,3)
    pg.evaluate('__smTest.hm({gold:20000})')
    for i in range(1,4):
        buy.click()
        check(20000-5000*i,10*i,3-i)
    assert '조각 수집가 I ✓' in pg.inner_text('#fragBox'),pg.inner_text('#fragBox')
    pg.evaluate("setTab('forge')")
    pg.wait_for_timeout(3400)
    pg.reload()
    pg.wait_for_timeout(1000)
    if pg.is_visible('#liName'): login(pg,'골드교환','1111')
    pg.wait_for_timeout(1200)
    shop()
    check(5000,30,0)
    pg.click('[data-fx=gold]')
    check(5300,20,0)
    pg.evaluate("""()=>{
      const D=Date,day=Math.floor((D.now()+9*3600000)/86400000);
      window.Date=class extends D{constructor(...a){super(...(a.length?a:[(day+1)*86400000-9*3600000]))}};
    }""")
    shop()
    check(5300,20,3)
    buy.click()
    check(300,30,2)
    assert not pg.errs,pg.errs
    print('골드 부족, 교환 3회, 업적, 재접속, 역교환, 한국 자정 초기화 통과')
    b.close()
