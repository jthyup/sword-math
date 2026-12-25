# 시험의 탑 100층에서 장착한 펫·오라가 학생과 함께 나오는지(v1.20.8) — 가짜 Firebase로 실제 index.html을 띄워 확인해요.
# 앞 4마리(서기·달리기) · 녹스 장면(입장·공격·각성·황금 일격·패배)에서 펫만/오라만/둘 다/특수(황금 신룡·별빛 마법진),
# 잔상마다 겹쳐 그리지 않는지, 다시 하기 때 바꾸기·벗기 바로 반영, 99층은 예전 그대로, 저사양+동작 줄이기, 오류·새 전역 없음.
# 실행: python -X utf8 tools/test_tower100_pets.py   (화면: .claude-work/tower100_pets/)
import os, sys, time, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathlib import Path
from testlib import *

OUT = Path(ROOT, '.claude-work', 'tower100_pets'); OUT.mkdir(parents=True, exist_ok=True)
fails = []
def check(ok, msg):
    print(('  ✔ ' if ok else '  ✘ ') + msg)
    if not ok: fails.append(msg)

src = Path(ROOT, 'index.html').read_text(encoding='utf-8')
# 시험에서만 쓰는 도우미(받아 온 index.html에 끼워 넣음 — 실제 파일엔 없음)
HELP = """const T100P={st:[]};window.t100P={
  go:(f)=>{setTab('tower');twView='dg';const t=TW();t.f=f;t.tk=20;save();renderTower();return t.f},
  wear:(w,sx)=>{S.sex=sx;S.cos=Object.values(w);S.wear=Object.assign({},w);save();window.__heroRedo();render();return JSON.stringify(S.wear)},
  mobs:(a)=>{a.forEach((v,i)=>{if(v==null)return;twMobs[i].hp=v;twMobs[i].max=Math.max(v,1)});return twMobs.map(m=>m.hp)},
  bossBy:(k)=>{const m=twMobs[TW_N-1],h=twStat().dmg*k;m.hp=m.max=h;return h},
  left:(x)=>{twLeft=x},
  st:()=>({run:twRun,ph:t100A?t100A.ph:'',loaded:!!t100S,res:!!($('twRes')&&$('twRes').classList.contains('on')),
    win:!!($('twRes')&&$('twRes').classList.contains('win')),sw:!!tw3.sw,glob:typeof window.Tower100}),
  /* 펫·오라(fx) 호출 수: 장면별 ph0(몸 뒤)·ph1(몸 앞), 몸 그리기(walk/slash) 수와 비교 */
  wrap:()=>{if(!t100S)return false;if(t100S.__w)return true;const o=t100S.start;
    t100S.start=(h,op)=>{const H=op&&op.hero;T100P.st.push(H?(H.fx?'fx':'nofx'):null);
      const C=ph=>T100P[ph]||(T100P[ph]={f0:0,f1:0,body:0});
      if(H){for(const k of ['walk','slash']){const f=H[k];H[k]=(...a)=>{const r=f(...a);if(r)C(t100A?t100A.ph:'-').body++;return r}}
        if(H.fx){const f=H.fx;H.fx=(c,p,q)=>{C(t100A?t100A.ph:'-')['f'+p]++;return f(c,p,q)}}}
      return o(h,op)};t100S.__w=1;return true},
  cnt:()=>JSON.parse(JSON.stringify(T100P)),clr:()=>{for(const k in T100P)delete T100P[k];T100P.st=[]},
  snap:(T,keep,atk)=>{t100Off();const ar=$('twArena'),m=twMobs[TW_N-1];const hero=t100Skin();
    t100A=t100S.start(ar,{lite:LITE,spd:()=>1,hp:m.hp,max:m.max,hero});t100A.intro(T);
    if(atk){t100A.swing(.4,atk>1);for(let i=0;i<atk;i++)t100A.frame(.03,{hp:m.hp,max:m.max,run:0,mv:1})}
    const c=document.querySelector('.t100 .g'),d=Array.from(c.getContext('2d').getImageData(110,90,260,180).data);if(!keep)t100Off();return d},
  off:()=>{t100Off()},
  tw3snap:(run)=>{twMobs.forEach(m=>{m.dead=9});Object.assign(tw3,{z:.15,x:0,run:run?1:0,wt:0,atk:9,atkD:.4,freeze:0,shk:0,fl:0,win:-1,fx:[]});tw3Draw(0);
    const c=$('twCv'),W=c.width,H=c.height,x0=Math.round(W*.2),y0=Math.round(H*.3);return Array.from(c.getContext('2d').getImageData(x0,y0,Math.round(W*.6),Math.round(H*.68)).data)},
  wk:()=>t100Wk?(t100Wk.fx?'fx':'nofx'):'',pre:()=>['m','f'].every(x=>!!tw3Img(`img/hero/slash_${x}.png?v=63`)),
  keys:()=>Object.keys(window)
};function twEnd(win){"""
src = src.replace('function twEnd(win){', HELP, 1)

