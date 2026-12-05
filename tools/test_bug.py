# 버그 신고 시험(v1.7.0): python tools/test_bug.py
# 학생이 문제를 풀고 🐞 버그 신고를 보내면, 창조주 화면 「메시지·알림」에 뜨는지 봐요.
from testlib import *
U = serve(8843); ok = True
SHOT = os.environ.get('TEMP', HERE)
def check(name, cond):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name)
with sync_playwright() as p:
    b = browser(p); ctx, pg = page(b, 1100, 860)
    pg.goto(U); pg.wait_for_timeout(900)
    signup(pg, '김가람', '1', '1111')
    for _ in range(3): solve(pg)
    check('학생 화면에 🐞 버튼이 보여요', pg.is_visible('#bugOpen'))
    pg.click('#bugOpen'); pg.wait_for_timeout(300)
    check('분류를 고르기 전엔 보내기가 꺼져 있어요', pg.is_disabled('#bugSend'))
    pg.click('[data-bugcat="q"]'); pg.fill('#bugTx', '정답 12를 넣었는데 틀렸대요')
    pg.wait_for_timeout(200); pg.screenshot(path=os.path.join(SHOT, 'bug_student.png'))
    pg.click('#bugSend'); pg.wait_for_timeout(800)
    check('보내면 창이 닫히고 고맙다는 문구가 떠요', pg.is_hidden('#bugModal') and '보냈어요' in pg.inner_text('#fb'))
    bugs = store(pg, 'sm_bug/')
    v = list(bugs.values())[0] if bugs else {}
    check('신고가 서버에 저장돼요', len(bugs) == 1)
    check('방금 푼 문제 3개가 같이 가요', len(v.get('q', [])) == 3 and all(x['q'] for x in v['q']))
    check('분류·내용·버전이 들어가요', v.get('cat') == 'q' and '12' in v.get('tx', '') and v.get('v'))
    pg.click('#bugOpen'); pg.wait_for_timeout(200); pg.click('[data-bugcat="etc"]'); pg.click('#bugSend'); pg.wait_for_timeout(500)
    check('1분 안에 또 보내면 막아요', '1분 뒤' in pg.inner_text('#bugMsg') and len(store(pg, 'sm_bug/')) == 1)
    pg.keyboard.press('Escape')
    # 창조주 화면
    data = pg.evaluate("localStorage.__fbmock_store")  # 가짜 서버 내용을 창조주 브라우저로 옮겨요
    ctx2, ad = page(b, 1280, 1000); ad.goto(U); ad.wait_for_timeout(500)
    ad.evaluate("d=>{const s=JSON.parse(d);const o=JSON.parse(localStorage.__fbmock_store||'{}');o.docs=s.docs;localStorage.__fbmock_store=JSON.stringify(o)}", data)
    ad.reload(); ad.wait_for_timeout(900); admin(ad)
    ad.click('[data-asub="msg"]'); ad.wait_for_timeout(600)
    check('메시지·알림에 버그 신고가 떠요', ad.is_visible('#bugBox') and '정답 12를 넣었는데' in ad.inner_text('#bugBox'))
    check('관리 탭에 숫자 배지가 떠요', ad.locator('#tabAdmin .bugdot').count() == 1)
    ad.click('#bugBox details summary'); ad.wait_for_timeout(200)
    ad.screenshot(path=os.path.join(SHOT, 'bug_admin.png'))
    ctx2.grant_permissions(['clipboard-read', 'clipboard-write'])
    ad.click('[data-bugcopy]'); ad.wait_for_timeout(300)
    rep = ad.evaluate("navigator.clipboard.readText()")
    check('클로드용 복사에 이름이 없어요', '김가람' not in rep and '[소드매스 버그 신고]' in rep and '정답' in rep)
    print('--- 복사 미리보기 ---\n' + rep + '\n---')
    ad.click('[data-bugst]'); ad.wait_for_timeout(500)
    check('✅ 해결을 누르면 목록에서 빠져요', '새 신고가 없어요' in ad.inner_text('#bugBox') and ad.locator('#tabAdmin .bugdot').count() == 0)
    ad.click('#bugAllCk'); ad.wait_for_timeout(300)
    check('해결한 것도 보기로 다시 보여요', '정답 12를 넣었는데' in ad.inner_text('#bugBox'))
    check('화면 오류 없음', not pg.errs and not ad.errs)
    if pg.errs or ad.errs: print(pg.errs, ad.errs)
print('\n모두 통과!' if ok else '\n실패한 항목이 있어요.')
