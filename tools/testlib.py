# 소드매스 마스터 자동 시험 도우미 (가짜 Firebase로 진짜 서버 없이 시험)
# 준비: pip install playwright && python -m playwright install chromium
import http.server, threading, functools, os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 저장소 폴더
HERE = os.path.dirname(os.path.abspath(__file__))
class _Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def serve(port=8840):
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(_Q, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{port}/index.html'
# 가짜 Firebase + 처음 뜨는 안내창(튜토리얼·패치노트 등) 자동으로 닫기
MOCK = open(os.path.join(HERE, 'fbmock.js'), encoding='utf-8').read() + \
  "\nsetInterval(()=>{try{for(const id of ['obModal','trModal','bsModal','pnModal','twUnlock']){if(id==='trModal'&&window.__trKeep)continue;if(id==='twUnlock'&&window.__twKeep)continue;const m=document.getElementById(id);if(m&&!m.hidden)m.hidden=true}}catch(e){}},200);" + \
  "\ntry{if(!window.__roomOn)localStorage.setItem('sm-room','off')}catch(e){}" + \
  "\nif(!window.__newsOn)window.__noNews=1;" + \
  "\nif(!window.__wkOn)window.__wkOff=1;" + \
  "\nif(!window.__touchOn)try{Object.defineProperty(Navigator.prototype,'maxTouchPoints',{get:()=>0})}catch(e){}"  # 시험 브라우저가 터치 기기로 잡혀도 PC처럼(2026-12-07부터 headless가 터치 10점으로 나옴)
def browser(p):
    exe = os.environ.get('CHROME')  # 설치된 크롬을 쓰려면 CHROME 환경변수에 경로
    return p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
def page(b, w=1280, h=900):
    ctx = b.new_context(viewport={'width': w, 'height': h}); ctx.add_init_script(MOCK)
    pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    return ctx, pg
def signup(pg, nm, n, pin, grade='3', cls='2'):
    pg.click('#toJoin'); pg.wait_for_timeout(200); pg.fill('#suName', nm); pg.select_option('#suGrade', grade)
    pg.fill('#suCls', cls); pg.fill('#suNo', n); pg.fill('#suPin', pin); pg.fill('#suPin2', pin)
    pg.click('#signupForm .btn'); pg.wait_for_timeout(1000)
    pg.click('#urDone', timeout=5000); pg.wait_for_timeout(900); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
def login(pg, nm, pin):
    pg.fill('#liName', nm); pg.fill('#liPin', pin); pg.click('#loginForm .btn'); pg.wait_for_timeout(1500)
def admin(pg):
    pg.evaluate("window.__googleEmail='donnie05124@gmail.com'"); pg.click('#teacherLogin'); pg.wait_for_timeout(1500)
    pg.click('#tabAdmin'); pg.wait_for_timeout(500)
def solve(pg):
    a = pg.evaluate("String(__smTest.ans())"); ch = pg.evaluate("__smTest.choices()")
    if ch:
        L = [str(c) for c in ch]; pg.click(f'[data-ch="{L.index(a) if a in L else 0}"]')
    else:
        pg.fill('#ans', a); pg.press('#ans', 'Enter')
    pg.wait_for_timeout(60)
def store(pg, prefix):
    """가짜 서버에 저장된 문서들 (예: store(pg,'sm_boss/'))"""
    return pg.evaluate("p=>{const d=JSON.parse(localStorage.__fbmock_store).docs;return Object.fromEntries(Object.entries(d).filter(([k])=>k.startsWith(p)))}", prefix)
def stage(pg):
    """예시판: 대장간 방이 떠 있으면 「강화하기」로 강화 화면 열기 (본 서버엔 방이 없어 그냥 지나감)"""
    if pg.evaluate("(()=>{const r=document.getElementById('room');return !!(r&&!r.hidden&&r.offsetParent)})()"):
        pg.evaluate("__smTest.warp('anvil')"); pg.wait_for_timeout(400)
        pg.evaluate("document.getElementById('roomGo').click()"); pg.wait_for_timeout(300)
