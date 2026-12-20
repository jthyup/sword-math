# 보스 공격권은 그 주에만 + 지난주 기록으로 보스 체력 맞추기(v1.8.7): python tools/test_bossweek.py
from testlib import *
import datetime as dt, json
U = serve(8862); ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + ('' if cond or not info else ' → ' + str(info)))
KST = dt.timezone(dt.timedelta(hours=9))
def wk(d):  # 게임의 weekKey: 한국 시간 월요일
    k = d.astimezone(KST); m = k.date() - dt.timedelta(days=k.weekday()); return 'w' + m.strftime('%Y%m%d')
now = dt.datetime.now(dt.timezone.utc)
cur_w, prev_w = wk(now - dt.timedelta(hours=8)), wk(now - dt.timedelta(hours=8, days=7))
pm = dt.datetime.strptime(prev_w[1:], '%Y%m%d').replace(tzinfo=KST) + dt.timedelta(hours=8)   # 지난주 월요일 아침 8시
i = round((dt.datetime.strptime(cur_w[1:], '%Y%m%d') - dt.datetime(2026, 11, 30)).days / 7)
mult = lambda j: 1.2 ** (j % 4) * (1 + .2 * (j // 4))
base = round(10 * 72000 * mult(i) / 1000) * 1000
def seed(pg, docs):
    pg.evaluate("d=>{const o=JSON.parse(localStorage.__fbmock_store||'{\"users\":{},\"docs\":{}}');Object.assign(o.docs,d);localStorage.__fbmock_store=JSON.stringify(o)}", docs)
def saved(pg, cond, t=10000):
    import time; end = time.time() + t / 1000
    while True:
        dd = [v.get('def', v) for v in store(pg, 'sm_students/').values()]
        if any(cond(x) for x in dd) or time.time() > end: return dd
        pg.wait_for_timeout(300)
def enter_attack(pg):
    pg.click('#tabBoss'); pg.wait_for_timeout(500)
    if pg.is_visible('#bhOk'): pg.click('#bhOk')
    check('입구에 교환 안내', '월요일 오전 8시' in pg.inner_text('.bgate .btRule'))
    pg.click('#bEnter'); pg.wait_for_timeout(2800)
    check('전투에 교환 안내', '100골드' in pg.inner_text('.bctrl .btRule'))
    pg.click('#bAtk'); pg.wait_for_timeout(2500)
def boss_doc(pg):
    return store(pg, f'sm_boss/c3_2_{cur_w}').get(f'sm_boss/c3_2_{cur_w}', {})
with sync_playwright() as p:
    b = browser(p)
    # ① 지난주에 하루 만에 잡은 반 → 이번 주 체력이 늘어요(최대 3배 × 보스 배수 차이)
    ctx, pg = page(b); pg.goto(U); pg.wait_for_timeout(600)
    seed(pg, {'sm_settings/c3_2': {'n': 10}, f'sm_boss/c3_2_{prev_w}': {'k': 'tree', 'hp': 600000, 'dmg': 600001, 'by': {}, 'last': '', 'lastN': '', 'killedAt': (pm + dt.timedelta(hours=24)).isoformat()}})
    signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(1500)
    pg.evaluate("__smTest.bt(3)"); pg.evaluate("__smTest.setBest(30)"); enter_attack(pg)
    want = min(20000000, max(base, round(600000 * 3 * mult(i) / mult(i - 1) / 1000) * 1000))
    pg.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'bossweek_hp.png'))
    d = boss_doc(pg)
    check('지난주 하루 만에 잡았으면 이번 보스 체력이 커져요', d.get('hp') == want and want > base, f"hp={d.get('hp')} want={want} base={base}")
    check('보스 화면에 「📈 지난주 … 만에 처치」 표시', '만에 처치' in pg.inner_text('#tBoss') if pg.query_selector('#tBoss') else '만에 처치' in pg.content())
    pg.click('#bBack'); pg.wait_for_timeout(800)
    # ② 공격권: 지난주 공격권이 남아 있으면 골드로 바뀌어요
    g0 = pg.evaluate("__smTest.hm().gold")
    pg.evaluate(f"__smTest.hm({{bt:5,btw:'w20261130'}})"); pg.wait_for_timeout(200)
    pg.evaluate("document.getElementById('tabBoss').click()")
    pg.wait_for_timeout(600)
    st = pg.evaluate("__smTest.hm({})")
    check('지난주에 남은 공격권 5장 → 골드 500', st['gold'] == g0 + 500, f'{g0}->{st["gold"]}')
    pg.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'bossweek_bt.png'))
    check('안내 창이 떠요', pg.is_visible('#btReceipt') and '5장' in pg.inner_text('#btReceipt'), pg.inner_text('#btReceipt'))
    pg.click('#btOk'); pg.wait_for_timeout(200)
    pg.wait_for_timeout(600)
    check('화면의 공격권도 0장', pg.evaluate("document.body.innerText.replace(/\\s+/g,' ').includes('내 공격권 0장')"))
    dd = saved(pg, lambda x: x.get('bt') == 0 and x.get('btw') == cur_w)
    check('저장된 공격권 0장·이번 주 표시', any(x.get('bt') == 0 and x.get('btw') == cur_w for x in dd), [{k: x.get(k) for k in ('bt', 'btw')} for x in dd])
    # ③ 같은 주에는 공격권이 그대로예요
    pg.evaluate("__smTest.hm({bt:4})");  # hm은 저장까지 해요
    pg.evaluate("document.querySelector('[data-tab=\"prof\"]').click()"); pg.wait_for_timeout(200); pg.evaluate("document.getElementById('tabBoss').click()"); pg.wait_for_timeout(500)
    dd = saved(pg, lambda x: x.get('bt') == 4)
    check('같은 주에는 공격권이 그대로 남아요', any(x.get('bt') == 4 for x in dd), [x.get('bt') for x in dd])
    check('화면 오류 없음 ①②③', not pg.errs, pg.errs)
    ctx.close()
    # ④ 처음 이 기능을 받은 학생(btw 없음)은 가진 공격권을 그대로 둬요
    ctx, pg = page(b); pg.goto(U); pg.wait_for_timeout(600); signup(pg, '이나래', '2', '2222'); pg.wait_for_timeout(1200)
    pg.evaluate("__smTest.hm({bt:7,btw:''})"); pg.click('#tabBoss'); pg.wait_for_timeout(500)
    dd = saved(pg, lambda x: x.get('bt') == 7 and x.get('btw') == cur_w)
    check('처음 받은 주에는 공격권을 없애지 않아요(7장 그대로, 이번 주 표시)', any(x.get('bt') == 7 and x.get('btw') == cur_w for x in dd), [{k: x.get(k) for k in ('bt', 'btw')} for x in dd])
    # ⑤ 지난주에 못 잡은 반 → 체력이 줄어요(넣은 피해 비율, 최소 0.6)
    ctx.close(); ctx, pg = page(b); pg.goto(U); pg.wait_for_timeout(600)
    pg.evaluate("localStorage.removeItem('__fbmock_store')")
    seed(pg, {f'sm_boss/c4_1_{prev_w}': {'k': 'tree', 'hp': 2000000, 'dmg': 1000000, 'by': {}, 'last': '', 'lastN': '', 'killedAt': ''}})
    signup(pg, '박하늘', '3', '3333', grade='4', cls='1'); pg.wait_for_timeout(1500)
    pg.evaluate("__smTest.bt(2)"); pg.evaluate("__smTest.setBest(30)"); enter_attack(pg)
    d = store(pg, f'sm_boss/c4_1_{cur_w}').get(f'sm_boss/c4_1_{cur_w}', {})
    want = round(2000000 * .6 * mult(i) / mult(i - 1) / 1000) * 1000
    check('지난주에 못 잡았으면 체력이 줄어요(최소 0.6배)', d.get('hp') == want, f"hp={d.get('hp')} want={want}")
    check('화면 오류 없음 ⑤', not pg.errs, pg.errs)
    ctx.close()
    # 월요일 첫 접속 시 지난주 공격권 환급. 확인 전 재접속해도 중복 지급하지 않음.
    ctx, pg = page(b)
    pg.goto(U); pg.wait_for_timeout(700)
    signup(pg, '김단비', '5', '4321')
    pg.wait_for_timeout(3200)
    key, data = next(iter(store(pg,'sm_students/').items()))
    pg.goto('about:blank')
    pg.goto(U); pg.wait_for_timeout(600)
    seed(pg,{key:{**data,'bt':8,'btw':prev_w,'gold':1000,'btReceipt':None}})
    login(pg,'김단비','4321')
    pg.wait_for_selector('#btReceipt:visible',timeout=4000)
    check('첫 접속 8장 → 800골드', '8장 → 800골드' in pg.inner_text('#btAmount'))
    pg.locator('#btReceipt .gbox').screenshot(path=os.path.join(os.environ.get('TEMP', HERE),'bt-receipt.png'))
    saved(pg,lambda s:s.get('gold')==1800)
    pg.reload();pg.wait_for_timeout(600);login(pg,'김단비','4321')
    check('확인 전에는 다시 표시하고 지급은 한 번만', pg.is_visible('#btReceipt') and pg.evaluate('__smTest.st().gold')==1800)
    pg.click('#btOk');pg.wait_for_timeout(900)
    pg.reload();pg.wait_for_timeout(600);login(pg,'김단비','4321')
    check('확인 후 다시 표시하지 않음', pg.is_hidden('#btReceipt') and pg.evaluate('__smTest.st().gold')==1800)
    check('첫 접속 화면 오류 없음',not pg.errs,pg.errs)
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요'); sys.exit(0 if ok else 1)