W0 = {'body': 'body_royal', 'leg': 'leg_steel', 'shoe': 'shoe_steel', 'hair': 'hair_long', 'dye': 'dye_blue', 'acc': 'acc_cape'}
PETS = ['pet_slime', 'pet_ember', 'pet_golem', 'pet_dragon', 'pet_shinryong']
AURAS = ['aura_s1', 'aura_s2', 'aura_s3', 'aura_s4', 'aura_s5', 'aura_star', 'aura_bubble', 'aura_tower', 'aura_stars']

from playwright.sync_api import sync_playwright as _sp
pw = _sp().start()
PORT = {'A': 18991, 'X': 18992}
def setup(tag, lite=False):
    b = browser(pw)
    ctx = b.new_context(viewport={'width': 1280, 'height': 860}, reduced_motion='reduce' if lite else 'no-preference')
    ctx.add_init_script(MOCK + ";try{localStorage.setItem('sm-lite','%s')}catch(e){}" % ('on' if lite else 'off'))
    pg = ctx.new_page(); pg.set_default_timeout(8000); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.on('console', lambda m: (pg.errs.append('console:' + m.text[:200]), print('    [콘솔]', m.text[:300])) if m.type == 'error' else None)
    url = serve(PORT[tag])
    pg.route(url, lambda r: r.fulfill(content_type='text/html; charset=utf-8', body=src))
    pg.goto(url); pg.wait_for_timeout(900)
    signup(pg, '펫' + tag, '1', '1111')
    pg.evaluate("""() => {const t=twNorm({uk:1,f:99,best:99,high:99,got:{},tk:20,med:0,lv:{}});__smTest.hm({tw:t,nick:'용사',best:100,w:{L:100}})}""")
    pg.wait_for_timeout(1200)
    return b, ctx, pg
def st(pg): return pg.evaluate('t100P.st()')
def wait(pg, cond, sec=20, step=40):
    end = time.time() + sec
    while time.time() < end:
        s = st(pg)
        if cond(s): return s
        pg.wait_for_timeout(step)
    return st(pg)
def ready100(pg):
    pg.evaluate('t100P.go(100)')
    end = time.time() + 10
    while time.time() < end:
        s = st(pg)
        if s['loaded'] and s['sw'] and pg.evaluate('t100P.pre()'): break
        pg.wait_for_timeout(100)
    pg.wait_for_timeout(250)
    return pg.evaluate('t100P.wrap()')
def start(pg, boss):
    pg.evaluate('t100P.go(100)'); pg.wait_for_timeout(250)
    pg.evaluate('a=>t100P.mobs(a)', [0.01, 0.01, 0.01, 0.01])
    pg.evaluate('k=>t100P.bossBy(k)', boss)
    pg.click('#twGo')
def shot(pg, name):
    pg.locator('#twArena').screenshot(path=str(OUT / name))
    u = pg.evaluate("""()=>{const s=document.querySelector('.t100 .g');if(!s)return '';const c=document.createElement('canvas');c.width=1040;c.height=720;const x=c.getContext('2d');x.imageSmoothingEnabled=false;x.drawImage(s,110,90,260,180,0,0,1040,720);return c.toDataURL()}""")
    if u: (OUT / ('z_' + name)).write_bytes(base64.b64decode(u.split(',', 1)[1]))
def diff(a, b):
    return sum(1 for i in range(0, len(a), 4) if a[i] != b[i] or a[i+1] != b[i+1] or a[i+2] != b[i+2])
def wear(pg, w, sx='f'):
    pg.evaluate('([w,s])=>t100P.wear(w,s)', [dict(W0, **w), sx]); pg.wait_for_timeout(250)

# ---------------------------------------------------------------
b, ctx, pg = setup('A')
keys0 = set(pg.evaluate('t100P.keys()'))
print('[0] 하나씩 껴 보기 — 100층 앞 4마리(서기·달리기)와 녹스 장면(시간 고정)')
wear(pg, {}); pg.evaluate('t100P.go(99)'); pg.wait_for_timeout(250); f99_none = pg.evaluate('t100P.tw3snap(0)')
ready100(pg)
check(pg.evaluate('t100P.wk()') == 'nofx', '아무것도 안 끼면 펫·오라 그리기 없음(예전과 똑같이)')
base = {'fr': pg.evaluate('t100P.tw3snap(0)'), 'nx': pg.evaluate("t100P.snap(3.5)")}
pg.locator('#twCv').screenshot(path=str(OUT / '00_front_none.png'))
VAR = [(p, {'pet': p}) for p in PETS] + [(a, {'aura': a}) for a in AURAS] + [
    ('combo_slime_s3', {'pet': 'pet_slime', 'aura': 'aura_s3'}), ('combo_dragon_bubble', {'pet': 'pet_dragon', 'aura': 'aura_bubble'}),
    ('special_both', {'pet': 'pet_shinryong', 'aura': 'aura_stars'}), ('special_both_phoenix', {'pet': 'pet_shinryong', 'aura': 'aura_stars', 'acc': 'acc_phoenix'})]
