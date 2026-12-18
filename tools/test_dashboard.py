"""가상 학교 두 곳으로 교사 관리 홈과 기존 기능 연결 검사."""
from testlib import *

with sync_playwright() as p:
    b=browser(p)
    url=serve(18973)
    def staff(owner):
        c=b.new_context(viewport={'width':1364,'height':850})
        c.add_init_script('window.__roomOn=1;'+MOCK)
        t=c.new_page()
        t.set_default_timeout(5500)
        t.on('pageerror',lambda e:errors.append(str(e)))
        t.goto(url)
        t.wait_for_timeout(700)
        t.evaluate("""owner=>{
          window.__googleEmail=owner?'donnie05124@gmail.com':'kim@example.com'
          const s=JSON.parse(localStorage.__fbmock_store||'{"docs":{}}'),D=s.docs;
          const d=Math.floor((Date.now()+32400000)/86400000);
          D['sm_teachers/g_kim@example.com']={status:'approved',school:'main',grade:3,cls:2,name:'담임',email:'kim@example.com'};
          D['sm_teachers/g_demo@example.com']={status:'pending',school:'main',grade:3,cls:4,name:'승인 대기'};
          D['sm_schools/main']={name:'가상초등학교'};
          D['sm_schools/other']={name:'별빛초등학교'};
          for(let i=0;i<6;i++){
            const school=i===3?'other':'main',cls=i===4?4:2,k=school+'|3|'+cls;
            D['sm_students/s'+i]={school,grade:3,cls,no:i+1,name:'학생'+i,blk:i===5,last:new Date().toISOString(),
              daily:[{d,k,b:JSON.stringify([[9,'a1',10,i===0?5:8,200,0]])},
              {d,k:'old|3|2',b:'[[9,"a1",100,50,200,0]]'},
              ...[1,2,3,4,5,6,7].map(j=>({d:d-j,k,b:JSON.stringify([[8,'a2',j*2,1,0,0]])}))]}
          }
          localStorage.__fbmock_store=JSON.stringify(s)
          window.dispatchEvent(new StorageEvent('storage',{key:'__fbmock_store'}))
        }""",owner)
        t.click('#teacherLogin')
        t.wait_for_selector('#dhSummary .kpi')
        t.wait_for_timeout(1100)
        if os.environ.get('DASH_SHOT'):
            t.screenshot(path='dashboard-'+('owner' if owner else 'teacher')+'.png')
        return t
    errors=[]
    t=staff(False)
    assert not t.is_visible('[data-asub=bug]')
    assert '30문제' in t.inner_text('#dhSummary'),t.inner_text('#dhSummary')
    assert '70%' in t.inner_text('#dhSummary')
    def details(t,kind,scope='#dhSummary'):
        t.click(scope+' [data-dash='+kind+']')
        t.wait_for_selector('#dhDetail:visible')
        assert t.eval_on_selector('#dhDetail','d=>d.scrollWidth<=d.clientWidth+1 && d.getBoundingClientRect().right<=innerWidth')
        return t.inner_text('#dhDetailList')
    assert '30문제' in details(t,'solved')
    t.click('#dhDetailClose')
    names=details(t,'online')
    assert '1번 학생0' in names and '학생3' not in names and '학생5' not in names
    t.keyboard.press('Escape')
    t.click('#dhPlot [data-dash=week]')
    assert '42문제' in t.inner_text('#dhPlot')
    t.click('[data-dash=low]')
    f=t.frame_locator('iframe[title="학급 학습 리포트"]')
    f.locator('#rows [data-id]').first.wait_for()
    assert f.locator('#rows').inner_text().count('학생')==1
    f.locator('#exit').click()
    t.click('#dhQuick [data-dash=study]')
    t.wait_for_selector('#studyModal:visible')
    t.keyboard.press('Escape')
    t.click('#dhQuick [data-dash=range]')
    assert t.is_visible('#saveRange')
    t.click('[data-asub=home]')
    t.click('#dhQuick [data-dash=ls]')
    assert t.is_visible('#lsBox')
    t.click('[data-asub=home]')
    for w in [1024,820,390]:
        t.set_viewport_size({'width':w,'height':820})
        t.wait_for_timeout(280)
        if os.environ.get('DASH_SHOT'):
            t.screenshot(path='dashboard-'+str(w)+'.png')
        assert t.evaluate("document.querySelector('#dhHome').getBoundingClientRect().right<=innerWidth+1")
    t.click('#dhToggle')
    t.click('[data-asub=ros]')
    assert t.is_visible('#roster')
    print('담임 통계, 지난주, 학생 필터, 학습 측정, 범위, 우리 반 문제, 모바일 메뉴 통과')
    t=staff(True)
    assert '50문제' in t.inner_text('#dhSummary'),t.inner_text('#dhSummary')
    t.set_viewport_size({'width':390,'height':820})
    rooms=details(t,'solved')
    assert rooms.count('10문제')==2 and '30문제' in rooms and '3-4반' in rooms and '별빛초' in rooms,rooms
    assert t.locator('#dhDetailList section').count()==3
    t.click('#dhDetailClose')
    names=details(t,'online')
    assert '학생3' in names and '학생5' not in names and t.locator('#dhDetailList li').count()==5
    t.evaluate("""()=>{
      const s=JSON.parse(localStorage.__fbmock_store)
      s.docs['sm_students/s3'].last=new Date(Date.now()-360000).toISOString()
      localStorage.__fbmock_store=JSON.stringify(s)
      window.dispatchEvent(new StorageEvent('storage',{key:'__fbmock_store'}))
    }""")
    t.wait_for_function("document.querySelectorAll('#dhDetailList li').length===4")
    t.click('#dhDetailClose')
    t.set_viewport_size({'width':1364,'height':850})
    assert t.inner_text('#dhPend')=='1'
    t.click('#dhQuick [data-dash=schools]')
    assert '없어요' in details(t,'online','#dhSchools tr:has([data-dhschool=other])')
    t.click('#dhDetailClose')
    assert '학생3' not in details(t,'online','#dhSchools tr:has([data-dhschool=main])')
    t.click('#dhDetailClose')
    assert '10문제' in details(t,'solved','#dhSchools tr:has([data-dhschool=other])')
    assert t.locator('#dhDetailList section').count()==1
    t.click('#dhDetailClose')
    print('반별 풀이 수, 접속 명단, 학교 선택, 모바일 팝업 통과')
    t.click('[data-dhschool=main]')
    t.select_option('#rosGC','3-4')
    assert '학생4' in t.inner_text('#roster') and '학생3' not in t.inner_text('#roster')
    t.click('#reportTab')
    f=t.frame_locator('iframe[title="학급 학습 리포트"]')
    f.locator('#rows [data-id]').first.wait_for()
    assert f.locator('#room').input_value()=='main|3|4'
    f.locator('#exit').click()
    t.click('#studyTab')
    t.wait_for_selector('#studyModal:visible')
    assert t.input_value('#studyPick')=='main|3|4'
    t.keyboard.press('Escape')
    t.click('[data-asub=home]')
    t.click('#dhQuick [data-dash=approval]')
    assert t.is_visible('#reqBox')
    assert not errors,errors
    print('창조주 전체 통계, 학교별 학급 선택, 승인 연결 통과')
    b.close()
