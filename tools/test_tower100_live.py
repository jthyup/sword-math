# 시험의 탑 100층 녹스 본게임 연결(v1.20.6) 시험 — 가짜 Firebase로 실제 index.html을 띄워 확인해요.
# 99층은 그대로, 100층 마지막 적만 전용 장면(입장 중 시간 멈춤·각성·피날레·건너뛰기·보상 1번·재도전·패배·그만두기·관통 승리·불러오기 실패·저사양).
# 실행: python -X utf8 tools/test_tower100_live.py   (스크린샷: .claude-work/tower100_live/)
import os, sys, time
from pathlib import Path
from testlib import *

OUT = Path(ROOT, '.claude-work', 'tower100_live'); OUT.mkdir(parents=True, exist_ok=True)
fails = []
def check(ok, msg):
    print(('  ✔ ' if ok else '  ✘ ') + msg)
    if not ok: fails.append(msg)

src = Path(ROOT, 'index.html').read_text(encoding='utf-8')
s0 = src.index('const twFree=()=>')
src = src[:s0] + 'const twFree=()=>false' + src[src.index(',/* 시험판·테스트 모드', s0):]  # 입장권을 실제처럼 씀
HELP = """window.t100T={
  go:(f)=>{setTab('tower');twView='dg';const t=TW();t.f=f;t.tk=20;save();renderTower();return t.f},
  mobs:(a)=>{a.forEach((v,i)=>{if(v==null)return;twMobs[i].hp=v;twMobs[i].max=Math.max(v,1)});return twMobs.map(m=>m.hp)},
  bossBy:(k)=>{const m=twMobs[TW_N-1],h=twStat().dmg*k;m.hp=m.max=h;return h},
  left:(x)=>{twLeft=x},
  st:()=>({run:twRun,tgt:twTgt,left:twLeft,ph:t100A?t100A.ph:'',on:!!(t100A&&t100A.on),fin:t100Fin,loaded:!!t100S,ld:t100Ld,
    res:!!($('twRes')&&$('twRes').classList.contains('on')),win:!!($('twRes')&&$('twRes').classList.contains('win')),
    hp:twMobs.map(m=>m.hp),bmax:twMobs[TW_N-1]?twMobs[TW_N-1].max:0,got:TW().got[100],cyc:TW().cycle,tk:S.tk,gold:S.gold,ttk:TW().tk,best:TW().best,high:TW().high,
    ov:document.querySelectorAll('.t100').length,glob:typeof window.Tower100,lite:LITE})
};function twEnd(win){"""
src = src.replace('function twEnd(win){', HELP, 1)

# ---------- 기본(일반 그림) ----------
print('[1] 99층은 예전 그대로')
from playwright.sync_api import sync_playwright as _sp
pw = _sp().start()
def setup(lite=False, block=False, tag='B'):
    b = browser(pw)
    ctx = b.new_context(viewport={'width': 1280, 'height': 860})
    ctx.add_init_script(MOCK + ";try{localStorage.setItem('sm-lite','%s')}catch(e){}" % ('on' if lite else 'off'))
    pg = ctx.new_page(); pg.set_default_timeout(8000); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.on('console', lambda m: print('    [콘솔]', m.text[:300]) if m.type == 'error' else None)
    url = serve({'B': 18961, 'L': 18962, 'X': 18963}[tag])
    pg.route(url, lambda r: r.fulfill(content_type='text/html; charset=utf-8', body=src))
    if block: pg.route('**/js/tower100.js*', lambda r: r.abort())
    pg.goto(url); pg.wait_for_timeout(900)
    signup(pg, '녹스' + tag, '1', '1111')
    pg.evaluate("""() => {const t=twNorm({uk:1,f:99,best:99,high:99,got:{},tk:20,med:0,lv:{}});__smTest.hm({tw:t,nick:'용사',best:100,w:{L:100}})}""")
    pg.wait_for_timeout(2500)
    return b, ctx, pg
def st(pg): return pg.evaluate('t100T.st()')
def wait(pg, cond, sec=20, step=40):
    end = time.time() + sec
    while time.time() < end:
        s = st(pg)
        if cond(s): return s
        pg.wait_for_timeout(step)
    return st(pg)
def start(pg, f, mobs=None, boss=None):
    pg.evaluate('t100T.go(%d)' % f); pg.wait_for_timeout(400)
    if mobs: pg.evaluate('a=>t100T.mobs(a)', mobs)
    if boss: pg.evaluate('k=>t100T.bossBy(k)', boss)
    pg.click('#twGo')

