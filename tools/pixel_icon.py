# 도트 앱 아이콘 그리기: python tools/pixel_icon.py 출력폴더 이름  (지금 아이콘: FORGE=1 TEXT=MATH, 휴대폰용 여백 판은 MASK=1 추가)
import sys, json, math, base64, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from testlib import *
OUT = sys.argv[1]; NAME = sys.argv[2] if len(sys.argv) > 2 else 'pix2'
N = 32
C = {
 'K': '#0b0807',
 'A': '#c3ccd6', 'a': '#7d8794', 'd': '#3e444e', 'e': '#262a31',
 'c': '#e8eef4', 'W': '#fff6d6', 'Y': '#ffd27a', 'O': '#ff9a3c', 'R': '#e8590c', 'r': '#a8380a',
 'G': '#ffc95a', 'g': '#b8641c', 'B': '#7a4420', 'b': '#4a2812',
 'H': '#eef3f8', 'h': '#a9b4c1', 'i': '#6c7684', 'T': '#c07a3c', 't': '#6b3a1a',
 'S': '#ffe08a', 's': '#ff8a2a', 'L': '#fff1c2',
}
g = [[None] * N for _ in range(N)]
def put(x, y, c):
    if 0 <= x < N and 0 <= y < N: g[y][x] = c
def row(y, x0, x1, c):
    for x in range(x0, x1 + 1): put(x, y, c)
# ---- 모루 ----
row(17, 2, 27, 'A'); row(18, 4, 27, 'a'); row(19, 7, 27, 'd'); row(20, 9, 26, 'e')
put(2, 17, 'a'); put(3, 17, 'A')
for y in (21, 22, 23):
    row(y, 12, 21, 'a'); put(12, y, 'd'); put(21, y, 'e')
put(13, 21, 'A'); put(13, 22, 'A')
row(24, 10, 23, 'a'); row(25, 8, 25, 'a'); row(26, 7, 26, 'd'); row(27, 7, 26, 'e')
put(10, 24, 'A'); put(8, 25, 'A'); put(9, 25, 'A')
# ---- 검 (3줄 칼날, 손잡이 쪽이 더 뜨거움) ----
def heat(x):
    return 0 if x < 8 else 1 if x < 12 else 2 if x < 17 else 3
TOP = ['c', 'W', 'W', 'Y']; MID = ['A', 'Y', 'O', 'O']; LOW = ['a', 'O', 'R', 'R']
for x in range(5, 22): put(x, 14, TOP[heat(x)])
for x in range(4, 22): put(x, 15, MID[heat(x)])
for x in range(5, 22): put(x, 16, LOW[heat(x)])
put(3, 15, 'c')  # 칼끝
for y in range(12, 19): put(22, y, 'G'); put(23, y, 'g' if y in (12, 18) else 'G')
put(22, 12, 'Y'); put(22, 18, 'g')
row(14, 24, 26, 'B'); row(15, 24, 26, 'B'); row(16, 24, 26, 'b')
for y in (14, 15, 16): put(27, y, 'G'); put(28, y, 'g')
put(27, 14, 'Y')
# ---- 망치 (세로 머리, 오른쪽 손잡이, 때리는 면은 아래) ----
for y in range(3, 11):
    for x in range(13, 20):
        put(x, y, 'H' if x <= 14 else 'h')
