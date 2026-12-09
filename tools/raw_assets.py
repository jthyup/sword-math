# 제미나이 그림(img/raw/) → 게임용 도트 그림
#   python tools/raw_assets.py floor   → img/floor.png (이어 붙이는 바닥, 원래 도트 크기)
#   python tools/raw_assets.py icons   → img/ui/gi_*.png (아이콘 12개, 배경 투명)
#   python tools/raw_assets.py icons2  → img/ui/gi_*.png (메뉴 아이콘 16개, icon2.png 4×4)
#   python tools/raw_assets.py outfit  → img/ui/co_*.png (꾸미기 20개, outfit.png 5×4)
#   python tools/raw_assets.py shop    → img/shop/room.webp (예전 매끈한 판)
#   python tools/raw_assets.py forge   → img/forge/room.webp + anvil.png (제미나이 대장간 방)
#   python tools/raw_assets.py shop2   → img/shop/room2.webp (대장간과 같은 그림체 상점, 게임은 이걸 씀)
#   python tools/raw_assets.py hero    → img/hero/hero.png (제미나이 캐릭터 13칸)
#   python tools/raw_assets.py hero2   → img/hero/male.png·female.png (예전 캐릭터 2배 도트, 남·여)
#   python tools/raw_assets.py keeper  → img/shop/keeper.png (도트 상점 주인 4칸)
#   python tools/raw_assets.py pxshop  → img/shop/room_px.png (제미나이 도트 shop_px.png를 340×100 진짜 도트로, 게임은 이걸 씀) (shop_clean.png 배경 + 작은 탁자 지우기 + hammer_wall.png 망치 진열장에 다리 붙여 바닥에 세움)
#   python tools/raw_assets.py slash   → img/hero/slash_m.png·slash_f.png (뒷모습 베기 6칸, 검은 지우고 손 위치·각도는 출력되는 TW3_SL로)
#   python tools/raw_assets.py cheer   → img/hero/cheer_m.png·cheer_f.png (앞모습 환호 4칸, 칸 64×64·발바닥 62줄, 뛰어오른 칸은 떠 있게)
#   python tools/raw_assets.py towerbg → img/tower/bg_*.webp (뒤에서 보는 통로 배경 5장, 소실점 위치 출력)
#   python tools/raw_assets.py icons3  → img/ui/gi_*.png (정수·메달·불·얼음·나무·화산·물결·깃발·반짝·체크, icon3.png 4×3)
#   python tools/raw_assets.py mob     → img/tower/mob/forest1.webp (버섯 몬스터, mob_mushroom.png 자홍 배경 → 진짜 도트로 줄였다가 높이 180에 맞춰 키움)
#   python tools/raw_assets.py anvil   → img/anvil.png (모루+나무 받침, 배경 투명)
import sys, os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'img', 'raw')


