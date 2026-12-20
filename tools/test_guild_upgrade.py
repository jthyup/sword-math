from pathlib import Path
from testlib import *
import subprocess
root=Path(ROOT)
base=serve(18973).replace('/index.html','')
url=base+'/sword-math/index.html'
old=subprocess.check_output(['git','show','924f524:index.html']).decode('utf8')
new=(root/'index.html').read_text(encoding='utf8')
with sync_playwright() as p:
 b=browser(p)
 ctx=b.new_context(viewport={'width':1366,'height':768})
 ctx.add_init_script("window.__roomOn=1;if(location.protocol==='http:'){localStorage.setItem('sm-room','on');localStorage.setItem('sm-lite','on')}"+MOCK)
 errors=[]
 def init(t,src):
  t.set_default_timeout(8000)
  t.on('pageerror',lambda e:errors.append(str(e)))
  t.on('response',lambda r:errors.append(r.url) if r.status>=400 and r.url.startswith(base) else None)
  t.route(base+'/sword-math/**',lambda r:r.continue_(url=r.request.url.replace('/sword-math/','/')))
  t.route(url,lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=src.replace('const twFree=()=>','const twFree=()=>false&&').replace('const APP_VER=', 'window.audit=code=>eval(code);const APP_VER=',1)))
  t.goto(url);t.wait_for_timeout(950)
 t=ctx.new_page();init(t,old)
 signup(t,'별이','1','1234')
 def ev(x,tab=t):return tab.evaluate('code=>audit(code)',x)
 ev('S.best=243;S.w={L:243};S.inv=[{L:150},{L:150}];S.highWard=1;S.tw.tkc=9;S.tw.tk=19;S.tw.uk=1;S.tutDone=true;S.tk=50;save()')
 t.wait_for_timeout(3500)
 t.goto('about:blank');init(t,new)
 if t.is_visible('#liName'):login(t,'별이','1234')
 print('upgrade',ev('[APP_VER,S.best,S.w.L,S.highWard,TW().tk,TW().credit,gNext(244)[0],gBlock(209),LITE]'))
 assert ev('[S.best,S.w.L,S.highWard,TW().tk,TW().credit,gNext(244)[0],gBlock(209)]')==[243,243,1,20,2,250,True]
 t.set_viewport_size({'width':360,'height':680})
 def act(a):t.click('[data-gact="'+a+'"]')
 t.click('#roomMenu');t.click('[data-gm="guild"]');act('guideEnd');act('page2')
 for i in range(10):
  if i:act('guide'+str(i))
  assert ev('$("guild").scrollWidth<=$("guild").clientWidth+1')
 act('guideEnd');act('trip4');act('pick0');act('pick1')
 assert not t.locator('[data-gact="kit"]').count()
 act('send');t.wait_for_timeout(500)
 print('trip',ev('gData().trip'))
 act('answer');t.wait_for_timeout(500);solve(t)
 assert ev('gData().trip.done')==1
 ev('gData().trip.day--;gData().trip.done=60;gData().bits=2;save()')
 t.wait_for_timeout(3200)
 t2=ctx.new_page();init(t2,new)
 if t2.is_visible('#liName'):login(t2,'별이','1234')
 print('tab2',ev('[!!me,gData().trip,gData().bits]',t2))
 ev('gOpen(2)',t2);ev('gOpen(2)')
 act('claim');t.wait_for_timeout(3800)
 print('sync',ev('[gData().asc,gData().bits,gData().trip,$("guild").open]',t2))
 assert ev('gData().asc&&gData().bits===0&&!gData().trip&&!$("guild").open',t2)
 ev('gOpen(2);gDo("claim")',t2);assert ev('gData().asc&&gData().bits===0',t2)
 t.close()
 ev('gDo("close");S.w.L=209;S.inv=[{L:180}];S.tk=5;S.highWard=1;S.ham="";render()',t2)
 assert ev('hitOnce().then(v=>v===null&&S.tk===5&&gData().asc)',t2)
 ev('gClear();gData().passed=[210];suOdds=()=>({up:0,keep:0,boom:100,bonus:0})',t2)
 assert ev('hitOnce().then(v=>[v,S.w.L,S.highWard,gData().asc])',t2)==['ward',208,1,False]
 t2.wait_for_timeout(3600)
 t2.reload();t2.wait_for_timeout(1100)
 if t2.is_visible('#liName'):login(t2,'별이','1234')
 print('after use',ev('[S.w.L,S.highWard,gData().asc,gData().passed]',t2))
 assert ev('[S.w.L,S.highWard,gData().asc,gData().passed]',t2)==[208,1,False,[210]]
 print('errors',errors);assert not errors
 b.close()
