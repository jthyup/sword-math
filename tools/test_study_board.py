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
      docs['sm_students/s1'].wear={hat:'hat_wizard',body:'body_lava',dye:'dye_gold',acc:'acc_cape'}
      docs['sm_students/s1'].sex='f'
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
    tv.on('pageerror',lambda e:pg.errs.append(str(e)))
    assert not tv.is_visible('#battle')
    pg.select_option('#studyModeTV','dragon')
    tv.wait_for_function("data.dragon && data.image && document.querySelector('#hp').innerText==='18 / 40'",timeout=7000)
    assert tv.evaluate("data.correct===67 && !JSON.stringify(data).includes('학생1')")
    assert tv.evaluate("data.history[0].correct===23 && data.history.length===1")
    assert 'Lv. 1' in tv.inner_text('#past')
    assert tv.evaluate("[0,9,10,29,30,59,60,99,100].map(cleared)")==[0,0,1,1,2,2,3,3,4]
    assert tv.evaluate("[0,29,30,59,60,99,100,130,160,200].map(damage)")==[0,29,35,64,75,114,135,170,210,270]
    tv.click('#sound')
    tv.evaluate("""()=>{window.effects=[];new MutationObserver(()=>effects.push(document.querySelector('#skill').textContent)).observe(document.querySelector('#skill'),{childList:true})}""")
    tv.wait_for_timeout(1200)
    tv.screenshot(path=os.path.join(os.environ.get('TEMP',HERE),'raid.png'))
    pg.click('#studyClose')
    pg.click('#suFab')
    pg.wait_for_selector('#suEnd',timeout=4000)
    pg.wait_for_timeout(1500)
    assert tv.inner_text('#count')=='92개'
    assert pg.is_hidden('#studyTop')
    pg.evaluate("""()=>{
      const st=JSON.parse(localStorage.__fbmock_store)
      const a=st.docs['sm_students/s1']
      a.lessons[0].v+='+5+6+7'
      localStorage.__fbmock_store=JSON.stringify(st)
      window.dispatchEvent(new StorageEvent('storage',{key:'__fbmock_store'}))
    }""")
    tv.wait_for_function("data.correct===70",timeout=5000)
    tv.wait_for_function("document.querySelector('#hp').innerText==='15 / 40'",timeout=5000)
    assert tv.evaluate("effects.includes('화염 참격')")
    tv.evaluate("channel.close();last=0;attempt=Date.now();tick()")
    tv.click('#retry')
    tv.wait_for_function("document.querySelector('#count').innerText==='95개' && document.querySelector('#retry').innerText.includes('연결됨')",timeout=2500)
    pg.click('#suEnd')
    pg.click('#studyTop')
    assert len(ctx.pages)==2
    print('테스트 모드 중 실시간 집계와 TV 창 재연결 통과')
    tv.reload()
    tv.wait_for_function("document.querySelector('#hp').innerText==='15 / 40'",timeout=5000)
    pg.evaluate("""()=>{
      const st=JSON.parse(localStorage.__fbmock_store)
      st.docs['sm_students/s1'].lessons[0].v+=Array.from({length:31},(_,i)=>'+'+(i+8).toString(36)).join('')
      localStorage.__fbmock_store=JSON.stringify(st)
      window.dispatchEvent(new StorageEvent('storage',{key:'__fbmock_store'}))
    }""")
    tv.wait_for_function("document.querySelector('#hp').innerText==='14 / 50'",timeout=24000)
    assert tv.inner_text('#won')=='4마리'
    assert tv.inner_text('#right')=='101개'
    assert '1 / 30' in tv.inner_text('#chargeText')
    pg.evaluate("""()=>{
      const st=JSON.parse(localStorage.__fbmock_store),docs=st.docs,list=docs['sm_settings/c3_2'].study
      for(const n of [2,3,4,5,6,7]){
        const a=list[0].a-n*86400000
        list.push({a,b:a+600000,units:[n===6?'a1':'a3']})
        docs['sm_students/s1'].lessons.push({k:'c3_2',a,v:Array.from({length:n*50},(_,i)=>'+'+(i+1).toString(36)).join('')})
      }
      localStorage.__fbmock_store=JSON.stringify(st)
      window.dispatchEvent(new StorageEvent('storage',{key:'__fbmock_store'}))
    }""")
    tv.wait_for_function("data.history.length===3",timeout=5000)
    assert tv.evaluate("data.history.map(x=>x.correct)")==[23,100,150]
    assert 'Lv. 6' in tv.inner_text('#target') and '59개' in tv.inner_text('#target')
    tv.set_viewport_size({'width':1280,'height':720})
    assert tv.evaluate("document.documentElement.scrollHeight<=innerHeight+1")
    tv.screenshot(path=os.path.join(os.environ.get('TEMP',HERE),'raid-history.png'))
    tv.evaluate("data.until=Date.now()-1;tick()")
    assert tv.is_visible('#result')
    pg.evaluate("""()=>{
      const st=JSON.parse(localStorage.__fbmock_store)
      st.docs['sm_settings/c3_2'].study[0].b=Date.now()
      localStorage.__fbmock_store=JSON.stringify(st)
      window.dispatchEvent(new StorageEvent('storage',{key:'__fbmock_store'}))
    }""")
    tv.wait_for_function("data.ended && !document.querySelector('#result').hidden",timeout=5000)
    assert '+3단계' in tv.inner_text('#comparison') and '+78개' in tv.inner_text('#comparison')
    assert '+35점' in tv.inner_text('#comparison')
    assert tv.evaluate("document.documentElement.scrollHeight<=innerHeight+1")
    tv.screenshot(path=os.path.join(os.environ.get('TEMP',HERE),'raid-comparison.png'))
    tv.reload()
    tv.wait_for_selector('#result:visible',timeout=5000)
    assert '+30%p' in tv.inner_text('#comparison')
    tv.evaluate("raidRecords({...data,correct:17,count:46,accuracy:37},true)")
    assert '같음' in tv.inner_text('#comparison') and '−6개' in tv.inner_text('#comparison')
    tv.evaluate("raidRecords({...data,history:[],correct:0,count:0,accuracy:0},true)")
    assert '첫 도전' in tv.inner_text('#resultTitle') and 'NaN' not in tv.inner_text('#result')
    print('최근 3회, 목표, 종료 비교, 재연결, 첫 도전 통과')
    pg.select_option('#studyModeTV','stats')
    tv.wait_for_selector('#battle',state='hidden',timeout=4000)
    assert tv.is_hidden('#records')
    tv.wait_for_selector('#growth:visible')
    assert tv.evaluate("data.history.map(h=>h.correct)")==[23,100,150,200,250,350]
    assert tv.locator('#bars div').count()==5
    assert '분당 정답' in tv.inner_text('#comparison') and '토벌' not in tv.inner_text('#comparison')
    assert '학생1' not in tv.inner_text('body')
    assert tv.evaluate("document.documentElement.scrollHeight<=innerHeight+1")
    tv.evaluate("raidRecords({...data,history:[{correct:1,count:2,seconds:30}],correct:9,count:10,accuracy:90,start:0,until:60000},true)")
    assert '최고 기록' in tv.inner_text('#praise') and '+7개' in tv.inner_text('#comparison')
    tv.evaluate("raidRecords({...data,prep:true},false)")
    assert tv.is_hidden('#growth')
    tv.evaluate("""()=>{
      channel.onmessage=null;
      const base={...data,dragon:true,ended:false,until:Date.now()+60000,start:Date.now()-30000,correct:29,hits:[]};
      receive({data:base});
      receive({data:{...base,correct:30,hits:[{i:0,skill:0}]}});
    }""")
    tv.wait_for_function("document.querySelector('#hp').innerText==='25 / 30'",timeout=9000)
    assert tv.inner_text('#won')=='2마리'
    tv.evaluate("raid({...data,start:data.start-1,hits:[]})")
    assert tv.inner_text('#hp')=='25 / 30'
    print('협동 필살기 잔여 피해 이월과 재접속 체력 일치 통과')
    pg.reload()
    tv.evaluate("last=0;attempt=Date.now();tick()")
    pg.evaluate("window.__googleEmail='kim@example.com'")
    pg.click('#teacherLogin')
    tv.wait_for_function("document.querySelector('#count').innerText==='126개'",timeout=8000)
    assert len(ctx.pages)==2
    print('같은 교사 창 새로고침 후 자동 복구 통과')
    print('용 토벌전 착장 전송, 정답 반영, 재접속, 기본 통계 전환 통과')
    assert not pg.errs,pg.errs
    print('25명 한 화면, 3연속 오답, 이전 기록 비교, TV 최신 기록 유지 통과')
    b.close()