def grid_size(a, axis):
    """그림 속 도트 한 칸이 몇 픽셀인지 (색이 바뀌는 간격의 주기)"""
    d = np.abs(np.diff(a.astype(int), axis=axis)).sum(axis=(1 - axis, 2))
    f = np.abs(np.fft.rfft(d - d.mean()))
    lo = max(3, len(d) // 64)
    k = np.argmax(f[lo:]) + lo
    return len(d) / k


def sample(a, n_w, n_h):
    """도트 칸 가운데 색만 집어 원래 크기로 줄이기"""
    h, w = a.shape[:2]
    ys = ((np.arange(n_h) + .5) * h / n_h).astype(int)
    xs = ((np.arange(n_w) + .5) * w / n_w).astype(int)
    return a[ys][:, xs]


def floor():
    im = Image.open(os.path.join(RAW, 'floor.png')).convert('RGB')
    a = np.asarray(im)
    px = grid_size(a, 1)
    n = round(a.shape[1] / px)
    s = sample(a, n, n).copy()
    # 오른쪽 아래 제미나이 표시(밝은 회색 별) 지우기: 같은 돌의 조금 위 색으로 덮음
    v = s.astype(int)
    sat = v.max(2) - v.min(2)
    mask = (v.sum(2) > 330) & (sat < 40)
    mask[:int(n * .85), :] = False
    mask[:, :int(n * .85)] = False
    ys, xs = np.nonzero(mask)
    for y, x in zip(ys, xs):
        for dy in range(8, 30):
            yy = y - dy
            if yy >= 0 and not mask[yy, x]:
                s[y, x] = s[yy, x]
                break
    out = os.path.join(ROOT, 'img', 'floor.png')
    Image.fromarray(s).save(out, optimize=True)
    print('바닥', a.shape[1], '픽셀 / 칸', round(px, 2), '→', n, 'x', n, out, '지운 점', len(ys))


NAMES = ['frag', 'ticket', 'gold', 'shield', 'scroll', 'ward', 'swords', 'revive', 'trophy', 'tip', 'warn', 'boom']


NAMES3 = ['hat_straw', 'hat_knight', 'hat_wizard', 'hat_viking', 'hat_pirate',
          'body_apron', 'body_chain', 'body_robe', 'body_lava', 'body_royal',
          'shoe_leather', 'shoe_steel', 'shoe_wing', 'shoe_flame', 'shoe_fur',
          'acc_cape', 'acc_goggle', 'acc_scarf', 'acc_halo', 'acc_devil']


NAMES4 = ['ess', 'm1', 'm2', 'm3', 'fire', 'ice', 'tree', 'volcano', 'wave', 'flag', 'spark', 'check']
NAMES2 = ['home', 'chest', 'prof', 'hammer', 'boss', 'book', 'help', 'teach', 'key', 'target', 'snd', 'mute', 'fs', 'refresh', 'crown', 'letter']


def icons(src='icon.png', cols=4, rows=3, names=NAMES, pre='gi_'):
    im = Image.open(os.path.join(RAW, src)).convert('RGB')
    a = np.asarray(im).astype(int)
    H, W = a.shape[:2]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bgm = (r > g + 50) & (b > g + 50)          # 자홍 배경 + 방패 빛 번짐
    bgm[int(H * .9):, int(W * .9):] = True       # 제미나이 별 표시
    fg = ~bgm
    cw, ch = W / cols, H / rows
    px = float(np.median([grid_size(a[int(j*ch):int((j+1)*ch)].astype(np.uint8), 1) for j in range(rows)]))  # 모든 아이콘 같은 칸 크기
    os.makedirs(os.path.join(ROOT, 'img', 'ui'), exist_ok=True)
    for i, name in enumerate(names):
        x0, y0 = int((i % cols) * cw), int((i // cols) * ch)
        m = fg[y0:int(y0 + ch), x0:int(x0 + cw)]
        ys, xs = np.nonzero(m)
        t, btm, l, rt = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crop = a[y0 + t:y0 + btm, x0 + l:x0 + rt]
        cm = m[t:btm, l:rt]
        nw, nh = max(1, round(crop.shape[1] / px)), max(1, round(crop.shape[0] / px))
        rgb = sample(crop, nw, nh)
        al = sample(cm[..., None].repeat(3, 2).astype(np.uint8) * 255, nw, nh)[..., 0]
        # 정사각형 칸 가운데에 놓기
        S = max(nw, nh)
        out = np.zeros((S, S, 4), np.uint8)
        oy, ox = (S - nh) // 2, (S - nw) // 2
        out[oy:oy + nh, ox:ox + nw, :3] = rgb
        out[oy:oy + nh, ox:ox + nw, 3] = al
        f = os.path.join(ROOT, 'img', 'ui', f'{pre}{name}.png')
        Image.fromarray(out, 'RGBA').save(f, optimize=True)
        print(name, '칸', round(px, 1), '→', S, 'px')


def anvil():
    im = Image.open(os.path.join(RAW, 'anvil.png')).convert('RGB')
    a = np.asarray(im).astype(int)
    H, W = a.shape[:2]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bgm = (r > g + 50) & (b > g + 50)
    bgm[int(H * .8):, int(W * .88):] = True      # 제미나이 별 표시
    fg = ~bgm
    ys, xs = np.nonzero(fg)
    t, btm, l, rt = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop, cm = a[t:btm, l:rt], fg[t:btm, l:rt]
    px = (grid_size(crop.astype(np.uint8), 1) + grid_size(crop.astype(np.uint8), 0)) / 2
    nw, nh = round(crop.shape[1] / px), round(crop.shape[0] / px)
    out = np.zeros((nh, nw, 4), np.uint8)
    out[..., :3] = sample(crop, nw, nh)
    out[..., 3] = sample(cm[..., None].repeat(3, 2).astype(np.uint8) * 255, nw, nh)[..., 0]
    f = os.path.join(ROOT, 'img', 'anvil.png')
    Image.fromarray(out, 'RGBA').save(f, optimize=True)
    print('모루 칸', round(px, 1), '→', nw, 'x', nh, f)



def px_shop():
    """제미나이 도트 상점 그림 img/raw/shop_px.png(3698×1088, 도트 한 칸 ≈ 10.88px)을
    진짜 도트 칸 340×100으로 되돌려 img/shop/room_px.png로 저장.
    칸마다 가운데 부분의 중간값 색을 써서 번진 테두리를 없애고, 오른쪽 아래 제미나이 별은 왼쪽 바닥으로 덮어요.
    게임은 이 그림을 칸 그대로 2배로 키우고, 상점 방 캐릭터도 2배라서 도트 크기가 같아요."""
    import numpy as np
    a = np.asarray(Image.open(os.path.join(RAW, 'shop_px.png')).convert('RGB'))
    H, W, _ = a.shape; NW, NH = 340, 100; px, py = W / NW, H / NH; ox, oy = 9.5, 10.0   # 칸 경계 위치(가장자리 세기로 찾음)
    out = np.zeros((NH, NW, 3), np.uint8)
    for j in range(NH):
        y0 = oy + py * (j - 1)
        for i in range(NW):
            x0 = ox + px * (i - 1)
            blk = a[max(0, int(y0 + 2.5)):min(H, int(y0 + py - 2)), max(0, int(x0 + 2.5)):min(W, int(x0 + px - 2))].reshape(-1, 3)
            out[j, i] = np.median(blk, axis=0) if len(blk) else a[min(H - 1, int(y0 + py / 2)), min(W - 1, int(x0 + px / 2))]
    out[82:97, 318:340] = out[82:97, 296:318]      # 제미나이 별 지우기
    f = os.path.join(ROOT, 'img', 'shop', 'room_px.png'); Image.fromarray(out).save(f, optimize=True); print('→', f, (NW, NH))

# 대장간 방 제미나이 그림(img/raw/forge.png) 다듬기. 좌표는 방 칸(가로 680·세로 200) 단위, 저장은 3배(2040×600 = 게임 캔버스 크기)
FORGE_ANVIL = [(268,137.5),(281,137.5),(281,135),(315,135),(315,141),(305,143),(298,148),(298,151),(302,152.5),(306,152.5),(311,154),(312,160),
               (311,166),(314,172),(315,176),(312,180.5),(300,182),(285,182),(276,181),(272,177),(273,165),(274,160),(273,156),(279,153),
               (284,151),(284,148),(279,145),(274,143),(270,141)]
FORGE_ANVIL_BOX = (264, 132, 318, 185)   # 모루 그림 자르는 칸(x0,y0,x1,y1)

def forge():
    """img/raw/forge.png → img/forge/room.webp(2040×600, 망치 걸이의 그림 망치·제미나이 별 지움)
    + img/forge/anvil.png(모루만 오려 낸 것: 캐릭터가 모루 뒤로 지나갈 때 위에 덧그려요)"""
    from PIL import ImageDraw
    K = 3
    im = Image.open(os.path.join(RAW, 'forge.png')).convert('RGB').resize((680 * K, 200 * K), Image.LANCZOS)
    def cp(dx0, dx1, y0, y1, sx):   # 칸 단위로 [dx0,dx1)×[y0,y1) 자리를 sx칸 옆에서 복사해 덮기
        box = tuple(round(v * K) for v in (dx0 + sx, y0, dx1 + sx, y1))
        im.paste(im.crop(box), (round(dx0 * K), round(y0 * K)))
    # 망치 걸이(가로 390~442): 위·아래 판의 그림 망치 머리와 손잡이, 가운데 못을 옆 벽으로 덮어요
    for top, bot in ((62, 70.5), (89, 98)):            # 판 위 망치 머리
        cp(393, 408, top, bot, 14); cp(422, 437, top, bot, -14)
    for top, bot in ((75, 90), (102.5, 117)):          # 판 아래 손잡이·못
        cp(397, 404, top, bot, 7); cp(411.5, 418, top, bot, -7.5); cp(425.5, 433, top, bot, -8)
    cp(648, 680, 165, 193, -30)                        # 오른쪽 아래 제미나이 별
    os.makedirs(os.path.join(ROOT, 'img', 'forge'), exist_ok=True)
    f = os.path.join(ROOT, 'img', 'forge', 'room.webp'); im.save(f, quality=90, method=6); print('→', f, im.size)
    x0, y0, x1, y1 = FORGE_ANVIL_BOX
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon([(x * K, y * K) for x, y in FORGE_ANVIL], fill=255)
    av = im.copy(); av.putalpha(m); av = av.crop((x0 * K, y0 * K, x1 * K, y1 * K))
    f = os.path.join(ROOT, 'img', 'forge', 'anvil.png'); av.save(f, optimize=True); print('→', f, av.size, '자리', FORGE_ANVIL_BOX)

def shop2():
    """img/raw/shop_v3.png(대장간과 같은 그림체의 상점, 주인은 지운 판 — 주인은 keeper.png 도트로 따로 그려요) → img/shop/room2.webp(2040×600, 오른쪽 아래 제미나이 별 지움).
    망치판 못 자리(방 칸): x 207.7/221.3/234.9/248.2/261.6, y 71.6/94.3"""
    K = 3
    im = Image.open(os.path.join(RAW, 'shop_v3.png')).convert('RGB').resize((680 * K, 200 * K), Image.LANCZOS)
    # 오른쪽 아래 상자 위의 제미나이 별: 밝고 색이 옅은 점만 골라 주변 색으로 번지듯 메워요
    import numpy as np
    a = np.asarray(im).astype(float); x0, y0, x1, y1 = 646 * K, 166 * K, 674 * K, 192 * K
    reg = a[y0:y1, x0:x1]; mx, mn = reg.max(2), reg.min(2)
    m = (mx > 120) & ((mx - mn) < 45)
    m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)   # 가장자리 한 칸 더
    for _ in range(400):
        if not m.any(): break
        ok = ~m; acc = np.zeros_like(reg); n = np.zeros(m.shape)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(np.roll(reg * ok[..., None], dy, 0), dx, 1); n += np.roll(np.roll(ok, dy, 0), dx, 1)
        fill = m & (n > 0); reg[fill] = acc[fill] / n[fill][:, None]; m = m & ~fill
    a[y0:y1, x0:x1] = reg; im = Image.fromarray(a.clip(0, 255).astype('uint8'))
    f = os.path.join(ROOT, 'img', 'shop', 'room2.webp'); im.save(f, quality=90, method=6); print('→', f, im.size)

HERO_CELL = (128, 176, 170)   # 캐릭터 한 칸(가로, 세로, 발바닥 y). 게임은 이 칸을 방 3배 해상도로 써요(세로 176px = 방 58.7칸)

def hero():
    """img/raw/hero.png(제미나이 5×3칸 자홍 배경 캐릭터) → img/hero/hero.png 한 줄짜리 그림(13칸)
    칸 순서: 0 옆 서 있기, 1~4 옆 걷기, 5 뒷모습 서 있기, 6~9 뒷모습 걷기, 10~12 강화 점프(웅크림·뛰기·착지). 모두 오른쪽 보기"""
    import numpy as np
    im = Image.open(os.path.join(RAW, 'hero.png')).convert('RGB'); a = np.asarray(im).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bg = (r > 140) & (b > 140) & (g < 120) & (abs(r - b) < 90)
    pink = (r > g + 50) & (b > g + 50)                     # 테두리에 번진 자홍빛
    near = bg.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): near |= np.roll(np.roll(bg, dy, 0), dx, 1)
    alpha = np.where(bg | (near & pink), 0, 255).astype('uint8')
    rgb = a.copy(); rgb[alpha == 0] = (34, 22, 16)          # 투명한 곳은 어두운 테두리색(줄일 때 분홍 테두리 안 생기게)
    rgba = Image.fromarray(np.dstack([rgb, alpha]).astype('uint8'), 'RGBA')
    H, W = alpha.shape; cw, ch = W / 5, H / 3; base = {0: 480, 1: 987, 2: 1489}
    cells = [(0, c) for c in range(5)] + [(1, c) for c in range(5)] + [(2, 1), (2, 2), (2, 3)]
    fw, fh, fb = HERO_CELL; k = 430 / 160                     # 캐릭터 키 430px → 160px
    out = Image.new('RGBA', (fw * len(cells), fh), (0, 0, 0, 0))
    for i, (row, col) in enumerate(cells):
        cx = (col + .5) * cw; y1 = base[row]
        box = (round(cx - fw / 2 * k), round(y1 - fb * k), round(cx + fw / 2 * k), round(y1 + (fh - fb) * k))
        fr = rgba.crop(box).resize((fw, fh), Image.LANCZOS)
        out.paste(fr, (i * fw, 0))
    os.makedirs(os.path.join(ROOT, 'img', 'hero'), exist_ok=True)
    f = os.path.join(ROOT, 'img', 'hero', 'hero.png'); out.save(f, optimize=True); print('→', f, out.size)

HERO2_CELL = (48, 52, 50)   # 도트 캐릭터 한 칸(가로, 세로, 발바닥 아래 y) — 도트 1칸 = 그림 1px

def hero2():
    """img/raw/hero_male.png·hero_female.png(예전 캐릭터를 2배로 다시 그린 것, 도트 1칸 = 10px, 5×3칸 자홍 배경)
    → img/hero/male.png·female.png(13칸, 도트 1칸 = 1px). 칸 순서: 0 서 있기, 1~4 걷기, 5 뒷모습, 6~9 뒷모습 걷기, 10~12 점프"""
    import numpy as np
    fw, fh, fb = HERO2_CELL; D = 10
    for n in ('male', 'female'):
        a = np.asarray(Image.open(os.path.join(RAW, f'hero_{n}.png')).convert('RGB'))[D // 2::D, D // 2::D].astype(int)   # 칸 가운데 색
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        bg = ((r > 140) & (b > 140) & (g < 120) & (abs(r - b) < 90)) | ((r > g + 60) & (b > g + 60))   # 자홍 배경 + 테두리에 번진 자홍 점
        H, W = bg.shape; cw, ch = W / 5, H / 3
        cells = [(0, c) for c in range(5)] + [(1, c) for c in range(5)] + [(2, 0), (2, 1), (2, 2)]
        out = np.zeros((fh, fw * len(cells), 4), np.uint8)
        for i, (row, col) in enumerate(cells):
            y0, y1, x0, x1 = int(row * ch), int((row + 1) * ch), int(col * cw), int((col + 1) * cw)
            ys, xs = np.nonzero(~bg[y0:y1, x0:x1])
            base = y0 + ys.max() + 1 if row < 2 else int(ch * 3 - 2)            # 점프 줄은 땅 높이 그대로(뛰어오른 칸은 떠 있게)
            if row == 2: base = int(round(1580 / D))
            cx = int(round((col + .5) * cw))
            for yy in range(fh):
                for xx in range(fw):
                    sy, sx = base - fb + yy, cx - fw // 2 + xx
                    if 0 <= sy < H and 0 <= sx < W and y0 <= sy < y1 and x0 <= sx < x1 and not bg[sy, sx]:
                        out[yy, i * fw + xx] = (*a[sy, sx], 255)
        os.makedirs(os.path.join(ROOT, 'img', 'hero'), exist_ok=True)
        if n == 'male':   # 남자 서 있기 그림만 머리가 납작한 모자처럼 그려져 있어서, 걷기 1번의 머리(목 위 26줄)를 옮겨 붙여요
            out[:26, 0:fw] = out[:26, fw:2 * fw]
        f = os.path.join(ROOT, 'img', 'hero', f'{n}.png'); Image.fromarray(out, 'RGBA').save(f, optimize=True); print('→', f, out.shape[1], 'x', out.shape[0])

def keeper():
    """img/raw/keeper.png(도트 상점 주인 4칸: 서 있기·눈 감기·손 흔들기·웃기, 도트 1칸 = 10px) → img/shop/keeper.png(60×60칸 4개, 도트 1칸 = 1px)"""
    import numpy as np
    D = 10; a = np.asarray(Image.open(os.path.join(RAW, 'keeper.png')).convert('RGB'))[D // 2::D, D // 2::D].astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bg = ((r > 140) & (b > 140) & (g < 120) & (abs(r - b) < 90)) | ((r > g + 60) & (b > g + 60))
    fw = fh = 60; out = np.zeros((fh, fw * 4, 4), np.uint8)
    for c in range(4):
        x0, y0 = c * 64 + 2, 50
        blk = a[y0:y0 + fh, x0:x0 + fw]; m = ~bg[y0:y0 + fh, x0:x0 + fw]
        out[:, c * fw:(c + 1) * fw, :3] = blk; out[:, c * fw:(c + 1) * fw, 3] = m * 255
    f = os.path.join(ROOT, 'img', 'shop', 'keeper.png'); Image.fromarray(out, 'RGBA').save(f, optimize=True); print('→', f, out.shape[1], 'x', out.shape[0])

def counter():
    """img/shop/room2.webp에서 카운터(앞판·책·금화)만 오려 img/shop/counter.png — 주인 도트 위에 덮어 허리 아래를 가려요. 자리: 방 단위 (290,108)부터, 1단위 = 3px"""
    import numpy as np
    X0, Y0, X1, Y1 = 290, 108, 399, 152; k = 3
    a = np.asarray(Image.open(os.path.join(ROOT, 'img', 'shop', 'room2.webp')).convert('RGB'))[Y0 * k:Y1 * k, X0 * k:X1 * k].astype(int)
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; ux = X0 + xx / k; uy = Y0 + yy / k
    m = (uy >= 111.6) & (ux >= 290.5) & (ux <= 398)                       # 카운터 윗면·앞판
    lum = a.mean(2); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    book = (ux >= 309) & (ux <= 340) & (lum > 120)                          # 펼친 책(밝은 종이)
    coin = (ux >= 368) & (ux <= 388) & (r > 150) & (g > 100) & (b < 90)     # 금화
    extra = book | coin
    for _ in range(3):
        e = extra.copy(); e[1:] |= extra[:-1]; e[:-1] |= extra[1:]; e[:, 1:] |= extra[:, :-1]; e[:, :-1] |= extra[:, 1:]; extra = e
    extra = extra & (uy >= 108.3) & ((ux >= 307) & (ux <= 342) | (ux >= 366) & (ux <= 390))
    m = m | extra
    out = np.zeros((h, w, 4), np.uint8); out[..., :3] = a; out[..., 3] = m * 255
    f = os.path.join(ROOT, 'img', 'shop', 'counter.png'); Image.fromarray(out, 'RGBA').save(f, optimize=True); print('→', f, w, 'x', h)

def shop():
    """상점 방 배경: 제미나이 shop_clean.png(바닥 망치대 지운 판)에서
    ① 창문 밑 작은 공구 탁자를 왼쪽 벽 판자·바닥으로 덮고 ② 망치 진열장(hammer_wall.png)에 다리를 붙여 창문 앞 바닥 가운데에 세우고
    ③ 오른쪽 아래 제미나이 별을 지워 img/shop/room.webp(2000×588)로 저장. 망치 걸 못 자리(방 칸 단위)를 찍어 줘요."""
    bgi = Image.open(os.path.join(RAW, 'shop_clean.png')).convert('RGB')
    a = np.asarray(bgi).copy(); H, W = a.shape[:2]; k = W / 2000
    X = lambda v: int(round(v * k))
    # ① 탁자 지우기
    y0, y1 = X(246), X(368); s0, s1 = X(608), X(716); src = a[y0:y1, s0:s1].copy(); w = s1 - s0
    t, end = X(716), X(840)
    while t < end:
        n = min(w, end - t); a[y0:y1, t:t + n] = src[:, :n]; t += n
    # ③ 제미나이 별(오른쪽 아래)
    sy, sx = int(H * .86), int(W * .925)
    a[sy:, sx:] = a[sy:, sx - int(W * .06):W - int(W * .06)]
    # ② 망치 진열장(hammer_wall.png)에 다리를 붙여 창문 앞 나무 바닥 가운데에 세움
    r = np.asarray(Image.open(os.path.join(RAW, 'hammer_wall.png')).convert('RGB')).astype(int)
    rh, rw = r.shape[:2]; R, G, B = r[..., 0], r[..., 1], r[..., 2]
    bgm = (R > G + 80) & (B > G + 80); bgm[int(rh * .85):, int(rw * .88):] = True
    ys, xs = np.nonzero(~bgm); T, Bt, L, Rt = 286, ys.max() + 1, xs.min(), xs.max() + 1   # 위 벽걸이 쇠는 잘라 냄
    brd, bal = r[T:Bt, L:Rt].astype(np.uint8), (~bgm[T:Bt, L:Rt]).astype(np.uint8) * 255
    hh, ww = brd.shape[:2]
    # 다리: 판 왼쪽·오른쪽 틀 세로 결을 아래로 이어 붙이고, 바닥에 받침 나무
    legH, postW, footH = int(hh * .38), 150, 95
    tot = np.zeros((hh + legH, ww, 4), np.uint8)
    tot[:hh, :, :3] = brd; tot[:hh, :, 3] = bal
    col = brd[int(hh * .35):int(hh * .75)]       # 틀 기둥 무늬(세로)
    for x0 in (60, ww - 60 - postW):
        strip = col[:, x0:x0 + postW]
        y = hh
        while y < hh + legH:
            n = min(len(strip), hh + legH - y); tot[y:y + n, x0:x0 + postW, :3] = strip[:n]; tot[y:y + n, x0:x0 + postW, 3] = 255; y += n
        ol = np.array([59, 36, 18], np.uint8)       # 굵은 테두리
        tot[hh:, x0:x0 + 12, :3] = ol; tot[hh:, x0 + postW - 12:x0 + postW, :3] = ol
        fx0, fx1 = max(0, x0 - 70), min(ww, x0 + postW + 70)   # 받침
        foot = brd[hh - footH:hh, 200:200 + (fx1 - fx0)]
        tot[hh + legH - footH:hh + legH, fx0:fx1, :3] = foot; tot[hh + legH - footH:hh + legH, fx0:fx1, 3] = 255
        tot[hh + legH - footH:hh + legH - footH + 8, fx0:fx1, :3] = ol; tot[hh + legH - 8:hh + legH, fx0:fx1, :3] = ol
        tot[hh + legH - footH:hh + legH, fx0:fx0 + 8, :3] = ol; tot[hh + legH - footH:hh + legH, fx1 - 8:fx1, :3] = ol
    tw = 200; th = tw * tot.shape[0] / ww         # 배경(2000폭) 크기
    cx, bot = 724, 452                             # 창문 앞 나무 바닥 가운데, 다리 끝 높이
    bx0, by0 = cx - tw / 2, bot - th
    out = Image.fromarray(a)
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))   # 바닥 그림자
    from PIL import ImageDraw, ImageFilter
    ImageDraw.Draw(sh).ellipse((X(cx - tw * .55), X(bot - 9), X(cx + tw * .55), X(bot + 7)), fill=(30, 15, 5, 120))
    out = Image.alpha_composite(out.convert('RGBA'), sh.filter(ImageFilter.GaussianBlur(X(4)))).convert('RGB')
    im = Image.fromarray(tot, 'RGBA').resize((X(tw), X(th)), Image.LANCZOS)
    out.paste(im, (X(bx0), X(by0)), im)
    out = out.resize((2000, 588), Image.LANCZOS)
    f = os.path.join(ROOT, 'img', 'shop', 'room.webp'); out.save(f, quality=88, method=6)
    px_shop(out)
    peg_px = [(((c - L) / ww), ((cy - T) / tot.shape[0])) for c in (610, 923, 1247, 1571, 1884) for cy in (601, 1013)]
    U = 680 / 2000                                # 방 칸 = 배경 2000폭 × 0.34
    print('배경', f)
    print('못 자리(방 칸):', [(round((bx0 + px * tw) * U, 1), round((by0 + py * th) * U, 1)) for px, py in peg_px], '진열장 가운데', round(cx * U, 1))


TW_BG = ('forest', 'cave', 'crypt', 'lava', 'ice')

def towerbg():
    """img/raw/tw_*.png(제미나이 통로 16:9) → img/tower/bg_*.webp(1280×720). 오른쪽 아래 ✦ 표시는 왼쪽 아래를 뒤집어 덮어요. 소실점은 모두 가운데·위에서 45% 쯤(게임의 TW3_VY)"""
    for n in TW_BG:
        im = Image.open(os.path.join(RAW, f'tw_{n}.png')).convert('RGB').resize((1280, 720), Image.LANCZOS)
        w, h = im.size; pw, ph = 110, 90
        patch = im.crop((0, h - ph, pw, h)).transpose(Image.FLIP_LEFT_RIGHT); im.paste(patch, (w - pw, h - ph))
        f = os.path.join(ROOT, 'img', 'tower', f'bg_{n}.webp'); im.save(f, quality=80, method=6); print('→', f, os.path.getsize(f) // 1024, 'KB')

SL_CELL = (64, 52, 50)   # 칸 너비·높이·발바닥 줄

def mob():
    a = np.asarray(Image.open(os.path.join(RAW, 'mob_mushroom.png')).convert('RGB')).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    H, W = r.shape
    bg = (r > 170) & (b > 170) & (g < 110)
    bg[int(H * .85):, int(W * .9):] = True                       # 오른쪽 아래 제미나이 표시
    ys, xs = np.where(~bg)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    c = a[y0:y1, x0:x1].astype(np.uint8)
    px = (grid_size(c, 0) * 0 + grid_size(c, 1))
    px = (c.shape[1] / round(c.shape[1] / px) + c.shape[0] / round(c.shape[0] / grid_size(c, 0))) / 2
    nw, nh = round(c.shape[1] / px), round(c.shape[0] / px)
    sm = sample(c, nw, nh)
    m = sample((~bg[y0:y1, x0:x1]).astype(np.uint8)[..., None].repeat(3, 2), nw, nh)[..., 0] > 0
    rgba = np.dstack([sm, (m * 255).astype(np.uint8)])
    im = Image.fromarray(rgba, 'RGBA')
    k = max(1, round(180 / nh)); im = im.resize((nw * k, nh * k), Image.NEAREST)
    if im.height != 180: im = im.resize((round(im.width * 180 / im.height), 180), Image.NEAREST)
    im.save(os.path.join(ROOT, 'img', 'tower', 'mob', 'forest1.webp'), lossless=True)
    print('cell', round(px, 2), 'dots', nw, nh, '->', im.size)

def slash():
    """img/raw/slash_m.png·slash_f.png(제미나이: 뒷모습 베기 6칸, 자홍 배경, 은색 검)
    → img/hero/slash_*.png(칸 64×52, 도트 1칸 = 1px, 검은 지움) + 칸마다 [손x, 손y, 검 각도, 몸 앞이면 1, 검 길이, 머리 꼭대기 줄]"""
    fw, fh, fb = SL_CELL; res = {}
    for n in ('m', 'f'):
        a = np.asarray(Image.open(os.path.join(RAW, f'slash_{n}.png')).convert('RGB')).astype(int)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        H, W = r.shape
        bg = ((r > 140) & (b > 140) & (g < 120) & (abs(r - b) < 90)) | ((r > g + 40) & (b > g + 40))
        bg[int(H * .82):, int(W * .93):] = True                       # 오른쪽 아래 제미나이 표시
        mx, mn = a.max(2), a.min(2)
        loose = ~bg & (mx - mn < 34) & (mx > 45)                       # 회색 계열(칼날 테두리는 바지 색과 비슷)
        bright = loose & (mx > 115)                                    # 은색 칼날 속
        sword = bright                      # 은색 칼날·회색 테두리·손잡이 쇠
        skin = ~bg & (r > 190) & (g > 120) & (b > 70) & (r - b > 50)
        body = ~bg & ~sword
        colc = (~bg & ~loose).sum(0) > 60
        runs, st = [], None
        for x in range(W):
            if colc[x] and st is None: st = x
            if not colc[x] and st is not None:
                if x - st > 80: runs.append((st, x))
                st = None
        if st is not None: runs.append((st, W))
        mg = [runs[0]]
        for q in runs[1:]:
            if q[0] - mg[-1][1] < 60: mg[-1] = (mg[-1][0], q[1])
            else: mg.append(q)
        runs = mg
        assert len(runs) == 6, runs
        hts = []
        for x0, x1 in runs:
            ys, xs = np.nonzero(body[:, x0:x1]); hts.append(ys.max() - ys.min())
        D = float(np.median(hts)) / 42                                 # 캐릭터 키 42도트(지금 뒷모습과 같게)
        out = np.zeros((fh, fw * 6, 4), np.uint8); info = []
        GW, GH = fw * 2, fh + 30                                       # 검 찾기용 넓은 격자(칸 기준)
        for i, (x0, x1) in enumerate(runs):
            ys, xs = np.nonzero(body[:, x0:x1]); xs = xs + x0
            bot = ys.max(); low = ys > bot - (bot - ys.min()) * .15; cx = xs[low].mean()
            gy0 = fb + 30 - GH                                         # 격자 맨 위 줄의 칸 좌표
            Y = (bot + 1 - (fb - (np.arange(GH) + gy0) - .5) * D).astype(int)
            X = (cx + (np.arange(GW) - GW / 2 + .5) * D).astype(int)
            ok = (Y[:, None] >= 0) & (Y[:, None] < H) & (X[None] >= 0) & (X[None] < W)
            Yc, Xc = np.clip(Y, 0, H - 1), np.clip(X, 0, W - 1)
            gBr, gL, gK = bright[Yc][:, Xc] & ok, loose[Yc][:, Xc] & ok, skin[Yc][:, Xc] & ok
            dil = sum(np.roll(np.roll(gBr, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) > 0
            gS = gBr | (gL & dil)                                       # 칼날 + 칼날에 붙은 테두리 한 칸
            gB = ~bg[Yc][:, Xc] & ok & ~gS
            inrun = (X[None] >= x0) & (X[None] < x1)
            gB &= inrun
            # 혼자 떨어진 점 지우기
            nb = sum(np.roll(np.roll(gB, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) - gB
            gB &= nb >= 2
            ox = GW // 2 - fw // 2
            out[:, i * fw:(i + 1) * fw, :3] = a[Yc][:, Xc][-gy0:-gy0 + fh, ox:ox + fw]
            out[:, i * fw:(i + 1) * fw, 3] = gB[-gy0:-gy0 + fh, ox:ox + fw] * 255
            # 검 덩어리(이웃 8칸으로 이어진 것) 중 이 칸 손에 가장 가까운 것
            lab = -np.ones(gS.shape, int); comps = []
            for sy0, sx0 in zip(*np.nonzero(gS)):
                if lab[sy0, sx0] >= 0: continue
                st_ = [(sy0, sx0)]; lab[sy0, sx0] = len(comps); pts = []
                while st_:
                    y, x = st_.pop(); pts.append((x, y))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            yy, xx = y + dy, x + dx
                            if 0 <= yy < GH and 0 <= xx < GW and gS[yy, xx] and lab[yy, xx] < 0: lab[yy, xx] = len(comps); st_.append((yy, xx))
                comps.append(np.array(pts, float))
            K = np.array([(x, y) for y, x in zip(*np.nonzero(gK & inrun))], float)
            best = None
            for P in comps:
                if len(P) < 6: continue
                d = np.min(np.hypot(P[:, None, 0] - K[None, :, 0], P[:, None, 1] - K[None, :, 1]))
                sc = (0 if d <= 4 else 1, -len(P) if d <= 4 else d)       # 손에 닿은 것 중 가장 큰 덩어리
                if best is None or sc < best[0]: best = (sc, P)
            P = best[1]; m = P.mean(0); vt = np.linalg.svd(P - m, full_matrices=False)[2]; ax = vt[0]
            t = (P - m) @ ax; e1, e2 = m + ax * t.min(), m + ax * t.max()
            d1, d2 = [np.min(np.hypot(*(K - e).T)) for e in (e1, e2)]
            grip, tip = (e1, e2) if d1 < d2 else (e2, e1)
            ang = float(np.arctan2(tip[0] - grip[0], -(tip[1] - grip[1])))
            gx, gy = grip[0] - ox, grip[1] + gy0
            front = int(min(d1, d2) < 2.5); ln = float(np.hypot(*(tip - grip)))
            col = out[:, i * fw + fw // 2 - 8:i * fw + fw // 2 + 8, 3]; ht = int(np.nonzero(col.sum(1))[0].min())
            info.append([round(gx, 1), round(gy, 1), round(ang, 2), front, round(ln, 1), ht])
        f = os.path.join(ROOT, 'img', 'hero', f'slash_{n}.png'); Image.fromarray(out, 'RGBA').save(f, optimize=True)
        print('→', f, 'D=%.1f' % D); res[n] = info
    import json; print('const TW3_SL=' + json.dumps(res, separators=(',', ':')) + ';')


def cheer():
    """img/raw/cheer_m.png·cheer_f.png(제미나이: 앞모습 환호 4칸, 자홍 배경) → img/hero/cheer_*.png(칸 64×64, 발바닥 62줄, 도트 1칸 = 1px).
    네 칸 모두 같은 땅(가장 낮은 발)을 기준으로 잘라서 점프 칸은 그만큼 떠 있어요"""
    fw, fh, fb = 64, 64, 62
    for n in ('m', 'f'):
        a = np.asarray(Image.open(os.path.join(RAW, f'cheer_{n}.png')).convert('RGB')).astype(int)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]; H, W = r.shape
        bg = ((r > 140) & (b > 140) & (g < 120) & (abs(r - b) < 90)) | ((r > g + 40) & (b > g + 40))
        bg[int(H * .8):, int(W * .93):] = True
        colc = (~bg).sum(0) > 40
        runs, st = [], None
        for x in range(W):
            if colc[x] and st is None: st = x
            if not colc[x] and st is not None:
                if x - st > 60: runs.append((st, x))
                st = None
        if st is not None: runs.append((st, W))
        mg = [runs[0]]
        for q in runs[1:]:
            if q[0] - mg[-1][1] < 40: mg[-1] = (mg[-1][0], q[1])
            else: mg.append(q)
        runs = mg; assert len(runs) == 4, runs
        bots, hts = [], []
        for x0, x1 in runs:
            ys, xs = np.nonzero(~bg[:, x0:x1]); bots.append(ys.max()); hts.append(ys.max() - ys.min())
        ground = max(bots); D = float(np.median(hts)) / 44
        out = np.zeros((fh, fw * 4, 4), np.uint8)
        for i, (x0, x1) in enumerate(runs):
            ys, xs = np.nonzero(~bg[:, x0:x1]); cx = (xs.min() + xs.max()) / 2 + x0
            Y = (ground + 1 - (fb - np.arange(fh) - .5) * D).astype(int); X = (cx + (np.arange(fw) - fw / 2 + .5) * D).astype(int)
            ok = (Y[:, None] >= 0) & (Y[:, None] < H) & (X[None] >= x0) & (X[None] < x1)
            Yc, Xc = np.clip(Y, 0, H - 1), np.clip(X, 0, W - 1)
            m = ~bg[Yc][:, Xc] & ok
            nb = sum(np.roll(np.roll(m, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) - m
            m &= nb >= 2
            out[:, i * fw:(i + 1) * fw, :3] = a[Yc][:, Xc]; out[:, i * fw:(i + 1) * fw, 3] = m * 255
        f = os.path.join(ROOT, 'img', 'hero', f'cheer_{n}.png'); Image.fromarray(out, 'RGBA').save(f, optimize=True); print('→', f, 'D=%.1f' % D)


if __name__ == '__main__':
    {'floor': floor, 'icons': icons, 'anvil': anvil,
     'icons2': lambda: icons('icon2.png', 4, 4, NAMES2),
     'outfit': lambda: icons('outfit.png', 5, 4, NAMES3, 'co_'), 'shop': shop, 'pxshop': px_shop, 'forge': forge, 'shop2': shop2, 'hero': hero, 'hero2': hero2, 'keeper': keeper, 'counter': counter, 'slash': slash, 'cheer': cheer, 'towerbg': towerbg, 'mob': mob, 'icons3': lambda: icons('icon3.png', 4, 3, NAMES4)}[sys.argv[1]]()
