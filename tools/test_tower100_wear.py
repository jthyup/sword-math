# 시험의 탑 100층 녹스 장면에 학생 캐릭터(꾸미기·장착 검) 그대로 나오기(v1.20.7) 시험 — 가짜 Firebase로 실제 index.html을 띄워 확인해요.
# 여자·남자·다른 착장·기본 캐릭터·다시 하기(예전 옷이 안 남는지)·입장/공격/각성/피날레/패배에 학생 그림을 쓰는지,
# 베기 그림이 안 받아지거나 캐릭터 그림이 다 막혀도(원래 기사로) 끝까지 진행되는지, 저사양에서도 되는지.
# 실행: python -X utf8 tools/test_tower100_wear.py   (화면: .claude-work/tower100_wear/)
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathlib import Path
from testlib import *

OUT = Path(ROOT, '.claude-work', 'tower100_wear'); OUT.mkdir(parents=True, exist_ok=True)
fails = []
def check(ok, msg):
    print(('  ✔ ' if ok else '  ✘ ') + msg)
    if not ok: fails.append(msg)

src = Path(ROOT, 'index.html').read_text(encoding='utf-8')
# 시험에서만 쓰는 도우미(받아 온 index.html에 끼워 넣음 — 실제 파일엔 없음)
HELP = """const T100C={st:[]};window.t100W={
  go:(f)=>{setTab('tower');twView='dg';const t=TW();t.f=f;t.tk=20;save();renderTower();return t.f},
  wear:(w,sx)=>{S.sex=sx;S.cos=Object.values(w);S.wear=Object.assign({},w);save();window.__heroRedo();render();return JSON.stringify(S.wear)},
  mobs:(a)=>{a.forEach((v,i)=>{if(v==null)return;twMobs[i].hp=v;twMobs[i].max=Math.max(v,1)});return twMobs.map(m=>m.hp)},
  bossBy:(k)=>{const m=twMobs[TW_N-1],h=twStat().dmg*k;m.hp=m.max=h;return h},
  left:(x)=>{twLeft=x},
  st:()=>({run:twRun,ph:t100A?t100A.ph:'',on:!!(t100A&&t100A.on),loaded:!!t100S,res:!!($('twRes')&&$('twRes').classList.contains('on')),
    win:!!($('twRes')&&$('twRes').classList.contains('win')),sw:!!tw3.sw,glob:typeof window.Tower100}),
  /* 학생 그림 꾸러미를 몇 번, 어느 장면에서 썼는지 세요 */
  wrap:()=>{if(!t100S)return false;if(t100S.__w)return true;const o=t100S.start;
    t100S.start=(h,op)=>{const H=op&&op.hero;T100C.st.push(H?H.sx:null);
      if(H)for(const k of ['walk','slash','sword']){const f=H[k];H[k]=(...a)=>{const r=f(...a),ph=t100A?t100A.ph:'-',c=T100C[ph]||(T100C[ph]={walk:0,slash:0,sword:0,nul:0});if(r)c[k]++;else c.nul++;return r}}
      return o(h,op)};t100S.__w=1;return true},
  cnt:()=>JSON.parse(JSON.stringify(T100C)),clr:()=>{for(const k in T100C)delete T100C[k];T100C.st=[]},
  /* 같은 시각의 장면을 그대로 그려 보기(시간·화면이 매번 똑같아요): mode 'knight'=학생 그림 없이(원래 기사) */
  snap:(T,mode,keep,atk)=>{t100Off();const ar=$('twArena'),m=twMobs[TW_N-1];const hero=mode==='knight'?null:t100Skin();
    t100A=t100S.start(ar,{lite:LITE,spd:()=>1,hp:m.hp,max:m.max,hero});t100A.intro(T);
    if(atk){t100A.swing(.4,atk>1);for(let i=0;i<atk;i++)t100A.frame(.03,{hp:m.hp,max:m.max,run:0,mv:1})}
    const c=document.querySelector('.t100 .g'),d=Array.from(c.getContext('2d').getImageData(150,130,180,140).data);if(!keep)t100Off();return d},
  off:()=>{t100Off()},
  /* 앞 4마리 구간(일반 탑 그림 tw3Hero) 한 장면: 몹은 숨기고 캐릭터 둘레만 읽어요. run=1이면 달리기 칸 */
  tw3snap:(run)=>{twMobs.forEach(m=>{m.dead=9});Object.assign(tw3,{z:.15,x:0,run:run?1:0,wt:0,atk:9,atkD:.4,freeze:0,shk:0,fl:0,win:-1,fx:[]});tw3Draw(0);
    const c=$('twCv'),W=c.width,H=c.height,x0=Math.round(W*.38),y0=Math.round(H*.45);return Array.from(c.getContext('2d').getImageData(x0,y0,Math.round(W*.24),Math.round(H*.5)).data)},
  wk:()=>!!t100Wk,pre:()=>['m','f'].every(x=>!!tw3Img(`img/hero/slash_${x}.png?v=63`)),wr:()=>JSON.stringify(S.wear)+S.sex+(S.w&&S.w.L),
  keys:()=>Object.keys(window)
};function twEnd(win){"""
src = src.replace('function twEnd(win){', HELP, 1)

