"""학습 측정. 브라우저 탭끼리 공유하는 가짜 서버로만 시험."""
from testlib import *
import os, zipfile, xml.etree.ElementTree as ET

with sync_playwright() as p:
    b=browser(p)
    url=serve(8897)
    ctx,stu=page(b)
    errors=stu.errs
    def new():
        pg=ctx.new_page()
        pg.set_default_timeout(6500)
        pg.on('pageerror',lambda e: errors.append(str(e)))
        pg.goto(url)
        pg.wait_for_timeout(700)
        return pg
    def teacher():
        pg=new()
        pg.evaluate("window.__googleEmail='kim@example.com'")
        pg.click('#teacherLogin')
        pg.wait_for_timeout(1850)
        pg.click('#studyTop')
        pg.wait_for_selector('#studyPrepare:enabled:visible,#studyEnd:enabled:visible')
        return pg
    stu.goto(url)
    stu.wait_for_timeout(800)
    signup(stu,'김가람','1','1111')
    assert not stu.is_visible('#studyTop')
    solve(stu)
    stu.evaluate("""()=>{
        const s=JSON.parse(localStorage.__fbmock_store)
        s.docs['sm_teachers/g_kim@example.com']={status:'approved',school:'main',grade:3,cls:2,name:'담임',email:'kim@example.com'}
        s.docs['sm_settings/c3_2']={signup:true,bsSeen:true,units:['a1']}
        s.docs['sm_students/s2']={school:'main',grade:3,cls:2,no:2,name:'이하늘'}
        s.docs['sm_students/s3']={school:'other',grade:3,cls:2,no:3,name:'다른학교'}
        localStorage.__fbmock_store=JSON.stringify(s)
    }""")
    t=teacher()
    assert not t.is_visible('#studyPick')
    assert t.input_value('#studyLen')=='60분'
    t.click('#studyPrepare')
    stu.wait_for_selector('#studyWait:visible')
    t.click('#studyCancel')
    stu.wait_for_selector('#studyWait',state='hidden')
    t.click('#studyPrepare')
    stu.wait_for_selector('#studyWait:visible')
    assert '측정 준비 중' in stu.inner_text('#studyWaitTitle')
    assert '나눗셈' in stu.inner_text('#studyWaitUnits') if t.is_checked('#studyCustom') else stu.inner_text('#studyWaitUnits')
    if os.getenv('STUDY_SHOT'): stu.screenshot(path='study-ready.png')
    t.click('#studyBegin')
    for n in (3,2,1):
        stu.wait_for_function(f"document.querySelector('#studyCount').textContent=='{n}'")
    stu.wait_for_selector('#studyWait',state='hidden')
    t.wait_for_selector('#studyEnd:visible')
    doc=store(t,'sm_settings/c3_2')['sm_settings/c3_2']
    assert doc['units']==['a1'] and set(doc['study'][0])=={'a','b','guided'}
    assert doc['study'][0]['b']-doc['study'][0]['a']==3600000
    t.close()
    stu.wait_for_timeout(300)
    for i in range(11): solve(stu)
    assert '11 COMBO!' in stu.inner_text('#studyCombo')
    if stu.evaluate('__smTest.choices()'):
        stu.evaluate("""()=>[...document.querySelectorAll('[data-ch]')].find(b=>b.offsetParent&&
        String(__smTest.choices()[+b.dataset.ch])!==String(__smTest.ans())).click()""")
    else:
        stu.fill('#ans','999999')
        stu.press('#ans','Enter')
    stu.wait_for_selector('#exModal:visible',timeout=2500)
    assert '0 COMBO!' in stu.inner_text('#studyCombo')
    stu.wait_for_timeout(3200)
    t=teacher()
    t.on('dialog',lambda d:d.accept())
    t.wait_for_function("document.querySelector('#studyReport').textContent.includes('총 12문제')")
    print(t.inner_text('#studyReport'),errors,flush=True)
    assert '다른학교' not in t.inner_text('#studyReport')
    assert '참여 1/2명' in t.inner_text('#studyReport')
    assert '92%' in t.inner_text('#studyReport')
    assert t.locator('#studyBoard #grid button').count()==2
    with t.context.expect_page() as popup:
        t.click('#studyTV')
    tv=popup.value
    tv.wait_for_function("document.getElementById('count').innerText==='12개'",timeout=5000)
    assert tv.inner_text('#accuracy')=='92%' and tv.evaluate('!window.opener')
    t.locator('#studyBoard #grid button').first.click()
    assert '지도 참고' in t.inner_text('#studyBoard #personal')
    assert '12 정답' in t.inner_text('#studyBoard #personal') or ' / ' in t.inner_text('#studyBoard #personal')
    assert '김가람' not in tv.inner_text('body')
    t.click('#studyBoard #detail button')
    t.click('#studyReplay')
    t.click('#guideSkip')
    t.click('#studyBoard #filters button:last-child')
    assert '어려워한 유형' in t.inner_text('#studyBoard #report')
    t.click('#studyBoard #filters button:first-child')
    print('학생 카드·지도 의견·학급 분석·TV 집계와 개인 정보 분리 통과')
    for width,height in [(1152,740),(390,780),(844,390)]:
        t.set_viewport_size({'width':width,'height':height})
        t.wait_for_timeout(180)
        assert t.evaluate("document.querySelector('#studyModal .gbox').scrollWidth<=document.querySelector('#studyModal .gbox').clientWidth+1")
        if os.getenv('STUDY_SHOT'):
            t.screenshot(path=f'study-{width}.png')
    t.set_viewport_size({'width':1152,'height':740})
    t.click('#studyEnd')
    t.wait_for_selector('#studyPrepare:visible')
    tv.wait_for_function("document.getElementById('time').innerText==='측정 종료'",timeout=4000)
    stu.click('#exlOk')
    solve(stu)
    t.select_option('#studyLen','10분')
    assert t.is_checked('#studyDefault')
    t.check('#studyCustom')
    assert t.is_disabled('#studyPrepare')
    t.select_option('#studySem','3-1')
    t.click('#studyAll')
    assert t.locator('#studyUnits input:checked').count()==6
    t.click('#studyClear')
    t.check('#studyUnits input[value=a3]')
    t.select_option('#studySem','1-1')
    t.check('#studyUnits input[value=c1]')
    assert '2개 선택' in t.inner_text('#studySelected')
    if os.getenv('STUDY_SHOT'):
        t.screenshot(path='study-scope.png')
    stu.evaluate("__smTest.hm({jail:{u:'a1',n:2,ok:1},units:['a1']})")
    t.click('#studyPrepare')
    stu.wait_for_selector('#studyWait:visible')
    assert '측정 준비 중' in stu.inner_text('#studyWaitTitle')
    assert '나눗셈' in stu.inner_text('#studyWaitUnits') if t.is_checked('#studyCustom') else stu.inner_text('#studyWaitUnits')
    if os.getenv('STUDY_SHOT'): stu.screenshot(path='study-ready.png')
    t.click('#studyBegin')
    for n in (3,2,1):
        stu.wait_for_function(f"document.querySelector('#studyCount').textContent=='{n}'")
    stu.wait_for_selector('#studyWait',state='hidden')
    t.wait_for_selector('#studyEnd:visible')
    stu.wait_for_function("['a3','c1'].includes(__smTest.jail().cur)",timeout=4000)
    tv.wait_for_function("document.getElementById('time').innerText.includes(':')",timeout=4000)
    assert set(stu.evaluate('Array.from({length:100},()=>__smTest.gq()[2])'))=={'a3','c1'}
    assert not stu.evaluate('__smTest.jail().cj')
    assert '나눗셈' in t.inner_text('#studyReport')
    assert '총 0문제' in t.inner_text('#studyReport')
    solve(stu)
    t.wait_for_function("document.querySelector('#studyReport').textContent.includes('총 1문제')")
    t.click('#studyEnd')
    stu.wait_for_function("__smTest.jail().cur==='a1'&&__smTest.jail().cj",timeout=4000)
    assert stu.evaluate('__smTest.jail().jail.ok')==1
    assert '나눗셈' in t.inner_text('#studyReport')
    t.select_option('#studyPast',index=1)
    assert tv.inner_text('#count')=='1개'
    assert '총 12문제' in t.inner_text('#studyReport')
    with t.expect_download() as dl: t.click('#studyXls')
    with zipfile.ZipFile(dl.value.path()) as z:
        assert not z.testzip()
        for f in z.namelist(): ET.fromstring(z.read(f))
        text=z.read('xl/worksheets/sheet1.xml').decode()
        assert '김가람' in text and '총 12문제' in text and '다른학교' not in text
    stu.evaluate('__smTest.hm({jail:null})')
    stu.evaluate("document.querySelector('#tabGame').click()")
    t.check('#studyCustom')
    t.select_option('#studySem','3-1')
    t.check('#studyUnits input[value=a4]')
    stu.evaluate("""()=>{
        const c=document.getElementById('roomCv').getContext('2d'), draw=c.drawImage
        window.roomDraws=0
        c.drawImage=function(...args){window.roomDraws++;return draw.apply(this,args)}
    }""")
    stu.wait_for_function('window.roomDraws>0')
    t.click('#studyPrepare')
    stu.wait_for_selector('#studyWait:visible')
    stu.wait_for_timeout(200)
    draws=stu.evaluate('window.roomDraws')
    stu.wait_for_timeout(500)
    assert stu.evaluate('window.roomDraws')==draws
    t.click('#studyCancel')
    stu.wait_for_function(f'window.roomDraws>{draws}')
    print('측정 준비 중 대장간 그리기 중단 및 취소 후 재개 통과')
    t.click('#studyPrepare')
    stu.wait_for_selector('#studyWait:visible')
    assert '측정 준비 중' in stu.inner_text('#studyWaitTitle')
    t.click('#studyBegin')
    t.wait_for_selector('#studyEnd:visible')
    stu.wait_for_function("__smTest.jail().cur==='a4'",timeout=4000)
    stu.wait_for_selector('#qClose:visible')
    assert set(stu.evaluate('Array.from({length:30},()=>__smTest.gq()[2])'))=={'a4'}
    for pg in (t,stu):
        pg.evaluate("()=>{const now=Date.now;Date.now=()=>now()+601000}")
    t.wait_for_selector('#studyPrepare:visible')
    stu.wait_for_function("__smTest.jail().cur==='a1'",timeout=4000)
    assert store(t,'sm_settings/c3_2')['sm_settings/c3_2']['units']==['a1']
    print('단원 직접 선택·특훈 보존·중간/자동 종료 후 복귀 통과')
    owner=new()
    admin(owner)
    owner.click('#studyTop')
    assert owner.locator('#studyPick option').count()==2
    owner.select_option('#studyPick','other|3|2')
    owner.wait_for_function("document.querySelector('#studyPrepare').disabled===false")
    assert '김가람' not in owner.inner_text('#studyReport')
    assert not errors,errors
    print('학습 측정·창 닫기·중간 종료·지난 기록·엑셀·시간 종료·학교 분리 통과')
    b.close()
