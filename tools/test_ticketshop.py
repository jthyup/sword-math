from testlib import *

with sync_playwright() as p:
    b=browser(p)
    ctx=b.new_context(viewport={'width':1280,'height':800})
    ctx.add_init_script('window.__roomOn=1;'+MOCK)
    pg=ctx.new_page()
    errors=[]
    pg.on('pageerror',lambda e: errors.append(str(e)))
    pg.on('dialog',lambda d:d.accept())
    pg.set_default_timeout(5000)
    pg.goto(serve(18892))
    pg.wait_for_timeout(800)
    signup(pg,'김가람','1','1111')
    pg.wait_for_timeout(1200)
    def state():
        return pg.evaluate('__smTest.ticketState()')
    def shop():
        pg.evaluate("setTab('shop');document.querySelector('[data-stab=cos]').click()")
        pg.click('[data-merchant=ticket]')
    for spot in ('shop','s_cos'):
        pg.evaluate('id=>__smTest.warp(id)',spot)
        pg.wait_for_timeout(500)
        pg.locator('#roomGo[data-spot="'+spot+'"]').click(force=True)
        if spot=='shop': pg.wait_for_function("__smTest.room().scene==='shop'")
    pg.click('[data-merchant=ticket]')
    assert pg.is_visible('#ticketCv')
    print('상점 주인 진입 통과')
    assert not pg.locator('[data-buytk]').count()
    pg.click('[data-trytk=pet_shinryong]')
    assert 'pet_shinryong' not in pg.evaluate('__smTest.cosSt().cos')
    pg.evaluate('__smTest.hm({tk:3210,ward:1})')
    shop()
    for item in ['highWard','aura_stars','acc_phoenix','acc_galaxy','pet_shinryong']:
        pg.click('[data-buytk='+item+']')
        pg.wait_for_timeout(250)
        assert not pg.locator('[data-buytk='+item+']').count()
    assert state()['tk']==10 and state()['high']==1,state()
    assert pg.evaluate('__smTest.cosSt().wear.acc')=='acc_galaxy'
    pg.wait_for_timeout(500)
    pg.locator('#ticketBox').screenshot(path=os.path.join(os.environ['TEMP'],'ticket-shop-check.png'))
    for width,height in [(844,390),(390,844)]:
        pg.set_viewport_size({'width':width,'height':height})
        pg.wait_for_timeout(500)
        assert pg.evaluate("()=>{const el=document.querySelector('#ticketBox');return el.scrollWidth<=el.clientWidth+1}")
    pg.set_viewport_size({'width':1280,'height':800})
    pg.click('#ticketBox [data-coswear=acc_phoenix]')
    pg.wait_for_timeout(3000)
    pg.reload()
    pg.wait_for_timeout(900)
    if pg.is_visible('#liName'): login(pg,'김가람','1111')
    pg.wait_for_timeout(1500)
    assert state()['tk']==10 and state()['high']==1,state()
    assert pg.evaluate('__smTest.cosSt().wear.acc')=='acc_phoenix'
    print('가격·미리보기·중복 구매 방지·날개 교체·재접속 저장 통과')
    stage(pg)
    for lv,high,ward in [(149,1,0),(150,0,1)]:
        pg.evaluate('lv=>__smTest.hm({w:{L:lv},ward:1})',lv)
        pg.evaluate("""()=>{const old=Math.random;Math.random=()=>0.99999;
            document.getElementById('hammer').click();Math.random=old}""")
        pg.wait_for_timeout(2500)
        s=state()
        assert (s['L'],s['high'],s['ward'])==(lv-1,high,ward),s
    assert not errors,errors[:3]
    print('149강 일반 부적 / 150강 고강 부적 분리·소모·1단계 하락 통과')
    b.close()
