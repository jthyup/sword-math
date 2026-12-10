# 시험의 탑 기본 공개(v1.9.0): 예전 설정(tower:false)이 남아 있어도 학생에게 탭이 보이고, 창조주가 끄면(towerOff) 닫혀요
import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from testlib import *
ok=True
def chk(c,m):
    global ok;print(('  OK ' if c else '  FAIL ')+m);ok=ok and c
with sync_playwright() as p:
    b=browser(p);url=serve(8871);ctx=b.new_context(viewport={'width':1280,'height':800});ctx.add_init_script(MOCK);pg=ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(url);pg.wait_for_timeout(800)
    pg.evaluate("()=>{const s=JSON.parse(localStorage.__fbmock_store||'{\"users\":{},\"docs\":{}}');s.docs['sm_settings/class']={signup:true,ranking:true,tower:false};localStorage.__fbmock_store=JSON.stringify(s)}")
    pg.reload();pg.wait_for_timeout(800);signup(pg,'김가람','1','1111');pg.wait_for_timeout(1500)
    chk(pg.evaluate("!document.getElementById('tabTower').hidden"),'예전 설정(tower:false)이어도 탑 탭이 보여요')
    pg.evaluate("()=>{const s=JSON.parse(localStorage.__fbmock_store);s.docs['sm_settings/class'].towerOff=true;localStorage.__fbmock_store=JSON.stringify(s)}")
    pg.reload();pg.wait_for_timeout(2000)
    chk(pg.evaluate("document.getElementById('tabTower').hidden"),'창조주가 끄면(towerOff) 탑 탭이 숨어요')
    chk(not errs,'오류 없음 '+(';'.join(errs)[:200]))
print('통과' if ok else '실패');sys.exit(0 if ok else 1)
