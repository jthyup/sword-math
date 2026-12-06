# 제미나이가 만든 보스 돌문(img/raw/boss_door.png)을 반으로 잘라 도트로 줄여요: python tools/boss_door.py
from PIL import Image, ImageOps
import numpy as np
src = Image.open('img/raw/boss_door.png').convert('RGB'); W, H = src.size
a = np.asarray(src).astype(float)
# 1) 가운데 이음새 찾기: 가운데 ±15% 안에서 가장 밝은(보라빛) 세로줄
lo, hi = int(W * .35), int(W * .65)
seam = lo + int(np.argmax(a[:, lo:hi].mean(axis=(0, 2))))
print('이음새', seam, '/', W)
# 2) 오른쪽 아래 제미나이 표시(✦)는 왼쪽 아래를 거울처럼 뒤집어 덮어요
im = src.copy(); bw, bh = int(W * .09), int(H * .16)
patch = ImageOps.mirror(src.crop((0, H - bh, bw, H))); im.paste(patch, (W - bw, H - bh))
# 3) 반쪽씩 자르기(이음새 빛줄기 절반씩 포함)
L = im.crop((0, 0, seam, H)); R = im.crop((seam, 0, W, H))
# 4) 도트로 줄이기: 세로 192칸(원본 도트 크기 약 8px)
PH = 192
def px(img):
    w = round(img.width * PH / img.height)
    return img.resize((w, PH), Image.BOX).quantize(colors=48, method=Image.MEDIANCUT, dither=Image.NONE).convert('RGB')
L, R = px(L), px(R)
L.save('img/boss_door_l.png', optimize=True); R.save('img/boss_door_r.png', optimize=True)
print('저장', L.size, R.size)
