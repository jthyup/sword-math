# 처음 온 학생 튜토리얼 시험(v1.9.1): python tools/test_tut.py
# 대장간 방 기준 단계마다 빛낼 곳이 화면에 보이는지, 대장장이가 그 자리로 가서 버튼이 뜨는지 봐요.
from testlib import *
U = serve(8862); ok = True
def check(name, cond, extra=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + (f'  {extra}' if extra and not cond else ''))
OUT = os.environ.get('TUTSHOT', '')
with sync_playwright() as p:
    b = browser(p)
    for (w, h, tag) in [(1280, 800, 'pc'), (900, 1100, 'tab')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}); ctx.add_init_script('window.__roomOn=1;' + MOCK)
        pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
        pg.goto(U); pg.wait_for_timeout(900)
        signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(600)
        pg.evaluate("document.getElementById('tutAgain').click()"); pg.wait_for_timeout(700)
        n = pg.evaluate("document.getElementById('tutStep').textContent")
        total = int(n.split('/')[-1])
        check(f'[{tag}] 튜토리얼이 대장간 방에서 시작해요 ({total}단계)', total >= 15 and pg.evaluate("document.body.classList.contains('roomMode')"), n)
        bad = []
        for i in range(total):
            pg.wait_for_timeout(500)
            st = pg.evaluate("""()=>{const h=document.getElementById('tutHole'),r=h.getBoundingClientRect(),b=document.getElementById('tutBox').getBoundingClientRect();
              return {t:document.getElementById('tutTitle').textContent,none:h.classList.contains('none'),w:r.width,top:r.top,bot:r.bottom,bt:b.top,bb:b.bottom,
                room:!document.getElementById('room').hidden,go:!document.getElementById('roomGo').hidden&&document.getElementById('roomGo').textContent}}""")
            t = st['t']
            want_el = not (t.startswith('소드매스') or t.startswith('준비'))
            if want_el and (st['none'] or st['w'] < 10): bad.append(('빛낼 곳 없음', t))
            if st['bt'] < 0 or st['bb'] > h + 1: bad.append(('설명 상자가 화면 밖', t))
            if t[:2] in ('5.', '6.', '7.', '8.') and st['room']: bad.append(('강화대 안이 아님', t))
            if t[:2] in ('4.',) or t[:3] in ('9. ', '10.', '11.', '12.', '13.', '14.'):
                if not st['go']: bad.append(('버튼이 안 뜸', t))
            if OUT: pg.screenshot(path=os.path.join(OUT, f'{tag}_{i:02d}.png'))
            pg.click('#tutNext')
        check(f'[{tag}] 단계마다 빛낼 곳·버튼이 제대로 보여요', not bad, bad)
        pg.wait_for_timeout(500)
        check(f'[{tag}] 끝나면 대장간 방 처음 자리로 돌아와요', pg.evaluate("!document.getElementById('room').hidden&&document.getElementById('tut').hidden"))
        check(f'[{tag}] 화면 오류 없음', not pg.errs, pg.errs[:3])
        ctx.close()
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요')
