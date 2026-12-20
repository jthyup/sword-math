from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()/'tools'))
from testlib import *
url=serve(18956)
html=Path('index.html').read_text(encoding='utf8')
assert html.count('gInit();')==1
assert "const APP_VER='" in html and '-test' not in html.split("const APP_VER='",1)[1].split("'",1)[0]
html=html.replace('const twFree=()=>','const twFree=()=>false&&').replace('gInit();','gInit();window.qa95=code=>eval(code);',1)
with sync_playwright() as p:
 b=browser(p);ctx,pg=page(b)
 pg.set_default_timeout(12000)
 pg.route(url,lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=html))
 pg.goto(url);pg.wait_for_timeout(750)
 def ev(x):return pg.evaluate('code=>qa95(code)',x)
 signup(pg,'가람이','1','1111');pg.wait_for_timeout(800)

 t=pg;cur=['시작']
 def st(x):cur[0]=x;print('[단계]',x)
 def act(x):t.click('[data-gact="'+x+'"]')
 def skip():
  if t.locator('[data-gact="guideEnd"]').count():act('guideEnd')
 def snap():return ev('JSON.stringify([S.inv,gData(),S.ess,S.gold,S.tk,TW()])')
 RND='const _r=Math.random;try{Math.random=()=>0;while(gBattle)gStep(gBattle)}finally{Math.random=_r}'
 try:
  st('학생 로그인·test=false');assert ev('test')==False and ev('!!me'),ev('[test,!!me]')
  assert ev('twFree()')==False
  st('도전 조건 세팅');ev('S.w={L:209};S.tk=50;S.best=209;S.inv=[{L:150},{L:175},{L:200}];TW().best=50;TW().tk=20;TW().med=335;render();gOpen(0)')
  assert ev('$("guild").open');assert not t.locator('#suPanel,#suFab').count();skip()
  st('선생님용 체험 설정·데모 없음');assert t.locator("#guild details:has-text('선생님용')").count()==0 and t.locator('[data-gact^="demo"]').count()==0
  a=snap();ev('gDo("demo0")');assert a==snap(),'demo0가 상태를 바꿈'
  st('시련 미통과 강화 잠금');ev('gDo("close")')
  r=ev('hitOnce().then(x=>[x,S.w.L,S.tk,$("guild").open])');assert r==[None,209,50,True],r
  st('시련 입장권 1장');act('plan');act('fight');t.wait_for_timeout(600);assert ev('TW().tk')==19,ev('TW().tk')
  st('시련 통과');ev(RND);r=ev('gData().passed');assert r==[210] and ev('!gBlock(209)&&gBlock(229)'),r;print(' passed',r);act('again')
  st('쌍검');act('page1');skip();act('hand0');assert ev('twStat().dmg>twStat(true).dmg')
  st('원정 출발');act('page2');skip();act('pick0');act('pick1');act('send');assert ev('gData().trip.done===0')
  st('문제 5개');act('close')
  for i in range(5):solve(t);t.wait_for_timeout(300)
  st('아침 7시 이전 수령 금지')
  ev('gOpen(2)');skip();g=ev('S.gold')
  assert ev('gData().trip.done')==5
  assert not t.locator('[data-gact="claim"],[data-gact="fast"],[data-gact="early"]').count()
  ev('gDo("fast");gDo("claim")');assert ev('S.gold')==g
  st('재접속 시 원정 복구')
  def reconnect():
   ev('(async()=>{save();await flush()})()');t.wait_for_timeout(1500)
   t.reload();t.wait_for_timeout(1000)
   if t.is_visible('#liName'):login(t,'가람이','1111');t.wait_for_timeout(800)
   assert ev('!!me&&!test')
  reconnect()
  data=ev('gData().trip');print('첫 원정 저장',data)
  assert ev('gData().trip?.day===gDay()&&gData().trip.done===5')
  ev('gData().trip.day--;gOpen(2)');skip();act('claim')
  g2=ev('S.gold');assert g2==g+3333,(g,g2)
  ev('gDo("claim")');assert ev('S.gold')==g2,'보상 두 번'
  st('전쟁터 3회·재접속·조각 자동 조합')
  for cycle in range(3):
   ev('gOpen(2);gDo("trip4");gDo("pick0");gDo("pick1");gDo("send");for(let i=0;i<72;i++)gProg()')
   assert ev('gData().trip.team.join()')=='209,150,175'
   reconnect()
   assert ev('gData().trip?.done===72&&gData().trip.day===gDay()')
   ev('gData().trip.day--;gOpen(2)');g=ev('S.gold');act('claim')
   ev('gDo("claim")');assert ev('S.gold')==g+1000
   reconnect()
   assert ev('[gData().asc,gData().bits,gData().prizes]')==[cycle==2,(cycle+1)%3,[4]]
  ev('gOpen(2)')
  st('토벌');act('page3');skip()
  for i in range(3):act('pick'+str(i))
  e=ev('S.ess');act('raid');t.wait_for_timeout(500);ev(RND)
  assert ev('gData().raid') and ev('S.ess')==e+5,ev('[gData().raid,S.ess,'+str(e)+']')
  st('방문 코드');act('again');act('page4');skip();act('share0')
  t.fill('#gCode',t.input_value('#gCopy'));act('visit');print(' visit',ev('gVisit'))
  st('저장 후 새로고침');ev('(async()=>{save();await flush()})()');t.wait_for_timeout(1500)
  t.reload();t.wait_for_timeout(1000)
  if t.is_visible('#liName'):login(t,'가람이','1111');t.wait_for_timeout(800)
  r=ev('[S.guild,S.inv]');print(' saved',json.dumps(r,ensure_ascii=False))
  assert r[0] and r[0].get('passed') and r[0].get('raid'),'guild 저장 안 됨'
  assert any(i.get('side') for i in r[1]),'보조검 저장 안 됨'
  st('기존 검·계정 병합')
  assert ev('(()=>{S=fromRaw({best:243,w:{L:243},guild:{raid:true}});return S.w.L===243&&gNext(244)[0]===250&&GS.every(([l])=>gBlock(l-1)&&!gBlock(l))})()')
  assert ev('(()=>{const m=mergeSt({ess:2,inv:[{L:200,side:true}],guild:{passed:[210],trip:{i:0,team:[55,50],day:gDay(),done:2}}},{ess:5,inv:[{L:190,side:true}],guild:{passed:[230],raid:true,trip:{i:1,team:[100,100],day:gDay(),done:4}}}).data;return [m.guild.passed,m.guild.trip.i,m.guild.raid,m.inv.filter(w=>w.side).length,m.ess]})()')==[[210,230],0,True,1,7]
  st('입장권 정산')
  assert ev('S.tw=twNorm({tkc:9,tk:19});twSettle();twSettle();[TW().tk,TW().credit,TW().tkc]')==[20,2,0]
  assert ev('S.tw=twNorm({...TW(),tk:10,tkn:15});twSettle();[TW().tk,TW().credit]')==[10,2]
  assert ev('TW().tkd="";twSettle();twSettle();[TW().tk,TW().credit,TW().tkn]')==[12,0,2]
  st('탑 닫힘·수업 중단·포기')
  ev('S.w.L=209;S.inv=[{L:243}];TW().best=50;gOpen(0);gDraw();clsTowerOn=false;twTab()')
  assert ev('!gCan(GS[0])&&$("guild").textContent.includes("선생님이 시험의 탑")&&qPaused()&&!resumeSafe()')
  assert ev('clsTowerOn=true;twTab();gStart(GS[0]);TW().tk')==11
  assert ev('gInterruptStudy();gInterruptStudy();[TW().tk,!!gBattle,$("guild").open]')==[12,False,False]
  assert ev('gOpen(0);gStart(GS[0]);gDo("quit");gInterruptStudy();[TW().tk,gBlock(209)]')==[11,True]
  st('주간 보스')
  assert ev('BOSS_HP1===72000')
  assert ev('(()=>{const n=clsN,doc=bossDoc;try{clsN=0;const base=bossHpBase();clsN=10;const small=bossHpBase();bossDoc={hp:765000,dmg:1};return base===Math.round(1800*bossInfo().mult)*1000&&small===Math.round(720*bossInfo().mult)*1000&&bossState().hp===765000}finally{clsN=n;bossDoc=doc}})()')
  assert ev('S.inv=[{L:1000,side:true}];Math.round(2.2*gBoss(1000))')==353496
  for n in [113256,353496,400000,400001]:
   value=ev('(async()=>{try{await bossWrite('+str(n)+');return "ok"}catch(e){return e.code||String(e)}})()')
   assert value==('ok' if n<=400000 else 'permission-denied'),(n,value)
  st('용군주의 망치 +2 경계')
  ev('S.ham="dragon";S.hams.push("dragon");S.tk=10;S.w.L=208;render()')
  assert ev('(async()=>{const rand=Math.random;try{Math.random=()=>0;await hitOnce();return [S.w.L,gBlock(S.w.L)]}finally{Math.random=rand}})()')==[209,True]
  assert not pg.errs,pg.errs
  print('OK')
 finally:
  b.close()
