// 수호자 전용 연출. 판정과 독립된 3초 주기, 전투용 난수는 쓰지 않는다.
window.guardianFX=(()=>{
 const titles=['태엽 돌진','홍련의 깃털','빙하의 송곳니','시간의 역류','심연의 포박','천상의 심판'];
 const colors=['#ffb441','#ff5722','#65deff','#41ffc5','#df67ff','#ffde78'];
 const {sin,cos,PI,abs,min,max,pow}=Math,T=2*PI;
 const unit=x=>min(1,max(0,x)),ease=x=>unit(x)**2*(3-2*unit(x));
 function draw(cv,stage,seconds,lite=false){
  const c=cv.getContext('2d'),i=(stage-50)/10,t=seconds%3/3,col=colors[i];
  const root=cv.parentElement,actor=root.querySelector('.guardian'),hero=root.querySelector('.duelBlade');
  if(actor.dataset.stage!==String(stage))actor.dataset.stage=stage;
  const fade=(a,b,x=t)=>ease((x-a)/(b-a)),arc=(x,y,r,a=0,b=T)=>c.arc(x,y,r,a,b);
  const power=fade(.22,.34)*(1-fade(.68,.81));
  let X=502,Y=135+4*sin(T*t),hit=.61;
  if(cv.width!==320){cv.width=320;cv.height=130;cv.style.imageRendering='pixelated';cv.style.zIndex='0'}
  c.setTransform(cv.width/640,0,0,cv.height/260,0,0);c.clearRect(0,0,640,260);
  c.lineJoin='round';c.lineCap='round';
  function local(x,y,a,fn){c.save();c.translate(x,y);c.rotate(a);fn();c.restore()}
  function path(p){c.beginPath();c.moveTo(p[0],p[1]);for(let k=2;k<p.length;k+=2)c.lineTo(p[k],p[k+1])}
  function poly(color,...p){path(p);c.closePath();c.fillStyle=color;c.fill()}
  function stroke(color,w,...p){path(p);c.strokeStyle=color;c.lineWidth=w;c.stroke()}
  function circle(x,y,r,color,w=0,a=0,b=T){if(r<=0)return;c.beginPath();arc(x,y,r,a,b);if(w){c.lineWidth=w;c.strokeStyle=color;c.stroke()}else{c.fillStyle=color;c.fill()}}
  function glow(x,y,r,color){
   if(r<1)return;
   const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,color);g.addColorStop(1,color+'00');c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2)
  }
  function star(x,y,r,color='#fffde9'){poly(color,x-r,y,x-r*.18,y-r*.16,x,y-r*1.5,x+r*.18,y-r*.16,x+r,y,x+r*.18,y+r*.16,x,y+r*1.5,x-r*.18,y+r*.16)}
  function shard(x,y,a,w,h,light,dark){
   local(x,y,a,()=>{poly(dark,-w,0,0,-h,w,0,0,w);poly(light,-w,0,0,-h,0,w);stroke('#fff',1.6,-w,0,0,-h)})
  }
  function wheel(x,y,r,a,n,fn){for(let j=0;j<n;j++)local(x,y,a+T*j/n,()=>fn(r,j))}
  function flecks(x,y,n,span,spread,base,bright,dir=1){
   for(let k=0;k<(lite?n>>1:n);k++){
    const u=unit((t-base-(k%6)*.006)/span);
    if(u<=0||u>=1)continue;
    const px=x+dir*u*spread*(.18+(k*31%53)/60),py=y-(40+k*17%70)*u*(1-u)*3.3+u*u*12;
    const size=1+3*(1-u);
    c.fillStyle=k%3===1?bright:col;c.fillRect(Math.round(px),Math.round(py),size*(k%2+1),size)
   }
  }
  c.save();c.globalAlpha=power;
  if(i===0){
   // 갑옷에 그려진 태엽은 그대로 두고 눈과 뿔, 바닥의 마찰만 강조한다.
   const brace=fade(.28,.37),rush=fade(.37,.555),returning=fade(.62,.825);
   X=502+22*brace-253*rush+231*returning;
   Y=134+7*(brace-rush)-4*sin(PI*rush)+3*sin(PI*returning)*sin(45*t);
   hit=.55;
   const charge=fade(.24,.38)*(1-fade(.56,.65));
   c.fillStyle='#130a0799';c.beginPath();c.ellipse(X,221,91,7,0,0,T);c.fill();
   if(charge>0){
    glow(X-40,Y+14,16*charge,'#18ffe9');star(X-40,Y+14,5*charge,'#dafffa');
    const p=fade(.32,.48),hx=X-87+23*p,hy=Y-22-57*p;
    glow(hx,hy,16*charge,'#ffad42');star(hx,hy,7*charge,'#fffad8');
    for(let j=0;j<3;j++){
     const f=sin(rush*PI),x=X+68+j*9,y=Y+40-j*24;
     if(f>.06)poly(j===2?'#52f5d99c':'#ffbc5fba',x,y,x+100*f,y-3,x+9,y+4)
    }
   }
   for(let k=0;k<5;k++){
    const u=unit((t-.37-k*.035)/.21),px=505-49*k;
    if(u===0||u===1)continue;
    c.save();c.globalAlpha=(1-u)*.57;
    for(let j=0;j<5;j++){
     const x=px+u*(15+j*15)+sin(k*13+j*4)*10,y=219-sin(u*PI)*(6+((k+j)%3)*8);
     circle(x,y,4+7*u,'#583126');circle(x-2,y-3,3+5*u,j%2?'#986543':'#bf8751')
    }c.restore()
   }
   flecks(488,216,12,.18,101,.355,'#fff2bb');flecks(304,215,20,.21,149,.52,'#ffdf95');
   flecks(197,148,16,.15,78,.548,'#87fff1');
  }else if(i===1){
   const lift=fade(.265,.40)*(1-fade(.55,.76));
   Y-=28*lift;X-=22*lift;
   glow(X-40,Y-30,14*lift,'#ff8728');
   for(let j=-2;j<=2;j++){
    const u=unit((t-.32-.018*abs(j))/.245);
    if(!u||u===1)continue;
    const point=q=>[X-44+(173-X+44)*q,Y-26+q*(174-Y)+sin(q*PI)*j*31];
    for(let n=lite?4:9;n>=1;n--){
     const [x,y]=point(max(0,u-n*.024));circle(x,y,10-n*.82,n>4?'#e6351477':'#ff7e18ae')
    }
    const [x,y]=point(u);
    glow(x,y,28,col);local(x,y,Math.atan2(-j*31*PI*cos(PI*u)-60,270),()=>{
     poly('#a21c21',-18,0,12,-12,10,-6,39,-2,16,5,21,10,2,8);
     poly('#ff8214',-16,0,12,-9,5,-3,33,-2,9,3,13,7);
     stroke('#fff3a4',2,-14,0,18,-1)
    })
   }
   flecks(170,150,13,.16,115,.58,'#ffe173')
  }else if(i===2){
   const lift=fade(.28,.39)*(1-fade(.6,.75));X+=10*lift;
   glow(X-47,Y+15,15*lift,'#b3eaff');
   for(let j=0;j<8;j++){
    const u=unit((t-.31-.033*j)/.16),x=435-j*39;
    if(!u||u===1)continue;
    const h=sin(PI*pow(u,.64))*(52+9*j+(j%2?12:-10));
    glow(x,214,33,'#417fff');
    local(x,213,-.28,()=>{
     poly('#303880',-16,0,-11,-h*.57,0,-h-4,14,-h*.48,18,0);
     poly('#77baff',-12,0,-9,-h*.55,0,-h,11,-h*.48,14,0);
     poly('#defaff',-9,-h*.55,0,-h,-2,-h*.36,-12,0);
     poly('#4958ba',0,0,10,-h*.48,14,0);stroke('#fff',2,0,-h,-2,-h*.36,10,-h*.48)
    });
    shard(x+12,216,.3,7,h*.44,'#c3eaff','#4647ae');
    star(x-11,200-h*.86,4)
   }
   flecks(171,204,19,.22,144,.527,'#f1fdff')
  }else if(i===3){
   const wind=fade(.24,.4)*(1-fade(.59,.75));
   Y-=11*wind;
   // 모래시계에서 나온 금빛 모래가 방어막을 중심으로 거꾸로 흐른다.
   const u=fade(.3,.57),cx=X-38+(167-X+38)*u,cy=Y+9-39*sin(PI*u);
   glow(X-38,Y+8,28*wind,'#12ffad');
   if(wind>0){
    const r=(18+49*u)*wind;
    c.save();c.globalAlpha=wind;
    local(cx,cy,-t*9,()=>{
     circle(0,0,r,'#123433',5,.18,5.9);circle(0,0,r,'#e0a14c',2,.2,5.88);
     circle(0,0,r*.83,'#33edbd',1,2.1,6.9);
     wheel(0,0,r,0,24,(q,k)=>{stroke(k%2?'#54bc91':'#ffe397',k%2?1:3,q*.89,0,q,0);if(k%6===0)star(q,0,6)});
     stroke('#664120',5,0,0,r*.72,0);stroke('#ffdf84',2,0,0,r*.72,0);
     local(0,0,-t*19,()=>stroke('#a1ffcf',2,0,0,r*.52,0));
     star(0,0,7)
    });
    for(let k=0;k<27;k++){
     const v=(k*.618+t*2)%1;
     c.fillStyle=k%2?'#ffd579':'#68ffce';c.fillRect(cx+(X-38-cx)*v,cy+(Y+8-cy)*v+17*sin(9*v+k),3,3)
    }c.restore()
   }
  }else if(i===4){
   const reach=fade(.265,.555)*(1-fade(.62,.775));hit=.568;
   X-=16*reach;
   glow(X-18,Y-13,23*reach,'#f445ff');
   for(const j of [-1,1]){
    const a=[];
    for(let k=0;k<=52;k++){
     const u=k/52,s=u*reach;
     a.push([X-48-261*s+7*sin(3*PI*s)-12*sin(2*PI*s),Y+15+j*(30+15*sin(3*PI*s+3*t)+27*sin(PI*s)-33*pow(s,5))])
    }
    c.save();c.globalAlpha=reach;
    for(const [color,w] of [['#210f35',5],['#512576',0],['#813aad',-5],['#a44cce',-10]]){
     for(let k=1;k<a.length;k++){
      const width=((1-k/56)*21+w)*min(1,k/8);
      if(width>0)stroke(color,width,...a[k-1],...a[k])
     }
    }
    for(let k=1;k<a.length;k++){
     const w=(1-k/56)*21,[x,y]=a[k],[px,py]=a[k-1];
     stroke('#ef9ae0',1.5,px,py+j*w*.34,x,y+j*w*.34);
     if(k%2===0&&reach>.2){
      circle(x,y-j*w*.2,w*.24,'#541140');circle(x,y-j*w*.2,w*.18,'#ff73ba');circle(x,y-j*w*.2,w*.09,'#95135e')
     }
    }c.restore()
   }
   if(t>.515&&t<.65){const w=sin((t-.515)/.135*PI);stroke('#c747eb77',11*w,X-18,Y-13,168,140);stroke('#ffe0fa',3*w,X-18,Y-13,168,140);star(X-18,Y-13,14*w)}
  }else{
   Y-=12*fade(.27,.41)*(1-fade(.59,.75));
   glow(X,Y-22,27*fade(.26,.39)*(1-fade(.5,.7)),'#95caff');
   for(let j=-2;j<=2;j++){
    const u=unit((t-.30-.038*(2-abs(j)))/.234),x=167+j*44;
    if(!u)continue;
    const y=-12+u*u*224;
    c.save();c.globalAlpha=1-fade(.585,.715);
    glow(x,y-45,39,'#ffc145');
    local(x,y,j*.13,()=>{
     poly('#663540',0,0,-9,-20,-8,-98,0,-109,8,-98,9,-20);
     poly('#ffbb32',0,-3,-7,-20,-6,-97,0,-106,6,-97,7,-20);
     poly('#fffae7',0,-7,-4,-21,-3,-98,0,-95,4,-98,4,-21);
     stroke('#e49a36',6,0,-100,0,-127);poly('#965126',-25,-112,0,-101,25,-112,16,-93,-16,-93);
     poly('#ffe37e',-23,-109,0,-102,23,-109,16,-96,-16,-96);circle(0,-98,6,'#282248');circle(0,-98,4,'#499bff');star(0,-128,5)
    });c.restore()
   }
   flecks(174,215,18,.19,120,.542,'#fffac7')
  }
  c.restore();
  const u=unit((t-hit)/.14),flash=sin(u*PI);
  if(u>0&&u<1){
   c.save();c.translate(34,14);c.globalAlpha=1-u;
   glow(136,132,51,col);star(136,132,24*(1-u));
   const n=lite?9:24;
   for(let k=0;k<n;k++){
    const a=k*2.4,r=(38+61*(k%5)/5)*pow(u,.55),x=136+r*cos(a),y=124+r*sin(a)+38*u*u;
    stroke(k%2?col:'#fffddf',k%3+1,x,y,x+cos(a)*10,y+sin(a)*10)
   }c.restore()
  }
  actor.style.left=X/6.4+'%';actor.style.top=Y/2.6+'%';
  hero.style.left=(136-24*flash)/6.4+'%';
  root.querySelector('.artName').style.opacity=.65+.35*power
 }
 return {draw,titles}
})();
