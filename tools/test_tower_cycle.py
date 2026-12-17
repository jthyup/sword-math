"""한국 시간으로 시즌 1~5를 넘겨 기존 탑 기록·보상·랭킹을 확인한다."""
from datetime import datetime
from pathlib import Path
from testlib import *

with sync_playwright() as p:
    b = browser(p)
    ctx = b.new_context(viewport={'width':1366,'height':768})
    ctx.add_init_script('window.__roomOn=1;' + MOCK)
    pg = ctx.new_page()
    pg.set_default_timeout(6500)
    errors = []
    pg.on('pageerror',lambda e:errors.append(str(e)))
    url = serve(18943)
    # 로컬 시험판의 층 이동·자동 도전 무제한을 끄고 일반 학생 조건으로 검사
    src = Path(ROOT,'index.html').read_text(encoding='utf-8')
    start = src.index('const twFree=()=>')
    src = src[:start]+'const twFree=()=>false'+src[src.index(',/* 시험판·테스트 모드',start):]
    src = src.replace("function twEnd(win){","""window.cycleTest={
        check:(top,band)=>twAutoOk()&&twTop()===top&&towerBand(1)===band&&cosHas(cosOf('aura_tower')),
        state:()=>({tk:S.tk,sn:S.sn,sk:S.sk}),
        clear:()=>{setTab('tower');twView='dg';TW().f=10;renderTower();twEnd(true)}
    };function twEnd(win){""")
    pg.route(url,lambda route:route.fulfill(content_type='text/html; charset=utf-8',body=src))
    def day(d):
        pg.clock.set_fixed_time(datetime.fromisoformat(d+'T10:00:00+09:00'))
    def restore(d):
        day(d)
        pg.reload()
        pg.wait_for_timeout(900)
        if pg.is_visible('#liName'): login(pg,'가람','1111')
        pg.wait_for_timeout(1800)
        pg.evaluate("setTab('forge')")
    def tower():
        return pg.evaluate('__smTest.twg()')
    def clear10():
        pg.evaluate("cycleTest.clear()")
    day('2026-12-17')
    pg.goto(url)
    pg.wait_for_timeout(850)
    signup(pg,'가람','1','1111')
    pg.evaluate("""() => {
      const t=twNorm({uk:1,f:66,best:65,got:{10:1,30:1,50:1},tk:12,med:333,lv:{atk:4}});
      delete t.cycle; delete t.high;
      __smTest.hm({tw:t,nick:'용사',best:100,w:{L:100},sn:50,sk:'s1'});
    }""")
    pg.wait_for_timeout(3400)
    assert 'D-3' in pg.inner_text('#gHud .seasonFlag')
    pg.click('#gHud .seasonFlag')
    assert '시즌 2에도' in pg.inner_text('#seasonInfo')
    if '--preview' in sys.argv:
        Path('tmp').mkdir(exist_ok=True)
        pg.screenshot(path='tmp/season-detail.png')
    pg.set_viewport_size({'width':390,'height':844})
    assert pg.locator('#seasonContent').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    pg.click('[data-season-go=season]')
    pg.wait_for_selector('.seasonbar')
    pg.set_viewport_size({'width':1366,'height':768})
    pg.evaluate("setTab('forge')")
    restore('2026-12-21')
    assert tower()['f']==66 and tower()['high']==65 and tower()['best']==65,tower()
    assert pg.evaluate('cycleTest.check(66,0)')
    assert pg.evaluate('cycleTest.state().sn===0 && cycleTest.state().sk==="s2"')
    pg.click('#gHud .seasonFlag')
    assert '학교 1등' in pg.inner_text('#seasonInfo'),pg.inner_text('#seasonInfo')
    pg.keyboard.press('Escape')
    assert pg.is_hidden('#seasonInfo')
    tk=pg.evaluate('cycleTest.state().tk')
    clear10()
    assert pg.evaluate('cycleTest.state().tk')==tk
    pg.evaluate("setTab('forge')")
    restore('2027-01-04')
    t=tower()
    assert (t['cycle'],t['f'],t['high'],t['best'],t['tk'],t['lv']['atk'])==(2,1,0,65,12,4),t
    assert t['med']>=333 and pg.evaluate('cycleTest.check(1,1)')
    pg.evaluate("setTab('rank')")
    pg.click('[data-rtab=tower]')
    pg.wait_for_timeout(600)
    assert '아직 탑' in pg.inner_text('#rankBody'),pg.inner_text('#rankBody')
    tk=pg.evaluate('cycleTest.state().tk')
    clear10()
    clear10()
    assert pg.evaluate('cycleTest.state().tk')==tk+3
    pg.wait_for_timeout(3600)
    pg.evaluate("setTab('rank')")
    pg.wait_for_selector('#rankBody li')
    assert '10층' in pg.inner_text('#rankBody'),pg.inner_text('#rankBody')
    pg.evaluate("setTab('forge')")
    restore('2027-01-18')
    assert tower()['high']==10 and tower()['got']['10']==2,tower()
    restore('2027-02-01')
    assert tower()['high']==0 and tower()['best']==65 and tower()['cycle']==3,tower()
    assert not errors,errors[:3]
    print('기존 탑 보존, 두 시즌마다 초기화, 배경, 랭킹, 돌파 보상, 모바일 안내 통과')
    b.close()
