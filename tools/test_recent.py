# 최근 10문제 O/X·푼 시간 시험(v1.8.2): python tools/test_recent.py
from testlib import *
U = serve(8852); ok = True
def check(name, cond, extra=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + (f'  {extra}' if extra and not cond else ''))
def wrong(pg):
    a = pg.evaluate("String(__smTest.ans())"); ch = pg.evaluate("__smTest.choices()")
    if ch:
        L = [str(c) for c in ch]; pg.click(f'[data-ch="{[i for i, c in enumerate(L) if c != a][0]}"]')
    else:
        pg.fill('#ans', str(int(float(a)) + 1) if a.replace('.', '', 1).isdigit() else '1'); pg.press('#ans', 'Enter')
def close_ex(pg):
    pg.wait_for_selector('#exlOk:enabled', timeout=8000); pg.click('#exlOk'); pg.wait_for_timeout(100)
def rq(pg):
    d = store(pg, 'sm_students/'); return next(iter(d.values()), {}).get('rq', [])
with sync_playwright() as p:
    b = browser(p); ctx, pg = page(b)
    pg.goto(U); pg.wait_for_timeout(900)
    signup(pg, '김가람', '1', '1111')
    pg.wait_for_timeout(4000); solve(pg)                      # 1: 4초 생각하고 맞힘
    wrong(pg); close_ex(pg)                                   # 2: 바로 틀림 → ⚡
    pg.wait_for_timeout(1500); wrong(pg); close_ex(pg)        # 3: 1.5초 만에 틀림 → ⚡
    # 4: 화면을 3초 껐다 켜도 그 시간은 빼요 (1초 + 꺼짐 3초 + 1초 ≈ 2초)
    pg.wait_for_timeout(1000)
    pg.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'hidden'});document.dispatchEvent(new Event('visibilitychange'))}")
    pg.wait_for_timeout(3000)
    pg.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'visible'});document.dispatchEvent(new Event('visibilitychange'))}")
    pg.wait_for_timeout(1000); solve(pg)
    for _ in range(9): solve(pg)                              # 5~13: 빨리 맞힘 (맞으면 ⚡ 아님)
    pg.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'hidden'});document.dispatchEvent(new Event('visibilitychange'))}")
    pg.wait_for_timeout(1500)
    R = rq(pg)
    check('최근 기록은 10개까지만 저장돼요', len(R) == 10, len(R))
    # 처음 4개 중 뒤 3개(2,3,4번)가 남았는지는 13문제라 잘렸으니, 따로 살펴봐요: 10개 = 4~13번
    first = R[0] if R else {}
    check('화면을 끈 시간은 빼고 재요 (약 2초)', 1.5 <= first.get('s', 0) <= 3.5, first)
    check('맞힌 문제는 O로 저장돼요', all(x['o'] == 1 for x in R), [x['o'] for x in R])
    check('문제·정답·학생 답·단원이 같이 저장돼요', all(x['q'] and x['a'] and x['m'] and x['u'] for x in R))
    # 앞쪽 틀린 기록 확인용: 처음부터 다시, 10개 안에 남게
    ctx.close(); ctx, pg = page(b); pg.goto(U); pg.wait_for_timeout(900)
    signup(pg, '이나래', '2', '2222')
    pg.wait_for_timeout(4000); solve(pg)
    wrong(pg); close_ex(pg)
    pg.wait_for_timeout(1500); wrong(pg); close_ex(pg)
    pg.wait_for_timeout(6500); wrong(pg); close_ex(pg)       # 천천히 생각하고 틀림 → ⚡ 아님
    pg.wait_for_timeout(500)
    pg.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'hidden'});document.dispatchEvent(new Event('visibilitychange'))}")
    pg.wait_for_timeout(1500)
    R = rq(pg); s = [x['s'] for x in R]
    check('4문제가 순서대로 저장돼요', [x['o'] for x in R] == [1, 0, 0, 0], R)
    check('걸린 시간이 맞아요 (약 5초 / 0초 / 1.5초 / 6.5초)', len(s) == 4 and 4.5 <= s[0] <= 6 and s[1] < 1 and 1.2 <= s[2] <= 2.3 and 6 <= s[3] <= 7.5, s)
    check('해설 창 5초는 다음 문제 시간에 안 들어가요', len(s) == 4 and s[2] < 3, s)
    # 문제 도중 상점 탭에 3초 다녀와도 그 시간은 빼요 (1초 + 상점 3초 + 1초 ≈ 2초)
    pg.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'visible'});document.dispatchEvent(new Event('visibilitychange'))}")
    pg.wait_for_timeout(1000)
    pg.evaluate("document.querySelector('[data-tab=shop]').click()"); pg.wait_for_timeout(3000); pg.evaluate("window.smRoom?smRoom(0):document.querySelector('[data-tab=forge]').click()"); pg.wait_for_timeout(1000)  # 예시판은 대장간 탭이 방을 띄워서 방 끄고 돌아와요
    solve(pg)
    pg.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'hidden'});document.dispatchEvent(new Event('visibilitychange'))}")
    pg.wait_for_timeout(1500)
    R2 = rq(pg)
    check('다른 탭(상점)에 다녀온 시간은 빼요 (약 2초)', len(R2) == 5 and 1.5 <= R2[-1]['s'] <= 3.2, R2[-1] if R2 else None)
    data = pg.evaluate("localStorage.__fbmock_store")
    # 선생님(창조주) 화면
    ctx2, ad = page(b, 1100, 1000); ad.goto(U); ad.wait_for_timeout(500)
    ad.evaluate("d=>{const s=JSON.parse(d);const o=JSON.parse(localStorage.__fbmock_store||'{}');o.docs=s.docs;localStorage.__fbmock_store=JSON.stringify(o)}", data)
    ad.reload(); ad.wait_for_timeout(900); admin(ad)
    ad.click('[data-asub="ros"]'); ad.wait_for_timeout(500)
    sd = ad.locator('[data-sd]').filter(has_text='이나래').first; sd.click(); ad.wait_for_timeout(400)
    body = ad.inner_text('#sdBody')
    check('학생 창에 「최근 10문제」가 보여요', '최근 10문제' in body)
    cells = ad.locator('#sdBody .rqc')
    check('O/X 칸이 5개 보여요', cells.count() == 5, cells.count())
    txt = [cells.nth(i).inner_text().replace('\n', ' ') for i in range(cells.count())]
    check('맞은 건 O, 틀린 건 X', [t.split()[0] for t in txt] == ['O', 'X', 'X', 'X', 'O'], txt)
    fast = [('⚡' in cells.nth(i).inner_text()) or cells.nth(i).locator('img[alt="⚡"]').count() > 0 for i in range(cells.count())]  # ⚡는 도트 아이콘 그림으로 바뀔 수 있어요
    check('빨리 틀린 2개만 ⚡ (천천히 틀린 건 아님)', fast == [False, True, True, False, False], txt)
    check('평균 시간과 ⚡ 횟수 요약', '평균' in body and '너무 빨리 틀림 2번' in body)
    cells.nth(1).click(); ad.wait_for_timeout(300)
    check('칸을 누르면 문제와 학생 답·정답이 보여요', ad.locator('#sdBody .rqinfo').count() == 1 and '정답' in ad.inner_text('#sdBody .rqinfo'))
    ad.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'recent.png'))
    cells.nth(1).click(); ad.wait_for_timeout(300)
    check('같은 칸을 한 번 더 누르면 닫혀요', ad.locator('#sdBody .rqinfo').count() == 0)
    check('화면 오류 없음', not pg.errs and not ad.errs, (pg.errs + ad.errs)[:3])
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요')