b, ctx, pg = setup()
start(pg, 99, [0.01, 0.01, 0.01, 0.01, 0.01])
s = wait(pg, lambda s: s['res'])
check(s['res'] and s['win'] and s['ov'] == 0 and s['ph'] == '', '99층: 전용 장면 없이 바로 결과 창(승리)')
check(s['ld'] == 0 and s['glob'] == 'undefined', '99층: 100층 그림 파일을 불러오지 않음')

print('[2] 100층 승리: 입장(시간 멈춤) → 전투 → 각성 → 피날레 → 건너뛰기 → 결과')
pg.click('#twResOk'); pg.wait_for_timeout(200)
tk0 = st(pg)['tk']
start(pg, 100, [0.01, 0.01, 0.01, 0.01], 10)
s = wait(pg, lambda s: s['ph'] == 'intro')
if s['ph'] != 'intro': print('    상태:', s, pg.errs[:3])
check(s['ph'] == 'intro' and s['on'], '마지막 적에서 입장 장면 시작')
check(s['loaded'] and s['glob'] == 'undefined', '100층에서만 그림 파일을 불러오고 전역 이름은 지움')
pg.wait_for_timeout(500); pg.screenshot(path=str(OUT / '01_intro.png'))
l1 = st(pg)['left']; pg.wait_for_timeout(800); s = st(pg)
check(s['ph'] == 'intro' and abs(s['left'] - l1) < 1e-9, f'입장 중엔 전투 시간이 줄지 않음 ({l1:.2f}→{s["left"]:.2f})')
s = wait(pg, lambda s: s['ph'] in ('fight', 'awk'), 8)
check(s['ph'] in ('fight', 'awk'), '입장이 끝나면 실제 전투로 넘어감')
l2 = s['left']; pg.wait_for_timeout(600); s = st(pg)
check(s['left'] < l2, '전투 중엔 시간이 흐름')
pg.screenshot(path=str(OUT / '02_fight.png'))
s = wait(pg, lambda s: s['ph'] == 'awk' or s['res'] or s['ph'] == 'fin', 15)
check(s['ph'] == 'awk' and 0 < s['hp'][4] <= s['bmax'] / 2, '실제 체력 50% 이하에서 각성')
pg.wait_for_timeout(900); pg.screenshot(path=str(OUT / '03_awaken.png'))
s = wait(pg, lambda s: s['ph'] == 'fin', 15)
check(s['ph'] == 'fin' and not s['run'] and not s['res'], '승리하면 피날레가 먼저 나오고 결과 창은 아직 안 뜸')
check(s['got'] == s['cyc'] and s['high'] == 100 and s['tk'] > tk0, f'피날레 전에 100층 보상·기록이 이미 저장됨 (강화권 {tk0}→{s["tk"]})')
check(pg.is_disabled('#twGo'), '피날레 중엔 도전 버튼이 잠김')
check(pg.locator('.twdg.running').count()==1, '피날레가 끝날 때까지 상점이 펼쳐지지 않음')
pg.wait_for_timeout(1700); pg.screenshot(path=str(OUT / '04_gold.png'))
txt = pg.inner_text('.t100 .hp span')
check(txt == '격파', f'보스 체력 표시가 실제 값(격파) — {txt}')
tk1 = st(pg)['tk']
pg.click('.t100 .skip')
s = wait(pg, lambda s: s['res'], 3)
check(s['res'] and s['win'] and s['ph'] == 'done', '연출 건너뛰기 → 승리 결과 창')
check(s['tk'] == tk1, '건너뛰어도 보상이 또 들어오지 않음')
pg.screenshot(path=str(OUT / '05_result.png'))