snaps = {}
for nm, w in VAR:
    wear(pg, w); ready100(pg)
    check(pg.evaluate('t100P.wk()') == 'fx', f'{nm}: 100층 도전 착장에 펫·오라 그리기 있음')
    fr = pg.evaluate('t100P.tw3snap(0)'); pg.locator('#twCv').screenshot(path=str(OUT / f'01_front_{nm}.png'))
    pg.evaluate('t100P.tw3snap(1)'); pg.locator('#twCv').screenshot(path=str(OUT / f'02_front_run_{nm}.png'))
    nx = pg.evaluate("t100P.snap(3.5,1)"); shot(pg, f'03_nox_{nm}.png'); pg.evaluate('t100P.off()')
    snaps[nm] = nx
    d1, d2 = diff(base['fr'], fr), diff(base['nx'], nx)
    check(d1 > 40 and d2 > 25, f'{nm}: 앞 4마리·녹스 모두 그림에 나타남 (다른 점 {d1} / {d2})')
check(len({tuple(snaps[p][::97]) for p in PETS}) == len(PETS), '펫 5종이 녹스 장면에서 서로 다르게 보임')
check(len({tuple(snaps[a][::97]) for a in AURAS}) == len(AURAS), '오라 9종이 녹스 장면에서 서로 다르게 보임')

print('[1] 잔상이 생기는 순간(입장 달리기 1.2초·베기)에도 펫·오라는 한 번만')
wear(pg, {'pet': 'pet_shinryong', 'aura': 'aura_stars'}); ready100(pg); pg.evaluate('t100P.clr()')
pg.evaluate("t100P.snap(1.2,1)"); shot(pg, '10_special_run_afterimage.png'); pg.evaluate('t100P.off()')
pg.evaluate("t100P.snap(5.2,1,5)"); shot(pg, '11_special_slash.png'); pg.evaluate('t100P.off()')
c = pg.evaluate('t100P.cnt()'); v = c.get('intro', {})
print('    호출 수:', {k: x for k, x in c.items() if k != 'st'})
check(v.get('f0', 0) == v.get('f1', 0) and 0 < v.get('f0', 0) < v.get('body', 0), f'몸(잔상 포함) {v.get("body")}번 그릴 때 펫·오라는 진짜 몸에만 {v.get("f0")}번')

print('[2] 실제 전투(황금 신룡+별빛 마법진+불사조 날개): 앞 4마리 → 입장 → 공격 → 각성 → 황금 일격 → 승리')
wear(pg, {'pet': 'pet_shinryong', 'aura': 'aura_stars', 'acc': 'acc_phoenix'}); ready100(pg); pg.evaluate('t100P.clr()')
start(pg, 10)
pg.wait_for_timeout(120); pg.locator('#twArena').screenshot(path=str(OUT / '20_battle_front4.png'))
s = wait(pg, lambda s: s['ph'] == 'intro')
pg.wait_for_timeout(700); shot(pg, '21_intro_run.png')
pg.wait_for_timeout(1600); shot(pg, '22_intro_stand.png')
s = wait(pg, lambda s: s['ph'] in ('fight', 'awk'), 8); pg.wait_for_timeout(450); shot(pg, '23_fight.png')
s = wait(pg, lambda s: s['ph'] in ('awk', 'fin'), 15); pg.wait_for_timeout(1200); shot(pg, '24_awaken.png')
s = wait(pg, lambda s: s['ph'] == 'fin', 15)
pg.wait_for_timeout(900); shot(pg, '25_gold_charge.png')
pg.wait_for_timeout(550); shot(pg, '26_gold_strike.png')
s = wait(pg, lambda s: s['res'], 12)
c = pg.evaluate('t100P.cnt()')
print('    장면별:', {k: x for k, x in c.items() if k != 'st'})
for ph, nm in (('intro', '입장'), ('fight', '공격'), ('awk', '각성'), ('fin', '피날레')):
    v = c.get(ph, {})
    check(v.get('f0', 0) > 0 and v.get('f0') == v.get('f1') and v.get('f0') <= v.get('body', 0), f'{nm} 장면에 펫·오라 {v}')
