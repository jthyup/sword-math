from testlib import *

with sync_playwright() as p:
    b=browser(p)
    ctx,pg=page(b)
    pg.set_default_timeout(6000)
    pg.goto(serve(18923))
    pg.wait_for_timeout(800)
    signup(pg,'부적시험','1','1111')
    def state():
        return pg.evaluate('__smTest.ticketState()')
    def fragments():
        pg.evaluate("setTab('shop');document.querySelector('[data-stab=frag]').click()")
    def boss():
        pg.evaluate("setTab('boss')")
        pg.wait_for_timeout(500)
        if pg.is_visible('#bhOk'): pg.click('#bhOk')
    pg.evaluate('__smTest.hm({frag:240,ess:24,tk:20,ward:0,highWard:1})')
    fragments()
    for i in [1,2]:
        pg.click('[data-fx=ward]')
        assert state()['ward']==i
    boss()
    pg.click('[data-essbuy=wd]')
    assert state()['ward']==3 and pg.is_disabled('[data-essbuy=wd]')
    assert pg.evaluate('__smTest.cosSt().ess')==16
    fragments()
    assert pg.is_disabled('[data-fx=ward]')
    assert pg.evaluate('__smTest.hm().frag')==120
    pg.evaluate("setTab('forge')")
    pg.wait_for_timeout(3200)
    pg.reload()
    pg.wait_for_timeout(900)
    if pg.is_visible('#liName'): login(pg,'부적시험','1111')
    pg.wait_for_timeout(1200)
    assert state()['ward']==3,state()
    print('두 상점 합산 한도 및 재접속 확인')
    for lv,remain,high in [(149,2,1),(150,2,0),(149,1,0),(148,0,0)]:
        pg.evaluate('lv=>__smTest.hm({w:{L:lv}})',lv)
        pg.evaluate("""()=>{const old=Math.random;Math.random=()=>.99999;
            document.getElementById('hammer').click();Math.random=old}""")
        pg.wait_for_timeout(2400)
        s=state()
        assert (s['L'],s['ward'],s['high'])==(lv-1,remain,high),s
    fragments()
    for i in range(2): pg.click('[data-fx=ward]')
    assert state()['ward']==2
    pg.evaluate('__smTest.hm({ward:5,frag:100})')
    assert pg.is_disabled('[data-fx=ward]')
    boss()
    assert pg.is_disabled('[data-essbuy=wd]') and state()['ward']==5
    pg.evaluate("setTab('forge')")
    for lv in (199,200):
        pg.evaluate('lv=>__smTest.hm({w:{L:lv},tk:5,ward:1,highWard:1,tipBoom:true})',lv)
        if lv==200:
            assert '+200부터는 부적이 작동하지 않아요' in pg.inner_text('#pity')
        pg.evaluate("""()=>{const old=Math.random;Math.random=()=>.99999;
            document.getElementById('hammer').click();Math.random=old}""")
        pg.wait_for_timeout(2600)
        s=state()
        assert (s['L'],s['ward'],s['high'])==((198,1,0) if lv==199 else (0,1,1)),s
    print('+199 파괴 보호, +200 파괴 시 두 부적 보존 확인')
    assert not pg.errs,pg.errs[:2]
    print('일반·고강 분리, 1개씩 사용, 재구매, 기존 초과분 보존 확인')
    b.close()
