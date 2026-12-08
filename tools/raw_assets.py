# 제미나이 그림(img/raw/) → 게임용 도트 그림
#   python tools/raw_assets.py floor   → img/floor.png (이어 붙이는 바닥, 원래 도트 크기)
#   python tools/raw_assets.py icons   → img/ui/gi_*.png (아이콘 12개, 배경 투명)
#   python tools/raw_assets.py icons2  → img/ui/gi_*.png (메뉴 아이콘 16개, icon2.png 4×4)
#   python tools/raw_assets.py outfit  → img/ui/co_*.png (꾸미기 20개, outfit.png 5×4)
#   python tools/raw_assets.py shop    → img/shop/room.webp + room_px.png(도트판) (shop_clean.png 배경 + 작은 탁자 지우기 + hammer_wall.png 망치 진열장에 다리 붙여 바닥에 세움)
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



PX_W = 425   # 상점 방 도트 칸: 방 680칸 ÷ 캐릭터 1.6배 = 425칸 (색 줄이기는 불빛이 죽어서 안 함)

def px_shop(im=None):
    """상점 배경을 대장간 방처럼 굵은 도트로: 425×125로 줄여서 → img/shop/room_px.png
    (게임은 이걸 칸 그대로 키워서 그려요. 캐릭터 도트(1.6배) 크기와 같아요)"""
    im = (im or Image.open(os.path.join(ROOT, 'img', 'shop', 'room.webp'))).convert('RGB')
    gh = round(PX_W * 200 / 680)
    q = im.resize((PX_W, gh), Image.LANCZOS)
    f = os.path.join(ROOT, 'img', 'shop', 'room_px.png'); q.save(f, optimize=True); print('→', f, q.size)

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


if __name__ == '__main__':
    {'floor': floor, 'icons': icons, 'anvil': anvil,
     'icons2': lambda: icons('icon2.png', 4, 4, NAMES2),
     'outfit': lambda: icons('outfit.png', 5, 4, NAMES3, 'co_'), 'shop': shop, 'pxshop': px_shop}[sys.argv[1]]()