check(s['res'] and s['win'], '승리 결과 창까지 진행')
pg.evaluate("document.querySelector('#twRes').classList.remove('on')"); shot(pg, '27_victory.png')
pg.evaluate("document.querySelector('#twRes').classList.add('on')")

print('[3] 다시 하기: 슬라임+번개 오라로 바꾸기 → 패배 / 그다음 벗고 다시')
pg.click('#twResOk'); pg.wait_for_timeout(200)
wear(pg, {'pet': 'pet_slime', 'aura': 'aura_s3'}); pg.evaluate('t100P.clr()')
start(pg, 100000)
pg.wait_for_timeout(150); pg.locator('#twArena').screenshot(path=str(OUT / '30_retry_front4.png'))
s = wait(pg, lambda s: s['ph'] == 'fight', 10); pg.wait_for_timeout(500); shot(pg, '31_retry_fight.png')
pg.evaluate('t100P.left(0.2)'); s = wait(pg, lambda s: s['res'], 5)
check(s['res'] and not s['win'] and s['ph'] == 'lose', '시간이 끝나면 패배 결과')
pg.evaluate("document.querySelector('#twRes').classList.remove('on')"); shot(pg, '32_retry_lose.png')
pg.evaluate("document.querySelector('#twRes').classList.add('on')")
nx = pg.evaluate("t100P.snap(3.5)")
check(diff(nx, snaps['combo_slime_s3']) == 0, f'다시 하기 착장이 바로 반영(앞 도전의 신룡·마법진 안 남음, 다른 점 {diff(nx, snaps["combo_slime_s3"])})')
pg.click('#twResOk'); pg.wait_for_timeout(200)
wear(pg, {}); ready100(pg); pg.evaluate('t100P.clr()')
check(pg.evaluate('t100P.wk()') == 'nofx', '벗으면 다음 도전부터 펫·오라 없음')
nx = pg.evaluate("t100P.snap(3.5)"); fr = pg.evaluate('t100P.tw3snap(0)')
check(diff(nx, base['nx']) == 0 and diff(fr, base['fr']) == 0, f'벗은 뒤 그림이 처음(안 낀 것)과 똑같음 ({diff(nx, base["nx"])} / {diff(fr, base["fr"])})')
wear(pg, {'pet': 'pet_golem', 'aura': 'aura_s5'}); pg.evaluate('t100P.go(99)'); pg.wait_for_timeout(250)
f99 = pg.evaluate('t100P.tw3snap(0)')
check(pg.evaluate('t100P.wk()') == '' and diff(f99, f99_none) == 0, f'99층은 예전 그대로(펫·오라 덧그림 없음, 다른 점 {diff(f99, f99_none)})')
keys1 = set(pg.evaluate('t100P.keys()'))
check(keys1 - keys0 <= {'t100P'} and st(pg)['glob'] == 'undefined', f'새 전역 이름 없음 {sorted(keys1 - keys0)}')
check(not pg.errs, '오류 없음 ' + str(pg.errs[:3]))
ctx.close(); b.close()

print('[4] 저사양 + 동작 줄이기: 아기 용+물방울, 황금 신룡+별빛 마법진 끝까지')
b, ctx, pg = setup('X', lite=True)
for nm, w in (('lite_dragon_bubble', {'pet': 'pet_dragon', 'aura': 'aura_bubble'}), ('lite_special', {'pet': 'pet_shinryong', 'aura': 'aura_stars'})):
    wear(pg, w); ready100(pg); pg.evaluate('t100P.clr()')
    start(pg, 4)
    pg.wait_for_timeout(150); pg.locator('#twArena').screenshot(path=str(OUT / f'40_{nm}_front4.png'))
    s = wait(pg, lambda s: s['ph'] in ('fight', 'awk'), 12); pg.wait_for_timeout(400); shot(pg, f'41_{nm}_fight.png')
    s = wait(pg, lambda s: s['ph'] == 'fin', 15)
    if s['ph'] == 'fin': pg.click('.t100 .skip')
    s = wait(pg, lambda s: s['res'], 12)
    c = pg.evaluate('t100P.cnt()'); v = c.get('fight', {})
    check(s['res'] and s['win'] and v.get('f0', 0) > 0, f'{nm}: 승리까지 진행, 전투 중 펫·오라 {v}')
    pg.click('#twResOk'); pg.wait_for_timeout(200)
check(not pg.errs, '오류 없음 ' + str(pg.errs[:3]))
ctx.close(); b.close()
pw.stop()

print()
print('결과:', '모두 통과' if not fails else f'실패 {len(fails)}개')
for f in fails: print('  ✘', f)
print('화면:', OUT)
sys.exit(1 if fails else 0)
