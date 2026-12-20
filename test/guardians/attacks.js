// 수호자 전용 연출. 판정과 독립된 3초 주기, 전투용 난수는 쓰지 않는다.
window.guardianFX=(()=>{
 const titles=['태엽 돌진','홍련의 깃털','빙하의 송곳니','시간의 역류','심연의 포박','천상의 심판'];
 const colors=['#ffb441','#ff5722','#65deff','#41ffc5','#df67ff','#ffde78'];
 const {sin,cos,PI,abs,min,max,pow}=Math,T=2*PI;
 const unit=x=>min(1,max(0,x)),ease=x=>unit(x)**2*(3-2*unit(x));
 function draw(cv,stage,seconds,lite=false){
  const c=cv.getContext('2d'),i=(stage-50)/10,t=seconds%3/3,col=colors[i];
  const root=cv.parentElement,actor=root.querySelector('.guardian'),hero=root.querySelector('.duelBlade');
  const fade=(a,b,x=t)=>ease((x-a)/(b-a)),arc=(x,y,r,a=0,b=T)=>c.arc(x,y,r,a,b);
  const travel=fade(.21,.6),out=1-fade(.68,.91),power=fade(.015,.18)*out;
  let X=502,Y=135+4*sin(T*t),hit=.61;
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
  function clock(x,y,r,angle,gear){
   local(x,y,angle,()=>{
    circle(0,0,r,gear?'#21111eee':'#07131c44');circle(0,0,r,col,4);circle(0,0,r*.76,'#fff0ac',1.6);
    wheel(0,0,r,0,gear?12:24,(q,j)=>{
     if(gear){poly('#ffbb44',q-2,-6,q+7,-5,q+7,5,q-2,6);if(j%2===0)stroke('#e08c2d',4,0,0,q*.75,0)}
     else stroke(j%2?'#69d6bc':'#fff6bc',j%2?1:3,q*.81,0,q*.94,0)
    });
    if(!gear){stroke('#ffea9f',4,0,0,0,-r*.68);local(0,0,-angle*2.6,()=>stroke('#fffaea',3,-6,0,r*.57,0))}
    circle(0,0,r*.21,'#342532');circle(0,0,r*.18,'#ffe078',2);star(0,0,r*.15)
   })
  }
  c.save();c.globalAlpha=power;
  if(i===0){
   // 발을 구른 뒤 기어와 함께 돌진, 지면이 차례로 솟는다.
   X+=21*fade(.02,.23)-337*fade(.28,.55)+316*fade(.64,.9);Y+=9*fade(.06,.28)*out;
   hit=.54;
   for(let k=0;k<6;k++){let u=unit((t-.3-k*.044)/.24),x=419-54*k;
    if(u>0&&u<1){const h=sin(u*PI);shard(x,218,-.42,17,68*h,'#ffdc77','#b95716');stroke('#ffd676',3,x-21,220,x+20,220)}
   }
   if(t<.65)for(let j=0;j<3;j++)stroke('#ffc55c',3,X+70,128+j*18,X+90+125*sin(travel*PI),128+j*18);
   clock(X-52,Y+26,30,-t*18,true);clock(X+54,Y+42,19,t*16,true);
  }else if(i===1){
   Y-=29*sin(PI*power/2);X-=28*power;
   for(let j=-2;j<=2;j++){
    const u=unit((t-.14-.04*abs(j))/.47);
    if(!u||u===1)continue;
    const point=q=>[X-15+(136-X+15)*q,Y+q*(133-Y)+sin(q*PI)*j*47];
    for(let n=lite?5:11;n>=1;n--){
     const [x,y]=point(max(0,u-n*.018));circle(x,y,12-n*.86,n>4?'#fe441499':'#ff9619')
    }
    const [x,y]=point(u);
    glow(x,y,35,col);local(x,y,Math.atan2(-j*47*PI*cos(PI*u),345),()=>{
     poly('#ff5a11',-17,0,18,-15,10,-6,45,-2,17,4,22,10);poly('#fff395',-15,0,21,-5,9,0,12,4);star(-9,0,7)
    })
   }
  }else if(i===2){
   X+=12*power;
   for(let j=0;j<8;j++){
    const u=unit((t-.12-.057*j)/.34),x=412-j*43;
    if(!u||u===1)continue;
    const h=sin(PI*pow(u,.65))*(j<5?86:158);
    glow(x,209,42,'#448aff');shard(x,207,-.27,17,h,'#b3faff','#388de0');
    shard(x+14,215,.27,9,h*.61,'#70dfff','#2860c3');
    star(x-8,190-h*.82,7)
   }
   const x=419-285*travel;
   wheel(x,101,25,t*5,6,r=>{stroke('#b8fcff',3,0,0,r,0);stroke('#a3ebff',2,r,-6,r*.6,0,r,6)});
  }else if(i===3){
   Y-=14*power;
   const r=80*fade(.03,.34)*(1-.76*fade(.58,.71));
   for(let j=0;j<3;j++){const x=430-j*88,y=135+sin(t*T*2+j*2)*27;circle(x,y,6,col,2);star(x,y,5)}
   if(r>1){
    circle(136,130,r+10,col,1,-T*t,-T*t+4.7);clock(136,130,r,-t*10,false);
    wheel(136,130,r+23,t*4,8,q=>star(q,0,4,col))
   }
   if(t>.5&&t<.75)for(let j=-1;j<=1;j++){const x=170+375*(t-.5);stroke('#e5fff0',5,x+20+j*39,104,x+j*39,130,x+20+j*39,156)}
  }else if(i===4){
   const reach=fade(.09,.56)*(1-fade(.65,.9));
   X-=25*reach;
   for(let j of [-1,1]){
    const a=[];
    for(let k=0;k<=42;k++){
     const u=k/42,s=u*reach;
     a.push([X-16-352*s+20*sin(s*PI*3)-45*sin(s*PI*2),134+j*(38+23*sin(s*PI*3+t*3)+39*sin(PI*s)-86*pow(s,8))])
    }
    for(let n=0;n<2;n++)for(let k=1;k<a.length;k++){
     const w=(1-k/46)*29;
     stroke(n?'#953bbd':'#290e46',n?w:w+5,...a[k-1],...a[k]);
    }
    for(let k=1;k<a.length;k++){
     const w=(1-k/46)*29,[x,y]=a[k],[px,py]=a[k-1];
     stroke('#d45bdf',w*.1,px,py+j*w*.32,x,y+j*w*.32);
     stroke('#60258f',w*.29,px,py-j*w*.2,x,y-j*w*.2);
     if(k%2===0&&reach>.21){
      circle(x,y-j*w*.19,w*.22,'#ff8ace');circle(x,y-j*w*.19,w*.115,'#701374')
     }
    }
   }
   if(t>.49&&t<.75){stroke('#9b35db',10,X-20,126,130,128);stroke('#fff3fe',3,X-20,126,130,128);star(X-20,126,21)}
  }else{
   Y-=14*power;
   for(let j=-2;j<=2;j++){
    const u=unit((t-.12-.08*(2-abs(j)))/.32),x=136+j*47;
    const y=-12+u*u*221;
    if(!u)continue;
    glow(x,y-45,50,'#ffc145');
    local(x,y,j*.13,()=>{
     poly('#fbda62',0,0,-8,-20,-7,-99,0,-108,7,-99,8,-20);poly('#fffcee',0,-3,-5,-21,-4,-98,0,-100);
     stroke('#edab3b',7,0,-100,0,-127);poly('#ffdc75',-26,-108,0,-101,26,-108,16,-94,-16,-94);circle(0,-99,5,'#47dfff');star(0,-128,6)
    })
   }
   if(t>.56&&t<.8){const w=sin((t-.56)/.24*PI);stroke('#ffc63266',66*w,136,0,136,218);stroke('#fff9bd',12*w,136,0,136,218)}
  }
  c.restore();
  const u=unit((t-hit)/.26),flash=sin(u*PI);
  if(u>0&&u<1){
   c.save();c.globalAlpha=1-u;
   glow(136,132,68,col);circle(136,132,12+93*ease(u),col,4*(1-u));star(136,132,40*(1-u));
   const n=lite?9:24;
   for(let k=0;k<n;k++){
    const a=k*2.4,r=(54+81*(k%5)/5)*pow(u,.55),x=136+r*cos(a),y=124+r*sin(a)+38*u*u;
    stroke(k%2?col:'#fffddf',k%3+1,x,y,x+cos(a)*10,y+sin(a)*10)
   }c.restore()
  }
  actor.style.left=X/6.4+'%';actor.style.top=Y/2.6+'%';
  hero.style.left=(136-24*flash)/6.4+'%';
  root.querySelector('.artName').style.opacity=.65+.35*power
 }
 return {draw,titles}
})();
