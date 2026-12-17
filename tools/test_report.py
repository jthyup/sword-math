"""학교·학급 분리와 기간별 학습 리포트. 가상 서버 전용."""
from testlib import *
import json

with sync_playwright() as p:
    b=browser(p)
    url=serve(18964)
    ctx,stu=page(b)
    stu.goto(url)
    stu.wait_for_timeout(800)
    signup(stu,'김가람','1','1111')
    assert not stu.is_visible('#reportTop')
    solve(stu)
    stu.wait_for_function("""()=>Object.entries(JSON.parse(localStorage.__fbmock_store).docs)
      .some(([k,v])=>k.startsWith('sm_students/')&&v.daily?.length)""",timeout=16000)
    day=next(iter(store(stu,'sm_students/').values()))['daily'][0]
    assert day['k']=='main|3|2' and json.loads(day['b'])[0][2:4]==[1,1]
    stu.evaluate("""d=>{
      const s=JSON.parse(localStorage.__fbmock_store)
      s.docs['sm_teachers/g_kim@example.com']={status:'approved',school:'main',grade:3,cls:2,name:'담임',email:'kim@example.com'}
      const row={school:'main',grade:3,cls:2,no:7,name:'이하늘',daily:[
        {d,k:'main|3|2',b:'[[9,"a1",10,5,600,2]]'},
        {d:d-1,k:'main|3|2',b:'[[10,"a1",12,9,900,0]]'},
        {d,k:'main|3|3',b:'[[9,"a1",100,50,600,0]]'}]}
      s.docs['sm_students/s2']=row
      s.docs['sm_students/s3']={...row,school:'other',name:'다른학교'}
      s.docs['sm_students/s4']={...row,cls:3,name:'다른반'}
      localStorage.__fbmock_store=JSON.stringify(s)
    }""",day['d'])
    t=ctx.new_page()
    t.on('pageerror',lambda e: print('ERROR',e))
    t.set_default_timeout(6500)
    t.goto(url)
    t.wait_for_timeout(800)
    t.evaluate('window.__noNews=false')
    t.evaluate("window.__googleEmail='kim@example.com'")
    t.click('#teacherLogin')
    t.wait_for_selector('#teachGuide[open]')
    if '교사 새 기능' in t.inner_text('#guideStep'):
        t.click('#guideSkip')
        t.wait_for_function("Object.keys(localStorage).some(k=>k.startsWith('sm-teach-admin-1-'))")
        t.reload()
        t.wait_for_timeout(800)
        t.evaluate("window.__noNews=false;window.__googleEmail='kim@example.com'")
        t.click('#teacherLogin')
        t.wait_for_selector('#teachGuide[open]')
    assert '학습 리포트' in t.inner_text('#guideStep')
    t.click('#guideNext')
    t.click('#guideBack')
    t.click('#guideNext')
    t.click('#guideNext')
    assert t.inner_text('#guideNext')=='학습 리포트 열기'
    t.click('#guideNext')
    f=t.frame_locator('iframe[title="학급 학습 리포트"]')
    def click(s): f.locator(s).click()
    def total(): return f.locator('#metrics .value').nth(1).inner_text().split()[0]
    click('[data-range="0"]')
    assert total()=='11',total()
    t.wait_for_function("Object.keys(localStorage).some(k=>k.startsWith('sm-teach-report-1-')&&localStorage[k]==='1')")
    click('#replay')
    t.click('#guideNext')
    t.click('#guideNext')
    assert t.inner_text('#guideNext')=='학습 리포트로 돌아가기'
    t.click('#guideNext')
    assert total()=='11'
    assert f.locator('#rows tr').count()==2
    click('#rows [data-id="1"]')
    assert '7번 이하늘' in f.locator('#modal').inner_text() and '2회' in f.locator('#modal').inner_text()
    click('#modal button:first-of-type >> nth=0')
    click('[data-range="1"]')
    assert total()=='12'
    click('[data-range="5"]')
    click('#apply')
    click('#exclude')
    click('.choice input[value="1"]')
    click('#save')
    assert total()=='0'
    click('[data-range="0"]')
    assert total()=='1'
    with t.expect_download() as download:
        click('#csv')
    csv=download.value.path().read_text(encoding='utf-8-sig')
    assert '김가람' in csv and '이하늘' not in csv
    click('#exit')
    assert not t.locator('iframe[title="학급 학습 리포트"]').count()
    assert not stu.errs,stu.errs
    print('학습 리포트 저장·반 분리·기간·개인·제외·CSV 통과')
    b.close()
