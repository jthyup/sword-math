"""교사 새 기능, 길잡이, 로그인 설명서. --export 시 설명서 JPG 갱신."""
from testlib import *
from pathlib import Path

with sync_playwright() as p:
    b=browser(p)
    u=serve(18996)
    ctx,t=page(b,1364,850)
    t.set_default_timeout(5000)
    t.goto(u)
    t.wait_for_timeout(850)
    assert not t.locator('#teacherHelper').count(),t.errs
    t.click('#gate #mnOpen')
    for role in ['student','teacher']:
        t.click('[data-mn='+role+']')
        assert t.locator('#mnPaper section').count()==9
        t.fill('#mnSearch','비밀번호')
        assert 0<t.locator('#mnPaper section').count()<9
        t.fill('#mnSearch','')
        assert t.locator('#mnSearch').bounding_box()['height']<=50
        assert t.locator('#mnView').bounding_box()['height']>350
        assert role in t.get_attribute('#mnDl','href')
        assert t.is_visible('#mnPrint') == (role == 'student')
        if role == 'student':
            assert t.request.get(t.eval_on_selector('#mnPrint','a=>a.href')).body().startswith(b'%PDF-')
        if '--export' in sys.argv:
            t.wait_for_timeout(350)
            t.screenshot(path='tmp/manual-'+role+'.png')
            out=b.new_page(viewport={'width':800,'height':900},device_scale_factor=2)
            out.set_content('<base href="'+u+'">'+t.evaluate("Array.from(document.querySelectorAll('style')).map(e=>e.outerHTML).join('')")+
                            '<body style="margin:0;padding:0">'+t.eval_on_selector('#mnPaper','e=>e.outerHTML'))
            out.evaluate('document.fonts.ready')
            out.wait_for_timeout(400)
            out.locator('#mnPaper').screenshot(path=str(Path(ROOT)/'img/manual'/('manual-'+role+'.jpg')),quality=93)
            out.close()
    t.set_viewport_size({'width':390,'height':820})
    assert t.locator('#mnView').bounding_box()['height']>250
    assert t.eval_on_selector('#mnPaper','e=>e.scrollWidth<=e.clientWidth+1')
    t.click('#mnClose')
    t.set_viewport_size({'width':1364,'height':850})
    t.evaluate("""()=>{
      const s=JSON.parse(localStorage.__fbmock_store||'{"docs":{}}')
      s.docs['sm_teachers/g_kim@example.com']={status:'approved',school:'main',grade:3,cls:2,name:'담임',email:'kim@example.com'}
      s.docs['sm_students/one']={name:'예시',school:'main',grade:3,cls:2,no:1}
      localStorage.__fbmock_store=JSON.stringify(s)
      window.__noNews=false;window.__googleEmail='kim@example.com'
    }""")
    t.click('#teacherLogin')
    t.wait_for_selector('#teachGuide[open]')
    for title in ['관리 홈','마법사','오류 신고']:
        assert title in t.inner_text('#guideTitle'),t.inner_text('#guideTitle')
        t.click('#guideNext')
    t.wait_for_selector('#teacherHelper #ask')
    def ask(q):
        t.fill('#teacherHelper #ask',q)
        t.press('#teacherHelper #ask','Enter')
    def jump():
        t.locator('#teacherHelper #thread .primary').last.click()
    ask('측정 어디 있어?')
    t.wait_for_timeout(350)
    if '--export' in sys.argv:t.screenshot(path='tmp/teacher-chat.png')
    jump()
    t.wait_for_selector('#studyModal:visible')
    t.click('#teacherHelper #wizard')
    ask('학습 리포트')
    jump()
    t.wait_for_selector('iframe[title="학급 학습 리포트"]')
    t.click('#teacherHelper #wizard')
    ask('비번 까먹음')
    jump()
    t.wait_for_selector('#roster:visible')
    t.click('#teacherHelper #wizard')
    ask('오류 신고')
    assert '창조주 전용' in t.locator('#thread').inner_text()
    t.click('#teacherHelper #fold')
    t.click('[data-asub=home]')
    t.click('#staffReplay')
    t.click('#guideSkip')
    t.wait_for_function("Object.keys(localStorage).some(k=>k.startsWith('sm-teach-admin-1-'))")
    t.click('[data-tab=forge]')
    t.wait_for_selector('#teacherHelper',state='hidden')
    assert not t.errs,t.errs
    print('설명서 검색, 교사 안내 3단계, 길잡이 대화와 이동, 권한 구분 통과')
    b.close()
