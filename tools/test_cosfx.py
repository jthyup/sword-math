# 꾸미기 확장 시험(v1.10.2 예시): 하의·세트 오라·펫·발자국·강화 불꽃·보스/탑/시즌 꾸미기 + 대장간 방 효과 스크린샷
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from testlib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
ok = True
def check(nm, c, x=''):
    global ok
    print(('  OK ' if c else '  XX ') + nm, x if not c else ''); ok = ok and bool(c)
def shot(pg, name, w=150, h=110, dy=-38):
    """대장간 방에서 캐릭터 둘레만 잘라 찍기"""
    r = pg.evaluate("__smTest.room()"); bb = pg.locator('#room').bounding_box()
    cx = bb['x'] + (r['me']['x'] - r['camX']) * r['S']; cy = bb['y'] + (r['me']['y'] + dy) * r['S']
    pg.screenshot(path=os.path.join(OUT, name), clip={'x': max(0, cx - w * r['S'] / 2), 'y': max(0, cy - h * r['S'] / 2), 'width': w * r['S'], 'height': h * r['S']})
def walk(pg, key, ms):
    pg.keyboard.down(key); pg.wait_for_timeout(ms); pg.keyboard.up(key)
with sync_playwright() as p:
    b = browser(p); url = serve(8853)
    ctx = b.new_context(viewport={'width': 1280, 'height': 900}); ctx.add_init_script('window.__roomOn=1;' + MOCK)
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(800)
    # 1) 새 옷 도트 한 장
    pg.evaluate("""()=>{const ids=['leg_work','leg_sail','leg_steel','leg_royal','leg_lava','hat_wreath','hat_rock','hat_crown','acc_icecape','acc_twwing'];const cv=document.createElement('canvas');cv.width=5*130;cv.height=3*130;cv.id='sheet';
      const x=cv.getContext('2d');x.fillStyle='#3a3230';x.fillRect(0,0,cv.width,cv.height);x.imageSmoothingEnabled=false;
      ids.forEach((id,i)=>{const w={};w[id.split('_')[0]]=id;const s=smHero(w);x.drawImage(s,(i%5)*130+20,(i/5|0)*130+2,s.width*2,s.height*2)});
      [{hat:'hat_straw',body:'body_apron',leg:'leg_work',shoe:'shoe_leather'},{hat:'hat_pirate',body:'body_chain',leg:'leg_sail',shoe:'shoe_fur'},{hat:'hat_viking',body:'body_robe',leg:'leg_steel',shoe:'shoe_steel'},{hat:'hat_knight',body:'body_royal',leg:'leg_royal',shoe:'shoe_wing'},{hat:'hat_wizard',body:'body_lava',leg:'leg_lava',shoe:'shoe_flame'}].forEach((w,i)=>{const s=smHero(w);x.drawImage(s,i*130+20,262,s.width*2,s.height*2)});
      cv.style.cssText='position:fixed;left:0;top:0;z-index:99999';document.body.appendChild(cv)}""")
    pg.locator('#sheet').screenshot(path=os.path.join(OUT, 'cosfx_sheet.png'))
    pg.evaluate("document.getElementById('sheet').remove()")
    signup(pg, '김가람', '1', '1111'); pg.wait_for_timeout(1200)
    # 2) 상점: 세트 모으기
    pg.evaluate("__smTest.setGold(30000)")
    pg.evaluate("setTab('shop')"); pg.wait_for_timeout(400)
    if pg.locator('[data-stab="cos"]').count() and pg.is_visible('[data-stab="cos"]'):
        pg.click('[data-stab="cos"]')
    else:
        pg.evaluate("document.querySelector('[data-stab=\"cos\"]').click()")
    pg.wait_for_timeout(300)
    check('세트 카드 5개', pg.locator('.setcard').count() == 5)
    check('세트 오라는 「세트 0/4」로 잠김', '세트 0/4' in pg.inner_text('[data-cospv="aura_s1"] ~ .bt'))
    for id in ('hat_straw', 'body_apron', 'leg_work'):
        pg.click(f'[data-cosbuy="{id}"]'); pg.click(f'[data-cosbuy="{id}"]'); pg.wait_for_timeout(200)
    check('3개 사면 「세트 3/4」', '3/4' in pg.inner_text('#shopMsg'), pg.inner_text('#shopMsg'))
    pg.click('[data-cosbuy="shoe_leather"]'); pg.click('[data-cosbuy="shoe_leather"]'); pg.wait_for_timeout(300)
    st = pg.evaluate("__smTest.cosSt()")
    check('4개째에 세트 완성 → 오라 바로 두름', st['wear'].get('aura') == 'aura_s1' and '모두 모았어요' in pg.inner_text('#shopMsg'), [st['wear'], pg.inner_text('#shopMsg')])
    check('세트 카드 완성 표시', pg.locator('.setcard.done').count() == 1)
    check('탑 50층 오라는 잠김', '탑 50층' in pg.inner_text('[data-cospv="aura_tower"] ~ .bt'))
    check('시즌 왕관 잠김', '시즌' in pg.inner_text('[data-cospv="hat_crown"] ~ .bt'))
    pg.click('[data-cospv="pet_dragon"]'); pg.wait_for_timeout(200)
    pg.locator('#cosBox').screenshot(path=os.path.join(OUT, 'cosfx_shop.png'))
    pg.locator('.coshead').screenshot(path=os.path.join(OUT, 'cosfx_pv.png'))
    pg.click('[data-cospv="pet_dragon"]')
    # 조건 꾸미기: 탑 기록이 없으면 억지로 입혀도 벗겨져요
    pg.evaluate("__smTest.hm({wear:{...__smTest.cosSt().wear,aura:'aura_tower'}})")
    check('조건 안 되는 오라는 벗겨짐', pg.evaluate("__smTest.cosSt().wear.aura") is None)
    pg.evaluate("__smTest.hm({tw:{...__smTest.twg(),best:52},wear:{...__smTest.cosSt().wear,aura:'aura_tower'}})")
    check('탑 52층이면 탑의 기운 입기', pg.evaluate("__smTest.cosSt().wear.aura") == 'aura_tower')
    # 3) 강화 불꽃 색
    allc = pg.evaluate("[...document.querySelectorAll('[data-cospv]')].map(b=>b.dataset.cospv)")
    pg.evaluate("ids=>__smTest.hm({cos:ids.filter(i=>!/^(aura_s|aura_tower|hat_crown|acc_twwing)/.test(i))})", allc)
    pg.evaluate("__smTest.hm({wear:{fx:'fx_rainbow'}})"); pg.evaluate("__smTest.tk()")
    pg.evaluate("setTab('forge')"); pg.wait_for_timeout(600)
    stage(pg)
    pg.evaluate("document.getElementById('hammer').click()"); pg.wait_for_timeout(500)
    sp = pg.evaluate("[...document.querySelectorAll('#sparks span')].map(s=>s.getAttribute('style'))")
    check('무지개 불꽃: 불꽃마다 색', len(sp) > 0 and all('--spk:hsl' in s for s in sp), sp[:2])
    pg.wait_for_timeout(1500)
    if pg.is_visible('#exlOk'): pg.wait_for_timeout(5200); pg.click('#exlOk')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    if pg.is_visible('#roomBack'): pg.evaluate("document.getElementById('roomBack').click()")
    pg.evaluate("setTab('forge')"); pg.wait_for_timeout(800)
    check('대장간 방이 보여요', pg.is_visible('#room'))
    # 4) 대장간 방 효과
    combos = [
        ('s1', {'hat': 'hat_straw', 'body': 'body_apron', 'leg': 'leg_work', 'shoe': 'shoe_leather', 'aura': 'aura_s1', 'pet': 'pet_slime', 'trail': 'trail_flower'}),
        ('s2', {'hat': 'hat_pirate', 'body': 'body_chain', 'leg': 'leg_sail', 'shoe': 'shoe_fur', 'aura': 'aura_s2', 'pet': 'pet_golem', 'trail': 'trail_snow'}),
        ('s3', {'hat': 'hat_viking', 'body': 'body_robe', 'leg': 'leg_steel', 'shoe': 'shoe_steel', 'aura': 'aura_s3', 'acc': 'acc_cape', 'pet': 'pet_ember'}),
        ('s4', {'hat': 'hat_knight', 'body': 'body_royal', 'leg': 'leg_royal', 'shoe': 'shoe_wing', 'aura': 'aura_s4', 'acc': 'acc_halo', 'pet': 'pet_dragon', 'trail': 'trail_star'}),
        ('s5', {'hat': 'hat_wizard', 'body': 'body_lava', 'leg': 'leg_lava', 'shoe': 'shoe_flame', 'aura': 'aura_s5', 'acc': 'acc_devil', 'pet': 'pet_dragon', 'trail': 'trail_ember'}),
        ('boss', {'hat': 'hat_wreath', 'aura': 'aura_bubble', 'acc': 'acc_icecape', 'pet': 'pet_slime'}),
        ('tower', {'hat': 'hat_rock', 'aura': 'aura_tower', 'acc': 'acc_twwing', 'pet': 'pet_ember'}),
        ('star', {'hat': 'hat_crown', 'aura': 'aura_star', 'pet': 'pet_golem', 'trail': 'trail_star'}),
    ]
    pg.evaluate("ids=>__smTest.hm({cos:ids,tw:{...__smTest.twg(),best:100},sbd:'s0_1'})", allc)
    for nm, w in combos:
        pg.evaluate("w=>__smTest.hm({wear:w})", w); pg.wait_for_timeout(100)
        pg.evaluate("__smTest.warp('anvil')"); pg.wait_for_timeout(200)
        walk(pg, 'ArrowLeft', 900); pg.wait_for_timeout(120)
        shot(pg, f'cosfx_room_{nm}_walk.png')
        pg.wait_for_timeout(1100)
        shot(pg, f'cosfx_room_{nm}_idle.png')
        got = pg.evaluate("__smTest.cosSt().wear")
        if nm in ('star',):
            check('지난 시즌 학교 1등 왕관은 입을 수 있음(이번 시즌만)', got.get('hat') == 'hat_crown', got)
    check('오류 없음', not errs, errs[:3])
    b.close()
print('\n모두 통과!' if ok else '\n실패'); sys.exit(0 if ok else 1)