WA = {'hat': 'hat_viking', 'acc': 'acc_cape', 'body': 'body_royal', 'hair': 'hair_long', 'dye': 'dye_red', 'leg': 'leg_lava', 'shoe': 'shoe_steel'}
WB = {'hat': 'hat_wizard', 'acc': 'acc_devil', 'body': 'body_lava', 'hair': 'hair_spike', 'dye': 'dye_blue', 'leg': 'leg_steel', 'shoe': 'shoe_flame'}

from playwright.sync_api import sync_playwright as _sp
pw = _sp().start()
PORT = {'A': 18981, 'X': 18982, 'Y': 18983}
def setup(tag, lite=False, block=None):
    b = browser(pw)
    ctx = b.new_context(viewport={'width': 1280, 'height': 860})
    ctx.add_init_script(MOCK + ";try{localStorage.setItem('sm-lite','%s')}catch(e){}" % ('on' if lite else 'off'))
    pg = ctx.new_page(); pg.set_default_timeout(8000); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.on('console', lambda m: print('    [콘솔]', m.text[:300]) if m.type == 'error' else None)
    url = serve(PORT[tag])
    pg.route(url, lambda r: r.fulfill(content_type='text/html; charset=utf-8', body=src))
    if block: pg.route(block, lambda r: r.abort())
    pg.goto(url); pg.wait_for_timeout(900)
    signup(pg, '꾸민' + tag, '1', '1111')
    pg.evaluate("""() => {const t=twNorm({uk:1,f:99,best:99,high:99,got:{},tk:20,med:0,lv:{}});__smTest.hm({tw:t,nick:'용사',best:100,w:{L:100}})}""")
    pg.wait_for_timeout(1500)
    return b, ctx, pg
def st(pg): return pg.evaluate('t100W.st()')
def wait(pg, cond, sec=20, step=40):
    end = time.time() + sec
    while time.time() < end:
        s = st(pg)
        if cond(s): return s
        pg.wait_for_timeout(step)
    return st(pg)
def ready100(pg):
    pg.evaluate('t100W.go(100)')
    end = time.time() + 10
    while time.time() < end:
        s = st(pg)
        if s['loaded'] and s['sw'] and pg.evaluate('t100W.pre()'): break
        pg.wait_for_timeout(100)
    pg.wait_for_timeout(500)  # 베기 그림·꾸미기 그림 받기
    return pg.evaluate('t100W.wrap()')
def start(pg, mobs, boss=None):
    pg.evaluate('t100W.go(100)'); pg.wait_for_timeout(300)
    pg.evaluate('a=>t100W.mobs(a)', mobs)
    if boss: pg.evaluate('k=>t100W.bossBy(k)', boss)
    pg.click('#twGo')
