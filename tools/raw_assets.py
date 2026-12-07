# 제미나이 그림(img/raw/) → 게임용 도트 그림
#   python tools/raw_assets.py floor   → img/floor.png (이어 붙이는 바닥, 원래 도트 크기)
#   python tools/raw_assets.py icons   → img/ui/gi_*.png (아이콘 12개, 배경 투명)
#   python tools/raw_assets.py icons2  → img/ui/gi_*.png (메뉴 아이콘 16개, icon2.png 4×4)
#   python tools/raw_assets.py outfit  → img/ui/co_*.png (꾸미기 20개, outfit.png 5×4)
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


if __name__ == '__main__':
    {'floor': floor, 'icons': icons, 'anvil': anvil,
     'icons2': lambda: icons('icon2.png', 4, 4, NAMES2),
     'outfit': lambda: icons('outfit.png', 5, 4, NAMES3, 'co_')}[sys.argv[1]]()
