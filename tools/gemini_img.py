# 제미나이로 그림 만들기: python tools/gemini_img.py "만들 그림 설명" -o 저장할파일.png [-r 참고그림.png ...] [-m 모델]
#   python tools/gemini_img.py --list        → 그림을 만들 수 있는 모델 목록
# API 키는 저장소 밖 파일 C:\Users\Admin\.gemini_key(한 줄) 또는 환경변수 GEMINI_API_KEY 에서 읽어요.
# 키는 화면에 찍지 않고, 저장소에 절대 올리지 않아요.
import argparse, base64, json, mimetypes, os, sys, urllib.request, urllib.error

API = 'https://generativelanguage.googleapis.com/v1beta'
KEYFILE = os.path.join(os.path.expanduser('~'), '.gemini_key')
DEFAULT_MODELS = ['gemini-3-pro-image-preview', 'gemini-2.5-flash-image', 'gemini-2.5-flash-image-preview']


def key():
    k = os.environ.get('GEMINI_API_KEY', '').strip()
    if not k and os.path.exists(KEYFILE):
        k = open(KEYFILE, encoding='utf-8-sig').read().strip()
    if not k:
        sys.exit(f'API 키가 없어요. {KEYFILE} 파일에 키 한 줄을 넣어 주세요.')
    return k


def call(path, body=None):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'x-goog-api-key': key(), 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        msg = e.read().decode('utf-8', 'replace')
        try:
            msg = json.loads(msg)['error']['message']
        except Exception:
            pass
        raise RuntimeError(f'{e.code}: {msg[:400]}')


def list_models():
    out, tok = [], ''
    while True:
        d = call('/models?pageSize=200' + (f'&pageToken={tok}' if tok else ''))
        out += d.get('models', [])
        tok = d.get('nextPageToken')
        if not tok:
            break
    return [m['name'].split('/', 1)[1] for m in out
            if 'generateContent' in m.get('supportedGenerationMethods', []) and 'image' in m['name']]


def gen(prompt, refs, model):
    parts = [{'text': prompt}]
    for f in refs:
        mt = mimetypes.guess_type(f)[0] or 'image/png'
        parts.append({'inline_data': {'mime_type': mt, 'data': base64.b64encode(open(f, 'rb').read()).decode()}})
    d = call(f'/models/{model}:generateContent',
             {'contents': [{'parts': parts}], 'generationConfig': {'responseModalities': ['TEXT', 'IMAGE']}})
    imgs, txt = [], []
    for c in d.get('candidates', []):
        for p in c.get('content', {}).get('parts', []):
            b = p.get('inlineData') or p.get('inline_data')
            if b:
                imgs.append(base64.b64decode(b['data']))
            elif p.get('text'):
                txt.append(p['text'])
    return imgs, ' '.join(txt)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('prompt', nargs='?')
    ap.add_argument('-o', '--out', default='gemini_out.png')
    ap.add_argument('-r', '--ref', action='append', default=[])
    ap.add_argument('-m', '--model')
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    if a.list:
        print('\n'.join(list_models()) or '그림 모델이 안 보여요')
        sys.exit()
    if not a.prompt:
        ap.error('그림 설명을 적어 주세요')
    models = [a.model] if a.model else DEFAULT_MODELS
    for m in models:
        try:
            imgs, txt = gen(a.prompt, a.ref, m)
        except RuntimeError as e:
            print(f'[{m}] 안 됨 → {e}')
            continue
        if not imgs:
            print(f'[{m}] 그림 없이 답만 옴: {txt[:300]}')
            continue
        base, ext = os.path.splitext(a.out)
        for i, b in enumerate(imgs):
            f = a.out if i == 0 else f'{base}_{i}{ext}'
            open(f, 'wb').write(b)
            print(f'[{m}] 저장: {f}')
        if txt:
            print('제미나이 말:', txt[:300])
        break
    else:
        sys.exit('그림을 만들지 못했어요.')