import base64
def shot(pg, name):
    pg.locator('#twArena').screenshot(path=str(OUT / name))
    # 캐릭터 둘레를 4배로 키운 그림(z_…)도 남겨요
    u = pg.evaluate("""()=>{const s=document.querySelector('.t100 .g');if(!s)return '';const c=document.createElement('canvas');c.width=880;c.height=600;const x=c.getContext('2d');x.imageSmoothingEnabled=false;x.drawImage(s,130,120,220,150,0,0,880,600);return c.toDataURL()}""")
    if u: (OUT / ('z_' + name)).write_bytes(base64.b64decode(u.split(',', 1)[1]))
def diff(a, b):  # 다른 점(픽셀) 수
    return sum(1 for i in range(0, len(a), 4) if a[i] != b[i] or a[i+1] != b[i+1] or a[i+2] != b[i+2])

# ---------------------------------------------------------------
b, ctx, pg = setup('A')
keys0 = set(pg.evaluate('t100W.keys()'))
print('[0] 같은 성별·같은 옷에서 모자·장신구만 바꾸기 — 100층 앞 4마리 구간 · 녹스 입장 후 · 99층(예전 그대로)')
W0 = {'body': 'body_royal', 'leg': 'leg_lava', 'shoe': 'shoe_steel', 'hair': 'hair_long', 'dye': 'dye_red'}
VAR = {'base': {}, 'hat': {'hat': 'hat_viking'}, 'cape': {'acc': 'acc_cape'}, 'phoenix': {'acc': 'acc_phoenix'}, 'galaxy': {'acc': 'acc_galaxy'}}
front, frun, nox, f99 = {}, {}, {}, {}
for nm, v in VAR.items():
    pg.evaluate('([w,s])=>t100W.wear(w,s)', [dict(W0, **v), 'f']); pg.wait_for_timeout(300)
    pg.evaluate('t100W.go(99)'); pg.wait_for_timeout(300)
    f99[nm] = pg.evaluate('t100W.tw3snap(0)')
    ready100(pg)
    check(pg.evaluate('t100W.wk()'), f'{nm}: 100층에 들어오면 지금 착장을 복사해 둠')
    front[nm] = pg.evaluate('t100W.tw3snap(0)'); pg.locator('#twCv').screenshot(path=str(OUT / f'00_front_{nm}.png'))
    frun[nm] = pg.evaluate('t100W.tw3snap(1)'); pg.locator('#twCv').screenshot(path=str(OUT / f'00_front_run_{nm}.png'))
    nox[nm] = pg.evaluate("t100W.snap(3.5,'',1)"); shot(pg, f'00_nox_{nm}.png'); pg.evaluate('t100W.off()')
for nm in ('hat', 'cape', 'phoenix', 'galaxy'):
    check(diff(front['base'], front[nm]) > 40, f'100층 앞 4마리(서기·베기): {nm}만 바꾸면 그림이 달라짐 (다른 점 {diff(front["base"], front[nm])})')
    check(diff(frun['base'], frun[nm]) > 40, f'100층 앞 4마리(달리기): {nm}만 바꾸면 그림이 달라짐 (다른 점 {diff(frun["base"], frun[nm])})')
    check(diff(nox['base'], nox[nm]) > 15, f'녹스 입장 후: {nm}만 바꾸면 그림이 달라짐 (다른 점 {diff(nox["base"], nox[nm])})')
check(diff(front['phoenix'], front['galaxy']) > 40 and diff(nox['phoenix'], nox['galaxy']) > 15, '불사조 날개와 은하수 날개가 서로 다르게 보임')
pg.evaluate('t100W.go(99)'); pg.wait_for_timeout(200)
print('    99층 다른 점: 모자', diff(f99['base'], f99['hat']), '망토', diff(f99['base'], f99['cape']), '불사조', diff(f99['base'], f99['phoenix']))
check(not pg.evaluate('t100W.wk()') and diff(f99['base'], f99['cape']) == 0 and diff(f99['base'], f99['phoenix']) == 0,
      '99층은 예전 그대로(100층 착장 복사 없음, 망토·특수 날개 덧그림 추가 안 됨)')
