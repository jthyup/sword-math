# v1.20.5 계정 합치기 안전 시험 (가짜 계정·가짜 서버만 사용)
# 1) 시험의 탑 기록 합치기  2) 망치 강화 단계  3) 트랜잭션(실패·재시도·중복·바뀐 계정)
# 4) 두 계정 모두 원정 중이면 미루기(수동·자동·학생 화면)  5) 높은 검의 봉인 안내·백과사전 질문
# python -X utf8 tools/test_merge_safe.py
from pathlib import Path
import sys,json,time
sys.path.insert(0,str(Path.cwd()/'tools'))
from testlib import *
url=serve(18963)
html=Path('index.html').read_text(encoding='utf8')
assert html.count('gInit();')==1
html=html.replace('const twFree=()=>','const twFree=()=>false&&').replace('gInit();','gInit();window.qa95=code=>eval(code);',1)

# 가짜 서버의 runTransaction은 쓰기를 하나씩 해서 실제와 달라요. 이 시험에서만 실제처럼 바꿔요:
# 읽은 문서가 쓰기 전에 바뀌면 처음부터 다시(최대 5번), 쓰기는 한꺼번에(하나라도 실패하면 모두 되돌림).
# __txFailAt: 'begin'=시작 전에 끊김, 'commit'=쓰기 직전에 끊김(아무것도 안 바뀜), 'ack'=저장은 됐는데 응답이 끊김
# __txHook: 첫 시도에서 읽은 뒤·쓰기 전에 다른 기기가 문서를 바꿈
ATOMIC='''(()=>{const FF=window.__fbMock.FF,K='__fbmock_store',docs=()=>JSON.parse(localStorage.getItem(K)).docs,
 cut=()=>Object.assign(new Error('unavailable'),{code:'unavailable'});window.__txN=0;
 FF.runTransaction=async(db,fn)=>{window.__txN++;
  if(window.__txFailAt==='begin'){window.__txFailAt='';throw cut()}
  for(let i=0;i<5;i++){const reads={},w=[];
   const tx={get:async r=>{const s=await FF.getDoc(r);reads[r.path]=JSON.stringify(docs()[r.path]??null);return s},set:(r,d,o)=>{w.push([r,d,o])}};
   const out=await fn(tx);
   if(window.__txHook){const h=window.__txHook;window.__txHook=null;await h()}
   const cur=docs();if(Object.entries(reads).some(([p,v])=>JSON.stringify(cur[p]??null)!==v))continue;
   if(window.__txFailAt==='commit'){window.__txFailAt='';throw cut()}
   const bak=localStorage.getItem(K);
   try{await Promise.all(w.map(([r,d,o])=>FF.setDoc(r,d,o)))}catch(e){localStorage.setItem(K,bak);throw e} // 가짜 setDoc은 부르는 즉시 써서, 같은 순간에 모두 반영돼요
   if(window.__txFailAt==='ack'){window.__txFailAt='';throw cut()}
   return out}
  throw Object.assign(new Error('aborted'),{code:'aborted'})}})()'''
