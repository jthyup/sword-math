"""실제 서버 없이 같은 브라우저의 반별·전체 새로고침 시험."""
from testlib import *

url=serve(18861)
mock=MOCK.replace('name,currentUser:null',"name,currentUser:JSON.parse(sessionStorage.mockUser||'null')").replace('a.currentUser=u;', 'a.currentUser=u;sessionStorage.mockUser=JSON.stringify(u);')
with sync_playwright() as p:
    b=browser(p)
    ctx=b.new_context()
    ctx.add_init_script(mock+"\nif(window===top)sessionStorage.loads=1+Number(sessionStorage.loads||0)")
    errors=[]
    def new():
        t=ctx.new_page()
        t.on('pageerror',lambda e:errors.append(str(e)))
        t.set_default_timeout(9000)
        t.goto(url)
        t.wait_for_timeout(700)
        return t
    def staff(email):
        t=new()
        t.evaluate('email=>window.__googleEmail=email',email)
        t.click('#teacherLogin')
        t.wait_for_selector('#dhSummary .kpi')
        t.click('[data-asub=ros]')
        return t
    def send(t,button,yes=True):
        t.once('dialog',lambda d:d.accept() if yes else d.dismiss())
        t.click(button)
        if yes:t.wait_for_function("document.querySelector('#reloadReport').innerText.includes('보냈어요')")
    def loads(t):
        return t.evaluate('Number(sessionStorage.loads)')
    def refreshed(t,expected):
        # 게임이 주소에서 r을 바로 지우므로 학생 탭마다 실제 문서 로드 횟수를 센다.
        t.wait_for_function("n=>Number(sessionStorage.loads)===n",arg=expected)
        t.wait_for_selector('#gate',state='hidden')
        t.wait_for_timeout(750)
    a=new()
    signup(a,'가람','1','1111')
    a.evaluate("""()=>{
      const s=JSON.parse(localStorage.__fbmock_store)
      s.docs['sm_teachers/g_kim@example.com']={status:'approved',school:'main',grade:3,cls:2,name:'담임',email:'kim@example.com'}
      s.docs['sm_settings/c3_2']={signup:true,bsSeen:true,units:['a1']}
      s.docs['sm_settings/class']={ranking:true,towerOff:true}
      localStorage.__fbmock_store=JSON.stringify(s)
    }""")
    c=new()
    signup(c,'나래','2','2222',cls='4')
    t=staff('kim@example.com')
    assert t.is_hidden('#reloadAll')
    send(t,'#reloadClass',False)
    assert 'reloadId' not in store(t,'sm_settings/')['sm_settings/c3_2']
    solve(a)
    def measure(active):
        t.evaluate("""active=>{
          const s=JSON.parse(localStorage.__fbmock_store),now=Date.now()
          s.docs['sm_settings/c3_2'].study=active?[{a:now-2000,b:now+60000}]:[]
          localStorage.__fbmock_store=JSON.stringify(s)
        }""",active)
    measure(True)
    send(t,'#reloadClass')
    a.wait_for_selector('#reloadNotice:visible')
    a.wait_for_timeout(3600)
    assert loads(a)==1
    measure(False)
    refreshed(a,2)
    assert loads(c)==loads(t)==1
    assert any(s.get('rq') for s in store(t,'sm_students/').values())
    assert store(t,'sm_settings/')['sm_settings/c3_2']['units']==['a1']
    print('담임 반만 갱신, 취소, 풀이·반 설정 보존 통과')
    owner=staff('donnie05124@gmail.com')
    owner.select_option('#rosGC','3-4')
    send(owner,'#reloadClass')
    refreshed(c,2)
    assert loads(a)==2
    send(owner,'#reloadAll')
    refreshed(a,3)
    refreshed(c,3)
    assert store(owner,'sm_settings/')['sm_settings/class']['towerOff']
    a.wait_for_timeout(3700)
    assert loads(a)==loads(c)==3 and loads(t)==loads(owner)==1
    assert not errors,errors
    print('창조주 선택 반·전체 갱신, 교사 제외, 반복 방지 통과')
    b.close()
