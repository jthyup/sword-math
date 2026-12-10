# 마무리 확정(killedAt)이 안 붙어도 체력이 0이면 보상을 자동으로 받아요(v1.8.10): python tools/test_bossrw.py
from testlib import *
import datetime as dt, time
U = serve(8873); ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + ('' if cond or not info else ' → ' + str(info)))
KST = dt.timezone(dt.timedelta(hours=9))
def wk(d):
    k = d.astimezone(KST); m = k.date() - dt.timedelta(days=k.weekday()); return 'w' + m.strftime('%Y%m%d')
cur_w = wk(dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=8))
key = f'sm_boss/c3_2_{cur_w}'
def seed(pg, docs):
    pg.evaluate("d=>{const o=JSON.parse(localStorage.__fbmock_store||'{\"users\":{},\"docs\":{}}');Object.assign(o.docs,d);localStorage.__fbmock_store=JSON.stringify(o)}", docs)
def me_rec(pg):
    return [v.get('def', v) for v in store(pg, 'sm_students/').values()]
with sync_playwright() as p:
    b = browser(p)
    for name, c, last_me, want in (('2번 공격+마지막 일격', 2, True, True), ('1번 공격', 1, False, False)):
        ctx = b.new_context(viewport={'width': 1280, 'height': 900}); ctx.add_init_script(MOCK); ctx.add_init_script('window.__txFail=1')
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(U); pg.wait_for_timeout(600); signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(1500)
        uid = [k.split('/')[1] for k in store(pg, 'sm_students/')][0]
        f0 = me_rec(pg)[0].get('frag', 0); now = int(time.time() * 1000)
        by = {uid: {'n': '가람', 'd': 300000, 'c': c, 't': now if last_me else now - 60000}, 'other': {'n': '친구', 'd': 400000, 'c': 5, 't': now - 30000 if last_me else now}}
        seed(pg, {key: {'k': 'tree', 'hp': 700000, 'dmg': 700000, 'by': by, 'last': '', 'lastN': '', 'killedAt': ''}})
        pg.reload(); pg.wait_for_timeout(600)
        if pg.is_visible('#liName'): login(pg, '김가람', '1111')
        pg.wait_for_timeout(3000)
        r = me_rec(pg)[0]; bd = store(pg, key)[key]
        check(f'[{name}] 확정이 안 붙은 상태(시험용으로 막음)', not bd.get('killedAt'))
        check(f'[{name}] 보상 ' + ('받음' if want else '없음(2번부터)'), (r.get('frag', 0) > f0) == want and r.get('brw') == key.split('/')[1], f"frag {f0}->{r.get('frag')} brw={r.get('brw')}")
        if want: check(f'[{name}] 보스 슬레이어', r.get('bslN', 0) == 1, r.get('bslN'))
        check(f'[{name}] 오류 없음', not errs, errs[:2])
        ctx.close()
print('\n모두 통과!' if ok else '\n실패'); sys.exit(0 if ok else 1)
