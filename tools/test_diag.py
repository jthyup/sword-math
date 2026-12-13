# 보스전 진단 화면 시험(v1.6.8): python tools/test_diag.py
# 가짜 서버에 일부러 이상한 학생 기록·다른 주 기록을 넣고, 진단 화면이 찾아내는지 봐요.
from testlib import *
U = serve(8842); ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name)
SEED = r"""()=>{
 const k=new Date(Date.now()-8*3600e3+9*3600e3),day=(k.getUTCDay()+6)%7;
 const wk='w'+new Date(Date.UTC(k.getUTCFullYear(),k.getUTCMonth(),k.getUTCDate()-day)).toISOString().slice(0,10).replace(/-/g,'');
 const st=JSON.parse(localStorage.__fbmock_store||'{"docs":{},"users":{}}');st.docs=st.docs||{};
 const D=st.docs,cd='skgumi_c3_7',now=new Date().toISOString();
 D['sm_schools/kgumi']={name:'구미인덕초'};D['sm_schools/kother']={name:'다른초'};
 const S=(id,o)=>{D['sm_students/'+id]={name:'진짜이름'+id,last:now,...o}};
 S('a1',{school:'kgumi',grade:3,cls:7,no:1});
 S('a2',{school:'kgumi',grade:3,cls:'07',no:2});
 S('a3',{school:'kgumi',grade:'3',cls:7,no:3});
 S('a4',{school:'kgumi',grade:3,cls:7,no:4,blk:true});
 S('a5',{school:'zzgone',grade:3,cls:7,no:5});
 S('a6',{school:'kother',grade:3,cls:7,no:6});
 S('m1',{school:'main',grade:3,cls:7,no:7});
 const B=(i,o)=>{D['sm_blog/b'+i]={u:'a1',n:'진짜이름a1',cd,wk,ok:true,code:'',msg:'',d:5000,v:'1.6.8',t:now,ty:'number/number/kgumi/k0',ua:'Mozilla/5.0 (Linux; Android 13; SM-X200) Chrome/120',...o}};
 B(1,{});B(2,{u:'a2',n:'진짜이름a2',ok:false,code:'permission-denied',msg:'Missing or insufficient permissions.',d:4000});
 B(3,{u:'a1',wk:'w20261123',t:'2026-11-26T01:00:00.000Z',ty:'number/number/kgumi/k-12960'});
 localStorage.__fbmock_store=JSON.stringify(st);return wk}"""
with sync_playwright() as p:
    b = browser(p); ctx, ad = page(b, 1280, 1000)
    ad.goto(U); ad.wait_for_timeout(600); wk = ad.evaluate(SEED)
    ad.reload(); ad.wait_for_timeout(900); admin(ad)
    ad.click('#tabBoss'); ad.wait_for_timeout(500)
    if ad.is_visible('#bhOk'): ad.click('#bhOk')
    ad.click('[data-bpick="kgumi|3|7"]'); ad.wait_for_timeout(600)
    ad.click('#bDiag'); ad.wait_for_timeout(1000)
    body = ad.inner_text('#bdBody')
    check('이름이 가려져요', '진짜이름' not in body and '학생 1' in body)
    check('글자로 저장된 반("07")을 잡아요', '"07"' in body)
    check('글자로 저장된 학년("3")을 잡아요', '"3"' in body)
    check('막힌 계정을 잡아요', '막힌 계정' in body)
    check('모르는 학교 학생을 보여 줘요', 'zzgone' in body)
    check('다른 학교 같은 반은 빼요', body.count('학생 ') - body.count('학생 기록') - body.count('학생 이름') < 12 and '다른초' not in body)
    check('기기 시계 틀림(9일 느림)을 보여 줘요', '9일 느림' in body)
    check('보안 규칙 실패 원인이 보여요', '보안 규칙에 막힘' in body)
    check('처음 학교(main) 같은 반은 이상으로 안 세고 따로 알려 줘요', ad.locator('.bdtwin').count() == 1 and '1명은 따로 있는 반' in ad.inner_text('.bdtwin') and '다른 보스를 때려요 c3_7' not in body)
    ad.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'diag_shot.png'), full_page=False)
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    ad.click('#bdCopy'); ad.wait_for_timeout(400)
    rep = ad.evaluate("navigator.clipboard.readText()")
    check('리포트가 복사돼요', '[소드매스 보스전 진단 리포트]' in rep and 'skgumi_c3_7_' in rep)
    check('리포트에 이름이 없어요', '진짜이름' not in rep and '학생 2' in rep)
    check('리포트에 막힌 원인과 "07"이 들어가요', 'permission-denied' in rep and '"07"(글자)' in rep)
    check('복사 안내 문구가 보여요', '복사했어요' in ad.inner_text('#bdCopyMsg'))
    print('--- 리포트 미리보기 ---\n' + rep + '\n---')
    ad.click('#bdMask'); ad.wait_for_timeout(300)
    ad.click('#bdCopy'); ad.wait_for_timeout(300)
    check('이름 보기 상태에서도 리포트엔 이름이 없어요', '진짜이름' not in ad.evaluate("navigator.clipboard.readText()"))
    check('체크를 풀면 이름이 보여요', '진짜이름a1' in ad.inner_text('#bdBody'))
    check('화면 오류 없음', not ad.errs)
    if ad.errs: print(ad.errs)
print('\n모두 통과!' if ok else '\n실패한 항목이 있어요.')
