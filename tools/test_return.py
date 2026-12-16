"""복귀 시 자동 갱신. 인증 유지와 시계, 버전, 화면 숨김을 로컬에서 흉내 낸다."""
from testlib import *
from pathlib import Path

url=serve(8869)
html=Path(ROOT,'index.html').read_text(encoding='utf8')
mock=MOCK.replace('name,currentUser:null',"name,currentUser:JSON.parse(sessionStorage.mockUser||'null')").replace('a.currentUser=u;', 'a.currentUser=u;sessionStorage.mockUser=JSON.stringify(u);')
with sync_playwright() as p:
    b=browser(p)
    ctx=b.new_context()
    ctx.add_init_script(mock)
    pg=ctx.new_page()
    pg.set_default_timeout(7500)
    errors=[]
    pg.on('pageerror',lambda e:errors.append(str(e)))
    newer=False
    def route(r):
        body=html.replace('let awayAt=0',"""window.blockReturn=(kind)=>{
          studyWindows=kind==='study'?[{a:Date.now(),b:Date.now()+60000}]:[];
          bossBusy=kind==='boss';writing=kind==='save'
        };
        let awayAt=0""")
        if newer: body=body.replace("const APP_VER='","const APP_VER='new-")
        r.fulfill(content_type='text/html; charset=utf-8',body=body)
    pg.route('**/index.html*',route)
    pg.goto(url)
    signup(pg,'김가람','1','1111')
    def back(seconds):
        pg.evaluate("""s=>{
            const now=Date.now;
            Object.defineProperty(document,'hidden',{configurable:true,value:true})
            Date.now=()=>now()-1000*s
            document.dispatchEvent(new Event('visibilitychange'))
            Date.now=now;delete document.hidden
            document.dispatchEvent(new Event('visibilitychange'))
        }""",seconds)
    def stays():
        pg.wait_for_timeout(1300)
        assert pg.url==before,(pg.url,errors)
    def refreshed():
        pg.wait_for_url(lambda u:u!=before and '?r=' in u)
        pg.wait_for_selector('#gate',state='hidden')
        pg.wait_for_timeout(900)
        assert not errors,errors
    before=pg.url
    back(599);stays()
    solve(pg)
    pg.evaluate("blockReturn('study')")
    back(600);stays()
    for kind in ('boss','save'):
        pg.evaluate("k=>blockReturn(k)",kind)
        pg.wait_for_timeout(1100);stays()
    pg.evaluate("blockReturn('')")
    refreshed()
    assert any(d.get('rq') for d in store(pg,'sm_students/').values())
    print('10분 기준, 측정·전투·저장 중 보류, 로그인 및 풀이 기록 유지 통과')
    before=pg.url
    ctx.set_offline(True)
    back(700);stays()
    ctx.set_offline(False);refreshed()
    print('오프라인 대기 및 재연결 통과')
    before=pg.url
    pg.evaluate("""()=>{
        const now=Date.now
        Date.now=()=>now()+605000
        window.dispatchEvent(new Event('focus'))
        Date.now=now
    }""")
    refreshed()
    print('화면 숨김 신호 없는 절전 후 복귀 통과')
    before=pg.url
    newer=True
    back(3);refreshed()
    print('짧게 떠난 동안 새 버전이 나오면 갱신 통과')
    b.close()
