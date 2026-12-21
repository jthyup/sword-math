from testlib import *
with sync_playwright() as p:
    b=browser(p)
    url=serve(18865)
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
        assert '2번 이상' in pg.inner_text('#curBody')
        assert pg.locator('.guideCard').count()>=12
        pg.click('[data-bookpage="0"]')
        assert pg.inner_text('#curBody b')=='7'
        assert pg.locator('[data-curk]').count()==14
        pg.screenshot(path=f'book{w}.png')
        assert pg.evaluate("document.querySelector('.curbox').scrollWidth<=document.querySelector('.curbox').clientWidth")
        pg.fill('#bookFind','보스 조각')
        assert pg.locator('[data-curk]').count()==2
        pg.click('[data-curk=frag]')
        assert '20개' in pg.inner_text('#curBody') and pg.inner_text('#curBody b')=='25'
        pg.fill('#bookFind','없는아이템')
        assert pg.is_hidden('#curGo')
        pg.click('#bookReset')
        pg.fill('#bookFind','파괴방지부적')
        assert pg.locator('[data-curk]').count()==3
        pg.click('[data-curk=highWard]')
        assert '200장' in pg.inner_text('#curBody')
        pg.click('#curGo')
        assert pg.is_visible('#ticketBox')
        assert not pg.errs,pg.errs
        print(w,'OK')
        ctx.close()
    b.close()