pg.evaluate('([w,s])=>t100W.wear(w,s)', [{}, 'f']); pg.wait_for_timeout(300); ready100(pg)
fdef = pg.evaluate('t100W.tw3snap(0)'); pg.locator('#twCv').screenshot(path=str(OUT / '00_front_default.png'))
check(diff(fdef, front['base']) > 40, '기본 옷도 100층 앞 4마리에서 자기 기본 캐릭터')
pg.evaluate('([w,s])=>t100W.wear(w,s)', [dict(W0, shoe='shoe_flame', acc='acc_phoenix'), 'f']); pg.wait_for_timeout(300); ready100(pg)
pg.evaluate("t100W.snap(3.5,'',1)"); shot(pg, '00_nox_flame_phoenix.png'); pg.evaluate('t100W.off()')
pg.evaluate('t100W.tw3snap(1)'); pg.locator('#twCv').screenshot(path=str(OUT / '00_front_flame_phoenix.png'))
print('[1] 같은 장면을 착장만 바꿔 그려 보기(입장 3.5초·달리기 1.2초·베기)')
pg.evaluate('([w,s])=>t100W.wear(w,s)', [WA, 'f']); pg.wait_for_timeout(600)
check(ready100(pg), '100층 그림 파일을 불러옴')
kn = pg.evaluate("t100W.snap(3.5,'knight')")
fa = pg.evaluate("t100W.snap(3.5,'',1)"); shot(pg, '01_snap_female_A_idle.png')
fa_run = pg.evaluate("t100W.snap(1.2,'',1)"); shot(pg, '02_snap_female_A_run.png')
fa_atk = pg.evaluate("t100W.snap(5.2,'',1,5)"); shot(pg, '03_snap_female_A_slash.png')
pg.evaluate("t100W.off()")
c = pg.evaluate('t100W.cnt()')
print('    사용 횟수:', {k: v for k, v in c.items() if k != 'st'})
used = lambda ph, k: sum(v.get(k, 0) for kk, v in c.items() if kk != 'st' and (ph is None or kk == ph))
check(used(None, 'slash') > 0 and used(None, 'walk') > 0 and used(None, 'sword') > 0, '학생 베기 그림·걷기 그림·장착 검을 씀')
check(diff(kn, fa) > 300, f'학생 그림이 원래 파란 기사와 다름 (다른 점 {diff(kn, fa)})')
check(diff(fa, fa_atk) > 100, f'베기 자세가 서 있는 자세와 다름 (다른 점 {diff(fa, fa_atk)})')

pg.evaluate('([w,s])=>t100W.wear(w,s)', [WB, 'm']); pg.wait_for_timeout(600)
mb = pg.evaluate("t100W.snap(3.5,'',1)"); shot(pg, '04_snap_male_B_idle.png'); wrB = pg.evaluate('t100W.wr()')
mb_atk = pg.evaluate("t100W.snap(5.2,'',1,5)"); shot(pg, '05_snap_male_B_slash.png')
pg.evaluate('([w,s])=>t100W.wear(w,s)', [{}, 'm']); pg.wait_for_timeout(600)
dm = pg.evaluate("t100W.snap(3.5,'',1)"); shot(pg, '06_snap_default_male.png')
pg.evaluate('([w,s])=>t100W.wear(w,s)', [{}, 'f']); pg.wait_for_timeout(600)
df = pg.evaluate("t100W.snap(3.5,'',1)"); shot(pg, '07_snap_default_female.png')
pg.evaluate('([w,s])=>t100W.wear(w,s)', [WA, 'f']); pg.wait_for_timeout(600)
fa2 = pg.evaluate("t100W.snap(3.5,'')")
check(diff(fa, mb) > 150, f'여자·착장 A와 남자·착장 B가 다르게 그려짐 (다른 점 {diff(fa, mb)})')
check(diff(dm, df) > 30, f'기본 캐릭터도 남녀가 다름 (다른 점 {diff(dm, df)})')
check(diff(dm, kn) > 300 and diff(df, kn) > 300, '기본 학생도 기사가 아니라 자기 기본 캐릭터')
check(diff(dm, mb) > 100, f'기본 남자와 꾸민 남자가 다름 (다른 점 {diff(dm, mb)})')
check(diff(fa, fa2) == 0, f'착장을 바꿨다 되돌리면 똑같이 그려짐 — 예전 착장·검이 안 남음 (다른 점 {diff(fa, fa2)})')

