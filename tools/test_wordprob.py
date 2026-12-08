# 3학년 문장제 시험: python tools/test_wordprob.py
# 단원마다 문장제를 여러 번 만들어 보기·정답·해설을 점검하고, 실제 화면에서 맞히면 강화권 +2인지 봐요.
from testlib import *
import re
U = serve(8848); ok = True
def check(name, cond, extra=''):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name + (f'  {extra}' if extra and not cond else ''))
with sync_playwright() as p:
    b = browser(p); ctx, pg = page(b)
    pg.goto(U); pg.wait_for_timeout(1200)
    ids = pg.evaluate("__smTest.wpIds()")
    check('3학년 12개 단원 모두 문장제가 있어요', len(ids) == 12 and all(i[0] in 'ab' for i in ids), ids)
    bad = []
    for i in ids:
        for k in range(60):
            w = pg.evaluate("id=>__smTest.wp(id)", i)
            t = w['q'] + ' ' + ' '.join(w['ch']) + ' ' + w['ex']
            prob = []
            if len(w['ch']) != 4 or len(set(w['ch'])) != 4: prob.append('보기 4개 아님')
            if w['ans'] not in w['ch']: prob.append('정답이 보기에 없음')
            if not (w['hard'] and w['wp']): prob.append('어려운 문제 표시 없음')
            if '이렇게 풀어요' not in w['ex']: prob.append('해설 없음')
            if re.search(r'undefined|NaN|null|-\d|−\s*-', t): prob.append('이상한 값')
            if w['ans'] not in w['ex'].replace('<b class="exok">', '').replace('</b>', '') and re.sub(r'[^0-9./]', '', w['ans']) not in re.sub(r'<[^>]+>', '', w['ex']): prob.append('해설에 정답 없음')
            if prob: bad.append((i, prob, w['q'][:60], w['ans'], w['ch']))
    check('문장제 720개: 보기 4개·정답 포함·해설·어려운 문제 표시', not bad, bad[:5])
    # 섞이는 비율 (4번에 1번쯤)
    rate = pg.evaluate("()=>{let n=0,w=0;for(let k=0;k<400;k++)for(const id of __smTest.wpIds()){n++;if(__smTest.wpGen(id))w++}return w/n}")
    check('문장제가 3학년 문제에 섞여 나와요 (대략 4번에 1번)', 0.15 < rate < 0.4, rate)
    # 실제 화면: 문장제가 나올 때까지 풀어서 강화권 +2 확인
    signup(pg, '김가람', '1', '1111')
    got = False
    for _ in range(80):
        if '문장제' in pg.inner_text('#q'):
            tk0 = pg.evaluate("__smTest.st().tk"); 
            pg.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'wp_q.png'))
            check('화면에 「📝 문장제 · ★ 어려운 문제」 표시와 보기 4개', '★ 어려운 문제' in pg.inner_text('#q') and pg.evaluate("document.querySelectorAll('#choices [data-ch]').length") == 4)
            solve(pg); pg.wait_for_timeout(300)
            fb = pg.inner_text('#fb'); tk1 = pg.evaluate("__smTest.st().tk")
            check('문장제를 맞히면 강화권 +2 (콤보 보너스 빼고)', tk1 - tk0 >= 2 and '강화권 +' in fb, fb)
            got = True; break
        solve(pg)
    check('80문제 안에 문장제가 나왔어요', got)
    # 틀렸을 때 해설
    for _ in range(80):
        if '문장제' in pg.inner_text('#q'):
            a = pg.evaluate("String(__smTest.ans())"); ch = [str(c) for c in pg.evaluate("__smTest.choices()")]
            pg.click(f'[data-ch="{[i for i,c in enumerate(ch) if c != a][0]}"]'); pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(os.environ.get('TEMP', HERE), 'wp_wrong.png'))
            check('문장제를 틀리면 「이렇게 풀어요」 해설이 나와요', '이렇게 풀어요' in pg.evaluate("document.body.innerHTML"))
            break
        solve(pg)
    check('화면 오류 없음', not pg.errs, pg.errs[:3])
print('\n모두 통과!' if ok else '\n실패한 시험이 있어요')
