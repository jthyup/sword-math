# 담임 선생님: 「📚 범위」 버튼(탭 화면 맨 위 줄·게임 화면 상태창)과 문제 창 단원 이름으로 우리 반 문제 범위 바꾸기
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
ok = True
def check(nm, c, x=''):
    global ok
    print(('  OK ' if c else '  XX ') + nm, x if not c else ''); ok = ok and bool(c)
EM = 'kim.teacher@gmail.com'
SEED = """(()=>{const st=JSON.parse(localStorage.getItem('__fbmock_store')||'{"users":{},"docs":{}}');
 st.docs['sm_teachers/g_%s']={status:'approved',school:'main',grade:3,cls:2,name:'김선생',email:'%s'};
 st.docs['sm_settings/c3_2']={units:['a1','a2','a3','a4','a5','a6'],bsSeen:true,signup:true};localStorage.setItem('__fbmock_store',JSON.stringify(st))})()""" % (EM, EM)
def login(b, U, room):
    ctx = b.new_context(viewport={'width': 1280, 'height': 900})
    ctx.add_init_script('window.__trKeep=1' + (';window.__roomOn=1' if room else '')); ctx.add_init_script(MOCK)
    pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.goto(U); pg.wait_for_timeout(600); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(1200)
    pg.evaluate(f"window.__googleEmail='{EM}'"); pg.click('#teacherLogin'); pg.wait_for_timeout(2500)
    if room and pg.is_visible('#hHome'): pg.click('#hHome'); pg.wait_for_timeout(800)
    pg.wait_for_timeout(1200); return pg
with sync_playwright() as p:
    b = browser(p); U = serve(8854)
    # 1) 탭 화면(지금 본 서버 모습)
    pg = login(b, U, False)
    check('[탭 화면] 전체화면 버튼 옆에 「📚 3-2반 범위」 버튼', pg.is_visible('#rngTop') and '3-2반 범위' in pg.inner_text('#rngTop'))
    print('   버튼 글:', pg.inner_text('#rngTop'))
    pg.screenshot(path=os.path.join(OUT, 'rng_classic.png'), clip={'x': 0, 'y': 0, 'width': 1280, 'height': 320})
    pg.click('#rngTop'); pg.wait_for_timeout(400)
    check('[탭 화면] 누르면 범위 창(지금 범위로 시작, 단계 표시 없음)', pg.is_visible('#trModal') and '바꾸기' in pg.inner_text('#trT') and not pg.is_visible('#trModal .obsteps') and '6개 단원' in pg.inner_text('#trSum') and '3학년 1학기' in pg.inner_text('#rngTop'), pg.inner_text('#trSum'))
    pg.locator('#trModal .gbox').screenshot(path=os.path.join(OUT, 'rng_modal.png'))
    pg.click('#trClose'); pg.wait_for_timeout(200)
    check('닫기 버튼', not pg.is_visible('#trModal'))
    pg.click('#rngTop'); pg.wait_for_timeout(300); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    check('Esc로 닫기', not pg.is_visible('#trModal'))
    pg.click('[data-tab="forge"]'); pg.wait_for_timeout(800)
    if pg.is_visible('#qFab'): pg.click('#qFab'); pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT, 'rng_q.png'))
    check('[문제 창] 단원 이름이 「범위 ✏️」 버튼', pg.locator('#q .rngq').count() == 1)
    pg.click('#q .rngq'); pg.wait_for_timeout(300)
    check('[문제 창] 누르면 범위 창', pg.is_visible('#trModal'))
    pg.click('[data-trq="grade"]'); pg.wait_for_timeout(200); pg.click('#trSave'); pg.wait_for_timeout(800)
    v = list(store(pg, 'sm_settings/c3_2').values())[0]
    check('3학년 전체로 저장', len(v['units']) > 6 and all(U_.startswith(('a', 'b')) for U_ in v['units']), v['units'])
    check('창 닫히고 버튼 글이 「3학년 전체」', not pg.is_visible('#trModal') and '3학년 전체' in pg.inner_text('#rngTop'), pg.inner_text('#rngTop'))
    check('기초학력 안내 창은 안 떠요', not pg.is_visible('#bsModal'))
    check('[탭 화면] 오류 없음', not pg.errs, pg.errs)
    # 2) 게임 화면(대장간 방)
    pg = login(b, U, True)
    check('[게임 화면] 상태창에 「📚 3-2반 범위」', pg.is_visible('#hRng') and '3-2반 범위' in pg.inner_text('#hRng'), pg.inner_text('#hRng'))
    pg.screenshot(path=os.path.join(OUT, 'rng_hud.png'), clip={'x': 0, 'y': 0, 'width': 1280, 'height': 120})
    pg.click('#hRng'); pg.wait_for_timeout(400)
    check('[게임 화면] 누르면 범위 창', pg.is_visible('#trModal') and '바꾸기' in pg.inner_text('#trT'))
    check('[게임 화면] 오류 없음', not pg.errs, pg.errs)
    # 3) 창조주: 「📚 출제 범위」 → 관리 탭 출제 범위
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); ctx.add_init_script(MOCK); pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.goto(U); pg.wait_for_timeout(900); pg.evaluate("window.__googleEmail='donnie05124@gmail.com'"); pg.click('#teacherLogin'); pg.wait_for_timeout(2500)
    check('[창조주] 「📚 출제 범위」 버튼', pg.is_visible('#rngTop') and '출제 범위' in pg.inner_text('#rngTop'))
    pg.screenshot(path=os.path.join(OUT, 'rng_admin.png'), clip={'x': 0, 'y': 0, 'width': 1280, 'height': 200})
    pg.click('#rngTop'); pg.wait_for_timeout(600)
    check('[창조주] 누르면 관리 탭 출제 범위', pg.is_visible('#saveRange'))
    check('[창조주] 오류 없음', not pg.errs, pg.errs)
    b.close()
print('통과' if ok else '실패'); sys.exit(0 if ok else 1)