print('[2] 실제 전투(여자·착장 A): 입장 → 공격 → 각성 → 황금 일격 → 승리')
pg.evaluate('t100W.clr()')
start(pg, [0.01, 0.01, 0.01, 0.01], 10)
s = wait(pg, lambda s: s['ph'] == 'intro')
pg.wait_for_timeout(700); shot(pg, '10_A_intro_run.png')
pg.wait_for_timeout(1600); shot(pg, '11_A_intro_stand.png')
s = wait(pg, lambda s: s['ph'] in ('fight', 'awk'), 8)
pg.wait_for_timeout(450); shot(pg, '12_A_fight_slash.png')
s = wait(pg, lambda s: s['ph'] == 'awk' or s['ph'] == 'fin', 15)
pg.wait_for_timeout(1200); shot(pg, '13_A_awaken.png')
s = wait(pg, lambda s: s['ph'] == 'fin', 15)
check(s['ph'] == 'fin', '승리 피날레 시작')
pg.wait_for_timeout(900); shot(pg, '14_A_gold_charge.png')
pg.wait_for_timeout(550); shot(pg, '15_A_gold_strike.png')
pg.wait_for_timeout(1400); shot(pg, '16_A_shatter.png')
s = wait(pg, lambda s: s['res'], 10)
pg.wait_for_timeout(100)
c = pg.evaluate('t100W.cnt()')
print('    장면별 사용:', {k: v for k, v in c.items() if k != 'st'})
check(c['st'] == ['f'], f'도전 1번에 학생(여자) 그림 꾸러미 1번 — {c["st"]}')
for ph, nm in (('intro', '입장'), ('fight', '공격'), ('awk', '각성'), ('fin', '피날레')):
    v = c.get(ph, {})
    check(v.get('slash', 0) + v.get('walk', 0) > 0 and v.get('sword', 0) > 0 and v.get('nul', 0) == 0, f'{nm} 장면에서 학생 그림과 장착 검을 씀 {v}')
check(c.get('intro', {}).get('walk', 0) > 0, '입장 달리기는 탑과 같은 뒷모습 걷기 그림')
check(s['res'] and s['win'] and s['ph'] == 'done', '피날레 끝 → 승리 결과 창')
pg.evaluate("document.querySelector('#twRes').classList.remove('on')")
shot(pg, '17_A_victory_pose.png')
pg.evaluate("document.querySelector('#twRes').classList.add('on')")

print('[3] 이 층 다시(남자·착장 B로 갈아입고)')
pg.click('#twResOk'); pg.wait_for_timeout(200)
pg.evaluate('([w,s])=>t100W.wear(w,s)', [WB, 'm']); pg.wait_for_timeout(600)
pg.evaluate('t100W.clr()')
start(pg, [0.01, 0.01, 0.01, 0.01], 3)
s = wait(pg, lambda s: s['ph'] == 'intro'); pg.wait_for_timeout(2500); shot(pg, '20_B_intro.png')
s = wait(pg, lambda s: s['ph'] in ('fight', 'awk'), 8); pg.wait_for_timeout(300); shot(pg, '21_B_fight.png')
s = wait(pg, lambda s: s['ph'] == 'fin', 15); pg.wait_for_timeout(1400); shot(pg, '22_B_gold.png')
pg.click('.t100 .skip'); s = wait(pg, lambda s: s['res'], 3)
c = pg.evaluate('t100W.cnt()')
check(c['st'] == ['m'], f'다시 하기: 새 도전은 남자 그림 꾸러미 — {c["st"]}')
check(s['res'] and s['win'], '건너뛰기 → 승리 결과 창')
mb2 = pg.evaluate("t100W.snap(3.5,'',1)"); shot(pg, '23_B_snap_again.png'); pg.evaluate('t100W.off()')
wrB2 = pg.evaluate('t100W.wr()')
if wrB != wrB2: print('    (참고) 착장 기록:', wrB, '→', wrB2)
check(diff(mb, mb2) == 0, f'다시 해도 지금 착장(B) 그대로, 앞 도전(A)의 옷이 안 남음 (다른 점 {diff(mb, mb2)})')

