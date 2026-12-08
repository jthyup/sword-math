# 검 조각 기록 시험(v1.8.3): python tools/test_fraglog.py
# 조각이 들어오고 나갈 때마다 S.fl에 남는지, 선생님 학생 창에 「검 조각 기록」으로 보이는지 봐요.
from testlib import *
U = serve(8858); ok = True
def check(name, cond, extra=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + (f'  {extra}' if extra and not cond else ''))
with sync_playwright() as p:
    b = browser(p); ctx, pg = page(b)
    pg.goto(U); pg.wait_for_timeout(900)
    signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(500)
    # 1) 파멸의 망치 +4로 +38 검을 부숴요 → 38 × 1.7 = 64개
    pg.evaluate("__smTest.hm({hams:['ruin'],ham:'ruin',hamLv:{ruin:4},w:{L:38},tk:5,ward:0,frag:10,gold:50000})")
    stage(pg)
    pg.evaluate("window.__R=Math.random;Math.random=()=>0.9999"); pg.click('#hammer'); pg.wait_for_timeout(2600)
    pg.evaluate("Math.random=window.__R")
    if pg.locator('.collectbtn').count(): pg.click('.collectbtn'); pg.wait_for_timeout(2000)
    fl = pg.evaluate("__smTest.fl()")
    check('검이 부서지면 기록이 남아요 (+64, 남은 74)', len(fl) == 1 and fl[0]['r'] == 'boom' and fl[0]['d'] == 64 and fl[0]['f'] == 74, fl)
    check('부서진 검 단계·망치·배수도 같이 남아요', fl and '+38' in fl[0]['n'] and '파멸의 망치 +4' in fl[0]['n'] and '1.7' in fl[0]['n'], fl)
    # 2) 망치 강화로 조각을 쓰면 빠진 기록
    pg.evaluate("__smTest.hm({hamLv:{ruin:3}})")
    pg.evaluate("document.querySelector('[data-pe=equip]')?document.querySelector('[data-pe=equip]').click():0"); pg.wait_for_timeout(300)
    pg.evaluate("(()=>{const b=document.createElement('button');b.dataset.hamup='ruin';document.body.appendChild(b);b.click();b.remove()})()"); pg.wait_for_timeout(300)
    fl = pg.evaluate("__smTest.fl()")
    check('망치 강화에 쓴 조각도 남아요 (-)', len(fl) == 2 and fl[1]['r'] == 'hamup' and fl[1]['d'] < 0 and '+4' in fl[1]['n'], fl[-1:] if fl else fl)
    pg.evaluate("document.querySelector('.pepop .pex')&&document.querySelector('.pepop .pex').click()")
    # 3) 다른 기기 기록이 덮어쓰면 ⚠️ 기록 (조각이 줄어든 걸 잡아내요)
    pg.wait_for_timeout(3200)
    pg.evaluate("""()=>{const o=JSON.parse(localStorage.__fbmock_store);const k=Object.keys(o.docs).find(k=>k.startsWith('sm_students/'));
      const d=o.docs[k];d.frag=(d.frag||0)-7;d.sess='otherdev';d.last=new Date(Date.now()+5000).toISOString();localStorage.__fbmock_store=JSON.stringify(o);
      window.dispatchEvent(new StorageEvent('storage',{key:'__fbmock_store'}))}""")
    pg.wait_for_timeout(1500)
    fl = pg.evaluate("__smTest.fl()")
    check('다른 기기 기록이 덮어써서 조각이 줄면 ⚠️ 기록 (-7)', fl and fl[-1]['r'] == 'sync' and fl[-1]['d'] == -7, fl[-2:] if fl else fl)
    pg.evaluate("__smTest.hm({})"); pg.wait_for_timeout(3200)
    data = pg.evaluate("localStorage.__fbmock_store")
    # 4) 선생님 화면
    ctx2, ad = page(b, 1100, 1000); ad.goto(U); ad.wait_for_timeout(500)
    ad.evaluate("d=>{const s=JSON.parse(d);const o=JSON.parse(localStorage.__fbmock_store||'{}');o.docs=s.docs;localStorage.__fbmock_store=JSON.stringify(o)}", data)
    ad.reload(); ad.wait_for_timeout(900); admin(ad)
    ad.click('[data-asub="ros"]'); ad.wait_for_timeout(500)
    ad.locator('[data-sd]').filter(has_text='김가람').first.click(); ad.wait_for_timeout(400)
    check('학생 창에 「검 조각 기록」이 있어요', '검 조각 기록' in ad.inner_text('#sdBody'))
    ad.click('#sdBody .sdfl summary'); ad.wait_for_timeout(200)
    rows = ad.locator('#sdBody .flr')
    txt = [rows.nth(i).inner_text().replace('\n', ' ') for i in range(rows.count())]
    check('펼치면 최근 것이 위에, 파괴 +64 줄이 보여요', any('검 파괴' in t and '+64' in t for t in txt) and any('망치 강화' in t for t in txt) and any('다른 기기' in t and '-7' in t for t in txt), txt)
    check('⚠️ 줄은 빨갛게 보여요', ad.locator('#sdBody .flr.warn').count() == 1)
    ad.locator('#sdBody .sdfl').scroll_into_view_if_needed()
    ad.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'fraglog.png'))
    check('화면 오류 없음', not pg.errs and not ad.errs, (pg.errs + ad.errs)[:3])
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요')
