from testlib import *
with sync_playwright() as p:
    b=browser(p)
    url=serve(18895)
    for w,h in [(1024,768),(844,390),(390,844)]:
        ctx=b.new_context(viewport={'width':w,'height':h})
        ctx.add_init_script('window.__roomOn=1;'+MOCK)
        pg=ctx.new_page()
        pg.errs=[]
        pg.on('pageerror',lambda e: pg.errs.append(str(e)))
        pg.set_default_timeout(5000)
        pg.goto(url)
        pg.wait_for_timeout(1100)
        assert not pg.errs,pg.errs
        if pg.is_visible('#rotNo'): pg.click('#rotNo')
        signup(pg,'김백과','1','1111')
        pg.evaluate("__smTest.hm({ess:7,frag:25,scroll:2})")
        pg.wait_for_timeout(1000)
        if pg.is_visible('#rotNo'): pg.click('#rotNo')
        pg.click('#roomMenu')
        pg.click('[data-gm=items]')
        pg.click('#btSkip')
        for i in [3,4,5,6,7,1,8]:
            pg.click(('.guideSub' if i==8 else '.guideNav')+f' [data-bookpage="{i}"]')
            assert not pg.errs,pg.errs
            assert pg.evaluate("document.querySelector('.curbox').scrollWidth<=document.querySelector('.curbox').clientWidth"),(w,i)
            if i==4:
                pg.select_option('#guideSelect','209')
                assert '+209' in pg.inner_text('#guideStats')
            if i==5:
                assert pg.locator('.guideTry').count()>=69
                pg.click('[data-filterbook="세트"]')
                assert pg.locator('.guideTry').count()==5
            if i==6:
                pg.click('[data-filterbook="각성 시련"]')
                assert pg.locator('.guideCard').count()==6
            if i==8: assert pg.locator('.guideCard').count()==2
        pg.click('.guideNav [data-bookpage="4"]')
        pg.click('[data-guide=codex]')
        assert pg.is_hidden('#curModal') and not pg.errs,pg.errs
        print(w,'OK')
        ctx.close()
    ctx,pg=page(b)
    pg.set_default_timeout(6000)
    pg.goto(url)
    pg.wait_for_timeout(1100)
    signup(pg,'조각검사','1','1111')
    for count in [60,260]:
        pg.evaluate("n=>__smTest.hm({frag:n,fragTotal:n,ess:5})",count)
        pg.evaluate("setTab('boss')")
        pg.wait_for_timeout(700)
        if pg.is_visible('#bhOk'): pg.click('#bhOk')
        pg.click('[data-essbuy=fr]')
        pg.evaluate("setTab('shop');document.querySelector('[data-stab=frag]').click()")
        assert pg.locator('.fcard.ach.done').count()==(1 if count==60 else 2),pg.locator('.fcard.ach').all_inner_texts()
    assert not pg.errs,pg.errs
    print('조각 업적 지급 OK')
    pg.evaluate("__smTest.hm({fragTotal:300,bgs:[],soulFx:false})")
    pg.wait_for_timeout(4000)
    pg.reload()
    pg.wait_for_timeout(1500)
    if pg.is_visible('#liName'): login(pg,'조각검사','1111')
    pg.wait_for_timeout(1300)
    pg.evaluate("setTab('shop');document.querySelector('[data-stab=frag]').click()")
    assert pg.locator('.fcard.ach.done').count()==2,(pg.errs,pg.locator('.fcard.ach').all_inner_texts())
    print('재접속 시 업적 복구 OK')
    b.close()