row(3, 13, 19, 'c'); row(4, 15, 19, 'H')
for x in range(13, 20): put(x, 6, 'i' if x > 14 else 'h'); put(x, 7, 'i' if x > 14 else 'h')
row(9, 15, 19, 'i'); row(10, 13, 19, 'd')
row(5, 20, 26, 'T'); row(6, 20, 26, 'T'); row(7, 20, 26, 't'); put(20, 5, 't')
for y in (5, 6, 7): put(27, y, 't')
# ---- 검은 테두리 ----
fill = [[g[y][x] is not None for x in range(N)] for y in range(N)]
for y in range(N):
    for x in range(N):
        if not fill[y][x] and any(0 <= x + dx < N and 0 <= y + dy < N and fill[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            g[y][x] = 'K'
# ---- 휘두르는 자국과 불꽃(테두리 없이) ----
for x, y in [(11, 2), (11, 3), (11, 5), (21, 2), (22, 3), (10, 7), (9, 4)]:
    if g[y][x] is None: g[y][x] = 'L'
FX = [(16, 13, 'W'), (17, 13, 'W'), (15, 13, 'S'), (18, 13, 'S'), (17, 12, 'W'), (16, 12, 'S'),
      (19, 12, 'S'), (20, 11, 's'), (21, 10, 'S'), (22, 9, 's'), (20, 9, 'S'), (23, 11, 's'),
      (14, 12, 's'), (12, 13, 'S'), (11, 12, 's'), (10, 13, 'S'), (9, 11, 's'), (8, 13, 's'),
      (24, 8, 'S'), (25, 11, 's'), (19, 10, 's'), (6, 12, 'S'), (26, 9, 'S'), (21, 7, 's')]
for x, y, c in FX:
    if g[y][x] is None: g[y][x] = c
# ---- 글자 띠 (TEXT=MATH 또는 TEXT=수학) ----
FONT = {
 'M': ['10001','11011','10101','10001','10001'], 'A': ['01110','10001','11111','10001','10001'],
 'T': ['11111','00100','00100','00100','00100'], 'H': ['10001','10001','11111','10001','10001'],
 '수': ['0001000','0010100','1100011','0000000','1111111','0001000','0001000'],
 '학': ['0110010','1111010','0110011','1001010','0110010','1111110','0000010'],
}
TEXT = os.environ.get('TEXT', '')
MASK = os.environ.get('MASK') == '1'
# 글자가 있으면 40칸 판에 그림을 옮기고 모루 아래에 띠를 붙여요(모루가 안 가려지게)
M = 40 if TEXT else 32
OX, OY = (4, 1) if TEXT else (0, 0)
G = [[None] * M for _ in range(M)]
for y in range(N):
    for x in range(N):
        if g[y][x] and 0 <= y + OY < M and 0 <= x + OX < M: G[y + OY][x + OX] = g[y][x]
if TEXT:
    gl = [FONT[ch] for ch in TEXT]; gh = len(gl[0]); gap = 1 if gh == 5 else 2
    tw = sum(len(x[0]) for x in gl) + gap * (len(gl) - 1)
    r1 = M - 3; r0 = r1 - gh - 1  # 띠의 위·아래 줄
    x0, x1 = 6, M - 7
    for y in range(r0 - 1, r1 + 2):
        for x in range(x0 - 1, x1 + 2): G[y][x] = 'K'
    for y in range(r0, r1 + 1):
        for x in range(x0, x1 + 1): G[y][x] = 'Y' if y == r0 else 'g' if y == r1 else 'G'
    for y in range(r0 + 1, r1 + 2):  # 띠 끝 꼬리(뒤로 접힌 부분)
        for x in (x0 - 3, x0 - 2, x1 + 2, x1 + 3): G[y][x] = 'g' if y < r1 + 1 else 'K'
        G[y][x0 - 4] = 'K'; G[y][x1 + 4] = 'K'
    mid = (r0 + 1 + r1 + 1) // 2
    G[mid][x0 - 4] = None; G[mid][x0 - 3] = 'K'; G[mid][x1 + 4] = None; G[mid][x1 + 3] = 'K'
    for x in list(range(x0 - 4, x0 - 1)) + list(range(x1 + 2, x1 + 5)): G[r0][x] = 'K' if G[r0][x] is None else G[r0][x]
    cx0 = (M - tw) // 2 + ((M - tw) % 2); ty = r0 + (r1 - r0 + 1 - gh) // 2
    for gi in gl:
        for yy, line in enumerate(gi):
            for xx, ch in enumerate(line):
                if ch == '1': G[ty + yy][cx0 + xx] = 'K'
        cx0 += len(gi[0]) + gap
# ---- 배경: 둥근 네모 + 내려치는 곳에서 퍼지는 숯불 빛 ----
def glow(x, y):
    dist = math.hypot((x - 16 - OX) * 0.95, (y - 14 - OY) * 1.1)
    return '#7a3a12' if dist < 5 else '#5a2a10' if dist < 8.5 else '#3a1b0c' if dist < 12 else '#24120a' if dist < 16 else '#160c07'
FORGE = os.environ.get('FORGE') == '1'
def forge(x, y):
    # 뒤쪽 벽돌 화로: 아치 입구 안에서 불길이 타올라요
    gx, gy = x - OX, y - OY          # 32칸 그림 기준 좌표
    ax, top, bot = 16, 4, 22          # 아치 가운데, 아치 꼭대기, 바닥
    hw = 10.5                         # 입구 반폭
    inside = abs(gx + .5 - ax) <= hw and gy >= top and (gy >= top + hw * .55 or math.hypot((gx + .5 - ax) / hw, (gy + .5 - top - hw * .55) / (hw * .55)) <= 1)
    if inside and gy <= bot:
        fh = 13 + 2.6 * math.sin(gx * 1.3) + 1.8 * math.sin(gx * .61 + 2) + (3 if abs(gx - ax) < 5 else 0)
        t = bot - gy                   # 바닥에서 높이
        if t < 3: return '#ffe8a0'
        if t < fh * .45: return '#f0a038'
        if t < fh * .75: return '#d8641e'
        if t < fh: return '#a83a16'
        if t < fh + 2: return '#6a200c'
        return '#3a140a'
    # 아치 테두리 돌
    if abs(gx + .5 - ax) <= hw + 2 and gy >= top - 2 and (gy >= top + hw * .55 or math.hypot((gx + .5 - ax) / (hw + 2), (gy + .5 - top - hw * .55) / (hw * .55 + 2)) <= 1) and gy <= bot:
        return '#6a3a24' if (gx + gy) % 3 else '#55301d'
    if gy > bot:                       # 바닥
        return '#2a1a12' if (gx // 3 + gy) % 2 else '#24160f'
    # 벽돌 벽
    br = (gy // 3) % 2
    if gy % 3 == 0 or (gx + br * 2) % 5 == 0: return '#1e0f09'
    return '#3e1f13' if ((gx + br * 2) // 5 + gy // 3) % 3 else '#4a2617'
NOBG = os.environ.get('NOBG') == '1'  # 게임 화면 맨 위 로고용: 배경 없이 그림만
def bg(x, y):
    if NOBG: return '#000' if G[y][x] else None
    if FORGE and not MASK:
        r = 5.5 * M / 32
        qx = min(max(x + .5, r), M - r); qy = min(max(y + .5, r), M - r)
        dd = math.hypot(x + .5 - qx, y + .5 - qy)
        if dd > r: return None
        if dd > r - 1: return '#9a521e'
        return forge(x, y)
    if FORGE and MASK: return forge(x, y)
    if MASK: return glow(x, y)
    r = 5.5 * M / 32
    qx = min(max(x + .5, r), M - r); qy = min(max(y + .5, r), M - r)
    dd = math.hypot(x + .5 - qx, y + .5 - qy)
    if dd > r: return None
    if dd > r - 1: return '#9a521e'
    return glow(x, y)
cells = []
for y in range(M):
    for x in range(M):
        b = bg(x, y)
        if b is None: continue
        cells.append([x, y, C[G[y][x]] if G[y][x] else b])
T = M
if MASK:  # 휴대폰이 동그랗게 잘라도 안 잘리게 바깥 여백
    pad = M // 8; T = M + pad * 2
    cells = [[x + pad, y + pad, c] for x, y, c in cells]
    have = {(x, y) for x, y, _ in cells}
    cells += [[x, y, '#160c07'] for y in range(T) for x in range(T) if (x, y) not in have]
with sync_playwright() as p:
    br = browser(p); pg = br.new_page()
    js = """([cells,n,t])=>{const c=document.createElement('canvas');c.width=c.height=n;const x=c.getContext('2d');const k=n/t;for(const [a,b,col] of cells){x.fillStyle=col;x.fillRect(Math.round(a*k),Math.round(b*k),Math.round((a+1)*k)-Math.round(a*k),Math.round((b+1)*k)-Math.round(b*k))}return c.toDataURL('image/png')}"""
    for n in [int(v) for v in os.environ.get('SIZES', '512,192,180,64,48,32').split(',')]:
        dd = pg.evaluate(js, [cells, n, T]); open(os.path.join(OUT, f'{NAME}-{n}.png'), 'wb').write(base64.b64decode(dd.split(',')[1]))
print('ok')
