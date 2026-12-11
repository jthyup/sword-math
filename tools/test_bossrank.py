# 주간 보스 랭킹(딜·공격 횟수) + 보스 슬레이어·보스 최강 딜러 칭호 + 대장간 방 머리 위 칭호 (v1.10.1)
# python tools/test_bossrank.py [스크린샷 폴더]
from testlib import *
import datetime as dt, time
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
U = serve(8874); ok = True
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
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); ctx.add_init_script('window.__roomOn=1;' + MOCK)
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(U); pg.wait_for_timeout(600); signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(1500)
    uid = [k.split('/')[1] for k in store(pg, 'sm_students/')][0]
    now = int(time.time() * 1000)
    by = {uid: {'n': '가람', 'd': 500000, 'c': 4, 't': now},
          'f1': {'n': '번개망치', 'd': 300000, 'c': 9, 't': now - 30000},
          'f2': {'n': '불꽃검', 'd': 150000, 'c': 2, 't': now - 60000}}
    seed(pg, {key: {'k': 'tree', 'hp': 900000, 'dmg': 950000, 'by': by, 'last': uid, 'lastN': '가람', 'killedAt': ''}})
    pg.reload(); pg.wait_for_timeout(600)
    if pg.is_visible('#liName'): login(pg, '김가람', '1111')
    pg.wait_for_timeout(3000)
    r = me_rec(pg)[0]
    check('막타 → 보스 슬레이어 1번', r.get('bslN') == 1, r.get('bslN'))
    check('딜 1등 → 보스 최강 딜러 1번', r.get('bdN') == 1, r.get('bdN'))
    # 랭킹: 별명 정하고 주간 보스 탭
    pg.evaluate("setTab('rank')"); pg.wait_for_timeout(400)
    if pg.is_visible('#nickIn'): pg.fill('#nickIn', '가람이'); pg.click('#nickForm button'); pg.wait_for_timeout(800)
    check('주간 보스 탭 보임', pg.is_visible('[data-rtab="boss"]'))
    pg.click('[data-rtab="boss"]'); pg.wait_for_timeout(400)
    names = pg.locator('.bossrank .nk').all_inner_texts()
    check('딜 순위: 가람 > 번개망치 > 불꽃검', [(n[1:] if n.startswith('나가') else n).split(' ')[0].strip() for n in names] == ['가람', '번개망치', '불꽃검'], names)
    check('학교·학년·반 버튼 숨김', not pg.is_visible('#rscBar'))
    pg.locator('#rankCard').screenshot(path=os.path.join(OUT, 'bossrank_d.png'))
    pg.click('[data-bossrk="c"]'); pg.wait_for_timeout(300)
    names = pg.locator('.bossrank .nk').all_inner_texts()
    check('공격 횟수: 번개망치(9) > 가람(4) > 불꽃검(2)', [(n[1:] if n.startswith('나가') else n).split(' ')[0].strip() for n in names] == ['번개망치', '가람', '불꽃검'], names)
    pg.locator('#rankCard').screenshot(path=os.path.join(OUT, 'bossrank_c.png'))
    pg.click('[data-rtab="best"]'); pg.wait_for_timeout(500)
    check('다른 탭으로 가면 학교·학년·반 버튼 다시 보임', pg.is_visible('#rscBar'))
    # 칭호 고르기
    pg.evaluate("openPE('prof')"); pg.wait_for_timeout(400)
    check('칭호 「보스 슬레이어」 열림', pg.is_enabled('[data-pf="title"][data-v="slayer"]'))
    check('칭호 「보스 최강 딜러」 열림', pg.is_enabled('[data-pf="title"][data-v="dealer"]'))
    pg.click('[data-pf="title"][data-v="slayer"]'); pg.wait_for_timeout(300)
    pg.locator('.pfcard').screenshot(path=os.path.join(OUT, 'bossrank_prof.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    if pg.is_visible('#eqBack'): pg.evaluate("document.getElementById('eqBack').click()")
    pg.evaluate("setTab('forge')"); pg.wait_for_timeout(1500)
    t = pg.locator('#roomTtl')
    check('대장간 방 머리 위 칭호', t.is_visible() and '보스 슬레이어' in t.inner_text(), t.inner_text() if t.count() else '')
    pg.locator('#room').screenshot(path=os.path.join(OUT, 'bossrank_room.png'))
    # 11등 밖이면 맨 아래에 내 줄 고정
    by2 = dict(by); by2[uid] = {'n': '가람', 'd': 1000, 'c': 1, 't': now}
    for i in range(14): by2[f'z{i}'] = {'n': f'친구{i+1}', 'd': 400000 - i * 25000, 'c': 20 - i, 't': now}
    seed(pg, {key: {'k': 'tree', 'hp': 9000000, 'dmg': 3000000, 'by': by2}})
    pg.reload(); pg.wait_for_timeout(600)
    if pg.is_visible('#liName'): login(pg, '김가람', '1111')
    pg.wait_for_timeout(2500); pg.evaluate("setTab('rank')"); pg.wait_for_timeout(400)
    pg.click('[data-rtab="boss"]'); pg.wait_for_timeout(400)
    pin = pg.locator('.bossrank li.pin')
    check('11등 밖이면 내 줄이 맨 아래에 고정', pin.count() == 1 and '가람' in pin.inner_text() and pin.locator('.rk').inner_text() == '17', pin.inner_text() if pin.count() else '')
    check('학생은 10명 + 내 줄만', pg.locator('.bossrank li .nk').count() == 11, pg.locator('.bossrank li .nk').count())
    pg.locator('#rankCard').screenshot(path=os.path.join(OUT, 'bossrank_pin.png'))
    check('오류 없음', not errs, errs[:2])
    ctx.close()
print('\n모두 통과!' if ok else '\n실패'); sys.exit(0 if ok else 1)
