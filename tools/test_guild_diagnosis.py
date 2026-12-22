# v1.20.4 각성 시련 조건표·승리 후 강화 바로가기·선생님 학생 상세 돌파 진단 (가짜 학생만 사용)
# python -X utf8 tools/test_guild_diagnosis.py
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()/'tools'))
from testlib import *
url=serve(18961)
html=Path('index.html').read_text(encoding='utf8')
assert html.count('gInit();')==1
html=html.replace('const twFree=()=>','const twFree=()=>false&&').replace('gInit();','gInit();window.qa95=code=>eval(code);',1)
RND='const _r=Math.random;try{Math.random=()=>0;while(gBattle)gStep(gBattle)}finally{Math.random=_r}'
SNAP='JSON.stringify([S.w,S.inv,S.tk,S.gold,S.frag,S.ess,TW().tk,TW().med,S.guild&&S.guild.passed])'
def mk(b,room=False):
 if room:
  ctx=b.new_context(viewport={'width':1280,'height':900});ctx.add_init_script('window.__roomOn=1;'+MOCK)
  pg=ctx.new_page();pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)))
 else:ctx,pg=page(b)
 pg.set_default_timeout(12000)
 pg.route(url,lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=html))
 pg.goto(url);pg.wait_for_timeout(750)
 return ctx,pg
def tools_for(pg):
 def ev(x):return pg.evaluate('code=>qa95(code)',x)
 def act(x):pg.click('#guild [data-gact="'+x+'"]')
 def skip():
  for _ in range(3):
   if pg.locator('#guild [data-gact="guideEnd"]').count():act('guideEnd')
 return ev,act,skip
# 시련 조건을 갖춘 상태(i번째 봉인)
def ready(i):return ('(()=>{const r=GS['+str(i)+'];S.w={L:r[0]-1};S.best=r[0]-1;S.tk=7;S.gold=1234;S.frag=55;S.inv=Array.from({length:r[3]-1},()=>({L:r[2]}));'
 'gData().passed=GS.slice(0,'+str(i)+').map(x=>x[0]);const t=TW();t.best=t.high=r[1];t.tk=5;t.med=400;clsTowerOn=true;render()})()')
def win_flow(pg,label):
 ev,act,skip=tools_for(pg)
 print('[단계]',label,'· 승리 후 바로가기')
 ev(ready(0));ev('gOpen(0)');skip()
 assert pg.locator('#guild .gCheck li[data-ok="no"]').count()==0,label
 act('plan');act('fight');pg.wait_for_timeout(500);ev(RND)
 assert ev('gData().passed')==[210],ev('gData().passed')
 assert pg.locator('#guild [data-gact="forge"]').count()==1 and pg.locator('#guild [data-gact="again"]').count()==1
 txt=pg.inner_text('#guild');assert '따로 강화' in txt and '저절로 되지 않아요' in txt,txt
 before=ev(SNAP);act('forge');pg.wait_for_timeout(500)
 r=ev('[$("guild").open,tab,!!$("hammer").offsetParent,document.activeElement&&document.activeElement.id,!!gBattle,multiRun?1:0]')
 assert r==[False,'forge',True,'hammer',False,0],r
 assert ev(SNAP)==before,'바로가기가 자원을 바꿈'
 assert ev('S.w.L')==209 and ev('!gBlock(209)'),'봉인 해제 뒤 강화 막힘'
 return ev