def docs(pg,pre='sm_students/'):return store(pg,pre)
with sync_playwright() as p:
 b=browser(p)
 ctx=b.new_context(viewport={'width':1280,'height':900});ctx.add_init_script(MOCK)
 ctx.route(url,lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=html))
 def mkpage():
  pg=ctx.new_page();pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)));pg.set_default_timeout(12000)
  pg.goto(url);pg.wait_for_timeout(750);return pg
 try:
  # ───────────── 선생님(창조주) 화면 ─────────────
  T=mkpage();admin(T);T.wait_for_timeout(800)
  def ev(x,pg=None):return (pg or T).evaluate('code=>qa95(code)',x)
  def aev(x,pg=None):return (pg or T).evaluate('code=>qa95(code)',x)
  assert ev('isAdmin&&canManage')
  def step(x):print('[단계]',x)
  def until(js,pg=None,ms=8000):
   t0=time.time()
   while time.time()-t0<ms/1000:
    if ev(js,pg):return True
    (pg or T).wait_for_timeout(150)
   raise AssertionError('기다렸지만 안 됨: '+js)

  # ───── 1. 탑 기록 합치기(순수 함수) ─────
  step('탑: 역대·이번 탑·층 보상·능력·메달·입장권')
  r=ev('''(()=>{const c=towerCycle(),d=kstDay();
   const A={tw:{cycle:c,high:30,best:60,f:31,med:10,lv:{atk:5},tk:15,tkd:d,tkn:10,tkc:2,credit:1,got:{10:c,20:c,30:c},uk:1}};
   const B={tw:{cycle:c,high:45,best:50,f:40,med:20,lv:{atk:3,aps:4},tk:12,tkd:d,tkn:6,tkc:2,credit:2,got:{10:c,40:c}}};
   const m=mergeSt(A,B).data.tw,a=fromRaw(A).tw,b=fromRaw(B).tw,total=a.med+b.med+gSpend(a.lv)+gSpend(b.lv);
   const back=fromRaw(JSON.parse(JSON.stringify({tw:m}))).tw;
   return {m,c,d,total,now:m.med+gSpend(m.lv),dup:gSpend({atk:3}),medA:a.med,medB:b.med,back}})()''')
  m=r['m'];c=r['c']
  assert m['best']==60 and m['high']==45 and m['f']==40 and m['cycle']==c and m['uk']==1,m
  assert m['lv']=={'atk':5,'aps':4,'mv':0,'crit':0,'time':0,'pierce':0},m['lv']
  # 높은 레벨 유지, 겹친 투자(공격력 3레벨)만 미사용 메달로 돌려줌, 전체 메달은 그대로(과지급 없음)
  assert r['now']==r['total'] and m['med']==10+20+r['dup'] and m['med']>=r['medA']+r['medB'],r
  assert m['tk']==20 and m['credit']==1+2+7+1 and m['tkc']==1 and m['tkn']==16 and m['tkd']==r['d'],m
  assert m['got']=={'10':c,'20':c,'30':c,'40':c},m['got']
  assert r['back']['credit']==11 and r['back']['tk']==20,'저장 뒤 다시 읽어도 credit 유지'
  merged_tw=m

  step('탑: 회차가 다른 기록·예전 기록')
  r=ev('''(()=>{const tc=towerCycle;try{towerCycle=()=>3;
   const A={tw:{cycle:2,high:80,best:80,f:81,got:{10:2,20:2,30:2,40:2,50:2,60:2,70:2,80:2}}},B={tw:{cycle:3,high:20,best:20,f:21,got:{10:3,20:3}}};
   const m=mergeSt(A,B).data.tw;
   towerCycle=()=>2;const o=mergeSt({tw:{best:40,got:{10:1,20:1,30:1,40:1}}},{}).data.tw;
   towerCycle=()=>1;const o1=mergeSt({tw:{best:40}},{tw:null}).data.tw;
   return [m,o,o1]}finally{towerCycle=tc}})()''')
  m,o,o1=r
  assert m['cycle']==3 and m['high']==20 and m['f']==21 and m['best']==80,m
  assert m['got']['10']==3 and m['got']['20']==3 and m['got']['30']==2 and m['got']['80']==2,m['got']
  assert o['cycle']==2 and o['high']==0 and o['best']==40 and o['f']==1 and o['got']['10']==1,o
  assert o1['cycle']==1 and o1['high']==40 and o1['best']==40,o1

  step('탑: 합친 credit은 하루 한도 안에서만 지급(학생 화면에서 확인은 아래 3단계)')

  step('+209 각성 조건(탑 50층)이 합친 뒤에도 남음')
  r=ev('''(()=>{const m=mergeSt({w:{L:209},guild:{passed:[]},tw:{best:10,high:10}},{w:{L:5},inv:[{L:100}],tw:{best:50,high:50}}).data;
   const st=fromRaw(JSON.parse(JSON.stringify(m)));return Object.fromEntries(gChecks(st,GS[0],{tower:true}).map(x=>[x.k,x.ok]))})()''')
  assert r['tower'] is True and r['main'] is True and r['bag'] is True,r
  r=ev('mergeSt({w:{L:209},tw:{best:50,high:50}},{tw:{best:10}}).data.tw.best')
  assert r==50

  # ───── 2. 망치 강화 단계 ─────
  step('망치마다 높은 강화 단계')
  r=ev('''(()=>{const m=mergeSt({hams:['iron','gold'],hamLv:{iron:3,gold:1,wood:2}},{hams:['gold','dragon'],hamLv:{gold:5,dragon:2,iron:1,zzz:9}}).data;
   const st=fromRaw(JSON.parse(JSON.stringify(m)));return [st.hamLv,st.hams.slice().sort()]})()''')
  assert r[0]=={'wood':2,'iron':3,'gold':5,'dragon':2},r
  assert r[1]==['dragon','gold','iron'],r
  assert ev('mergeSt({hamLv:{iron:99}},{}).data.hamLv.iron')==ev('HAM_MAX')

  # ───── 4-1. 원정 보류 판정(순수 함수, 기존 test_guild_student의 합치기 결과는 그대로) ─────
  step('원정: 둘 다면 보류, 한쪽이면 그대로 승계')
  r=ev('''(()=>{const t=(i,team,d)=>({guild:{trip:{i,team,day:gDay()-d,done:3}},inv:team.map(L=>({L}))});
   const both=mergeSt(t(0,[55,50],0),t(1,[100,100],1)),one=mergeSt({gold:1},t(1,[100,100],1)),one2=mergeSt(t(0,[55,50],1),{gold:1});
   return [both.hold,mergeHoldOf(t(0,[55,50],0),t(1,[100,100],1)),one.hold,one.data.guild.trip.i,one.data.guild.trip.done,one2.data.guild.trip.i,mergeHoldOf({},{})]})()''')
  assert r==['trip','trip','',1,3,0,''],r

  # ───── 3. 트랜잭션 ─────
  ev(ATOMIC)
  ev('''window.mk=async(id,x)=>{await window.__fbMock.FF.setDoc({path:'sm_students/'+id},{school:'main',grade:3,cls:4,solved:0,right:0,w:{L:10},inv:[],...x})};
   window.stu=id=>students.find(s=>s.id===id)''')
  def mk(pairs):
   aev('(async()=>{'+''.join(f'await mk("{i}",{x});' for i,x in pairs)+'})()');until('['+','.join(f'"{i}"' for i,_ in pairs)+'].every(i=>stu(i))')
  def merge(k,o,q='false'):return aev(f'(async()=>{{const r=await doMerge(stu("{k}")||{{id:"{k}"}},stu("{o}")||{{id:"{o}"}},{q});return [r,$("dmErr").textContent,$("tMsg").textContent]}})()')
  def gold(i):return docs(T).get('sm_students/'+i,{}).get('gold')

  step('수동 합치기 성공 + 랭킹 정리 + 탑·망치 저장')
  mk([('k1','{name:"합침",no:1,gold:1000,tw:{best:30,high:30,tk:15},hamLv:{iron:2}}'),('o1','{name:"합침2",no:1,gold:500,tw:{best:55,high:55,tk:12},hamLv:{iron:4}}')])
  ev('(()=>{const s=JSON.parse(localStorage.__fbmock_store);s.docs["sm_rank/o1"]={uid:"o1",nick:"x",best:1,school:"main"};localStorage.__fbmock_store=JSON.stringify(s)})()')
  r=merge('k1','o1');assert r[0] is True and '합쳤어요' in r[2],r
  d=docs(T);assert d['sm_students/k1']['gold']==1500 and d['sm_students/o1'].get('mergedInto')=='합침' and 'gold' not in d['sm_students/o1'],d['sm_students/o1']
  assert d['sm_students/k1']['tw']['best']==55 and d['sm_students/k1']['tw']['tk']==20 and d['sm_students/k1']['tw']['credit']==7 and d['sm_students/k1']['hamLv']=={'iron':4}
  assert 'sm_rank/o1' not in docs(T,'sm_rank/')
  until('!stu("o1")')

  step('같은 합치기를 다시 눌러도(예전 화면 정보) 골드 그대로')
  r=aev('(async()=>{const r=await doMerge({id:"k1",name:"합침"},{id:"o1",name:"합침2"},false);return [r,$("tMsg").textContent]})()')
  assert r[0] is True and '이미' in r[1] and gold('k1')==1500,r

  step('두 화면이 동시에 합치기 → 한 번만')
  mk([('k2','{name:"동시",no:2,gold:100}'),('o2','{name:"동시2",no:2,gold:40}')])
  r=aev('Promise.all([mergeTx("k2","o2"),mergeTx("k2","o2")]).then(x=>x.map(y=>y.why).sort())')
  assert r==['','done'],r
  assert gold('k2')==140,gold('k2')

  for at in ['begin','commit']:
   step(f'연결 끊김({at}) → 두 계정 그대로 → 다시 누르면 한 번만')
   k,o=f'k_{at}',f'o_{at}'
   mk([(k,'{name:"끊김'+at+'",no:3,gold:300,tw:{best:20}}'),(o,'{name:"끊김'+at+'2",no:3,gold:200}')])
   before=[docs(T)['sm_students/'+k],docs(T)['sm_students/'+o]]
   ev(f'window.__txFailAt="{at}"')
   r=merge(k,o);assert r[0] is False and '확인하지 못했어요' in r[1] and '명단' in r[1],r
   assert [docs(T)['sm_students/'+k],docs(T)['sm_students/'+o]]==before,'한쪽만 바뀜'
   r=merge(k,o);assert r[0] is True,r
   assert gold(k)==500 and docs(T)['sm_students/'+o].get('mergedInto'),gold(k)
   r=merge(k,o);assert gold(k)==500

  step('저장은 됐는데 응답이 끊김(ack) → 다시 눌러도 골드 두 번 안 들어감')
  mk([('k4','{name:"응답",no:5,gold:1000}'),('o4','{name:"응답2",no:5,gold:999}')])
  ev('window.__txFailAt="ack"');r=merge('k4','o4');assert r[0] is False,r
  # 저장은 됐을 수 있으니 「그대로」라고 하지 않고, 명단을 확인하고 필요하면 다시 하라고 안내
  assert '그대로' not in r[1] and '확인하지 못했어요' in r[1] and '명단' in r[1] and '다시 눌러' in r[1],r[1]
  assert gold('k4')==1999
  ev('mergeBusy=false');r=merge('k4','o4');assert r[0] is True and gold('k4')==1999,(r,gold('k4'))

  step('읽은 뒤 학생이 저장(다른 기기) → 최신 기록으로 다시 계산')
  mk([('k5','{name:"최신",no:6,gold:10}'),('o5','{name:"최신2",no:6,gold:20}')])
  ev('window.__txHook=()=>window.__fbMock.FF.setDoc({path:"sm_students/o5"},{gold:97},{merge:true})')
  r=merge('k5','o5');assert r[0] is True and gold('k5')==107,(r,gold('k5'))

  step('학교·학년·반·번호가 달라진 계정은 합치지 않음')
  mk([('k6','{name:"이동",no:8,gold:10}'),('o6','{name:"이동2",no:8,gold:20}')])
  st6=ev('[stu("k6"),stu("o6")]')
  for ch in ['{no:9}','{cls:5}','{grade:4}','{school:"other"}']:
   aev('window.__fbMock.FF.setDoc({path:"sm_students/o6"},'+ch+',{merge:true})')
   b6=[docs(T)['sm_students/k6'],docs(T)['sm_students/o6']]
   r=aev('(async()=>{const [k,o]=JSON.parse(%s);return [await doMerge(k,o,false),$("dmErr").textContent]})()'%json.dumps(json.dumps(st6)))
   assert r[0] is False and '달라요' in r[1],(ch,r)
   assert [docs(T)['sm_students/k6'],docs(T)['sm_students/o6']]==b6,ch
   aev('window.__fbMock.FF.setDoc({path:"sm_students/o6"},{no:8,cls:4,grade:3,school:"main"},{merge:true})')

  step('사라진 계정·이미 다른 계정으로 합쳐진 계정')
  mk([('k7','{name:"없음",no:10,gold:10}'),('o7','{name:"없음2",no:10,gold:20}'),('x7','{name:"없음3",no:10,gold:5}')])
  aev('window.__fbMock.FF.deleteDoc({path:"sm_students/o7"})')
  r=aev('(async()=>[await doMerge({id:"k7",name:"없음"},{id:"o7",name:"없음2"},false),$("dmErr").textContent])()')
  assert r[0] is False and '없거나' in r[1] and gold('k7')==10,r
  r=merge('x7','k7');assert r[0] is True
  r=aev('(async()=>[await doMerge({id:"o7x",name:"?"},{id:"k7",name:"없음"},false),await mergeTx("k7","x7").then(x=>x.why)])()')
  assert r==[False,'gone'],r
  assert gold('x7')==15

  step('두 계정 모두 원정 중 → 수동 합치기 보류(창에 안내, 버튼 잠김)')
  trip0='guild:{passed:[],trip:{i:0,team:[60,60],day:gDay(),done:4}},inv:[{L:60},{L:60}]'
  trip1='guild:{passed:[],trip:{i:1,team:[80,80],day:gDay()-1,done:30}},inv:[{L:80},{L:80}]'
  mk([('k8','{name:"원정",no:11,gold:100,'+trip0+'}'),('o8','{name:"원정2",no:11,gold:200,'+trip1+'}')])
  ev('openMerge("k8")')
  assert T.locator('#dmFoot [data-hold="trip"]').count()==1 and '보물 상자' in T.inner_text('#dmFoot')
  assert T.locator('#dmCh [data-dmkeep]:disabled').count()==2
  before=[docs(T)['sm_students/k8'],docs(T)['sm_students/o8']]
  r=merge('k8','o8');assert r[0] is False and '원정대' in r[1],r
  after=[docs(T)['sm_students/k8'],docs(T)['sm_students/o8']]
  assert [x.pop('dupHold') for x in after]==['trip','trip'] and after==before,'보류인데 기록이 바뀜'
  ev('$("dmModal").hidden=true')
  step('한쪽만 원정 → 그대로 승계')
  mk([('k9','{name:"한쪽",no:12,gold:100}'),('o9','{name:"한쪽2",no:12,gold:200,'+trip1+'}')])
  r=merge('k9','o9');assert r[0] is True
  g9=docs(T)['sm_students/k9']['guild'];assert g9['trip']['i']==1 and g9['trip']['done']==30,g9

  # ───── 4-2. 학생이 고르기 → 자동 합치기 보류 → 학생이 보상 받기 → 자동 합치기 ─────
  step('학생 가입·원정 출발')
  P=mkpage();signup(P,'원정이','7','7777');P.wait_for_timeout(800)
  sid_=ev('me.id',P);assert sid_ and ev('!test&&gStudent()',P)
  aev('(async()=>{S.gold=1000;S.inv=[{L:60},{L:60}];gData().trip={i:0,team:[60,60],day:gDay(),done:3};save();await flush()})()',P)
  until(f'stu("{sid_}")&&fromRaw(stu("{sid_}")).guild?.trip')
  # 다른 쌍(자동 합치기가 막히지 않는지)도 함께
  mk([('twinA','{name:"원정이2",grade:3,cls:2,no:7,gold:700,'+trip1+'}'),('pb1','{name:"다른쌍",cls:5,no:1,gold:11}'),('pb2','{name:"다른쌍2",cls:5,no:1,gold:22}')])
  step('선생님이 학생에게 고르게 하기(원정 여부 함께 전달)')
  ev(f'openMerge("{sid_}")');T.click('#dmAsk');T.wait_for_timeout(600)
  assert docs(T)['sm_students/'+sid_]['dupAsk']['trip'] is True
  ev('$("dmModal").hidden=true')
  step('학생 화면: 고르는 창에 원정 안내 → 지금 계정 고르기')
  until('!$("dpModal").hidden',P)
  assert '두 계정 모두 원정대' in P.inner_text('#dpSub')
  P.click(f'[data-dppick="{sid_}"]');P.wait_for_timeout(400)
  assert '⏸' in P.inner_text('#ntText');ev('$("ntModal").hidden=true',P)
  aev('window.__fbMock.FF.setDoc({path:"sm_students/pb1"},{dupPick:"pb1"},{merge:true})')
  step('자동 합치기: 원정 쌍은 보류(dupHold), 다른 쌍은 합침')
  until('!stu("pb2")')
  until(f'stu("{sid_}")?.dupHold==="trip"&&stu("twinA")?.dupHold==="trip"')
  assert docs(T)['sm_students/pb1']['gold']==33
  assert not docs(T)['sm_students/twinA'].get('mergedInto')
  step('학생 화면: 미룬 안내')
  until('dupHoldShown&&$("fb").textContent.includes("미뤘어요")',P)
  ev('$("ntModal").hidden=true',P)
  step('보류 중 학생이 문제를 풀어 저장해도 자동 합치기를 되풀이하지 않음')
  n0=ev('__txN')
  for _ in range(4):
   solve(P);P.wait_for_timeout(300)
  aev('(async()=>{save();await flush()})()',P);T.wait_for_timeout(2500)
  assert ev('__txN')==n0,(n0,ev('__txN'))
  step('고른 뒤에도 원정 보상 받기 → 자동으로 합쳐짐')
  # 처음 3개 + 위에서 푼 4개 = 정답 7개 → 고블린 숲 10,000×7/15 = 4,666골드(대성공·노력 보상 없음)
  g0=ev('S.gold',P);assert ev('gData().trip.done',P)==7;rw=4666
  aev('(async()=>{gData().trip.day--;gOpen(2);gDo("claim");gDo("claim");$("guild").close();save();await flush()})()',P)
  g1=ev('S.gold',P);assert g1==g0+rw and ev('!gData().trip',P),(g0,g1)
  until('!stu("twinA")',ms=10000)
  d=docs(T)
  assert d['sm_students/twinA'].get('mergedInto')=='원정이' and d['sm_students/'+sid_]['gold']==g1+700,(d['sm_students/'+sid_]['gold'],g1)
  assert d['sm_students/'+sid_]['guild']['trip']['i']==1 and not d['sm_students/'+sid_].get('dupHold') and not d['sm_students/'+sid_].get('dupPick')  # 가짜 서버엔 deleteField가 없어 null
  step('학생 화면이 합친 기록을 받고, 넘어온 원정 보상도 받음')
  until('gData().trip?.i===1&&S.gold==='+str(g1+700),P)
  f0=ev('S.frag',P);aev('(async()=>{gOpen(2);gDo("claim");$("guild").close();save();await flush()})()',P)
  assert ev('S.frag',P)==f0+60 and ev('S.gold',P)==g1+700+1000 and not ev('gData().trip',P)
  step('재접속해도 그대로')
  P.wait_for_timeout(1200);P.reload();P.wait_for_timeout(1000)
  if P.is_visible('#liName'):login(P,'원정이','7777');P.wait_for_timeout(800)
  assert ev('S.gold',P)==g1+1700 and not ev('gData().trip',P)
  n1=ev('__txN');T.wait_for_timeout(1500);assert ev('__txN')==n1,'합친 뒤에도 자동 합치기를 되풀이'

  step('합친 탑 credit은 하루 한도 안에서만(학생 화면)')
  r=ev('(()=>{S.tw=twNorm(%s);twSettle();const a=[TW().tk,TW().credit];TW().tk=5;twSettle();const b=[TW().tk,TW().credit];TW().tkd="";twSettle();return [a,b,[TW().tk,TW().credit,TW().tkn]]})()'%json.dumps(merged_tw),P)
  assert r==[[20,11],[5,11],[16,0,11]],r

  # ───── 5. 높은 검의 봉인 안내 ─────
  def faq(pg=P):return ev('(()=>{const x=guideData()[3].find(x=>x.name.includes("+209"));return [x.body,x.record,x.link]})()',pg)
  def seal(l,pg=P):return ev('guideData()[6].find(x=>x.name.startsWith("+%d 봉인")).record'%l,pg)
  def gate():
   ev('gOpen(0)',P)
   for _ in range(3):
    if P.locator('#guild [data-gact="guideEnd"]').count():P.click('#guild [data-gact="guideEnd"]')
   return P.inner_text('#guild')
  step('+300 · 봉인 기록 없음: 지금 할 시련 없음, 모두 풀림도 아님')
  ev('S.w={L:300};S.best=300;S.inv=[{L:150},{L:150}];S.tk=3;gData().passed=[];TW().best=40;TW().tk=2;clsTowerOn=true;render()',P)
  t=gate()
  assert '지금 주검 +300에는 할 시련이 없어요' in t and '0개' in t and '+210, +230, +250, +270, +290, +300' in t,t
  assert '모든 봉인이 풀렸어요' not in t and '+210 봉인 ·' not in t and '50층 태엽갑충' not in t,t
  assert P.locator('#guild [data-gact="fight"],#guild [data-gact="plan"]').count()==0
  assert ev('$("guildLock").textContent',P)==''
  ev('gGuide(0)',P);g=P.inner_text('#guild');assert '지금 할 시련은 없어요' in g and '이번 상대' not in g,g
  ev('gGuide(1)',P);g=P.inner_text('#guild');assert '준비할 시련이 없어요' in g and '주검 +209강' not in g,g
  ev('gDo("guideEnd");gDo("plan");gDo("fight")',P);assert not ev('gBattle',P) and ev('TW().tk',P)==2
  ev('$("guild").close()',P)
  body,rec,link=faq();assert '시련 없이' in body and '각성 시련에 도전' not in body and '강화권 3장' in rec,(body,rec)
  assert '지금은 필요 없어요' in seal(210) and '지금은 필요 없어요' in seal(300),seal(210)
  step('+300 · 일부만 통과(210·230): 남은 것만, 모두 풀림 아님')
  ev('gData().passed=[210,230]',P);t=gate();assert '2개' in t and '+250, +270, +290, +300' in t and '모든 봉인' not in t,t
  assert '✓ 모든 검에 봉인 해제' in seal(210);ev('$("guild").close()',P)
  step('+305 · 모두 통과')
  ev('S.w={L:305};gData().passed=GS.map(r=>r[0])',P);t=gate();assert '모든 봉인이 풀렸어요' in t and '할 시련이 없어요' not in t;ev('$("guild").close()',P)
  step('+250 · 기록 없음: 지금 해당하는 봉인은 +270(아래 봉인은 안 보임)')
  ev('S.w={L:250};gData().passed=[]',P);t=gate();assert '+270 봉인 ·' in t and '+210 봉인 ·' not in t,t;ev('$("guild").close()',P)
  step('이미 푼 +209: 백과사전은 잠금·강화권·일반 강화')
  ev('S.w={L:209,lk:true};gData().passed=[210];S.tk=0',P)
  body,rec,link=faq();assert '이미 풀렸어요' in body and '잠금' in body and '강화권' in body and '일반 강화' in body and '각성 시련에 도전' not in body,body
  assert '🔒 잠김' in rec and '강화권 0장' in rec and '탑 ' not in rec,rec
  assert '강화 화면' in link,link
  step('낮은 검으로 바꾸면(+209, 미통과) 정상 도전')
  ev('S.w={L:209};S.tk=3;gData().passed=[];TW().best=50;TW().tk=2;S.inv=[{L:100}];render()',P)
  body,rec,link=faq();assert '각성 시련에 도전' in body and '50/50층' in rec,(body,rec)
  t=gate();assert '+210 봉인 · 50층' in t,t
  assert P.locator('#guild [data-gact="fight"]').is_enabled()
  ev('TW().med=3000;gDo("plan");gDo("fight")',P);P.wait_for_timeout(300);assert ev('!!gBattle',P) and ev('TW().tk',P)==1
  ev('const _r=Math.random;try{Math.random=()=>0;while(gBattle)gStep(gBattle)}finally{Math.random=_r}',P)
  assert ev('gData().passed',P)==[210]
  ev('$("guild").close()',P)
  assert not T.errs,T.errs
  assert not P.errs,P.errs
  print('OK')
 finally:
  b.close()
