// 각성 전투용 캐릭터. 전투 상태는 읽기만 하며 시간은 게임 초 단위다.
window.duelist=(()=>{
 const {sin,cos,PI,min,max,floor,round,abs}=Math, tau=2*PI;
 const clamp=a=>max(0,min(1,a)),sm=a=>clamp(a)**2*(3-2*clamp(a));
 const hand=[[32,37],[34,35.6],[24.5,37.3],[35.4,35.4],[32.6,35.5]];
 function frames(wear){
  const h=window.__hero;if(!h?.ready())return null;
  const sheet=h.sheet(wear),atlas=document.createElement('canvas');
  atlas.width=240;atlas.height=64;
  const c=atlas.getContext('2d');
  for(let j=0;j<5;j++){
   const [pre,post,cape]=h.ov(wear,j);
   if(pre)c.drawImage(pre,48*j,0);
   c.drawImage(sheet,j*48,0,48,52,j*48,12,48,52);
   if(cape)c.drawImage(cape,48*j,0);
   if(post)c.drawImage(post,48*j,0);
  }
  return atlas
 }
 function paint(cv,actor,s,age,hit,low,still){
  const c=cv.getContext('2d'),t=still?0:age%3;
  c.setTransform(cv.width/640,0,0,cv.height/260,0,0);c.clearRect(0,0,640,260);
  const ramp=(a,b)=>sm((t-a)/(b-a)),pulse=(a,b,d)=>ramp(a,b)-ramp(b,d);
  const accent=s.tint;
  // 발을 딛고 돌진 → 올려 베기 → 내려치기 → 뒤로 빠져 방어 → 반격
  const dash=ramp(.055,.43)-ramp(.83,1.29),block=ramp(1.23,1.5)-ramp(2.02,2.22);
  const leap=clamp((t-2.12)/.73),air=4*leap*(1-leap),counter=ramp(2.15,2.54)-ramp(2.59,2.98);
  const hurt=pulse(1.62,1.8,2.05);
  const x=111+237*dash+250*counter-22*hurt-9*pulse(.01,.065,.17);
  const y=219-61*air-12*sin(PI*dash)-6*pulse(.38,.54,.71);
  const moving=(dash>.01&&dash<.99)||(counter>.02&&counter<.98);
  const run=moving?1+(floor(abs(x-111)/19)%4):0;
  const attack=pulse(.29,.48,.63)+pulse(.57,.73,.88)+pulse(2.34,2.55,2.7);
  const fi=attack>.38?3:block>.1?1:run;
  const rise=ramp(.28,.39)-ramp(.39,.505),down=ramp(.57,.67)-ramp(.67,.775);
  const tilt= .05*sin(5*t)+.18*dash-.18*block+.25*attack-.21*air;
  const a=.45+.075*sin(t*6)+moving*.24+rise*1.65-.84*pulse(.42,.52,.65)+1.49*ramp(.64,.77)-1.49*ramp(.77,.92)-.45*block-1.58*air+1.82*pulse(2.44,2.58,2.88);
  const radians=a+.18*block;
  function glow(px,py,r,color){
   const g=c.createRadialGradient(px,py,0,px,py,r);g.addColorStop(0,color);g.addColorStop(1,color.slice(0,7)+'00');c.fillStyle=g;c.fillRect(px-r,py-r,r*2,r*2)
  }
  function line(color,w,x,y,X,Y){c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.strokeStyle=color;c.lineWidth=w;c.stroke()}
  function flare(px,py,tone,r){
   glow(px,py,r,tone+'c0');
   c.save();c.translate(px,py);c.rotate(-.22);
   for(let j=0;j<4;j++){c.rotate(PI/2);c.fillStyle='#fffee0';c.beginPath();c.moveTo(-r*.1,0);c.lineTo(0,r*(j%2?.6:1));c.lineTo(r*.1,0);c.fill()}c.restore()
  }
  c.save();
  c.fillStyle='#090612a8';c.beginPath();c.ellipse(x,220,44-14*air,8,0,0,tau);c.fill();
  if(!low&&!still){
   for(let i=0;i<17;i++){
    const u=(age*.44+i*.618)%1;c.globalAlpha=.35*sin(u*PI);
    c.fillStyle='#ffcf76';c.fillRect(20+(i*157)%602+sin(7*u)*12,227-166*u,i%3+1,2)
   }c.globalAlpha=1;
   if(moving){
    const dir=t<.8||t>2&&t<2.58?-1:1;
    for(let j=0;j<9;j++){
     const u=(t*3+j/9)%1,dx=x+dir*(18+95*u);c.globalAlpha=(1-u)*.78;
     line(j%3?accent:'#fff4c7',1+j%3,dx,y-16-9*j,dx+dir*54,y-16-9*j);
     c.fillStyle='#e9bb90';c.fillRect(dx,218-32*u*(1-u)*4,4,3)
    }c.globalAlpha=1
   }
  }
  if(s.atlas){
   const sc=2.94;
   c.save();c.translate(round(x),round(y));c.rotate(tilt);c.scale(sc,sc);
   c.imageSmoothingEnabled=false;
   const [gx,gy]=hand[fi],hx=gx-24,hy=gy-50;
   c.drawImage(s.atlas,fi*48,0,48,64,-24,-62,48,64);
   c.translate(hx,hy);c.rotate(radians-tilt);
   c.imageSmoothingEnabled=true;
   // 검 손잡이와 손가락 중심을 맞춘다.
   glow(0,-28,24,accent+'4b');
   if(s.sword)c.drawImage(s.sword,-28,-46,56,59.5);
   c.rotate(tilt-radians);c.imageSmoothingEnabled=false;
   if(radians<.15)c.drawImage(s.atlas,fi*48+12,20,24,21,12-gx,8-gy,24,21);
   c.drawImage(s.atlas,fi*48+floor(gx)-1,floor(gy)+11,3,3,-1.5,-1.5,3,3);
   c.restore()
  }
  if(still){c.restore();return}
  function cut(start,len,flip,baseY){
   const u=(t-start)/len;if(u<0||u>=1)return;
   const f=sin(PI*u),angle=flip*1.2*(sm(u)*2-1);
   c.save();c.translate(339,baseY);c.globalAlpha=f;c.scale(1,flip);
   for(let j=0;j<3;j++){
    const r=119-j*8;c.fillStyle=[accent+'68',accent,'#fffde2'][j];
    c.beginPath();const a=-1.22,b=-.6+2.1*sm(u*1.7);
    c.arc(0,0,r,a,b);c.quadraticCurveTo(r*1.09-j*4,2,r*cos(a),r*sin(a));c.fill()
   }c.restore();
   flare(451,baseY+33*angle,accent,34*f);
   if(!low)for(let i=0;i<14;i++){
    const q=i*2.399,r=75*u*(.35+(i%7)/7);
    line(i%2?accent:'#ffecaf',2,451+r*cos(q),baseY+r*sin(q),451+(r+12*f)*cos(q),baseY+(r+12*f)*sin(q))
   }
  }
  cut(.35,.27,-1,148);cut(.64,.27,1,146);cut(2.42,.36,1,122);
  const recoil=pulse(.39,.48,.62)+pulse(.67,.75,.88)+pulse(2.49,2.56,2.73);
  actor.style.transform='translateX('+round(recoil*9)+'%) rotate('+round(recoil*7)+'deg)';
  const floorId=Number(actor.dataset.stage);
  if(floorId&&window.guardianMotion)guardianMotion.animate(actor,floorId,age,low,recoil);
  if(!low)actor.style.filter='drop-shadow(0 4px 5px #090518) brightness('+(1+recoil*.85)+')';
  if(block>0){
   c.save();c.globalAlpha=block;
   glow(x+44,154,71,'#48c9ff66');
   c.translate(x+48,154);
   for(let j=0;j<3;j++){
    c.beginPath();c.ellipse(0,0,21+j*4,56+j*6,0,-1.73,1.73);
    c.strokeStyle=['#e1ffff','#71e4ff','#459dff'][j];c.lineWidth=j===1?4:2;c.stroke()
   }
   if(hurt>0)flare(20,0,'#86efff',35*hurt);c.restore()
  }
  if(hit&&age-hit.at>=0&&age-hit.at<.4){
   const u=(age-hit.at)/.4;c.globalAlpha=1-u*u;
   const py=90-33*sin(PI*u*.8),px=481+hit.side*30;
   c.textAlign='center';c.font=(hit.crit?26:21)+'px "DNF Blade",sans-serif';
   c.strokeStyle='#241222';c.lineWidth=5;c.fillStyle=hit.crit?'#ffcf45':'#fff7dc';
   const label=(hit.crit?'✦ ':'')+hit.damage;c.strokeText(label,px,py);c.fillText(label,px,py);
   flare(px,142,accent,20*(1-u))
  }
  c.restore()
 }
 // ── 연속 레이드용 ──
 function glowAt(c,px,py,r,color){
  const g=c.createRadialGradient(px,py,0,px,py,r);g.addColorStop(0,color);g.addColorStop(1,color.slice(0,7)+'00');c.fillStyle=g;c.fillRect(px-r,py-r,r*2,r*2)
 }
 // paint와 같은 손 좌표·그리는 순서로 캐릭터와 검을 그린다.
 function hero(c,s,x,y,tilt,fi,rad,accent){
  const sc=2.94;
  c.save();c.translate(round(x),round(y));c.rotate(tilt);c.scale(sc,sc);
  c.imageSmoothingEnabled=false;
  const [gx,gy]=hand[fi],hx=gx-24,hy=gy-50;
  c.drawImage(s.atlas,fi*48,0,48,64,-24,-62,48,64);
  c.translate(hx,hy);c.rotate(rad-tilt);
  c.imageSmoothingEnabled=true;
  glowAt(c,0,-28,24,accent+'4b');
  if(s.sword&&(s.sword.naturalWidth||s.sword.width))c.drawImage(s.sword,-28,-46,56,59.5);
  c.rotate(tilt-rad);c.imageSmoothingEnabled=false;
  if(rad<.15)c.drawImage(s.atlas,fi*48+12,20,24,21,12-gx,8-gy,24,21);
  c.drawImage(s.atlas,fi*48+floor(gx)-1,floor(gy)+11,3,3,-1.5,-1.5,3,3);
  c.restore()
 }
 // 0 올려베기 · 1 내려치기 · 2 점프 공격. 타격 순간(p=0)에 검이 수평 근처를 지난다.
 const POSE=[[.45,2.55,1.57,-.35,.45],[.45,-.75,1.57,2.35,.45],[.45,-.95,1.57,2.5,.45]],KEY=[-.2,-.055,0,.055,.2];
 function keyed(v,p){
  p=max(KEY[0],min(KEY[4],p));
  for(let i=0;i<4;i++)if(p<KEY[i+1]||i===3)return v[i]+(v[i+1]-v[i])*sm((p-KEY[i])/(KEY[i+1]-KEY[i]))
 }
 const kindOf=n=>n%8===7?2:n%3;
 // q: t(게임 초), at(n)=n번째 타격 시각, n=친 횟수, w=들고 있는 검, sw=교대 시각(8번째 뒤), end, win, hit
 function raid(cv,boss,s,q,low,still){
  const c=cv.getContext('2d'),t=q.t,accent=s.tint,w=q.w;
  c.setTransform(cv.width/640,0,0,cv.height/260,0,0);c.clearRect(0,0,640,260);
  const X0=104,X1=326,last=q.n-1;
  let go=q.at(8*w)-.5,arrive=q.at(8*w)-.2,retreat=Infinity;
  if(q.end&&q.n<=8*w)go=arrive=Infinity;
  if(q.n>=8*w+8)retreat=q.at(8*w+7)+.24;else if(q.end&&last>=0)retreat=q.at(last)+.24;
  let x=X0,a=.45+.075*sin(6*t),tilt=.05*sin(5*t),fi=0,air=0,moving=false,dir=1,swing=null;
  if(still){a=.45;tilt=0}
  else if(t>=retreat){
   const u=clamp((t-retreat)/.32);x=X1-(X1-X0)*sm(u);air=.32*sin(PI*u);moving=u<1;dir=-1;a=1.1-.6*u;
   if(u>=1&&q.end){a=q.win?-.3+.06*sin(5*t):1.75;tilt=q.win?-.04:.1}
  }else if(t>=arrive){
   x=X1;let m=-1,p=0;
   if(!q.end&&q.n<8*w+8&&t>=q.at(q.n)-.2){m=q.n;p=t-q.at(q.n)}
   else if(last>=8*w&&t-q.at(last)<.2){m=last;p=t-q.at(last)}
   if(m>=0){
    const k=kindOf(m),v=POSE[k],lunge=sin(PI*clamp((p+.2)/.4));
    a=keyed(v,p);fi=abs(p)<.11?3:0;x+=16*lunge;tilt+=[.1,.2,-.12][k]*lunge;
    if(k===2){air=sin(PI*clamp((p+.2)/.32));x+=12*air}
    swing={k,p,v}
   }
  }else if(t>=go){const u=(t-go)/(arrive-go);x=X0+(X1-X0)*sm(u);moving=true;tilt+=.16;a=.95}
  const y=219-62*air-(moving?5*abs(sin(t*14)):0);
  if(moving)fi=1+(floor(abs(x-X0)/19)%4);
  c.save();
  c.fillStyle='#090612a8';c.beginPath();c.ellipse(x,220,44-14*air,8,0,0,tau);c.fill();
  if(!low&&!still){
   for(let i=0;i<12;i++){
    const u=(t*.44+i*.618)%1;c.globalAlpha=.32*sin(u*PI);
    c.fillStyle='#ffcf76';c.fillRect(20+(i*157)%602+sin(7*u)*12,227-166*u,i%3+1,2)
   }c.globalAlpha=1;
   if(moving)for(let j=0;j<7;j++){
    const u=(t*3+j/7)%1,dx=x-dir*(18+90*u);c.globalAlpha=(1-u)*.7;
    c.strokeStyle=j%3?accent:'#fff4c7';c.lineWidth=1+j%3;c.beginPath();c.moveTo(dx,y-20-10*j);c.lineTo(dx-dir*50,y-20-10*j);c.stroke()
   }c.globalAlpha=1
  }
  hero(c,s,x,y,tilt,fi,a,accent);
  if(still){c.restore();boss.style.transform='';return}
  // 검 빛깔 궤적: 손을 중심으로 칼끝이 지나간 부채꼴
  if(swing&&swing.p>-.07&&swing.p<.14){
   const a0=keyed(swing.v,swing.p-.08),fade=swing.p<.055?1:1-(swing.p-.055)/.085;
   const [gx,gy]=hand[fi],hx=(gx-24)*2.94,hy=(gy-50)*2.94;
   const px=x+hx*cos(tilt)-hy*sin(tilt),py=y+hx*sin(tilt)+hy*cos(tilt);
   const R=swing.k===2?140:128,r0=a0-PI/2,r1=a-PI/2,ccw=r1<r0;
   const band=low?[[R+2,R*.5]]:[[R+8,R*.35],[R+2,R*.6],[R-3,R*.84]];
   band.forEach(([ro,ri],j)=>{
    c.globalAlpha=max(0,fade)*(low?.8:[.45,.85,1][j]);
    c.fillStyle=low?accent:[accent+'70',accent,'#fffde2'][j];
    c.beginPath();c.arc(px,py,ro,r0,r1,ccw);c.arc(px,py,ri,r1,r0,!ccw);c.closePath();c.fill()
   });c.globalAlpha=1
  }
  // 보스 피격
  const h=q.hit,since=h?t-h.at:9,rec=since>=0&&since<.28?1-since/.28:0,big=h&&h.k===2?1.5:1;
  boss.style.transform=rec?'translateX('+round(rec*7*big)+'%) rotate('+round(rec*5*big)+'deg)':'';
  if(!low)boss.style.filter='drop-shadow(0 4px 5px #090518) brightness('+(1+rec*.9)+')';
  if(rec>0){
   const fx=470,fy=[148,122,150][h.k||0];
   glowAt(c,fx,fy,46*rec*big,accent+'c0');
   c.save();c.translate(fx,fy);c.rotate(-.22);
   for(let j=0;j<4;j++){c.rotate(PI/2);c.fillStyle='#fffee0';c.beginPath();c.moveTo(-3*rec,0);c.lineTo(0,34*rec*big*(j%2?.6:1));c.lineTo(3*rec,0);c.fill()}c.restore();
   if(!low)for(let i=0;i<10;i++){
    const g=i*2.399,r=60*(1-rec)*(.4+(i%5)/5);
    c.strokeStyle=i%2?accent:'#ffecaf';c.lineWidth=2;c.beginPath();c.moveTo(fx+r*cos(g),fy+r*sin(g));c.lineTo(fx+(r+10)*cos(g),fy+(r+10)*sin(g));c.stroke()
   }
  }
  if(h&&since>=0&&since<.5){
   const u=since/.5;c.globalAlpha=1-u*u;
   const py=88-33*sin(PI*u*.8),px=486+h.side*30;
   c.textAlign='center';c.font=(h.crit?26:21)+'px "DNF Blade",sans-serif';
   c.strokeStyle='#241222';c.lineWidth=5;c.fillStyle=h.crit?'#ffcf45':'#fff7dc';
   const label=(h.crit?'✦ ':'')+h.damage;c.strokeText(label,px,py);c.fillText(label,px,py);c.globalAlpha=1
  }
  // 다음 검으로 교대
  if(w>0){
   const d=t-(q.at(8*w-1)+q.sw);
   if(d>=0&&d<.55){
    const u=d/.55;c.globalAlpha=1-u;
    glowAt(c,x+20,y-90,70+30*u,accent+'a0');
    if(!low)for(let i=0;i<8;i++){const g=i*PI/4+u*2;c.fillStyle=i%2?accent:'#fffbe0';c.fillRect(x+20+cos(g)*(30+50*u)-2,y-90+sin(g)*(30+50*u)-2,4,4)}
    c.textAlign='center';c.font='20px "DNF Blade",sans-serif';c.strokeStyle='#241222';c.lineWidth=5;c.fillStyle='#ffe6a8';
    c.strokeText('검 교대!',x+10,y-178-10*u);c.fillText('검 교대!',x+10,y-178-10*u);c.globalAlpha=1
   }
  }
  c.restore()
 }
 // 결과 화면: 마지막에 쓴 검을 든 모습
 function pose(cv,s,win){
  const c=cv.getContext('2d');c.setTransform(cv.width/320,0,0,cv.height/260,0,0);c.clearRect(0,0,320,260);
  glowAt(c,175,120,110,s.tint+'40');
  c.fillStyle='#090612a8';c.beginPath();c.ellipse(140,220,44,8,0,0,tau);c.fill();
  hero(c,s,140,219,win?-.04:.08,0,win?-.3:1.75,s.tint)
 }
 return {frames,paint,raid,pose}
})();