print('[3] 이 층 다시 → 피날레 끝까지 보기(보상은 이미 받은 층이라 안 늘어남)')
pg.click('#twResOk'); pg.wait_for_timeout(200)
s = st(pg); check(s['ov'] == 0 and not s['on'], '다시 하기: 전용 장면 정리')
gold0 = s['gold']; tk2 = s['tk']
start(pg, 100, [0.01, 0.01, 0.01, 0.01], 3)
s = wait(pg, lambda s: s['ph'] == 'intro'); pg.click('.t100 .skip')
s = wait(pg, lambda s: s['ph'] in ('fight', 'awk'), 3)
check(s['ph'] in ('fight', 'awk'), '입장 장면도 건너뛸 수 있음')
s = wait(pg, lambda s: s['ph'] == 'fin', 15)
pg.wait_for_timeout(5600); pg.screenshot(path=str(OUT / '06_shatter.png'))
s = wait(pg, lambda s: s['res'], 10)
check(s['res'] and s['ph'] == 'done', '피날레를 끝까지 보면 결과 창이 뜸')
check(s['tk'] == tk2 and s['gold'] == gold0, '이미 받은 100층 보상은 다시 안 들어옴')
pg.screenshot(path=str(OUT / '07_victory.png'))

print('[4] 패배: 승리 연출 없음')
pg.click('#twResOk'); pg.wait_for_timeout(200)
start(pg, 100, [0.01, 0.01, 0.01, 0.01], 100000)
s = wait(pg, lambda s: s['ph'] in ('fight',), 10)
pg.evaluate('t100T.left(0.3)')
s = wait(pg, lambda s: s['res'], 5)
check(s['res'] and not s['win'] and s['ph'] == 'lose' and not s['fin'], '시간이 끝나면 피날레 없이 실패 결과')
pg.screenshot(path=str(OUT / '08_lose.png'))

print('[5] 입장 중 도전 그만두기')
pg.click('#twResOk'); pg.wait_for_timeout(200)
start(pg, 100, [0.01, 0.01, 0.01, 0.01], 10)
s = wait(pg, lambda s: s['ph'] == 'intro')
pg.click('#twExit'); pg.wait_for_timeout(300); s = st(pg)
check(not s['run'] and s['ov'] == 0 and not s['on'], '그만두면 장면이 사라지고 전투가 멈춤')

print('[6] 보스가 장면 전에 쓰러짐(관통·원킬과 같은 경우) → 바로 피날레')
start(pg, 100, [0.01, 0, 0, 0, 0])
s = wait(pg, lambda s: s['ph'] == 'fin' or s['res'], 10)
check(s['ph'] == 'fin', '입장 없이 바로 승리 피날레')
pg.click('.t100 .skip'); s = wait(pg, lambda s: s['res'], 3)
check(s['res'] and s['win'], '건너뛰기 → 결과 창')

print('[7] 2배속·나가기 중 피날레')
pg.click('#twResOk'); pg.wait_for_timeout(200)
pg.click('#twSpd')
start(pg, 100, [0.01, 0.01, 0.01, 0.01], 4)
s = wait(pg, lambda s: s['ph'] == 'fin', 20)
check(s['ph'] == 'fin', '2배속에서도 승리 피날레')
pg.click('#twExit'); pg.wait_for_timeout(1200); s = st(pg)
check(s['ov'] == 0 and not s['fin'], '피날레 중 탑에서 나가도 문제없음')
check(not pg.errs, '오류 없음 ' + str(pg.errs[:3]))
ctx.close(); b.close()

print('[8] 저사양 모드')
b, ctx, pg = setup(lite=True, tag='L')
start(pg, 100, [0.01, 0.01, 0.01, 0.01], 6)
s = wait(pg, lambda s: s['ph'] == 'intro')
check(s['lite'] and s['on'], '저사양에서도 장면 시작')
s = wait(pg, lambda s: s['ph'] == 'fin', 25)
pg.screenshot(path=str(OUT / '09_lite.png'))
pg.click('.t100 .skip'); s = wait(pg, lambda s: s['res'], 3)
check(s['res'] and s['win'] and not pg.errs, '저사양 승리·오류 없음 ' + str(pg.errs[:3]))
ctx.close(); b.close()

print('[9] 그림 파일을 못 받으면 일반 탑으로 전투')
b, ctx, pg = setup(block=True, tag='X')
start(pg, 100, [0.01, 0.01, 0.01, 0.01, 0.01])
s = wait(pg, lambda s: s['res'], 10)
check(s['res'] and s['win'] and s['ov'] == 0 and not s['loaded'], '불러오기 실패 → 일반 그림으로 바로 결과')
check(s['got'] == s['cyc'], '불러오기 실패해도 보상은 정상')
check(not pg.errs, '오류 없음 ' + str(pg.errs[:3]))
ctx.close(); b.close()
pw.stop()

print('\n결과:', '모두 통과' if not fails else f'실패 {len(fails)}개')
for f in fails: print('  -', f)
sys.exit(1 if fails else 0)
