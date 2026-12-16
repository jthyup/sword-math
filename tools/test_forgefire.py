"""강화 불꽃 구매와 대기·타격·연속 강화, 일반 및 저사양 모드."""
from testlib import *
import os
with sync_playwright() as p:
    b=browser(p)
    url=serve(8879)
    for lite in ['off','on']:
        ctx=b.new_context(viewport={'width':1366,'height':768})
        ctx.add_init_script("window.__roomOn=1;localStorage.setItem('sm-lite','"+lite+"');"+MOCK)
        pg=ctx.new_page()
        pg.set_default_timeout(6000)
        errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(url)
        pg.wait_for_timeout(750)
        signup(pg,'김가람','1','1111')
        pg.evaluate("__smTest.setGold(7000);__smTest.tk();setTab('shop')")
        pg.wait_for_timeout(400)
        pg.evaluate("""document.querySelector('[data-stab="cos"]').click()""")
        for _ in range(2):pg.click('[data-cosbuy="fx_blue"]')
        assert pg.evaluate("__smTest.cosSt().wear.fx")=='fx_blue'
        pg.keyboard.press('Escape')
        pg.evaluate("setTab('forge')")
        pg.wait_for_timeout(400)
        stage(pg)
        pg.wait_for_timeout(400)
        assert pg.locator('#bladeFire i').count()==(6 if lite=='on' else 10)
        area=pg.locator('.swordbox').bounding_box()
        for fx in ['blue','green','purple','rainbow']:
            if fx!='blue':
                pg.evaluate("fx=>__smTest.hm({cos:['fx_'+fx],wear:{fx:'fx_'+fx}})",fx)
            pg.wait_for_timeout(200)
            assert pg.is_visible('#bladeFire')
            if os.getenv('FIRE_SHOT'):
                pg.screenshot(path='fire-'+lite+'-'+fx+'.png',clip=area)
            for _ in range(3):
                pg.evaluate("__smTest.hm({w:{L:0},tk:10})")
                pg.click('#hammer')
                pg.wait_for_selector('#sparks span',state='attached')
                pg.wait_for_timeout(200)
                if pg.evaluate("document.getElementById('sparks').style.getPropertyValue('--burn')==='1500ms'"):break
                pg.wait_for_selector('#sparks span',state='detached')
            assert pg.evaluate("getComputedStyle(document.querySelector('#sparks span')).animationDuration")== '1.5s'
            if os.getenv('FIRE_SHOT') and fx=='blue':pg.screenshot(path='fire-'+lite+'-hit.png',clip=area)
            pg.wait_for_selector('#sparks span',state='detached',timeout=2000)
        pg.evaluate('__smTest.hm({wear:{}})')
        assert pg.is_hidden('#bladeFire')
        assert not errs,errs
        print(lite,'불꽃 4종·자동 장착·지속 시간·해제 통과',flush=True)
        ctx.close()
    b.close()
