// 움직이는 부위의 외곽선과 힌지. 좌표는 게임 원화의 256칸 기준.
// 앞쪽 부품을 먼저 떼어내어 뒷부분의 겹침 순서를 보존한다.
window.guardianMotion=(()=>{
 const PI=Math.PI,TAU=2*PI,{sin,cos,max,min,abs}=Math;
 const rigs={
  50:{
   near:[134,205,142,182,159,165,184,156,205,174,191,203,191,216,207,248,117,248,117,221],
   far:[0,159,31,165,43,154,55,167,65,198,61,238,0,238],
   hind:[201,159,235,143,256,144,256,236,212,234,198,204,209,183],
   under:[77,177,104,181,124,181,126,215,73,215],
   horn:[0,14,65,14,59,70,72,94,75,112,69,128,54,141,42,145,19,132,0,139]
  },
  60:{
   foot1:[32,142,69,137,85,147,90,157,71,182,37,176],
   foot2:[79,166,109,159,116,164,119,181,108,194,77,197],
   head:[78,48,139,31,158,35,157,89,121,103,108,110,93,111,81,101,72,92],
   left:[0,0,104,0,74,48,77,76,76,97,87,111,79,119,81,135,61,142,34,143,0,120],
   right:[118,115,149,101,159,75,159,0,256,0,256,124,216,130,192,143,160,151,132,152,122,138],
   curl:[145,162,205,147,215,133,256,129,256,225,210,220,189,198,167,181],
   train:[125,158,154,166,189,191,217,216,203,256,0,256,0,158,41,169,80,180,101,197,120,181]
  },
  70:{
   face:[34,94,95,68,95,95,127,100,132,125,118,143,98,157,70,161,49,170,35,151],
   raised:[20,168,45,161,85,178,75,201,27,213],
   front:[85,173,115,168,113,204,86,224,42,246,19,240,31,217,62,208],
   back:[186,214,209,216,225,239,218,247,179,242],
   low:[138,151,166,147,194,158,208,180,211,202,202,216,185,227,161,230,145,230,131,248,129,218,151,196],
   side:[136,143,149,126,178,116,205,117,256,148,256,244,222,234,208,214,206,180,186,157],
   high:[130,112,140,93,173,73,203,73,218,34,256,41,256,107,232,122,184,118,150,129,138,143],
   top:[92,0,223,0,210,71,160,77,134,111,125,105,102,96,95,89,99,68,78,46],
   left:[0,28,72,25,100,59,93,91,38,124,43,143,6,150,0,140]
  },
  80:{
   glass:[58,93,82,69,98,71,119,90,116,165,98,176,88,191,69,174,57,170],
   hand:[105,137,142,126,164,136,168,157,160,177,167,213,144,215,130,182,100,183],
   claw:[6,66,56,58,78,69,64,91,46,118,26,134,26,170,3,169],
   cape:[148,107,190,98,256,92,256,206,212,244,177,232,175,194,190,164,157,140],
   hem:[58,176,136,172,159,218,181,243,159,256,79,256],
   chain:[34,145,68,143,73,172,67,225,52,229,48,193,15,189],
   ribbon:[179,32,256,21,256,89,197,95,178,80]
  },
  90:{
   eye:[88,103,95,95,107,91,123,99,121,113,114,122,99,122,91,117],
   clawL:[0,179,25,162,57,156,91,169,113,191,114,229,91,252,12,251],
   clawR:[146,154,171,142,198,138,230,146,256,172,254,252,151,248,141,208,169,184],
   middle:[94,140,112,127,134,145,160,203,131,251,106,253,112,204,91,174],
   highL:[0,22,70,17,64,89,41,85,54,106,31,112,0,96],
   highR:[153,91,208,84,196,21,256,16,256,135,226,147,178,139,189,115,160,122],
   armL:[0,103,35,99,57,121,30,163,0,198],
   armR:[217,136,255,135,256,207,237,165]
  },
  100:{
   sword:[120,117,127,111,138,119,139,139,134,144,135,239,128,256,121,242,121,151,115,132],
   clothL:[87,130,100,134,117,138,109,186,68,239,15,226,11,183,72,164],
   clothR:[143,134,164,127,207,160,235,183,238,235,190,241,154,193],
   footL:[81,222,103,169,121,151,121,214,104,248],
   footR:[134,159,148,162,170,210,171,245,143,232],
   l1:[16,0,64,0,82,65,73,71,44,68,15,55],
   r1:[184,0,251,0,245,63,198,68,181,78,173,58],
   l2:[0,54,49,62,76,70,89,87,108,90,98,106,56,95,0,111],
   r2:[154,93,176,78,187,67,219,59,256,56,256,109,214,96,167,103],
   l3:[0,109,45,95,95,103,107,113,90,128,55,156,7,204,0,202],
   r3:[149,106,180,98,210,94,256,109,256,208,224,163,176,135,160,128]
  }
 };
 const cache=new WeakMap();
 function surface(w,h){const d=document.createElement('canvas');d.width=w;d.height=h;return d}
 function carve(img,stage){
  const base=surface(256,256),c=base.getContext('2d'),parts={};
  c.drawImage(img,0,0,256,256);
  if(stage>=70){
   const liner=surface(256,256),under=liner.getContext('2d');
   under.drawImage(img,0,0,256,256);under.globalCompositeOperation='destination-in';
   const depth=stage===70?8:6;
   for(let j=0;j<8;j++)under.drawImage(img,depth*cos(j*PI/4),depth*sin(j*PI/4),256,256);
   parts.liner={cv:liner,x:0,y:0};
  }
  for(const [name,p] of Object.entries(rigs[stage])){
   const xs=p.filter((_,i)=>!(i%2)),ys=p.filter((_,i)=>i%2);
   const x=min(...xs),y=min(...ys),w=max(...xs)-x,h=max(...ys)-y;
   const cv=surface(w,h),g=cv.getContext('2d'),path=new Path2D();
   path.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)path.lineTo(p[i],p[i+1]);path.closePath();
   g.translate(-x,-y);g.clip(path);g.drawImage(base,0,0);
   parts[name]={cv,x,y};
   c.save();c.clip(path);c.clearRect(0,0,256,256);c.restore()
  }
  parts.core={cv:base,x:0,y:0};return parts
 }
 function animate(img,stage,age,low,recoil=0){
  if(!img.naturalWidth||!rigs[stage])return;
  let state=cache.get(img);
  if(!state){
   const canvas=surface(416,416);
   canvas.setAttribute('aria-hidden','true');
   canvas.style.cssText='position:absolute;translate:-50% -50%;width:50.16%;height:123.5%;pointer-events:none;z-index:0;image-rendering:auto';
   img.before(canvas);state={canvas};cache.set(img,state)
  }
  const {canvas}=state;
  if(state.url!==img.src||state.stage!==stage){
   state.parts=carve(img,stage);state.url=img.src;state.stage=stage
  }
  const c=canvas.getContext('2d'),parts=state.parts;
  const t=age%3/3,w=t*TAU,beat=sin(w*2),breath=sin(w);
  const smooth=x=>{x=min(1,max(0,x));return x*x*(3-2*x)};
  const ease=(a,b)=>smooth((t-a)/(b-a));
  const prepare=ease(.22,.34)-ease(.35,.5),rush=ease(.35,.49)-ease(.56,.74);
  const wave=(n,f=0)=>sin(w*n+f);
  canvas.style.left=img.style.left;canvas.style.top=img.style.top;
  canvas.style.filter=low?'none':'drop-shadow(0 4px 5px #090518) brightness('+(1+recoil*.7)+')';
  img.style.visibility='hidden';
  c.resetTransform();c.clearRect(0,0,416,416);c.translate(80,80);
  c.translate(16*recoil,0);
  function at(x,y,r,fn,dx=0,dy=0){
   c.save();c.translate(x+dx,y+dy);c.rotate(r);c.translate(-x,-y);fn();c.restore()
  }
  function draw(key,dx=0,dy=0){const p=parts[key];c.drawImage(p.cv,p.x+dx,p.y+dy)}
  function swivel(key,x,y,r,dx,dy){at(x,y,r,()=>draw(key),dx,dy)}
  function pad(x,y,a,b,color){c.beginPath();c.ellipse(x,y,a,b,0,0,TAU);c.fillStyle=color;c.fill()}
  // 어깨 각도와 날개가 앞뒤로 접히는 깊이는 서로 다른 박자로 계산한다.
  function fan(key,x,y,angle,depth,side){
   at(x,y,angle,()=>{
    c.save();c.translate(x,y);c.transform(cos(depth),0,side*.12*sin(depth),1,0,0);c.translate(-x,-y);
    draw(key);c.restore()
   })
  }
  function shine(x,y,r,hue){
   if(low||r<1)return;
   const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,hue);g.addColorStop(1,hue+'00');
   c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)
  }
  at(128,164,recoil*.074,()=>{
   if(parts.liner)draw('liner');
   if(stage===50){
    const rolling=ease(.345,.39)-ease(.545,.59)+.7*(ease(.61,.665)-ease(.82,.87));
    const phase=TAU*(3*ease(.34,.58)+2*ease(.61,.87));
    const bob=2*beat+6*prepare+rolling*(2*cos(phase*2)-2);
    const legs=[['under',102,179,PI],['hind',221,163,0],['far',41,177,0],['near',175,176,PI]];
    function step([name,x,y,offset]){
     const a=phase+offset,lift=max(0,sin(a))*rolling;
     const dx=-cos(a)*15*rolling*(t<.6?1:-1);
     pad(x,y+4,18,16,'#492c21');
     swivel(name,x,y,-dx*.007+.02*beat,dx*.74,-16*lift-.42*bob)
    }
    step(legs[0]);step(legs[1]);
    at(138,165,.026*prepare-.052*rush+.013*beat,()=>{
     pad(157,177,41,16,'#452321');pad(54,164,19,16,'#32181a');
     pad(47,113,27,22,'#5f351d');draw('core');
     swivel('horn',52,122,.037*beat-.12*prepare+.11*rush);
    },0,bob);
    step(legs[2]);step(legs[3])
   }else if(stage===60){
    const flap=wave(4,-.32),plane=wave(4,-1),lift=4*wave(4,-1.85);
    at(109,125,.036*beat-.10*rush,()=>{
     pad(136,165,28,22,'#a51a0e');pad(103,119,30,37,'#a42a0e');
     swivel('train',124,167,.105*wave(2,-1.1)-.043*plane,0,-3);
     swivel('curl',143,169,.078*wave(2,-1.56)-.035*plane,-3,3);
     swivel('foot1',79,148,.22*wave(2,-.7)+.24*rush,3,-2);
     swivel('foot2',109,163,.18*wave(2,-1.3)-.25*rush,0,-3);
     for(const side of [-1,1]){
      const angle=side*(.29+.53*flap+.09*rush);
      const x=side<0?82:121;
      fan(side<0?'left':'right',x,123,angle,.18+.37*(1+plane)*.5,side)
     }
     draw('core');swivel('head',104,103,.061*wave(2,.4)-.16*prepare+.1*rush,1,2);
     shine(114,148,12+5*beat,'#ffab26')
    },0,lift+5)
   }else if(stage===70){
    const crouch=5*prepare+1.6*beat-4*rush;
    swivel('left',75,129,-.082*wave(2,-1.75));
    swivel('top',128,102,.085*wave(2,-.9)+.05*prepare,0,3);
    swivel('high',143,117,.123*wave(2,-.16)-.065*rush,-4,3);
    swivel('side',153,151,.094*wave(2,.56)-.05*rush,-4,-3);
    swivel('back',197,220,.035*beat);
    pad(168,168,34,31,'#434087');draw('core',0,crouch);
    swivel('low',157,162,.145*wave(2,1.34)+.1*rush,-2,-2);
    pad(90,181,19,15,'#434083');
    swivel('front',102,184,.047*beat,-3*rush,0);
    swivel('raised',76,185,.1*beat+.27*prepare-.33*rush,-5*rush,crouch-1);
    pad(82,140,31,22,'#c7c4f9');
    swivel('face',104,144,.035*beat+.08*prepare-.086*rush,0,crouch);
    shine(66,136+crouch,4+4*rush,'#ff3620')
   }else if(stage===80){
    const hover=3*wave(2,.4);
    pad(118,125,53,51,'#063032');
    swivel('ribbon',186,65,.17*wave(2,-2));
    swivel('cape',163,137,.135*wave(2,-.7)+.05*rush,-6,0);
    swivel('hem',119,174,.186*wave(2,-1.6),0,-6);
    swivel('chain',55,154,-.077*beat,1,-3);
    draw('core');
    const h=hover-9*prepare+4*rush;
    swivel('claw',55,104,.115*wave(2,.5)+.16*prepare,2,h*.68);
    swivel('glass',87,132,.042*beat,-4*rush,h);
    swivel('hand',155,148,-.113*wave(2,.28)+.13*prepare,-3*rush,h*.56);
    shine(88-4*rush,134+h,10+11*prepare,'#4ffff4')
   }else if(stage===90){
    pad(131,147,61,43,'#321c52');pad(88,160,39,24,'#1f1035');
    swivel('highL',46,101,.142*wave(2,-.2)-.09*prepare,3,3);
    swivel('highR',193,126,.13*wave(2,-1.4)+.1*prepare,-3,4);
    swivel('armL',44,132,-.16*wave(2,-.85),4,2);
    swivel('armR',222,162,.19*wave(2,-1.9),-3,0);
    swivel('middle',110,141,.12*wave(2,-2.7),-2,-3);
    pad(108,106,19,19,'#3c0931');draw('core');
    swivel('clawL',79,174,.136*wave(2,.3)+.085*prepare,3,-4);
    swivel('clawR',172,162,.137*wave(2,-1.35)-.08*prepare,-3,-2);
    const blink=1-.9*max(0,1-abs(t-.298)*52);
    c.save();c.translate(107,107);c.scale(1,blink);c.translate(-107,-107);draw('eye');c.restore();
    shine(106,107,6+10*rush,'#ff37bd')
   }else{
    const flap=wave(2,-.42);
    const bladeLift=12*prepare-4*rush+2*beat;
    pad(127,124,27,32,'#51395b');
    for(const side of [-1,1]){
     const key=side<0?'l':'r',pivot=128+side*36;
     pad(pivot,103,20,18,'#9784b9');
     fan(key+'1',pivot,95,side*(.15*flap-.08*prepare),.25+.21*beat,side);
     fan(key+'2',pivot,100,side*(.215*wave(2,-.91)-.11*prepare),.22+.2*flap,side);
     fan(key+'3',pivot,108,side*(.22*wave(2,-1.39)-.13*prepare),.2+.18*flap,side);
     const suffix=side<0?'L':'R';
     swivel('foot'+suffix,128+side*14,173,side*(.061*wave(2,-1.4)+.052*breath),0,-2);
     swivel('cloth'+suffix,128+side*21,137,side*(-.097*wave(2,-1.9)-.04),-side*2,-2)
    }
    pad(127,153,14,33,'#554879');
    draw('core');draw('sword',0,-bladeLift);
    shine(129,137-bladeLift,8+12*prepare,'#7bcaff')
   }
  })
 }
 return {animate}
})();
