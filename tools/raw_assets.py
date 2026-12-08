# 제미나이 그림(img/raw/) → 게임용 도트 그림
#   python tools/raw_assets.py floor   → img/floor.png (이어 붙이는 바닥, 원래 도트 크기)
#   python tools/raw_assets.py icons   → img/ui/gi_*.png (아이콘 12개, 배경 투명)
#   python tools/raw_assets.py icons2  → img/ui/gi_*.png (메뉴 아이콘 16개, icon2.png 4×4)
#   python tools/raw_assets.py outfit  → img/ui/co_*.png (꾸미기 20개, outfit.png 5×4)
#   python tools/raw_assets.py shop    → img/shop/room.webp (shop_clean.png 배경 + 작은 탁자 지우기 + hammer_wall.png 벽 망치걸이를 창문 밑에 넓혀 붙임)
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



def shop():
    """상점 방 배경: 제미나이 shop_clean.png(바닥 망치대 지운 판)에서
    ① 창문 밑 작은 공구 탁자를 왼쪽 벽 판자·바닥으로 덮고 ② 벽 망치걸이(hammer_wall.png)를 옆으로 넓혀 그 자리 벽에 붙이고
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
    # ② 벽 망치걸이
    r = np.asarray(Image.open(os.path.join(RAW, 'hammer_wall.png')).convert('RGB')).astype(int)
    rh, rw = r.shape[:2]; R, G, B = r[..., 0], r[..., 1], r[..., 2]
    bgm = (R > G + 80) & (B > G + 80); bgm[int(rh * .85):, int(rw * .88):] = True
    ys, xs = np.nonzero(~bgm); T, Bt, L, Rt = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    r, al = r[T:Bt, L:Rt].copy(), (~bgm[T:Bt, L:Rt]).astype(np.uint8) * 255
    hh, ww = r.shape[:2]
    sat = r.max(2) - r.min(2)
    gray = (sat < 28) & (r.max(2) < 150); gray[:int(hh * .25)] = False
    pegs = []  # (x0,x1,y0,y1) 못 + 그림자 여유
    for cx in (610, 923, 1247, 1571, 1884):
        for cy in (601, 1013):
            x0, x1, yy0, yy1 = cx - L - 70, cx - L + 80, cy - T - 75, cy - T + 85
            pegs.append((x0, x1, yy0, yy1))
    clean = r.copy()
    for x0, x1, yy0, yy1 in pegs:               # 못 지우기: 같은 높이의 왼쪽 판자로 덮기(판자 결이 가로라 자연스러움)
        sh = x1 - x0 + 20
        clean[yy0:yy1, x0:x1] = r[yy0:yy1, x0 - sh:x1 - sh]
    fl, fr = 166, ww - 171                        # 왼쪽·오른쪽 틀
    tw, th = 228, 88                              # 배경(2000폭)에서 차지할 크기
    newW = int(round(hh * tw / th)); mid = newW - fl - (ww - fr)
    midimg = Image.fromarray(clean[:, fl:fr].astype(np.uint8)).resize((mid, hh), Image.NEAREST)
    midal = Image.fromarray(al[:, fl:fr]).resize((mid, hh), Image.NEAREST)
    big = np.zeros((hh, newW, 3), np.uint8); bal = np.zeros((hh, newW), np.uint8)
    big[:, :fl] = clean[:, :fl]; bal[:, :fl] = al[:, :fl]
    big[:, fl:fl + mid] = np.asarray(midimg); bal[:, fl:fl + mid] = np.asarray(midal)
    big[:, fl + mid:] = clean[:, fr:]; bal[:, fl + mid:] = al[:, fr:]
    # 못 다시 꽂기(원래 못 그림, 가운데 칸 비율 그대로)
    fr0 = [(c - L - fl) / (fr - fl) for c in (610, 923, 1247, 1571, 1884)]
    peg_px = []
    for i, f in enumerate(fr0):
        for j, cy in enumerate((601, 1013)):
            x0, x1, yy0, yy1 = pegs[i * 2 + j]
            patch, pm = r[yy0:yy1, x0:x1], gray[yy0:yy1, x0:x1]
            dark = patch.max(2) < 95             # 못 그림자
            m = pm | dark
            nx = int(round(fl + f * mid)) - (x1 - x0) // 2 + (x0 + 70 - (int(round(fl + (x0 + 70 - fl) * 0)) )) * 0
            cxo = int(round(fl + f * mid)); ox = cxo - ((610, 923, 1247, 1571, 1884)[i] - L - x0)
            reg = big[yy0:yy1, ox:ox + (x1 - x0)]
            reg[m] = patch[m]
            peg_px.append((cxo / newW, (cy - T) / hh))
    rack = Image.fromarray(big); ra = Image.fromarray(bal)
    bx0, by0 = 610, 240
    rs = rack.resize((X(tw), X(th)), Image.LANCZOS); rsa = ra.resize((X(tw), X(th)), Image.LANCZOS)
    out = Image.fromarray(a); out.paste(rs, (X(bx0), X(by0)), rsa)
    out = out.resize((2000, 588), Image.LANCZOS)
    f = os.path.join(ROOT, 'img', 'shop', 'room.webp'); out.save(f, quality=88, method=6)
    U = 680 / 2000                                # 방 칸 = 배경 2000폭 × 0.34
    print('배경', f)
    print('못 자리(방 칸):', [(round((bx0 + px * tw) * U, 1), round((by0 + py * th) * U, 1)) for px, py in peg_px])


if __name__ == '__main__':
    {'floor': floor, 'icons': icons, 'anvil': anvil,
     'icons2': lambda: icons('icon2.png', 4, 4, NAMES2),
     'outfit': lambda: icons('outfit.png', 5, 4, NAMES3, 'co_'), 'shop': shop}[sys.argv[1]]()
