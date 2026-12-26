// 교사 전용 로컬 길잡이. 대화는 현재 로그인 동안에만 메모리에 둔다.
export function createHelper({admin,jumpTo,first}){
const host=document.createElement('div')
host.id='teacherHelper'
const root=host.attachShadow({mode:'open'}),$=id=>root.getElementById(id)
root.innerHTML=`<style>
:host{--title:Warhaven,"Malgun Gothic",sans-serif;position:fixed;right:0;bottom:0;z-index:1055;font:16px/1.5 "Malgun Gothic",sans-serif;text-align:left}
:host([hidden]){display:none!important}
*{box-sizing:border-box}
button,input{color:#fff3d8;background:#241617;border:1px solid #926747;border-radius:4px;font:inherit}
button{cursor:pointer}button:hover{filter:brightness(1.2)}button:focus-visible,input:focus-visible{outline:2px solid #ffbf67}
button.primary{background:linear-gradient(#d25a10,#9e3705);border:2px solid #ffae4e;box-shadow:0 2px 0 #120800}
#guide .tail small{color:#e2c7a8}
#guide #invite{bottom:39px;right:calc(100% + 6px);pointer-events:none}
#guide #invite:after{top:14px;bottom:auto;right:-8px;transform:rotate(-45deg)}
@media(min-width:641px){#guide #wizard canvas{width:84px;height:84px}}
@media(max-width:640px){#guide #invite{bottom:27px;max-width:calc(100vw - 148px);word-break:keep-all;font-size:14px}}

#guide{position:fixed;right:clamp(12px,2vw,34px);bottom:18px;z-index:2;color:#fff1d5;--sun:#ffcf77;--paper:#fff1cf}
#guide [hidden]{display:none!important}
#guide button{font:700 15px/1.4 var(--title)}
#guide button:disabled{opacity:.5;cursor:default}
#guide canvas{image-rendering:pixelated;display:block;filter:drop-shadow(0 3px 1px #090409a8)}
#guide #wizard{position:relative;display:flex;align-items:center;flex-direction:column;gap:0;border:none;padding:0;background:none}
#wizard canvas{width:100px;height:100px;animation:bob 3s ease-in-out infinite}
#wizard:before{content:"";position:absolute;inset:5px 0;background:radial-gradient(closest-side,#bc79ff66,transparent)}
#wizard span{margin-top:-6px;background:linear-gradient(#533461,#291831);border:2px solid #e7b455;padding:4px 10px;border-radius:5px;box-shadow:0 0 0 2px #241220,inset 0 2px #ffd89d42,0 4px 8px #0009;color:#ffdf97;z-index:1}
@keyframes bob{50%{transform:translateY(-4px)}}
#invite{position:absolute;bottom:110px;right:1px;width:max-content;max-width:80vw;padding:11px 13px;background:var(--paper);color:#392139;border:2px solid #e7b766;box-shadow:0 0 0 3px #2a1320,0 6px 14px #0006;border-radius:11px;font:700 16px/1.5 var(--title);visibility:hidden}
#invite:after{content:"";position:absolute;bottom:-8px;right:46px;width:13px;height:13px;background:var(--paper);transform:rotate(45deg);border-bottom:2px solid #e7b766;border-right:2px solid #e7b766}
#guide:has(#wizard:hover) #invite,#guide:has(#wizard:focus-visible) #invite,#invite.welcome{visibility:visible}
#chat{width:min(398px,calc(100vw - 24px));height:min(570px,calc(100dvh - 96px));display:flex;flex-flow:column;background:#211515;box-shadow:0 0 0 3px #110b09,0 16px 50px #000a;overflow:hidden;border:2px solid #c99754;border-radius:9px;transform-origin:bottom right;animation:unfold .2s ease-out}
@keyframes unfold{from{opacity:0;transform:translateY(12px) scale(.96)}}
#guide .cap{display:flex;align-items:center;gap:11px;padding:10px 13px;background:linear-gradient(120deg,#482658,#2e1b37 82%);box-shadow:inset 0 2px #ffffff17;border-bottom:2px solid #906240}
.cap canvas{width:55px;height:55px}
.cap strong{font:700 21px var(--title);color:var(--sun);text-shadow:0 2px #15101d}
#guide .cap small{display:block;font-size:13px;color:#ead8ff;margin-top:3px}
#guide .cap button{margin-left:auto;font:24px/1 sans-serif;padding:4px 9px;color:#ffedce;border:1px solid #976884;background:#23112c}
#thread{padding:17px 14px;overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#805336 #1a100e;flex:1;background:radial-gradient(ellipse at top left,#50345033,transparent 75%),#19100e}
#thread article{display:flex;gap:8px;margin-top:17px;align-items:flex-start}
#thread article:first-child{margin-top:0}
#thread canvas{width:41px;height:41px}
#thread .bubble{font:15px/1.65 'Malgun Gothic',sans-serif;word-break:keep-all;overflow-wrap:anywhere;white-space:pre-line;padding:11px 14px;background:#38261e;color:#ffefd6;border:1px solid #765138;border-radius:2px 13px 13px 13px;max-width:85%}
#thread .ask{justify-content:end}
#thread .ask .bubble{border-radius:13px 2px 13px 13px;background:#633516;border-color:#b97135;color:#fff4e4}
#thread .answers{display:flex;gap:7px;flex-wrap:wrap;margin:10px 0 0 49px}
#guide .answers button{padding:6px 11px;background:#31203b;border:1px solid #9164a4;color:#efd7ff;border-radius:6px}
#guide .bubble button{margin:12px 0 2px;width:100%;padding:4px 7px;display:flex;align-items:center;justify-content:center;gap:7px;font-size:16px}
#guide .bubble button img{width:21px;height:21px}
#guide form{padding:11px;background:#302019;border-top:1px solid #654631}
#guide .compose{display:flex;gap:7px}
#guide input{width:0;flex:1;color:#fff4da;padding:10px;background:#170f0e;font-size:16px}
#guide input::placeholder{color:#bea489}
#guide .compose button{padding:3px 10px}
#guide .tail{display:flex;align-items:center;justify-content:space-between;gap:4px;margin-top:9px}
#guide .tail small{font-size:12px}
#guide .tail button{padding:2px 6px;background:none;color:#ffd785;border:0;font-size:14px}
.guideFocus{outline:3px solid #ffce62;outline-offset:3px;box-shadow:0 0 24px #ffb735aa!important}
@media(max-width:640px){#guide{bottom:12px;right:12px}#wizard canvas{width:72px;height:72px}#wizard span{font-size:13px;padding:2px 6px}#invite{bottom:88px}#guide #chat{height:min(580px,calc(100dvh - 85px))}#thread{padding:12px 9px}#thread .bubble{font-size:14px}#thread canvas{width:33px;height:33px}#thread .answers{margin-left:41px}#guide .tail small{font-size:11px}}
@media(max-height:470px){#guide .cap{padding:4px 10px}.cap canvas{width:32px;height:32px}#guide .cap small,#guide .tail{display:none}#guide #chat{height:calc(100dvh - 24px)}}
@media(prefers-reduced-motion:reduce){#guide *{animation:none!important}}
</style>
<div id="guide">
<button id="wizard" aria-label="소드매스 길잡이 열기" aria-controls="chat" aria-expanded="false"><canvas width="48" height="48"></canvas><span>소드매스 길잡이</span></button>
<div id="invite">무엇이 궁금하신가요?</div>
<section id="chat" hidden aria-label="소드매스 길잡이">
<div class="cap"><canvas width="48" height="48"></canvas><div><strong>소드매스 길잡이</strong><small>선생님을 위한 사용법 안내</small></div><button id="fold" title="접기" aria-label="채팅창 접기">−</button></div>
<div id="thread" role="log" aria-live="polite"></div>
<form id="guideForm">
<div class="compose"><input id="ask" aria-label="길잡이에게 질문하기" autocomplete="off" maxlength="120" placeholder="기능 이름이나 질문을 입력하세요"><button class="primary">전송</button></div>
<div class="tail"><button id="examples" type="button">✦ 추천 질문</button><small>학생 이름이나 비밀번호는 쓰지 마세요.</small></div>
</form>
</section>
</div>
`
const menu={home:'관리 홈',kids:'학생 관리',measure:'학습 측정',report:'학습 리포트',range:'출제 범위',questions:'우리 반 문제',help:'특훈 도움 요청',inbox:'메시지·알림',settings:'계정·설정',bugs:'오류 신고',approve:'교사 승인',schools:'학교 관리',learn:'학생별 학습',edit:'학생 정보 수정',manual:'사용 설명서',tour:'교사 튜토리얼',view:'학생 화면 보기',games:'게임 기록'}
const guide=$('guide'),thread=$('thread'),ask=$('ask'),wizard=$('wizard'),chat=$('chat'),invite=$('invite')
const sprite=document.createElement('canvas')
sprite.width=sprite.height=48
const pen=sprite.getContext('2d'),ink='#1e1028',yellow='#ffd35d',white='#fff6df',shadow='#afa2cf'
function rect(x,y,w,h,c){pen.fillStyle=c;pen.fillRect(x,y,w,h)}
function band(y,widths,c,mid=24){widths.forEach((w,i)=>rect(mid-w,y+i,2*w,1,c))}
function star(x,y,c){rect(x-2,y,5,1,c);rect(x,y-2,1,5,c);rect(x,y,1,1,white)}
function paint(frame){
 pen.clearRect(0,0,48,48)
 const blink=frame%42===34,turn=frame%55
 // Robe and turned-up hat
 band(24,[9,10,11,12,13,14,15,16,17,18,18,19,19,19,18,18,18,19,19,19,17,15],ink)
 band(26,[9,10,11,12,13,14,15,16,16,17,17,17,16,16,16,17,16,15],'#643597')
 rect(11,33,3,8,'#ad77ec');rect(34,33,3,8,'#ad77ec')
 band(17,[9,11,12,13,13,13,13,13,13,13,12,12,11,10,9,8,7,6,5,4,3],ink)
 band(19,[10,11,12,12,12,12,12,11,11,10,10,9,8,7,6,5,4,3,2],shadow)
 band(20,[10,10,10,10,10,10,10,9,9,8,8,7,6,5,4,3,2],white)
 rect(15,20,18,7,'#cb714f');rect(16,22,16,6,'#ffb973')
 for(const x of [17,27]){
   rect(x-1,22,6,2,white);rect(x+1,blink?26:24,2,blink?1:3,ink)
   if(!blink)rect(x+1,24,1,1,white)
   rect(x-1,27,4,1,'#f28865')
 }
 rect(22,26,4,3,'#e18457');rect(23,26,2,2,'#ffcd8c')
 rect(21,30,6,2,shadow);rect(23,30,2,1,ink)
 for(let i=0;i<3;i++){rect(15+i*2,29-i,4,2,white);rect(29-i*2,29-i,4,2,white)}
 const rows=[[26,34],[23,36],[21,37],[19,37],[18,35],[17,32],[16,31],[15,32],[15,33],[14,33],[13,34],[13,35],[12,35],[12,36],[11,36],[9,38],[6,41],[4,43],[4,43],[6,41],[10,37]]
 rows.forEach(([x,r],j)=>{
  rect(x,j+1,r-x+1,1,ink)
  if(j>0&&j<20){
   rect(x+2,j+1,r-x-3,1,j<16?'#6d38aa':'#42216b')
   rect(x+2,j+1,Math.min(4,r-x-3),1,j<16?'#b77df9':'#9854de')
   if(j<16)rect(r-5,j+1,4,1,'#47216c')
  }
 })
 rect(31,6,6,2,ink);rect(34,7,2,3,yellow)
 rect(13,15,22,3,'#bb662d');rect(13,15,22,1,yellow)
 rect(20,13,8,6,ink);rect(21,13,6,5,yellow);rect(22,14,4,3,'#2594a4');rect(22,14,2,2,'#94fff6')
 star(23,9,yellow)
 // Gilded book, pages and thumbs
 for(let i=0;i<15;i++){
   const y=35-Math.floor(i/5),x=23-i,z=24+i
   for(const p of [x,z]){
    rect(p,y-2,1,13,ink);rect(p,y-1,1,10,'#8c3024');rect(p,y-1,1,2,white)
    rect(p,y+1,1,1,yellow);rect(p,y+8,1,1,'#e5a134')
   }
 }
 rect(22,36,4,10,ink);rect(23,36,2,9,'#d67d33');rect(9,34,1,8,yellow);rect(38,34,1,8,yellow)
 star(31,38,yellow)
 if(turn>45){const x=34-(turn-46)*2;rect(x,31,2,4,white);rect(x+1,30,2,2,'#fff8d5')}
 for(const x of [6,35]){rect(x,35,7,6,ink);rect(x+1,36,5,4,'#d7774f');rect(x+1,36,5,2,'#ffcc86')}
 star(6,frame%24<12?9:10,yellow);star(42,frame%22<11?26:27,'#dba2ff')
 if(frame%20<13)star(43,12,white)
 for(const cv of guide.querySelectorAll('canvas')){const ctx=cv.getContext('2d');ctx.clearRect(0,0,48,48);ctx.drawImage(sprite,0,0)}
}
let tick=0
paint(0)
const timer=matchMedia('(prefers-reduced-motion:reduce)').matches?0:setInterval(()=>{if(host.isConnected&&!host.hidden&&!document.hidden)paint(++tick)},110)
const answers=[
 [/튜토리얼|다시보기|새기능/,'관리 홈, 길잡이, 오류 신고 순으로 세 가지 기능을 안내해요.','tour'],
 [/학생화면|학생처럼/,'상단의 학생 화면 보기를 누르면 학생 입장에서 확인할 수 있어요. 창조주는 내 학교·반을 먼저 정해 주세요.','view'],
 [/기초|지원학생|느린학습/,'학생 관리 → 학습에서 학생별 기초 지원을 켜세요. 지원 학생은 같은 단원에서 5번 틀리면 특훈이 시작돼요.','learn'],
 [/틀린문제|오답|약한단원|최근문제|단원별정답/,'학생 관리 → 학습에서 학생 이름을 누르면 최근 풀이와 단원별 학습 기록을 확인할 수 있어요.','learn'],
 [/반이동|전학|반.*옮|반.*변경|번호수정|학년변경/,'학생 관리에서 수정 탭을 열고 학년·반·번호를 확인하세요. 학교 간 이동은 창조주에게 요청하세요.','edit'],
 [/게임기록|최고기록|강화단계/,'학생 관리 → 게임에서 학생별 무기와 최고 기록을 확인하세요.','games'],
 [/일괄|한꺼번에|계정만들|계정추가/,'계정·설정에서 학생 계정 한꺼번에 만들기를 누르세요.','settings'],
 [/공지|알림장/,'메시지·알림에서 반 공지를 작성하면 학생 화면 위에 표시돼요.','inbox'],
 [/오류|버그|신고/,'전체 운영 → 오류 신고에서 접수와 해결 현황을 확인하세요.','bugs'],
 [/교사승인|계정승인|가입승인/,'전체 운영 → 교사 승인에서 신청 내용을 확인하세요.','approve'],
 [/부적|파괴방지/,'일반 부적은 +150 미만, 고강 부적은 현재 +150~+199인 검에만 작동해요. +200부터는 보호되지 않아요. 파멸의 망치에는 두 부적 모두 적용되지 않아요.','manual'],
 [/보스전|공격권/,'보스 문제를 맞히면 공격권을 얻어요. 월요일 오전 8시에 보스가 바뀌면 남은 공격권은 장당 100골드로 바뀌어요.','manual'],
 [/강화권|상점/,'문제를 맞히면 강화권을 받아요. 메뉴 → 상점 → 강화권 상점에서 고강 부적과 꾸미기 아이템을 살 수 있어요.','manual'],
 [/메뉴얼|매뉴얼|설명서|길잡이/,'설명서에서 학생용과 선생님용을 바꾸거나 필요한 기능을 검색해 보세요.','manual'],
 [/비번|비밀|암호|로그인|패스워드/,'학생 관리 → 계정 탭에서 그 학생 ID 옆의 ‘비밀번호 초기화’를 누르고 새 숫자 4자리를 정하세요.\n학생 이름이나 비밀번호는 이 대화에 입력하지 마세요.','kids'],
 [/문제만들|문제제작|직접.*문제|우리반문제|문제.*추가|출제하기/,'‘우리 반 문제’에서 학기와 단원을 고른 뒤 직접 만든 문제를 추가하세요.','questions'],
 [/측정|재기|테스트|타이머|시간제한|용토벌|문제수재/,'왼쪽 학습 관리 메뉴에 ‘학습 측정’이 있어요.\n시간과 단원을 고르고 측정 준비를 누르세요. 학생들이 준비되면 시작을 누르면 돼요.','measure'],
 [/범위|단원|진도|출제|곱셈|나눗셈|분수/,'‘출제 범위’에서 풀게 할 단원만 체크하고 범위 저장을 누르세요.\n한 번의 측정에만 적용하려면 학습 측정에서 단원을 고르세요.','range'],
 [/몇문제|얼마나|풀이|정답률|리포트|레포트|통계|학습량|주간|성장|오늘|기록/,'‘학습 리포트’에서 기간별 풀이 수와 정답률을 확인할 수 있어요. 그래프의 막대를 눌러 날짜별 기록도 살펴보세요.','report'],
 [/도움요청|특훈|갇혔|갇힌/,'학생이 특훈에서 도움을 요청하면 학급 운영 메뉴의 ‘특훈 도움 요청’에 표시돼요.','help'],
 [/접속|명단|학생관리|학생목록|학생정보/,'화면 위 접속 현황에서 최근 5분 내 활동한 학생을 볼 수 있어요. 학생 관리에서 이름을 누르면 개별 기록이 열려요.','kids'],
 [/메시지|메세지|쪽지|문의|편지/,'왼쪽 학급 운영 메뉴에서 ‘메시지·알림’을 누르세요. 선생님이 먼저 말을 걸면 학생이 답장할 수 있어요.','inbox'],
 [/랭킹|순위|설정|가입|시험의탑|탑열/,'‘계정·설정’에서 우리 반의 게임 설정을 확인하세요. 전체 공개 여부는 창조주가 관리해요.','settings'],
 [/링크|주소|초대/,'학생 관리 위의 ‘학생용 링크 확인 · 복사’를 펼치고 학교를 확인한 뒤 링크 복사를 누르세요.','kids'],
 [/오류|버그|신고/,'전체 운영 → 오류 신고에서 날짜별 자동 안내 결과와 직접 확인할 신고를 볼 수 있어요.','bugs'],
 [/승인|선생님계정|교사계정/,'전체 운영 메뉴의 ‘교사 승인’에서 신청한 학교와 학급을 확인하세요.','approve'],
 [/학교관리|학교별/,'전체 운영 메뉴에서 ‘학교 관리’를 누른 뒤 학교와 학급을 선택하세요.','schools'],
 [/안녕|반가|누구|뭐해/,'안녕하세요! 소드매스에서 궁금한 기능을 찾아드려요. 아래 질문 중 하나를 눌러 보세요.']
]
function scrollEnd(){thread.scrollTop=thread.scrollHeight}
function bubble(text,mine=false,k){
 const row=document.createElement('article'),body=document.createElement('div')
 if(mine)row.className='ask'
 else row.append(sprite.cloneNode())
 body.className='bubble';body.textContent=text;row.append(body);thread.append(row)
 if(k){
   const btn=document.createElement('button')
   btn.className='primary';btn.textContent=menu[k]+(k==='view'?'':' 열기')+'　›'
   btn.onclick=()=>jump(k)
   body.append(btn)
 }
 while(thread.children.length>36)thread.firstElementChild.remove()
 paint(tick);scrollEnd()
}
function suggest(){
 thread.querySelector('.answers')?.remove()
 const group=document.createElement('div');group.className='answers'
 for(const q of admin?['교사 승인','오류 신고','학교별 현황','학습 측정']:['학습 측정','비밀번호 변경','출제 범위','학습 리포트']){
   const btn=document.createElement('button')
   btn.textContent=q;btn.onclick=()=>reply(q);group.append(btn)
 }
 thread.append(group);scrollEnd()
}
function reply(q){
 const query=q.trim()
 if(!query)return
 ask.value=''
 if(/\d{4}|@|https?:/.test(query)){bubble('비밀번호나 연락처는 빼고 기능 이름만 입력해 주세요.');return}
 thread.querySelector(".answers")?.remove()
 bubble(query,true)
 const match=answers.find(([re])=>re.test(query.replace(/\s/g,'')))
 if(!match){bubble('아직 그 질문은 잘 모르겠어요. 기능 이름으로 다시 물어보시겠어요?');suggest();return}
 const [,text,k]=match
 if(k&&['bugs','approve','schools'].includes(k)&&!admin){bubble('전체 학교 관리와 신고 내역은 창조주 전용이에요. 학생은 문제 화면에서 오류를 신고할 수 있고, 자동 안내로 해결되지 않으면 운영자에게 전달돼요.');return}
 bubble(text,false,k)
 if(!k)suggest()
}
function toggle(open){
 chat.hidden=!open;wizard.hidden=open;invite.classList.remove('welcome')
 wizard.setAttribute('aria-expanded',String(open))
 if(open){scrollEnd();if(innerWidth>640)ask.focus({preventScroll:true})}
 else wizard.focus({preventScroll:true})
}
function jump(k){toggle(false);wizard.blur();jumpTo(k)}
function reset(){
 thread.replaceChildren()
 bubble('안녕하세요, 선생님!\n찾고 싶은 기능을 물어보세요. 바로 가는 길도 알려 드릴게요.')
 suggest()
}
guide.addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Escape')toggle(false)})
guide.addEventListener('click',e=>e.stopPropagation())
wizard.onclick=()=>toggle(true)
$('fold').onclick=()=>toggle(false)
$('examples').onclick=suggest
$('guideForm').onsubmit=e=>{e.preventDefault();reply(ask.value)}
reset()
let hello
if(first){
 invite.classList.add('welcome');invite.textContent='선생님, 궁금한 기능을 물어보세요!'
 hello=setTimeout(()=>{invite.classList.remove('welcome');invite.textContent='무엇이 궁금하신가요?'},6000)
}
return {host,open:()=>toggle(true),dispose(){clearInterval(timer);clearTimeout(hello);host.remove()}}
}
