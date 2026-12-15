# 2주 시즌 시험: 시즌 번호, 맞히면 시즌 점수, 랭킹 문서 sn_키, 시즌 탭, 지난 시즌 보상
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
ok = True
def check(nm, c, x=''):
    global ok
    print(('  OK ' if c else '  XX ') + nm, x if not c else ''); ok = ok and bool(c)
with sync_playwright() as p:
    b = browser(p); url = serve(8851)
    ctx, pg = page(b); pg.goto(url); pg.wait_for_timeout(800)
    signup(pg, '김가람', '1', '1111')
    n = pg.evaluate("[seasonNo(new Date('2026-01-05T00:30:00+09:00')),seasonNo(new Date('2026-01-18T23:00:00+09:00')),seasonNo(new Date('2026-01-19T00:30:00+09:00')),seasonNo(new Date('2026-12-14T09:00:00+09:00'))]") if pg.evaluate("typeof seasonNo") == 'function' else None
    print('   season nums', n)
    for _ in range(5): solve(pg)
    pg.evaluate("document.querySelector('[data-tab=\"rank\"]').click()"); pg.wait_for_timeout(800)
    if pg.locator('#nickIn').count():
        pg.fill('#nickIn', '시즌짱'); pg.press('#nickIn', 'Enter')
    pg.wait_for_timeout(3500)
    rk = store(pg, 'sm_rank/')
    D = ["2026-12-10T23:59:00+09:00", "2026-12-11T00:01:00+09:00", "2026-12-18T23:59:00+09:00", "2026-12-21T00:01:00+09:00", "2027-01-03T23:59:00+09:00", "2027-01-04T00:01:00+09:00"]
    sn = pg.evaluate("D=>D.map(x=>seasonNo(new Date(x)))", D)
    check('시즌 1은 12/11~12/18, 시즌 2는 12/21(월)부터 2주', sn == [0, 1, 1, 2, 2, 3], sn)
    sp = pg.evaluate("[seasonSpan(1).txt,seasonSpan(2).txt,seasonSpan(3).txt]")
    check('시즌 기간 글(주말 포함)', sp == ['12/11~12/20', '12/21~1/3', '1/4~1/17'], sp)
    keys = [k for v in rk.values() for k in v if k.startswith('sn_')]
    check('랭킹 문서에 시즌 점수(sn_s..)', keys and all(v.get(keys[0], 0) >= 1 for v in rk.values()), rk)
    pg.click('[data-rtab="season"]'); pg.wait_for_timeout(1200)
    check('시즌 탭: 시즌 번호·남은 시간', '시즌' in pg.inner_text('.seasonbar') and '끝까지' in pg.inner_text('.seasonbar'))
    check('시즌 탭에 내가 보여요', pg.locator('.ranklist li').count() >= 1, pg.inner_text('#rankBody')[:200])
    pg.locator('#rankCard').screenshot(path=os.path.join(OUT, 'season.png'))
    # 지난 시즌 보상: 지난 시즌 점수를 넣고 보상 다시 받게
    sk = keys[0]; prev = 's' + str(int(sk[4:]) - 1)
    pg.evaluate(f"(()=>{{const st=JSON.parse(localStorage.getItem('__fbmock_store'));for(const k in st.docs)if(k.startsWith('sm_rank/'))st.docs[k]['sn_{prev}']=50;localStorage.setItem('__fbmock_store',JSON.stringify(st))}})()")
    pg.evaluate("__smTest.hm({srw:''})"); tk0 = pg.evaluate("__smTest.cosSt().tk")
    pg.evaluate("__smTest.season()"); pg.wait_for_timeout(1200)
    st = pg.evaluate("__smTest.cosSt()")
    check('지난 시즌 학교 1등 → 강화권 +10, 배지(시즌 2부터)', st['tk'] == tk0 + (10 if pg.evaluate('seasonNo()') >= 2 else 0), (tk0, st['tk']))
    check('보상은 한 번만', (pg.evaluate("__smTest.season()"), pg.wait_for_timeout(800), pg.evaluate("__smTest.cosSt().tk"))[2] == tk0 + (10 if pg.evaluate('seasonNo()') >= 2 else 0))
    check('오류 없음', not pg.errs, pg.errs)
    b.close()
print('통과' if ok else '실패'); sys.exit(0 if ok else 1)
