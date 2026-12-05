# 해설 글 뽑아 보기: python tools/ex_dump.py [단원id들]
from testlib import *
import re
ids = sys.argv[1:]
U = serve(8847)
with sync_playwright() as p:
    b = browser(p); ctx, pg = page(b)
    pg.goto(U); pg.wait_for_timeout(1200)
    if not ids: ids = [u['id'] for u in pg.evaluate("__smTest.units()") if not u['sem'].startswith('3')]
    for i in ids:
        for k in range(3):
            q, a, my, ex = pg.evaluate("id=>__smTest.ex(id)", i)
            t = re.sub(r'<[^>]+>', ' ', ex or '')
            t = re.sub(r'&nbsp;', ' ', re.sub(r'\s+', ' ', t)).strip()
            print(f'[{i}] {q[:90]} | 정답 {a} | 내답 {my}\n    {t[:400]}')
    print('오류:', pg.errs)
