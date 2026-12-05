# 오답 해설 범위 점검: python tools/ex_cover.py [반복수]
# 단원마다 문제를 여러 번 만들어 일부러 틀린 답을 넣고, 해설이 나오는지 세요.
from testlib import *
import json
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
U = serve(8846)
with sync_playwright() as p:
    b = browser(p); ctx, pg = page(b)
    pg.goto(U); pg.wait_for_timeout(1200)
    res = pg.evaluate("""N=>{const out=[];for(const u of UNITS_LIST()){let ok=0,miss=[];for(let i=0;i<N;i++){try{const [q,a,my,ex]=__smTest.ex(u.id);if(ex)ok++;else if(miss.length<3)miss.push(q+' ⇒ '+a)}catch(e){miss.push('오류 '+e)}}
      out.push({id:u.id,g:u.sem,name:u.name,ok,n:N,miss})}return out}""".replace('UNITS_LIST()', '__smTest.units()'), N)
    tot = sum(r['ok'] for r in res); n = sum(r['n'] for r in res)
    by = {}
    for r in res:
        g = r['g'][0]; by.setdefault(g, [0, 0]); by[g][0] += r['ok']; by[g][1] += r['n']
    print('학년별 해설 비율:', {k: f'{v[0]*100//v[1]}%' for k, v in sorted(by.items())}, f'전체 {tot*100//n}%')
    for r in res:
        if r['ok'] < r['n']:
            print(f"[{r['g']} {r['name']}] {r['id']} {r['ok']}/{r['n']}")
            for m in r['miss']: print('    ', m[:140])
    json.dump(res, open(os.path.join(os.environ.get('TEMP', HERE), 'ex_cover.json'), 'w', encoding='utf-8'), ensure_ascii=False)
