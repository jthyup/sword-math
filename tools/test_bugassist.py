"""자동 안내, 학생 확인, 창조주 일별 보고서. 가상 데이터만 사용."""
from testlib import *

with sync_playwright() as p:
    b=browser(p)
    url=serve(18974)
    docs={}
    for i,(category,text,answer,action) in enumerate([
        ('forge','부적잇는데터짐','파멸의 망치','send'),
        ('etc','푸른 불꽃을 샀는데 안떠요','장착하지','ok'),
        ('boss','8개 모았는데 없어요','',None),
        ('tower','시험의 탑에 못 들어가요','최고 기록','ok'),
        ('boss','공격권 사라짐','환급됐는지','send'),
        ('etc','강화권 상점 어디 있어요','메뉴','ok'),
        ('forge','검 조각 적게 들어왔어요','',None),
    ]):
        ctx,t=page(b,1200,900)
        t.set_default_timeout(5000)
        t.goto(url)
        t.wait_for_timeout(700)
        signup(t,'가상학생'+str(i),'1','1111')
        t.evaluate("__smTest.hm({cos:['fx_blue'],wear:{}})")
        t.click('#bugOpen')
        t.click('[data-bugcat='+category+']')
        t.fill('#bugTx',text)
        t.click('#bugSend')
        if action:
            t.wait_for_selector('#bugHelp[open]')
            assert answer in t.inner_text('#bugAdvice'),t.inner_text('#bugAdvice')
            assert not store(t,'sm_bug/')
            if i==0:
                t.click('#bugHelp [value=cancel]')
                assert not store(t,'sm_bug/')
                t.click('#bugSend')
            t.click('#bugHelp [value='+action+']')
        t.wait_for_selector('#bugModal',state='hidden')
        rows=store(t,'sm_bug/')
        assert len(rows)==1
        row=next(iter(rows.values()))
        assert ('assist' in row)==bool(action)
        assert row['st']==('done' if action=='ok' else 'new')
        assert not t.errs,t.errs
        docs.update(rows)
        ctx.close()
    print('학생 자동 안내, 취소, 해결·미해결, 모호한 신고 전달 통과')
    ctx,t=page(b)
    t.set_default_timeout(5000)
    t.goto(url)
    t.wait_for_timeout(700)
    t.evaluate("""docs=>{
        const s=JSON.parse(localStorage.__fbmock_store||'{"docs":{}}')
        Object.assign(s.docs,docs)
        localStorage.__fbmock_store=JSON.stringify(s)
    }""",docs)
    admin(t)
    t.wait_for_selector('#dhDigest button')
    assert '접수 7건' in t.inner_text('#dhDigest'),t.inner_text('#dhDigest')
    t.click('#dhDigest button')
    report=t.inner_text('#bugTotals')
    for line in ['자동 안내 5건','학생 해결 3건','직접 확인 필요 4건','바로 전달 2건']:
        assert line in report,report
    assert '가상학생' not in report
    assert t.locator('#bugBox .apit.new').count()==4
    t.select_option('#bugDay',index=1)
    assert '접수 0건' in t.inner_text('#bugTotals')
    assert not t.errs,t.errs
    print('창조주 보고서, 날짜, 처리 대기 목록 통과')
    b.close()
