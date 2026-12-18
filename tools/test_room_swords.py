"""가짜 대장간에서 검·날개 재시도, 액자 안쪽 범위, 모루 검 표시 검사."""
from pathlib import Path
from testlib import *

url=serve(18952)
hook="""
window.inspectSwords=async()=>{
  const pixels=c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data;
  const draw=async(svg,n)=>shrink(await new Promise(resolve=>svgImg(svg,resolve)),n);
  const outside=[];
  for(const lv of [...GRADES.map((_,i)=>i*STEP),184,185,201,224]){
    const svg=roomSwordSVG(lv,false);
    const cv=await draw(svg,FRAME_SIZE*Q),px=pixels(cv);
    let visible=0;
    for(let i=0;i<cv.width*cv.height;i++){
      if(px[i*4+3]<128)continue;
      visible++;
      if(Math.abs((i%cv.width+.5)/Q-FRAME_SIZE/2)>15 ||
         Math.abs((Math.floor(i/cv.width)+.5)/Q-FRAME_SIZE/2)>18.5){
        outside.push(lv);break
      }
    }
    if(!visible)throw Error('빈 그림 +'+lv)
  }
  return outside
};
window.matchSwords=async lv=>{
  for(const anvil of [true,false]){
    const cv=anvil?anvImg:swImg;
    if(!cv)return false;
    const expected=await new Promise(done=>svgImg(roomSwordSVG(lv,anvil),done));
    if(cv.toDataURL()!==shrink(expected,cv.width).toDataURL())return false
  }
  return true
};
"""
html=Path(ROOT,'index.html').read_text(encoding='utf8').replace('function loadDisp(){',hook+'function loadDisp(){')
with sync_playwright() as p:
    b=browser(p)
    for lite in [False,True]:
        ctx=b.new_context(viewport={'width':1440,'height':810})
        ctx.add_init_script("window.__roomOn=1;localStorage.setItem('sm-lite','"+('on' if lite else 'off')+"');"+MOCK)
        t=ctx.new_page()
        errors=[]
        t.on('pageerror',lambda e:errors.append(str(e)))
        t.route(url,lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=html))
        calls={}
        def flaky(r):
            if r.request.resource_type!='fetch':return r.continue_()
            key=r.request.url.split('?')[0]
            calls[key]=calls.get(key,0)+1
            if calls[key]==1:return r.abort()
            if calls[key]==2:return r.fulfill(content_type='image/webp',body=b'bad')
            r.continue_()
        for pattern in ['**/sw/m17.webp*','**/wingm17.webp*']:t.route(pattern,flaky)
        t.goto(url)
        t.click('#tryLocal')
        t.wait_for_timeout(800)
        t.keyboard.press('Escape')
        def level(lv):
            t.evaluate("lv=>__smTest.hm({w:{L:lv},best:lv})",lv)
            t.wait_for_timeout(450)
        level(180)
        level(175)
        t.wait_for_timeout(5000)
        assert len(calls)==2 and min(calls.values())>=3,calls
        assert t.evaluate("matchSwords(175)"),'늦게 받은 그림이 현재 검을 덮음'
        for lv in [180,185,201]:
            level(lv)
            assert t.evaluate("matchSwords("+str(lv)+")"),lv
        t.screenshot(path=os.path.join(os.environ['TEMP'],'forge-swords-'+str(lite)+'.png'),clip=dict(x=500,y=215,width=520,height=440))
        outside=t.evaluate('inspectSwords()')
        assert not outside,outside
        assert not errors,errors
        print('저사양' if lite else '일반','검·날개 복구, 늦은 응답 무시, 액자·모루 표시 통과')
        ctx.close()
    b.close()
