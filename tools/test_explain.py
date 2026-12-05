# 1·2·4·5·6학년 오답 해설 시험(v1.7.2): python tools/test_explain.py
from testlib import *
U = serve(8848); ok = True
SHOT = os.environ.get('TEMP', HERE)
def check(name, cond):
    global ok; ok &= bool(cond); print(('✅ ' if cond else '❌ ') + name)
CASES = [  # (문제, 정답, 내 답, 해설에 꼭 들어갈 말)
    ('시계가 가리키는 시각은?123456789101112', '4시 30분', '5시 30분', '지나온 숫자'),
    ('8은(는) 3와(과) 몇으로 가를 수 있을까요?', '5', '11', '두 수를 더하면 안 돼요'),
    ('? + 23 = 64', '41', '87', '빼기로 구해요'),
    ('삼각형의 두 각이 50°, 60°일 때 나머지 한 각은 몇 °?', '70', '250', '180°'),
    ('2 3/7 + 1 5/7 = ?', '4 1/7', '3 8/14', '분모는 그대로'),
    ('12 + 3 × 4 = ?', '24', '60', '곱셈을 먼저'),
    ('1/2 + 1/3 = ?', '5/6', '2/5', '통분'),
    ('5/8 ÷ 2/3 = ?', '15/16', '5/12', '뒤집지 않고'),
    ('반지름이 5 cm인 원의 넓이는 몇 cm²? (원주율 3.14)', '78.5', '31.4', '원주(둘레)를 구했어요'),
    ('사각뿔의 모서리은(는) 모두 몇 개?', '8', '12', '밑면 4개 + 옆 4개'),
    ('더 큰 수를 고르세요.', '47', '42', '일의 자리: 7 > 2'),
    ('4 − 4 = ?', '0', '1', '__받아내림 없음'),
]
with sync_playwright() as p:
    b = browser(p); ctx, pg = page(b, 520, 900)
    pg.goto(U); pg.wait_for_timeout(900)
    signup(pg, '김가람', '1', '1111')
    for q, a, my, key in CASES:
        h = pg.evaluate("([q,a,m])=>__smTest.exq(q,a,m)", [q, a, my])
        if key.startswith('__'): check(f'{q} → 엉뚱한 실수 안내 없음', h and '받아내림' not in h)
        else: check(f'{q[:30]} → "{key}"', key in (h or ''))
    h = pg.evaluate("__smTest.exq('2 3/7 + 1 5/7 = ?','4 1/7','3 8/14')")
    check('해설 속 분수가 진짜 분수 모양이에요', 'class="fr"' in h and '/7' not in h.replace('</','<'))
    h = pg.evaluate("__smTest.exq('8.23 − 5.6 = ?','2.63','3.63')")
    check('소수 해설은 그대로예요', 'class="fr"' not in h)
    # 단원별 해설이 모두 나오는지 (3학년 제외 전 단원 20번씩)
    miss = pg.evaluate("""()=>{const bad=[];for(const u of __smTest.units()){for(let i=0;i<20;i++){const r=__smTest.ex(u.id);if(!r[3]){bad.push(u.id+': '+r[0]);break}}}return bad}""")
    check('모든 단원에서 해설이 나와요', not miss)
    if miss: print(miss[:10])
    # 화면 캡처: 실제 해설 칸에 넣어 보기
    for i, (q, a, my, _) in enumerate([CASES[0], CASES[4], CASES[5], CASES[7]]):
        pg.evaluate("""([q,a,m])=>{const b=document.getElementById('exBox');b.innerHTML=__smTest.exfr(`<div class="exq">방금 문제: <b>${q.replace(/123456789101112$/,'')}</b> · 정답 <b class="exok">${a}</b> · 내 답 <s>${m}</s></div>`+__smTest.exq(q,a,m));b.hidden=false;b.scrollIntoView()}""", [q, a, my])
        pg.wait_for_timeout(200); pg.locator('#exBox').screenshot(path=os.path.join(SHOT, f'explain_{i+1}.png'))
    check('화면 오류 없음', not pg.errs)
    if pg.errs: print(pg.errs)
print('\n모두 통과!' if ok else '\n실패한 항목이 있어요.')