print('[4] 패배(기본 캐릭터)')
pg.click('#twResOk'); pg.wait_for_timeout(200)
pg.evaluate('([w,s])=>t100W.wear(w,s)', [{}, 'f']); pg.wait_for_timeout(500)
pg.evaluate('t100W.clr()')
start(pg, [0.01, 0.01, 0.01, 0.01], 100000)
s = wait(pg, lambda s: s['ph'] == 'fight', 10)
pg.wait_for_timeout(500); pg.evaluate('t100W.left(0.2)')
s = wait(pg, lambda s: s['res'], 5)
c = pg.evaluate('t100W.cnt()')
check(s['res'] and not s['win'] and s['ph'] == 'lose', '시간이 끝나면 패배 결과')
check(c['st'] == ['f'] and c.get('fight', {}).get('slash', 0) > 0, f'기본 여자 캐릭터로 싸움 {c.get("fight")}')
pg.evaluate("document.querySelector('#twRes').classList.remove('on')"); shot(pg, '30_default_lose.png')
pg.evaluate("document.querySelector('#twRes').classList.add('on')")
keys1 = set(pg.evaluate('t100W.keys()'))
check(keys1 - keys0 <= {'t100W'} and s['glob'] == 'undefined', f'새 전역 이름 없음 {sorted(keys1 - keys0)}')
check(not pg.errs, '오류 없음 ' + str(pg.errs[:3]))
ctx.close(); b.close()

print('[5] 저사양 + 베기 그림을 못 받음 → 뒷모습 그림으로 끝까지')
b, ctx, pg = setup('X', lite=True, block='**/img/hero/slash_*')
pg.evaluate('([w,s])=>t100W.wear(w,s)', [WA, 'f']); pg.wait_for_timeout(500)
ready100(pg); pg.evaluate('t100W.clr()')
start(pg, [0.01, 0.01, 0.01, 0.01], 4)
s = wait(pg, lambda s: s['ph'] in ('fight', 'awk'), 12); pg.wait_for_timeout(400); shot(pg, '40_lite_noslash_fight.png')
s = wait(pg, lambda s: s['ph'] == 'fin', 15)
check(s['ph'] == 'fin', '베기 그림 없이도 승리 피날레')
s = wait(pg, lambda s: s['res'], 12)
c = pg.evaluate('t100W.cnt()')
check(s['res'] and s['win'], '승리 결과 창까지 진행')
check(c.get('fight', {}).get('walk', 0) > 0 and c.get('fight', {}).get('slash', 0) == 0, f'베기 그림 대신 학생 뒷모습 그림 {c.get("fight")}')
check(not pg.errs, '오류 없음 ' + str(pg.errs[:3]))
ctx.close(); b.close()

print('[6] 캐릭터 그림을 하나도 못 받음 → 원래 기사로 끝까지')
b, ctx, pg = setup('Y', block='**/img/hero/*')
ready100(pg); pg.evaluate('t100W.clr()')
start(pg, [0.01, 0.01, 0.01, 0.01], 4)
s = wait(pg, lambda s: s['ph'] in ('fight', 'awk'), 12); pg.wait_for_timeout(400); shot(pg, '50_noimg_knight.png')
s = wait(pg, lambda s: s['ph'] == 'fin', 15)
pg.click('.t100 .skip'); s = wait(pg, lambda s: s['res'], 3)
c = pg.evaluate('t100W.cnt()')
check(s['res'] and s['win'], '그림이 없어도 승리 결과 창까지 진행')
check(sum(v.get('slash', 0) + v.get('walk', 0) for k, v in c.items() if k != 'st') == 0, '학생 그림이 없으면 원래 기사로 그림')
check(not pg.errs, '오류 없음 ' + str(pg.errs[:3]))
ctx.close(); b.close()
pw.stop()

print()
print('결과:', '모두 통과' if not fails else f'실패 {len(fails)}개')
for f in fails: print('  ✘', f)
print('화면:', OUT)
sys.exit(1 if fails else 0)
