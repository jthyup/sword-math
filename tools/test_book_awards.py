from testlib import *
with sync_playwright() as p:
    b=browser(p)
    url=serve(18869)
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
        pg.click('.guideNav [data-bookpage="1"]')
        assert pg.locator('.bookAward').count()==12
        pg.fill('#bookFind','콤보 장인')
        assert '미획득' in pg.inner_text('#curBody')
        pg.evaluate("__smTest.hm({maxCombo:21,fragTotal:300,medals:['s1_2'],sbd:'s1_2',bslN:1,hams:['stone']})")
        pg.fill('#bookFind','칭호')
        assert pg.locator('.bookAward.earned').count()==4
        pg.screenshot(path=f'titles{w}.png')
        pg.fill('#bookFind','뱃지')
        assert pg.locator('.bookAward').count()==8
        assert pg.locator('.bookAward.earned').count()==5
        assert '사용 중' in pg.inner_text('#curBody')
        assert '1/10' in pg.inner_text('#curBody')
        pg.screenshot(path=f'medals{w}.png')
        assert pg.evaluate("document.querySelector('.curbox').scrollWidth<=document.querySelector('.curbox').clientWidth")
        pg.fill('#bookFind','보스 슬레이어')
        assert '2번 이상' in pg.inner_text('#curBody')
        pg.click('.guideSub [data-bookpage="1"]')
        assert pg.locator('.bookAward').count()==1
        pg.fill('#bookFind','금배지')
        assert '학교 1등' in pg.inner_text('#curBody')
        pg.click('#bookProfile')
        assert pg.is_visible('#myMedals')
        assert not pg.errs,pg.errs
        ctx.close()
        print(w,'OK')
    b.close()