with sync_playwright() as p:
 b=browser(p)
 try:
  # ───── 학생(원래 화면) ─────
  ctx,pg=mk(b);ev,act,skip=tools_for(pg)
  signup(pg,'시련이','1','1111');pg.wait_for_timeout(800)
  assert ev('!test&&!!me&&gStudent()')
  print('[단계] 여섯 봉인 조건 경계 = gCan')
  bad=ev('''(()=>{const out=[];const keep=JSON.stringify([S.w,S.inv,S.guild,S.tw]);
   for(let i=0;i<GS.length;i++){const [l,f,min,n]=GS[i];
    for(const L of [l-2,l-1,l])for(const best of [f-1,f])for(const lvl of [min-1,min])for(const cnt of [n-2,n-1])for(const tk of [0,1])for(const tw of [true,false])for(const pass of [false,true]){
     S.w={L};S.inv=Array.from({length:Math.max(0,cnt)},()=>({L:lvl}));gData().passed=GS.slice(0,i).map(x=>x[0]).concat(pass?[l]:[]);
     const t=TW();t.best=best;t.tk=tk;clsTowerOn=tw;
     const c=gChecks(S,GS[i],gLive()),all=c.every(x=>x.ok===true),g=gCan(GS[i]);
     const want={main:L===l-1,tower:best>=f,bag:(lvl>=min?Math.max(0,cnt):0)>=n-1,ticket:tk>0,open:tw,seal:!pass};
     const flags=Object.fromEntries(c.map(x=>[x.k,x.ok]));
     if(all!==g||Object.entries(want).some(([k,v])=>flags[k]!==v))out.push([l,L,best,lvl,cnt,tk,tw,pass,all,g])}}
   [S.w,S.inv,S.guild,S.tw]=JSON.parse(keep);clsTowerOn=true;return out})()''')
  assert bad==[],bad[:5]
  print('[단계] 화면 체크리스트 글자')
  ev(ready(0));ev('TW().best=49;TW().tk=0;S.inv=[{L:99}];render();gOpen(0)');skip()
  li=lambda k:pg.locator('#guild .gCheck li[data-gck="'+k+'"]')
  assert li('main').get_attribute('data-ok')=='ok' and '지금 +209 / 필요 +209' in li('main').inner_text()
  assert li('tower').get_attribute('data-ok')=='no' and '지금 49층 / 필요 50층' in li('tower').inner_text()
  assert li('bag').get_attribute('data-ok')=='no' and '지금 0자루 / 필요 1자루' in li('bag').inner_text()
  assert li('ticket').get_attribute('data-ok')=='no' and '지금 0장 / 필요 1장' in li('ticket').inner_text()
  assert li('open').get_attribute('data-ok')=='ok' and li('seal').count()==0 and li('busy').count()==0
  assert pg.locator('#guild [data-gact="fight"]').is_disabled()
  assert '봉인만' in pg.inner_text('#guild .gHow')
  print('[단계] 탑 닫힘 ❌')
  ev(ready(0));ev('clsTowerOn=false;twTab();gDraw()')
  assert li('open').get_attribute('data-ok')=='no' and pg.locator('#guild [data-gact="fight"]').is_disabled()
  ev('clsTowerOn=true;twTab();gDo("close")')
  print('[단계] 미통과 강화 잠금')
  r=ev('hitOnce().then(x=>[x,S.w.L,S.tk])');assert r==[None,209,7],r
  ev('gDo("close")')
  # 승리 + 원래 화면 바로가기
  win_flow(pg,'원래 화면')
  assert ev('!document.body.classList.contains("roomMode")')
  print('[단계] 통과한 +209: +210 완료 안내 + 다음 +230')
  ev('gOpen(0)');skip()
  t=pg.inner_text('#guild')
  assert '+210 봉인은 이미 풀렸어요' in t and '다음 봉인 · +230' in t and '+209 → +210' in t,t
  assert li('main').get_attribute('data-ok')=='no' and '지금 +209 / 필요 +229' in li('main').inner_text()
  assert pg.locator('#guild .gDone [data-gact="forge"]').count()==1
  assert ev('$("guildLock").textContent')==''
  before=ev(SNAP);pg.click('#guild .gDone [data-gact="forge"]');pg.wait_for_timeout(300)
  assert ev('[$("guild").open,tab]')==[False,'forge'] and ev(SNAP)==before
  print('[단계] 일반 강화는 직접 눌러야 함')
  r=ev('(async()=>{const rand=Math.random;try{Math.random=()=>0;const x=await hitOnce();return [x,S.w.L,S.tk]}finally{Math.random=rand}})()')
  assert r==['up',210,6],r
  print('[단계] 패배엔 바로가기 없음')
  ev(ready(1));ev('gOpen(0)');skip();tk0=ev('TW().tk')
  ev('gStart(GS[1])');pg.wait_for_timeout(200);ev('gDo("quit")')
  assert ev('TW().tk')==tk0-1 and ev('gData().passed').count(230)==0
  assert pg.locator('#guild [data-gact="forge"]').count()==0 and pg.locator('#guild [data-gact="again"]').count()==1
  print('[단계] 레이드 승리엔 바로가기 없음')
  act('again');ev('S.inv=[{L:200},{L:200}];S.w={L:229};gDo("page3")');skip()
  for i in range(3):act('pick'+str(i))
  act('raid');pg.wait_for_timeout(300);ev(RND)
  assert '승리' in pg.inner_text('#guild') and pg.locator('#guild [data-gact="forge"]').count()==0
  act('again');ev('gDo("close")')
  assert not pg.errs,pg.errs
  ctx.close()

  # ───── 학생(대장간 방) ─────
  ctx,pg=mk(b,True);ev,act,skip=tools_for(pg)
  signup(pg,'방시련','2','2222');pg.wait_for_timeout(800)
  ev('if(typeof endTut==="function"&&!$("tut").hidden)endTut()');pg.wait_for_timeout(300)
  ev('setTab("forge");smRoomAt("start")');pg.wait_for_timeout(300)
  assert ev('document.body.classList.contains("roomMode")&&!$("room").hidden')
  win_flow(pg,'대장간 방')
  assert ev('[document.body.classList.contains("roomMode"),$("room").hidden,document.body.classList.contains("qOpen")]')==[True,True,False]
  assert not pg.errs,pg.errs
  ctx.close()

  # ───── 선생님(창조주) 학생 상세 ─────
  ctx,pg=mk(b);ev,act,skip=tools_for(pg)
  admin(pg);pg.wait_for_timeout(800)
  assert ev('isTeacher||isAdmin')
  # 선생님 자신의 상태를 학생과 다르게 둠(+209·통과·강화권 99·탑 100층)
  ev('S.w={L:209};S.tk=99;gData().passed=[210];TW().best=100;TW().tk=20;S.inv=[{L:300}]')
  base='{grade:3,cls:2,school:"main",solved:0,right:0'
  studs={
   'miss':base+',name:"미통과",no:1,w:{L:209},tk:5,inv:[{L:100}],guild:{passed:[]},tw:{best:40,high:40,tk:0}}',
   'ready':base+',name:"준비됨",no:2,w:{L:209},tk:5,inv:[{L:100}],guild:{passed:[]},tw:{best:50,high:50,tk:3}}',
   'pass':base+',name:"통과",no:3,w:{L:209},tk:3,inv:[],guild:{passed:[210]},tw:{best:50,high:50,tk:0}}',
   'lock':base+',name:"잠금",no:4,w:{L:209,lk:true},tk:3,inv:[],guild:{passed:[210]},tw:{best:50,high:50,tk:0}}',
   'notk':base+',name:"권부족",no:5,w:{L:209},tk:0,inv:[],guild:{passed:[210]},tw:{best:50,high:50,tk:0}}',
   'old':base+',name:"구기록",no:6,lvl:150}',
   'old209':base+',name:"구기록209",no:7,w:{L:209},tk:4}',
   'none':base+',name:"기록없음",no:8}',
   'next':base+',name:"다음봉인",no:9,w:{L:215},tk:2,guild:{passed:[210]},tw:{best:55,high:55,tk:1}}',
   'p300':base+',name:"고강일부",no:10,w:{L:300},tk:2,guild:{passed:[210,230]},tw:{best:70,high:70,tk:1}}',
   'all300':base+',name:"고강전부",no:11,w:{L:305},tk:2,guild:{passed:[210,230,250,270,290,300]},tw:{best:100,high:100,tk:1}}',
  }
  ev('students=['+','.join('{id:"'+k+'",'+v[1:] for k,v in studs.items())+']')
  def sd(k,tower=True):
   return ev('(()=>{cfg.tower='+('true' if tower else 'false')+';sdId="'+k+'";renderSD();$("sdModal").hidden=false;const g=document.querySelector("#sdBody .sdgd");'
     'const ck=Object.fromEntries([...g.querySelectorAll(".gCheck li")].map(x=>[x.dataset.gck,x.dataset.ok]));'
     'return {sdg:g.dataset.sdg,can:g.querySelector(".sdgdNext")?.dataset.can||null,ck,text:g.innerText}})()')
  print('[단계] 미통과·부족')
  r=sd('miss');assert r['sdg']=='seal' and r['can']=='false',r
  assert r['ck']=={'main':'ok','tower':'no','bag':'ok','ticket':'no','open':'unk','lock':'ok','tk':'ok'},r['ck']
  assert '지금 40층 / 필요 50층' in r['text'] and '봉인을 먼저 풀어야' in r['text'] and '시험의 탑에서 50층' in r['text']
  assert '강화권 5장' in r['text'] and '강화권 99장' not in r['text'],'선생님 상태가 섞임'
  print('[단계] 조건 갖춤(탑 열림은 모름)')
  r=sd('ready');assert r['sdg']=='seal' and r['ck']['open']=='unk' and '조건이 갖춰졌어요' in r['text'],r
  r=sd('ready',False);assert r['ck']['open']=='no',r
  print('[단계] 통과·잠금·강화권 부족')
  r=sd('pass');assert r['sdg']=='ok' and r['can']=='true' and '이미 풀었어요' in r['text'] and 'tower' not in r['ck'],r
  r=sd('lock');assert r['sdg']=='stop' and r['ck']['lock']=='no' and '검이 잠겨' in r['text'],r
  r=sd('notk');assert r['sdg']=='stop' and r['ck']['tk']=='no' and '강화권이 없어요' in r['text'],r
  print('[단계] 구기록·기록 없음·다음 봉인')
  r=sd('old');assert r['sdg']=='stop' and r['ck']['tk']=='no' and '아직 각성 시련 단계가 아니에요' in r['text'] and '모험단 기록이 아직 없어요' in r['text'],r
  r=sd('old209');assert r['sdg']=='seal' and r['ck']['tower']=='no' and '지금 0층' in r['text'] and '시험의 탑 기록이 없어요' in r['text'],r
  r=sd('none');assert r['sdg']=='none' and '저장된 검 기록이 없어요' in r['text'],r
  r=sd('next');assert r['sdg']=='ok' and '다음 봉인 +230' in r['text'],r
  print('[단계] +300 고강 검·봉인 일부만 통과')
  r=sd('p300');assert r['sdg']=='ok' and r['can']=='true',r
  assert '모두 풀었어요' not in r['text'] and '통과한 봉인은 2 / 6개' in r['text'] and '일부 없을 수' in r['text'],r['text']
  r=sd('all300');assert r['sdg']=='ok' and '여섯 봉인을 모두 풀었어요' in r['text'] and '일부 없을 수' not in r['text'],r['text']
  print('[단계] 입장권 팁 문구')
  r=sd('miss');assert '특훈의 방 밖에서' in r['text'] and '정답 3개마다 1장, 하루 15장까지' in r['text'],r['text']
  print('[단계] 선생님 자신의 기록은 그대로')
  assert ev('[S.w.L,S.tk,gData().passed,TW().best]')==[209,99,[210],100]
  ev('$("sdModal").hidden=true')
  assert not pg.errs,pg.errs
  ctx.close()
  print('OK')
 finally:
  b.close()
