# 비밀번호 새로 정하기 시험(v1.9.2): python tools/test_pwreset.py
# 선생님이 학생 창에서 새 비밀번호를 정하면, 새 비밀번호로 들어와서 검·골드·조각이 그대로인지 봐요.
from testlib import *
U = serve(8864); ok = True
def check(name, cond, extra=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + (f'  {extra}' if extra and not cond else ''))
def copy_store(src, dst):
    data = src.evaluate("localStorage.__fbmock_store")
    dst.evaluate("d=>{const s=JSON.parse(d);const o=JSON.parse(localStorage.__fbmock_store||'{}');o.docs=s.docs;o.users=s.users;localStorage.__fbmock_store=JSON.stringify(o)}", data)
with sync_playwright() as p:
    b = browser(p)
    ctx, pg = page(b); pg.goto(U); pg.wait_for_timeout(900)
    signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(500)
    pg.evaluate("__smTest.hm({gold:12345,frag:77,w:{L:21},best:21})"); pg.wait_for_timeout(3500)
    # 선생님(창조주)
    c2, ad = page(b, 1100, 1000); ad.goto(U); ad.wait_for_timeout(500); copy_store(pg, ad); ad.reload(); ad.wait_for_timeout(900); admin(ad)
    ad.click('[data-asub="ros"]'); ad.wait_for_timeout(500)
    ad.locator('[data-sd]').filter(has_text='김가람').first.click(); ad.wait_for_timeout(400)
    check('학생 창에 「🔑 비밀번호」가 있어요', '비밀번호' in ad.inner_text('#sdBody') and ad.locator('#sdPinGo').count() == 1)
    ad.fill('#sdPin', '12'); ad.click('#sdPinGo'); ad.wait_for_timeout(200)
    check('4자리가 아니면 안내해요', '4자리' in ad.inner_text('#sdPinMsg'))
    ad.fill('#sdPin', '2222'); ad.click('#sdPinGo'); ad.wait_for_timeout(200)
    check('한 번 더 눌러야 바뀌어요', '한 번 더' in ad.inner_text('#sdPinGo'))
    ad.click('#sdPinGo'); ad.wait_for_timeout(1500)
    nt = ad.inner_text('#ntModal') if ad.is_visible('#ntModal') else ''
    check('바꾼 뒤 이름·새 비밀번호를 보여 줘요', '2222' in nt and '김가람' in nt, nt[:80])
    ad.click('#ntOk'); ad.wait_for_timeout(600)
    n = ad.locator('[data-sd]').filter(has_text='김가람').count()
    check('학생 명단에는 김가람이 한 명만 보여요', n == 1, n)
    ad.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'pw_admin.png'))
    # 학생: 예전 비밀번호 / 새 비밀번호
    c3, st = page(b); st.goto(U); st.wait_for_timeout(500); copy_store(ad, st); st.reload(); st.wait_for_timeout(900)
    login(st, '김가람', '1111'); st.wait_for_timeout(800)
    g = st.inner_text('body')
    check('예전 비밀번호로는 못 들어오고 안내가 떠요', st.is_visible('#gate') and '새로 정해' in g)
    login(st, '김가람', '2222'); st.wait_for_timeout(1500)
    check('새 비밀번호로 들어와요', st.is_hidden('#gate'))
    hm = st.evaluate("__smTest.hm()")
    check('골드·조각·검이 그대로예요', hm['gold'] == 12345 and hm['frag'] == 77 and st.evaluate("__smTest.st().best") == 21, hm)
    # 한 번 더 바꿔도 돼요(v2)
    copy_store(st, ad); ad.reload(); ad.wait_for_timeout(900); admin(ad); ad.click('[data-asub="ros"]'); ad.wait_for_timeout(500)
    ad.locator('[data-sd]').filter(has_text='김가람').first.click(); ad.wait_for_timeout(400)
    ad.fill('#sdPin', '3333'); ad.click('#sdPinGo'); ad.click('#sdPinGo'); ad.wait_for_timeout(1500)
    c4, s2 = page(b); s2.goto(U); s2.wait_for_timeout(500); copy_store(ad, s2); s2.reload(); s2.wait_for_timeout(900)
    login(s2, '김가람', '3333'); s2.wait_for_timeout(1500)
    check('두 번째로 바꿔도 새 비밀번호로 들어와요', s2.is_hidden('#gate') and s2.evaluate("__smTest.hm()")['gold'] == 12345)
    check('화면 오류 없음', not (pg.errs + ad.errs + st.errs + s2.errs), (pg.errs + ad.errs + st.errs + s2.errs)[:3])
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요')
