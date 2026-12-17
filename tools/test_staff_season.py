"""가상 창조주와 승인된 담임의 대장간 시즌 안내."""
from testlib import *

with sync_playwright() as p:
    b = browser(p)
    url = serve(18987)
    for owner in (True, False):
        ctx = b.new_context(viewport={'width':1909,'height':906})
        ctx.add_init_script('window.__roomOn=1;' + MOCK)
        pg = ctx.new_page()
        pg.set_default_timeout(7000)
        errors = []
        pg.on('pageerror', lambda e:errors.append(str(e)))
        pg.goto(url)
        pg.wait_for_selector('#teacherLogin')
        if not owner:
            pg.evaluate("""()=>{
              const s=JSON.parse(localStorage.__fbmock_store||'{"docs":{}}');
              s.docs['sm_teachers/g_kim@example.com']={status:'approved',school:'main',grade:3,cls:2,name:'담임',email:'kim@example.com'};
              localStorage.__fbmock_store=JSON.stringify(s);
              window.__googleEmail='kim@example.com'
            }""")
        pg.click('#teacherLogin')
        pg.wait_for_selector('#hHome')
        assert pg.is_hidden('#gHud .seasonFlag')
        pg.click('#hHome')
        flag=pg.locator('#gHud .seasonFlag')
        flag.wait_for()
        pg.wait_for_timeout(650)
        for width in (1909,1366,1024,390):
            pg.set_viewport_size({'width':width,'height':800})
            pg.wait_for_timeout(200)
            assert flag.evaluate('b=>b.getBoundingClientRect().right<=innerWidth')
            if width>=1024:
                assert pg.locator('#gHud').evaluate('e=>e.scrollWidth<=e.clientWidth+1'),(owner,width)
            flag.click()
            assert '우리 학교 순위 보상' in pg.inner_text('#seasonInfo')
            assert '시험의 탑' in pg.inner_text('#seasonInfo')
            assert not pg.locator('#seasonInfo .srResult').count()
            pg.click('#seasonClose')
        pg.set_viewport_size({'width':1366,'height':800})
        flag.click()
        pg.click('[data-season-go=season]')
        pg.wait_for_selector('[data-rtab=season][aria-pressed=true]')
        assert not errors,errors
        ctx.close()
    b.close()
    print('창조주·담임 대장간 4개 화면 크기에서 시즌 깃발과 랭킹 이동 통과')
