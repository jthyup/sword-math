# 🛠 슈퍼 패널(교사·창조주 전용 관리자 디버그): python tools/test_super.py [스크린샷 폴더]
# 창조주로 「슈퍼 패널」 버튼 → 재화·강화 단계·해금·보스 원킬·탑 층·정답 보기/처리·단원 소환·콤보·꾸미기 미리보기·스냅샷
# → 끝내면 원래 기록, 서버(sm_tplay·sm_rank·sm_boss)엔 아무것도 안 써짐
# 담임에게도 버튼, 학생·로그인 전·체험 모드엔 버튼이 없고 억지로 만들어 눌러도 안 열림
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
ok = True
def check(nm, c, x=''):
    global ok
    print(('  OK ' if c else '  XX ') + nm, x if not c else ''); ok = ok and bool(c)
def docs(pg):  # 가짜 서버의 선생님 기록·랭킹·보스 문서(아직 없으면 빈 것)
    return pg.evaluate("(()=>{try{const d=JSON.parse(localStorage.__fbmock_store||'{}').docs||{};return JSON.stringify(Object.entries(d).filter(([k])=>/^sm_(tplay|rank|boss|top)\\//.test(k)))}catch(e){return ''}})()")
def su(pg): return pg.evaluate("__smTest.su()")
def ev(pg, js, t=250): pg.evaluate(js); pg.wait_for_timeout(t)
def opn(pg, nm):  # 패널 안 접힌 칸 열기
    pg.evaluate("n=>{for(const d of document.querySelectorAll('#suPanel details'))if(d.querySelector('summary').textContent.includes(n))d.open=true}", nm)
