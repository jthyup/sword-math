# 랭킹(최고 무기 등) 얇은 줄 + 1~3등 강조 + 11등 밖이면 내 줄 맨 아래 고정
# python tools/test_rankslim.py [스크린샷 폴더]
from testlib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
U = serve(8878); ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + ('' if cond or not info else ' → ' + str(info)))
NAMES = ['치킨','rkdPwns','김윤우','2불꽃','hi 3-4','야말','김민쥐','3학년4반','20','1441','박은산','24dnsgh']
BESTS = [72,65,61,55,48,44,40,37,33,30,26,22]
def run(p, n, shot):
    b = browser(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 1000}); ctx.add_init_script('window.__roomOn=1;' + MOCK + """
    ;(() => {
      const api=window.__fbMock.FF, listen=api.onSnapshot;
      window.rankWatch={starts:0,active:0};
      api.onSnapshot=(ref,...args)=>{
        const off=listen(ref,...args);
        if(ref.col!=='sm_rank')return off;
        rankWatch.starts++;rankWatch.active++;
        return ()=>{rankWatch.active--;off()};
      };
    })();
    """)
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(U); pg.wait_for_timeout(600); signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(1500)
    d = {f'sm_rank/z{i}': {'nick': NAMES[i], 'best': BESTS[i], 'grade': 3, 'cls': 2, 'school': 'main'} for i in range(n)}
    pg.evaluate("d=>{const o=JSON.parse(localStorage.__fbmock_store||'{\"users\":{},\"docs\":{}}');Object.assign(o.docs,d);localStorage.__fbmock_store=JSON.stringify(o)}", d)
    pg.reload(); pg.wait_for_timeout(600)
    if pg.is_visible('#liName'): login(pg, '김가람', '1111')
    pg.wait_for_timeout(2500); pg.evaluate("setTab('rank')"); pg.wait_for_timeout(400)
    if pg.is_visible('#nickIn'): pg.fill('#nickIn', '가람이'); pg.click('#nickForm button'); pg.wait_for_timeout(800)
    pg.click('[data-rtab="best"]'); pg.wait_for_timeout(1500)
    pg.locator('#rankCard').screenshot(path=os.path.join(OUT, shot))
    return pg, ctx, errs
with sync_playwright() as p:
    pg, ctx, errs = run(p, 12, 'rankslim_pin.png')
    rows = pg.locator('.ranklist.slim li:not(.rkgap)')
    check('10명 + 내 줄', rows.count() == 11, rows.count())
    pin = pg.locator('.ranklist.slim li.pin')
    check('내 줄이 맨 아래 고정(13등)', pin.count() == 1 and pin.locator('.rk').inner_text() == '13' and '가람이' in pin.inner_text(), pin.inner_text() if pin.count() else '')
    check('아래 「내 순위」 글은 숨김', pg.inner_text('#rankMe').strip() == '', pg.inner_text('#rankMe'))
    check('1등 줄 강조', pg.locator('.ranklist.slim li.r1').count() == 1)
    check('랭킹 연결 1개', pg.evaluate('rankWatch.active') == 1)
    starts = pg.evaluate('rankWatch.starts')
    pg.click('[data-rtab="week"]'); pg.wait_for_timeout(1200); pg.click('[data-rtab="best"]'); pg.wait_for_timeout(1500)
    check('같은 학교 종목 변경 시 재연결 없음', pg.evaluate('rankWatch.starts') == starts)
    check('탭을 오가도 내 줄 유지', pg.locator('.ranklist.slim li.pin').count() == 1)
    pg.evaluate("setTab('forge')")
    check('대장간에서 랭킹 연결 해제', pg.evaluate('rankWatch.active') == 0)
    pg.reload(); pg.wait_for_timeout(2200)
    if pg.is_visible('#liName'): login(pg, '김가람', '1111')
    pg.wait_for_timeout(1500)
    check('별명이 있는 학생도 대장간 접속 시 랭킹 요청 없음', pg.evaluate('rankWatch.starts') == 0)
    pg.evaluate("setTab('rank')")
    pg.wait_for_timeout(1000)
    check('재입장 시 다시 연결', pg.evaluate('rankWatch.active') == 1)
    check('오류 없음', not errs, errs[:2]); ctx.close()
    pg, ctx, errs = run(p, 5, 'rankslim_in.png')
    check('10등 안이면 고정 줄 없음', pg.locator('.ranklist.slim li.pin').count() == 0)
    check('목록 안 내 줄 강조', pg.locator('.ranklist.slim li.me').count() == 1)
    check('오류 없음', not errs, errs[:2]); ctx.close()
print('\n모두 통과!' if ok else '\n실패'); sys.exit(0 if ok else 1)
