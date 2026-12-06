# 도트 앱 아이콘 그리기(32×32): python tools/pixel_icon.py 출력폴더 이름  (MASK=1 이면 휴대폰용 여백 판)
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
# ---- 배경: 둥근 네모 + 내려치는 곳에서 퍼지는 숯불 빛 ----
def bg(x, y):
    r = 5.5
    qx = min(max(x + .5, r), N - r); qy = min(max(y + .5, r), N - r)
    dd = math.hypot(x + .5 - qx, y + .5 - qy)
    if dd > r: return None
    if dd > r - 1: return '#9a521e'
    dist = math.hypot((x - 16) * 0.95, (y - 14) * 1.1)
    return '#7a3a12' if dist < 5 else '#5a2a10' if dist < 8.5 else '#3a1b0c' if dist < 12 else '#24120a' if dist < 16 else '#160c07'
MASK = os.environ.get('MASK') == '1'
if MASK:  # 휴대폰이 동그랗게 잘라도 안 잘리게: 40칸 바탕 가운데에 32칸 그림
    _bg = bg
    def bg(x, y):
        dist = math.hypot((x - 16) * 0.95, (y - 14) * 1.1)
        return '#7a3a12' if dist < 5 else '#5a2a10' if dist < 8.5 else '#3a1b0c' if dist < 12 else '#24120a' if dist < 16 else '#160c07'
cells = []
for y in range(N):
    for x in range(N):
        b = bg(x, y)
        if b is None: continue
        cells.append([x, y, C[g[y][x]] if g[y][x] else b])
if MASK:
    cells = [[x + 4, y + 4, c] for x, y, c in cells]
    have = {(x, y) for x, y, _ in cells}
    cells += [[x, y, '#160c07'] for y in range(40) for x in range(40) if (x, y) not in have]
with sync_playwright() as p:
    br = browser(p); pg = br.new_page()
    js = """([cells,n])=>{const c=document.createElement('canvas');c.width=c.height=n;const x=c.getContext('2d');const k=n/(MASK40?40:32);for(const [a,b,col] of cells){x.fillStyle=col;x.fillRect(Math.round(a*k),Math.round(b*k),Math.ceil(k),Math.ceil(k))}return c.toDataURL('image/png')}"""
    for n in (512, 192, 180, 64, 48, 32):
        dd = pg.evaluate(js.replace('MASK40', 'true' if MASK else 'false'), [cells, n]); open(os.path.join(OUT, f'{NAME}-{n}.png'), 'wb').write(base64.b64decode(dd.split(',')[1]))
print('ok')
