# 새로 바뀐 곳 안내 시험: python tools/test_news.py
from testlib import *
U = serve(8858); ok = True
SHOT = os.environ.get('TEMP', HERE)
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + ('' if cond or not info else ' → ' + info))
with sync_playwright() as p:
    b = browser(p)
    ctx = b.new_context(viewport={'width': 1280, 'height': 860}); ctx.add_init_script('window.__roomOn=1;window.__newsOn=1'); ctx.add_init_script(MOCK); pg = ctx.new_page()
    pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.goto(U); pg.wait_for_timeout(800); signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(1500)
    st = pg.evaluate("__smTest.newsSt()")
    check('처음 온 학생에게는 새 기능 안내가 안 떠요', st['kind'] != 'news', str(st))
    if st['on']: pg.click('#tutSkip'); pg.wait_for_timeout(300)
    st = pg.evaluate("__smTest.newsSt()")
    check('튜토리얼을 끝내면 새 기능 안내도 본 걸로 쳐요', not st['on'] and st['seen'] == st['N'], str(st))
    pg.evaluate("__smTest.news()"); pg.wait_for_timeout(700)
    st = pg.evaluate("__smTest.newsSt()")
    check('예전 학생에게는 새로 바뀐 곳 안내가 떠요', st['on'] and st['kind'] == 'news' and st['n'] == 4, str(st))
    check('「✨ 새로 바뀐 곳」 표시', '새로 바뀐 곳' in pg.inner_text('#tutStep'))
    titles = []
    for i in range(4):
        pg.wait_for_timeout(500); titles.append(pg.inner_text('#tutTitle'))
        pg.screenshot(path=os.path.join(SHOT, f'news_{i+1}.png'))
        hole = pg.evaluate("(()=>{const h=document.getElementById('tutHole');return h.classList.contains('none')?0:h.getBoundingClientRect().width})()")
        check(f'{i+1}단계 「{titles[-1]}」: 그 부분을 빛내요', hole > 20)
        if i < 3: pg.click('#tutNext')
    check('마지막 단계에서 보관함 밑 현재 작업대가 보여요', pg.is_visible('#wbench'))
    check('마지막 버튼은 「알겠어요!」', pg.inner_text('#tutNext') == '알겠어요!')
    pg.click('#tutNext'); pg.wait_for_timeout(500)
    st = pg.evaluate("__smTest.newsSt()")
    check('끝나면 다시 안 떠요(본 번호 저장)', not st['on'] and st['seen'] == st['N'], str(st))
    check('끝나면 대장간 방으로 돌아와요', pg.is_visible('#room'))
    check('화면 오류 없음', not pg.errs, '; '.join(pg.errs))
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요'); sys.exit(0 if ok else 1)
