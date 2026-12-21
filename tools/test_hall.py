"""학교별 명예의 전당. 실제 서버를 쓰지 않고 한국 시간 시즌 경계를 넘긴다."""
from testlib import *
from datetime import datetime

with sync_playwright() as p:
    b=browser(p)
    ctx=b.new_context(viewport={'width':1120,'height':900})
    ctx.add_init_script('window.__roomOn=1;'+MOCK)
    pg=ctx.new_page()
    pg.set_default_timeout(6500)
    errors=[]
    pg.on('pageerror',lambda e:errors.append(str(e)))
    def day(d):
        pg.clock.set_fixed_time(datetime.fromisoformat(d+'T10:00:00+09:00'))
    def reload_student():
        pg.reload()
        pg.wait_for_timeout(900)
        if pg.is_visible('#liName'): login(pg,'가람','1111')
        pg.wait_for_timeout(1900)
    def hall():
        pg.evaluate("setTab('rank')")
        pg.click('[data-rtab=hall]')
        pg.wait_for_timeout(500)
        return pg.inner_text('#rankBody')
    def record():
        return next(iter(store(pg,'sm_students/').values()))
    day('2026-12-20')
    pg.goto(serve(18953))
    pg.wait_for_timeout(900)
    signup(pg,'가람','1','1111')
    pg.evaluate("__smTest.hm({nick:'빛나',best:90,w:{L:90},sk:'s1',sn:117,tk:7,cos:['hat_straw'],wear:{hat:'hat_straw'}})")
    pg.wait_for_timeout(3300)
    assert '12월 21일' in hall()
    pg.evaluate("setTab('forge')")
    pg.evaluate("""()=>{
      const st=JSON.parse(localStorage.__fbmock_store);
      const names=['달빛','나무','참새','솔방울','소금','하늘','햇살','초록','보라','별밤','바람'];
      names.forEach((nick,i)=>st.docs['sm_rank/z'+i]={school:'main',nick,sn_s1:100-i*3,sn_s2:i<2?180:0,p:{L:30+i,c:'f.hat_wizard'}});
      st.docs['sm_rank/teacher']={nick:'선생님',school:'main',t:true,sn_s1:900};
      st.docs['sm_rank/other']={nick:'타학교',school:'other',sn_s1:500};
      localStorage.__fbmock_store=JSON.stringify(st);
    }""")
    day('2026-12-21')
    reload_student()
    text=hall()
    print(text[:240],errors[:2])
    assert '빛나' in text and '117문제' in text and '타학교' not in text and '선생님' not in text
    assert '별밤' not in text and pg.locator('.hallStar').count()==3 and pg.locator('.hallRow').count()==7
    assert pg.evaluate('__smTest.cosSt().tk')==17
    pg.evaluate('__smTest.season()')
    assert pg.evaluate('__smTest.cosSt().tk')==17
    pg.locator('.hall').screenshot(path=os.path.join(os.environ['TEMP'],'hall-check.png'))
    pg.evaluate("setTab('forge');__smTest.hm({nick:'새별명',w:{L:5},sn:150,wear:{}})")
    pg.wait_for_timeout(3400)
    day('2027-01-04')
    reload_student()
    assert '새별명' in hall()
    assert pg.locator('.hallStar.h1').count()==2 and pg.locator('.hallStar.h3').count()==1
    pg.click('[data-hall="1"]')
    assert '빛나' in pg.inner_text('.hall') and '대표 검 +90' in pg.inner_text('.hall')
    assert '새별명' not in pg.inner_text('.hall')
    assert pg.evaluate('__smTest.cosSt().tk')==23
    pg.click('.hallStar.h1 .pcname')
    assert pg.inner_text('.pcnm')=='새별명' and '시즌 1 · 학교 1등 · 당시 별명 빛나' in pg.inner_text('.pcrk')
    assert not pg.locator('.pcwho').count() and '가람' not in pg.inner_text('#pcBody')
    pg.click('#pcClose')
    pg.locator('.hallRow .pcname').first.click()
    assert pg.inner_text('.pcnm')=='참새' and '학교 4등' in pg.inner_text('.pcrk')
    pg.click('#pcClose')
    pg.set_viewport_size({'width':390,'height':844})
    assert pg.locator('.hall').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    pg.set_viewport_size({'width':1120,'height':900})
    pg.evaluate("setTab('forge');setTab('prof')")
    pg.click('[data-pf=medal][data-v=s1_1]')
    pg.evaluate("setTab('forge')")
    pg.wait_for_timeout(3300)
    assert '시즌 1 1등' in pg.inner_text('#roomTtl')
    assert set(record()['medals'])=={'s1_1','s2_3'}
    assert record()['sbd']=='s2_3'
    reload_student()
    assert '시즌 1 1등' in pg.inner_text('#roomTtl')
    # 시즌 2 내내 접속하지 않은 경우. 시즌 1 배지를 복원하되 당시 강화권은 다시 주지 않는다.
    pg.evaluate("__smTest.hm({sbd:'',medals:[],srw:'',tk:7})")
    pg.evaluate('__smTest.season()')
    pg.wait_for_timeout(3300)
    assert set(record()['medals'])=={'s1_1','s2_3'}
    assert pg.evaluate('__smTest.cosSt().tk')==13
    pg.evaluate("setTab('prof')")
    pg.click('[data-pf=medal][data-v=off]')
    pg.evaluate("setTab('forge')")
    pg.wait_for_timeout(600)
    assert pg.is_hidden('#roomTtl')
    assert not errors,errors[:3]
    print('시즌 1~3 전환, 학교 분리, 동점, 교사 제외, 보상, 배지 보관·대표 배지, 재접속 통과')
    data=pg.evaluate('JSON.parse(localStorage.__fbmock_store).docs')
    data['sm_teachers/g_kim@example.com']=dict(status='approved',school='main',grade=3,cls=2,name='담임',email='kim@example.com')
    ctx,pg=page(b)
    pg.set_default_timeout(7000)
    day('2027-01-04')
    pg.goto('http://127.0.0.1:18953/index.html')
    pg.wait_for_selector('#teacherLogin')
    pg.evaluate('docs=>{localStorage.__fbmock_store=JSON.stringify({docs});window.__googleEmail="kim@example.com"}',data)
    pg.click('#teacherLogin')
    pg.wait_for_timeout(1800)
    hall()
    pg.click('.hallStar.h3 .pcname')
    assert '가람' in pg.inner_text('.pcwho') and '3-2-1' in pg.inner_text('.pcwho')
    pg.click('#pcClose')
    pg.locator('.hallStar.h1 .pcname').first.click()
    assert '다른 반' in pg.inner_text('.pcwho') and not pg.errs,pg.errs
    print('명예의 전당 프로필 및 담임 권한 통과')
    b.close()