with sync_playwright() as p:
    b = browser(p); U = serve(8879)
    # ── 창조주 ──
    ctx, pg = page(b, 1280, 900)
    pg.goto(U); pg.wait_for_timeout(800); admin(pg); pg.wait_for_timeout(1200)
    if pg.is_visible('#hHome'): pg.click('#hHome'); pg.wait_for_timeout(600)
    before = pg.evaluate("JSON.stringify({L:__smTest.su().L,gold:__smTest.su().gold,best:__smTest.su().best})")
    docs0 = docs(pg)
    check('창조주: 테스트 모드 전에도 「슈퍼 패널」 버튼', pg.is_visible('#suFab') and '슈퍼 패널' in pg.inner_text('#suFab') and not su(pg)['test'])
    check('예전 진입(테스트 모드 버튼) 없음', pg.locator('#testOn, #suOpenBtn').count() == 0)
    pg.screenshot(path=os.path.join(OUT, 'super_home.png'))
    for i in range(5): pg.click('.bmark img', force=True); pg.wait_for_timeout(60)
    pg.wait_for_timeout(300); check('로고 5번은 이제 안 통함', not su(pg)['test'])
    pg.click('#suFab'); pg.wait_for_timeout(800)
    s = su(pg)
    check('버튼 → 테스트 모드 + 패널', s['test'] and pg.is_visible('#suPanel'), s)
    pg.screenshot(path=os.path.join(OUT, 'super_panel.png'))
    # 접기/열기
    pg.click('#suMin'); pg.wait_for_timeout(150); check('접기', not pg.is_visible('#suPanel'))
    pg.click('#suFab'); pg.wait_for_timeout(150); check('다시 열기', pg.is_visible('#suPanel'))
    # 재화
    pg.fill('[data-sucur="gold"]', '12345'); pg.click('[data-suset="gold"]'); pg.wait_for_timeout(200)
    check('골드 직접 입력', su(pg)['gold'] == 12345, su(pg)['gold'])
    pg.click('[data-sumax="tk"]'); pg.wait_for_timeout(200); check('강화권 최대', su(pg)['tk'] == 9999999)
    pg.click('#suAllMax'); pg.wait_for_timeout(200); tw = pg.evaluate("__smTest.twg()")
    check('모두 최대(메달·입장권)', tw['med'] == 9999999 and tw['tk'] == 20, tw)
    # 강화 단계
    pg.fill('#suL', '137'); pg.click('#suLGo'); pg.wait_for_timeout(2600)
    check('강화 단계 +137', su(pg)['L'] == 137, su(pg)['L'])
    check('화면 숫자도 +137', '+137' in pg.inner_text('#lvl'))
    pg.click('[data-sul="180"]'); pg.wait_for_timeout(2600); check('+180 버튼', su(pg)['L'] == 180)
    # 100% 성공 / 파괴 방지
    pg.check('#suWin'); pg.wait_for_timeout(150)
    check('100% 성공 → 확률표', pg.inner_text('#pUp').strip() == '100%' and pg.evaluate("document.getElementById('forceWin').checked"))
    pg.uncheck('#suWin'); pg.check('#suNoBoom'); pg.wait_for_timeout(150)
    check('파괴 방지 → 파괴 0%', pg.inner_text('#pBoom').strip() == '0%', pg.inner_text('#pBoom'))
    # 실제 강화 버튼 6번(파괴 안 됨)
    for i in range(6):
        pg.evaluate("document.getElementById('hammer').click()"); pg.wait_for_timeout(1400)
    check('파괴 방지 중 강화해도 +180 이상 유지', su(pg)['L'] >= 180, su(pg)['L'])
    pg.uncheck('#suNoBoom')
    # 전체 해금
    opn(pg, '전체 해금'); pg.click('#suUnlock'); pg.wait_for_timeout(300)
    check('해금 메시지', '해금' in pg.inner_text('#suMsg'))
    # 꾸미기 미리보기
    opn(pg, '꾸미기'); w0 = su(pg)['wear']
    pg.select_option('[data-suwear="hat"]', 'hat_crown'); pg.wait_for_timeout(200)
    pg.select_option('[data-suwear="aura"]', 'aura_s5'); pg.wait_for_timeout(200)
    w1 = su(pg)['wear']; check('미리보기 겹쳐 입기(왕관+오라)', w1.get('hat') == 'hat_crown' and w1.get('aura') == 'aura_s5', w1)
    pg.click('#suWearOff'); pg.wait_for_timeout(200); check('미리보기 해제 → 원래 옷', su(pg)['wear'] == w0, (su(pg)['wear'], w0))
    # 문제: 정답 보기·소환·바로 정답
    opn(pg, '문제'); pg.check('#suAnsOn'); pg.wait_for_timeout(150)
    a = pg.inner_text('#suAns'); check('정답 보기', a and a == str(pg.evaluate("String(__smTest.ans())")), (a,))
    pg.select_option('#suUnit', 'b2'); pg.select_option('#suKind', 'wp'); pg.click('#suSum'); pg.wait_for_timeout(300)
    c = su(pg)['cur']; check('3-2 나눗셈 문장제 소환', c['unit'] == 'b2' and c['wp'], c)
    check('보기 문제 정답 단추 초록 테두리', pg.locator('#choices button.suok').count() == 1)
    pg.select_option('#suKind', ''); pg.click('#suSum'); pg.wait_for_timeout(300)
    c = su(pg)['cur']; check('보통 문제 소환', c['unit'] == 'b2' and not c['wp'], c)
    pg.screenshot(path=os.path.join(OUT, 'super_question.png'))
    cb0 = su(pg)['combo']; pg.click('#suOk'); pg.wait_for_timeout(400)
    check('바로 정답 처리 → 콤보 +1', su(pg)['combo'] == cb0 + 1, (cb0, su(pg)['combo']))
    # 콤보
    opn(pg, '콤보'); pg.click('[data-sucb="21"]'); pg.wait_for_timeout(300)
    check('21콤보 + 연출', su(pg)['combo'] == 21 and 't3' in pg.get_attribute('#combo', 'class'))
    pg.screenshot(path=os.path.join(OUT, 'super_combo.png'))
    # 보스 원킬
    opn(pg, '보스'); pg.select_option('#suBossK', '2'); pg.select_option('#suBossR', '1'); pg.click('#suBossGo'); pg.wait_for_timeout(800)
    s = su(pg); check('보스 고르기(심해 물정령)', s['boss'] == 'water', s['boss'])
    pg.check('#suOne'); pg.wait_for_timeout(100)
    pg.evaluate("document.getElementById('bEnter').click()"); pg.wait_for_timeout(2500)
    pg.evaluate("document.getElementById('bAtk').click()"); pg.wait_for_timeout(2500)
    s = su(pg); check('원킬 → 보스 체력 0', s['bossLeft'] == 0, (s['bossLeft'], s['bossHp']))
    pg.screenshot(path=os.path.join(OUT, 'super_boss.png'))
    pg.click('#suBossHeal'); pg.wait_for_timeout(500); s = su(pg); check('보스 체력 되살리기', s['bossLeft'] == s['bossHp'] and s['bossHp'] > 0, s)
    # 탑 층
    pg.fill('#suFl', '77'); pg.click('#suFlGo'); pg.wait_for_timeout(500); check('탑 77층', su(pg)['f'] == 77)
    # 스냅샷 내보내기·불러오기·초기화
    opn(pg, '스냅샷')
    with pg.expect_download() as dl: pg.click('#suExp')
    path = dl.value.path(); snap = json.load(open(path, encoding='utf-8'))
    check('JSON 내보내기', snap.get('app') == 'sword-math' and snap['S']['w']['L'] >= 180, list(snap.keys()))
    pg.click('#suFresh'); pg.wait_for_timeout(400); s = su(pg)
    check('처음 학생 상태', s['L'] == 0 and s['gold'] == 0 and s['best'] == 0, s)
    pg.set_input_files('#suImp', path); pg.wait_for_timeout(500)
    check('JSON 불러오기', su(pg)['L'] >= 180, su(pg)['L'])
    # 키보드가 게임으로 새지 않음
    pg.click('#suFl'); pg.keyboard.type('5'); check('패널 입력은 답 칸에 안 들어감', pg.input_value('#ans') == '')
    # 끝내기 → 원래대로, 서버엔 아무것도 안 써짐
    pg.evaluate("document.getElementById('testOff').click()"); pg.wait_for_timeout(1500)
    s = su(pg); after = json.dumps({'L': s['L'], 'gold': s['gold'], 'best': s['best']}, separators=(',', ':'))
    check('테스트 끝내기 → 원래 기록', json.loads(after) == json.loads(before), (before, after))
    check('끝내면 패널 숨김·버튼은 남음·원킬 꺼짐', not pg.is_visible('#suPanel') and pg.is_visible('#suFab') and not s['oneKill'] and s['boss'] != 'x')
    pg.wait_for_timeout(3000)
    docs1 = docs(pg)
    check('서버(선생님 기록·랭킹·보스)에 안 써짐', docs0 == docs1)
    check('오류 없음(창조주)', not pg.errs, pg.errs[:3])
    ctx.close()
    # ── 담임: 버튼 보임, 로그아웃하면 사라짐 ──
    EM = 'kim.teacher@gmail.com'
    ctx, pg = page(b, 1280, 900)
    pg.goto(U); pg.wait_for_timeout(800)
    pg.evaluate("d=>{const o=JSON.parse(localStorage.__fbmock_store||'{\"users\":{},\"docs\":{}}');Object.assign(o.docs,d);localStorage.__fbmock_store=JSON.stringify(o)}",
        {f'sm_teachers/g_{EM}': {'status': 'approved', 'school': 'main', 'grade': 3, 'cls': 2, 'name': '김선생', 'email': EM}})
    pg.reload(); pg.wait_for_timeout(1000)
    pg.evaluate(f"window.__googleEmail='{EM}'"); pg.click('#teacherLogin'); pg.wait_for_timeout(2500)
    check('담임: 「슈퍼 패널」 버튼', pg.is_visible('#suFab') and not su(pg)['test'])
    pg.screenshot(path=os.path.join(OUT, 'super_teacher.png'))
    pg.click('#suFab'); pg.wait_for_timeout(800)
    check('담임: 버튼 → 패널', su(pg)['test'] and pg.is_visible('#suPanel') and '테스트 중' in pg.inner_text('#suFab'))
    pg.click('#suEnd'); pg.wait_for_timeout(800)
    check('패널 「테스트 끝내기」 → 끝남', not su(pg)['test'] and not pg.is_visible('#suPanel') and '테스트 중' not in pg.inner_text('#suFab'))
    pg.evaluate("document.getElementById('logout').click()"); pg.wait_for_timeout(1500)
    check('로그아웃 → 버튼·패널이 지워짐', pg.locator('#suFab, #suPanel').count() == 0)
    check('오류 없음(담임)', not pg.errs, pg.errs[:3])
    ctx.close()
    # ── 로그인 전·학생: 버튼이 아예 없음, 억지로 만들어 눌러도 안 열림 ──
    ctx, pg = page(b, 1280, 900)
    pg.goto(U); pg.wait_for_timeout(800)
    check('로그인 전: 버튼 없음', pg.locator('#suFab').count() == 0)
    signup(pg, '김슈퍼', '1', '1111'); pg.wait_for_timeout(800)
    for i in range(6): pg.click('.bmark img', force=True); pg.wait_for_timeout(60)
    pg.wait_for_timeout(400)
    check('학생: 버튼·패널 없음', pg.locator('#suFab, #suPanel, #testOn, #suOpenBtn').count() == 0 and not su(pg)['test'])
    pg.evaluate("""(()=>{for(const id of ['suFab','testOn','suOpenBtn']){const e=document.createElement('button');e.id=id;document.body.appendChild(e);e.click()}
      document.getElementById('testbar').hidden=false;document.getElementById('forceWin').click()})()"""); pg.wait_for_timeout(600)
    s = su(pg)
    check('학생: 억지로 버튼을 만들어 눌러도 안 열림', not s['test'] and pg.locator('#suPanel').count() == 0 and s['gold'] == 0, s)
    check('학생: 강화 성공 확률도 그대로', pg.evaluate("document.getElementById('pUp').textContent.trim()") != '100%' or s['L'] == 0, s)
    check('오류 없음(학생)', not pg.errs, pg.errs[:3])
    ctx.close()
    # ── 휴대폰 가로 화면에서 패널이 화면 안에 ──
    ctx, pg = page(b, 844, 390)
    pg.goto(U); pg.wait_for_timeout(800); admin(pg); pg.wait_for_timeout(1000)
    if pg.is_visible('#hHome'): pg.click('#hHome'); pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(OUT, 'super_phone_btn.png'))
    pg.click('#suFab'); pg.wait_for_timeout(800); bx = pg.locator('#suPanel').bounding_box()
    check('휴대폰: 패널이 화면 안', bx and bx['y'] >= 0 and bx['x'] + bx['width'] <= 844, bx)
    pg.screenshot(path=os.path.join(OUT, 'super_phone.png'))
    ctx.close()
    b.close()
print('통과' if ok else '실패'); sys.exit(0 if ok else 1)
