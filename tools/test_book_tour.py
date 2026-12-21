from testlib import *
with sync_playwright() as p:
    b=browser(p)
    url=serve(18868)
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
        pg.evaluate("document.querySelector('[data-cur=frag]').click()")
        assert pg.is_visible('#curModal') and pg.is_hidden('#bookTour')
        pg.click('#bookClose')
        pg.click('#roomMenu')
        pg.click('[data-gm=items]')
        assert pg.is_visible('#bookTour'),pg.errs
        assert pg.is_disabled('#btBack')
        pg.click('#btNext')
        assert '보스 조각' in pg.inner_text('#btExample')
        pg.click('#btBack')
        for i in range(4):
            assert str(i+1)+' / 4' in pg.inner_text('#btCount')
            assert pg.evaluate("document.querySelector('#bookTour').scrollWidth<=document.querySelector('#bookTour').clientWidth")
            if '--shots' in __import__('sys').argv and i==1: pg.screenshot(path=f'tour{w}.png')
            pg.click('#btNext')
        assert pg.is_hidden('#bookTour') and pg.is_visible('#curModal')
        pg.click('#bookClose')
        pg.click('#roomMenu')
        pg.click('[data-gm=items]')
        assert pg.is_hidden('#bookTour')
        pg.fill('#bookFind','보스 조각')
        pg.click('#bookHelp')
        assert '1 / 4' in pg.inner_text('#btCount')
        pg.keyboard.press('Escape')
        assert pg.is_hidden('#bookTour') and pg.is_visible('#curModal')
        assert pg.input_value('#bookFind')=='보스 조각'
        assert not pg.errs,pg.errs
        print(w,'OK')
        ctx.close()
    b.close()
