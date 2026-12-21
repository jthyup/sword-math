"""슈퍼 패널의 학생용·교사용 튜토리얼 다시 보기. 가상 계정과 브라우저 저장소만 사용."""
from testlib import *
from pathlib import Path

def flags(t):
    return t.evaluate("""JSON.stringify(Object.entries(localStorage).filter(([k])=>
        k.includes('guide-')||k.startsWith('sm-teach-')||k.startsWith('sm-bosshelp:')).sort())""")

def replay(t, key):
    t.click('[data-su-guide="'+key+'"]')
    assert t.is_hidden('#suPanel')

def returned(t):
    t.wait_for_selector('#suGuides[open] summary')
    assert t.evaluate('__smTest.su().test')
    assert not t.locator('dialog[open]').count()

with sync_playwright() as p:
    b=browser(p)
    url=serve(18998)
    for owner in [True,False]:
        ctx,t=page(b,1280 if owner else 375,820)
        t.set_default_timeout(6500)
        t.goto(url); t.wait_for_timeout(800)
        assert not t.locator('#suGuides').count()
        if owner:
            admin(t)
        else:
            t.evaluate("""()=>{const email='teacher@example.com',o=JSON.parse(localStorage.__fbmock_store||'{"docs":{},"users":{}}');
              o.docs['sm_teachers/g_'+email]={status:'approved',school:'main',grade:3,cls:2,name:'담임',email};
              localStorage.__fbmock_store=JSON.stringify(o);window.__googleEmail=email}""")
            t.reload();t.wait_for_timeout(750)
            t.evaluate("window.__googleEmail='teacher@example.com'")
            t.click('#teacherLogin')
        t.wait_for_selector('#suFab');t.wait_for_timeout(1000)
        t.click('#suFab');t.click('#suGuides summary')
        assert t.locator('[data-su-guide]').count()==14
        assert t.evaluate("document.getElementById('suPanel').scrollWidth<=document.getElementById('suPanel').clientWidth+1")
        if '--shots' in sys.argv:
            t.locator('#suPanel').screenshot(path=str(Path(HERE).parents[1]/('replay-pc.png' if owner else 'replay-phone.png')))
        seen=flags(t)
        before=t.evaluate("JSON.stringify(__smTest.st())")
        replay(t,'book')
        t.click('#btNext')
        assert '보스 조각' in t.inner_text('#btExample')
        t.click('#btSkip')
        returned(t)
        for key,n in [('intro',17),('news1',4)]:
            replay(t,key)
            for j in range(n):
                assert t.inner_text('#tutStep').endswith(f'{j+1} / {n}')
                t.click('#tutNext')
            returned(t)
            replay(t,key);t.click('#tutSkip');returned(t)
            print(key,'OK')
        for key in ['btModal','twUnlock','bhModal']:
            replay(t,key)
            t.click('dialog.suTip button')
            returned(t)
        for i in range(5):
            key='guild'+str(i)
            replay(t,key)
            count=int(t.inner_text('#guild h2').split('/')[-1])
            if i==2: assert count==10
            for j in range(1,count):
                t.click(f'[data-gact="guide{j}"]')
            t.click('[data-gact="guideEnd"]');returned(t)
            replay(t,key); t.keyboard.press('Escape');returned(t)
            print(key,count,'OK')
        for key in ['study','staff','report']:
            replay(t,key)
            count=int(t.inner_text('#guideStep').split('/')[-1])
            for j in range(count): t.click('#guideNext')
            returned(t)
            replay(t,key);t.click('#guideSkip');returned(t)
            print(key,'OK')
        assert seen==flags(t)
        assert before==t.evaluate("JSON.stringify(__smTest.st())")
        t.click('#suEnd')
        assert not t.evaluate('__smTest.su().test')
        assert not t.errs,t.errs
        print('owner' if owner else 'teacher','PASS')
        ctx.close()
    b.close()
