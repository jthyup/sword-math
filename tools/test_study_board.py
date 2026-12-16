"""가상 학급으로 현황판·이전 기록·학생 정보 분리 확인."""
from testlib import *
with sync_playwright() as p:
    b=browser(p)
    ctx,pg=page(b,1366,768)
    pg.goto(serve(8878))
    pg.wait_for_timeout(800)
    pg.evaluate("""()=>{
      const now=Date.now(),a=now-100000,b=a+1200000,prev=a-86400000
      const docs={'sm_teachers/g_kim@example.com':{status:'approved',school:'main',grade:3,cls:2,name:'담임',email:'kim@example.com'},
        'sm_settings/c3_2':{study:[{a,b,units:['a3']},{a:prev,b:b-86400000,units:['a3']}]}}
      for(let i=1;i<=25;i++)docs['sm_students/s'+i]={school:'main',grade:3,cls:2,no:i,name:'학생'+i,
        lessons:i>23?[]:[{k:'c3_2',a,v:i===1?'+1-2-3-4':'+1+2+3-4',meta:'1:a3:c32;2:a3:c32;3:a3:c32;4:a3:c32;'},
        {k:'c3_2',a:prev,v:'+1-2'}]}
      localStorage.__fbmock_store=JSON.stringify({docs,users:{}})
      window.dispatchEvent(new StorageEvent('storage',{key:'__fbmock_store'}))
      window.__googleEmail='kim@example.com'
    }""")
    pg.click('#teacherLogin')
    pg.wait_for_timeout(1800)
    pg.click('#studyTop')
    grid=pg.locator('#studyBoard #grid')
    grid.wait_for()
    assert grid.locator('button').count()==25
    pg.screenshot(path=os.path.join(os.environ.get('TEMP',HERE),'study-board-25.png'))
    assert grid.evaluate("e=>e.getBoundingClientRect().bottom<=innerHeight"),grid.bounding_box()
    assert pg.evaluate("document.querySelector('#studyEnd').getBoundingClientRect().right<document.querySelector('#studyClose').getBoundingClientRect().left")
    with ctx.expect_page() as popup: pg.click('#studyTV')
    tv=popup.value
    tv.wait_for_function("document.getElementById('count').innerText==='92개'",timeout=6000)
    pg.click('#studyBoard #filters button:nth-child(2)')
    assert grid.locator('button:visible').count()==1
    grid.locator('button:visible').click()
    assert '-25%p' in pg.inner_text('#studyBoard #personal')
    assert '나눗셈' in pg.inner_text('#studyBoard #personal')
    pg.screenshot(path=os.path.join(os.environ.get('TEMP',HERE),'study-person.png'))
    tv.screenshot(path=os.path.join(os.environ.get('TEMP',HERE),'study-tv.png'))
    pg.click('#studyBoard #detail button')
    pg.click('#studyReplay')
    pg.screenshot(path=os.path.join(os.environ.get('TEMP',HERE),'study-guide.png'))
    pg.click('#guideSkip')
    pg.select_option('#studyPast',index=1)
    assert '총 46문제' in pg.inner_text('#studyReport')
    assert '시간 기록 없음' in grid.inner_text()
    assert tv.inner_text('#count')=='92개'
    assert '학생1' not in tv.inner_text('body')
    assert not pg.errs,pg.errs
    print('25명 한 화면, 3연속 오답, 이전 기록 비교, TV 최신 기록 유지 통과')
    b.close()
