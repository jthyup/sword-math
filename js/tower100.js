/* 시험의 탑 100층 · 종말의 왕좌(녹스) — 본게임 전용 장면 (v1.20.6, 학생 캐릭터 v1.20.7)
   index.html이 100층에 도전할 때만 불러요. 그림 부품·연출은 test/tower100.html 예시에서 tools/build_tower100.py로 옮겨 오고,
   본게임에선 고정 피해·시간 대신 실제 전투 값(체력·피해·치명타·남은 시간)으로 그려요. 보상·저장은 전혀 건드리지 않아요.
   주인공은 index.html이 넘겨준 학생 그림(start의 o.hero)으로 그리고, 그림이 없을 때만 예시의 파란 기사로 그려요.
   예시 전용 조작바·소리·시험 훅은 없어요. 아래쪽 「본게임 연결」(@live 표시 아래)만 손으로 고쳐요. */
(()=>{
'use strict';
const W=480,H=270,T=27.5,Y0=112,HC=2,F=170,ZB=4.05,HZ=2.75,PI=Math.PI,TAU=PI*2;
let LITE=false;
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- 기본 도구 ---------- */
const clamp=(v,a=0,b=1)=>v<a?a:v>b?b:v,lerp=(a,b,k)=>a+(b-a)*k;
const sm=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
const E={lin:k=>k,io:k=>k<.5?2*k*k:1-2*(1-k)*(1-k),o3:k=>1-(1-k)**3,i3:k=>k*k*k,o5:k=>1-(1-k)**5,i2:k=>k*k,
 back:k=>{const c=1.6;return 1+(c+1)*(k-1)**3+c*(k-1)**2}};
function hash(n){n|=0;n=Math.imul(n^(n>>>16),0x45d9f3b);n=Math.imul(n^(n>>>16),0x45d9f3b);n^=n>>>16;return(n>>>0)/4294967296}
const h2=(x,y)=>hash(Math.imul(x|0,73856093)^Math.imul(y|0,19349663)^0x5bd1e995);
const BAY=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5].map(v=>v/16-.47);
const bay=(x,y)=>BAY[((y|0)&3)*4+((x|0)&3)];
function vn(x,y,s=0){const xi=Math.floor(x),yi=Math.floor(y),xf=x-xi,yf=y-yi,u=xf*xf*(3-2*xf),v=yf*yf*(3-2*yf),o=s*131;
 return lerp(lerp(h2(xi+o,yi),h2(xi+1+o,yi),u),lerp(h2(xi+o,yi+1),h2(xi+1+o,yi+1),u),v)}
function fbm(x,y,s=0,o=4){let t=0,a=.5,f=1,n=0;for(let i=0;i<o;i++){t+=a*vn(x*f,y*f,s+i);n+=a;f*=2;a*=.5}return t/n}
function mk(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;c.x=c.getContext('2d',{willReadFrequently:true});c.x.imageSmoothingEnabled=false;return c}
const RGB={};const rgb=h=>RGB[h]||(RGB[h]=[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)]);
const nrm=v=>{const l=Math.hypot(v[0],v[1],v[2]);return[v[0]/l,v[1]/l,v[2]/l]};
const ell=(x,y,cx,cy,rx,ry)=>((x-cx)/rx)**2+((y-cy)/ry)**2<=1;
function inPoly(x,y,P){let c=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const a=P[i],b=P[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])c=!c}return c}
const tri=(x,y,a,b,c)=>inPoly(x,y,[a,b,c]);
function segD(x,y,ax,ay,bx,by){const dx=bx-ax,dy=by-ay,k=clamp(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy));return[Math.hypot(x-ax-dx*k,y-ay-dy*k),k]}
const rot=(v,a)=>{const c=Math.cos(a),s=Math.sin(a);return[v[0]*c-v[1]*s,v[0]*s+v[1]*c]};
const add=(a,b)=>[a[0]+b[0],a[1]+b[1]];
const fmt=n=>Math.round(n).toLocaleString('ko-KR');

/* ---------- 팔레트 ---------- */
const ARM=['#05040a','#0d0a18','#17112a','#231a3e','#322656','#463872','#5f4d93','#8070b8','#b9ace6'];
const GOLD=['#1a0b04','#3d1f08','#6a3a0e','#9a5e18','#c98a28','#ecbb44','#ffe48a','#fff6d0'];
const DGOLD=['#120804','#2c1606','#4e2a0a','#764512','#a2661e','#c98f34','#e8bf62'];
const OBS=['#040309','#0b0816','#151027','#21193b','#30254f','#463768','#665391','#9f8bcc'];
const CAPE=['#060208','#0f0510','#1c0a1a','#2d0f27','#431637','#5c2049','#7d2f5e','#a54878'];
const NX=['#020106','#06040d','#0c0818','#140e26','#1e1638','#2a1f4c','#3a2d66','#5a4f8c','#c8d4f4'];
const CR=['#040102','#0c0105','#180309','#28050e','#3c0913','#560d1a','#761422','#9e1e2c'];
const LEATH=['#08050a','#160c12','#26161a','#3a2422','#54382e'];
const STONE=['#05040b','#0a0816','#120f24','#1b1634','#262047','#342b5e','#463a7a','#5f509e'];
const FARR=['#030208','#07050f','#0c0919','#120e25','#1a1534','#241d46','#30275c','#40347a','#5a4aa0'];
const HAIR=['#16142a','#3a3d6a','#6d7fb6','#aebfea','#eef3ff'];
const HCAPE=['#0a1230','#13296a','#1c45a0','#2a6fd6','#4fa2ff','#a8dcff'];
const TUNIC=['#10142a','#262f52','#41507e','#6e83b8','#b0c3ee'];
const PANTS=['#0c0d1a','#1b1d33','#2e3150','#4a4e75'];
const BOOT=['#1a0f0a','#3a2214','#5e3a20','#8a5a32'];
const BLADE=['#2c4a78','#5f92d0','#a9d6ff','#e6f6ff','#ffffff'];
const GBLADE=['#5a3008','#a8661a','#e8a83a','#ffe07a','#fffbe0'];

/* ---------- 도트 셰이더: 모양 → 거리 → 높이 → 법선 → 빛 → 팔레트 ---------- */
function shade(w,h,o){
 const N=w*h,M=new Uint8Array(N),D=new Float32Array(N),HH=new Float32Array(N);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(o.mask(x+.5,y+.5))M[y*w+x]=1;
 for(let i=0;i<N;i++)D[i]=M[i]?1e9:0;
 const gD=(x,y)=>(x<0||y<0||x>=w||y>=h)?0:D[y*w+x];
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x;if(M[i])D[i]=Math.min(D[i],gD(x-1,y)+1,gD(x,y-1)+1,gD(x-1,y-1)+1.414,gD(x+1,y-1)+1.414)}
 for(let y=h-1;y>=0;y--)for(let x=w-1;x>=0;x--){const i=y*w+x;if(M[i])D[i]=Math.min(D[i],gD(x+1,y)+1,gD(x,y+1)+1,gD(x+1,y+1)+1.414,gD(x-1,y+1)+1.414)}
 const R=o.R||5,bl=o.bulge??1;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x;if(!M[i])continue;const q=Math.min(D[i],R)/R;HH[i]=R*bl*Math.sqrt(1-(1-q)*(1-q))+(o.h?o.h(x+.5,y+.5,D[i]):0)}
 const c=mk(w,h),im=c.x.createImageData(w,h),d=im.data;
 const ramp=o.ramp.map(rgb),n=ramp.length,amb=o.amb??.14,kd=o.kd??1,ks=o.ks??.4,spw=o.sp??22,dith=o.dith??1;
 let L=nrm(o.L||[-.45,-.62,.64]);const rimC=o.rim?rgb(o.rim):null,rimW=o.rimW??2.3,rd0=o.rd||[0,-1];
 const hh=(x,y)=>{if(x<0||y<0||x>=w||y>=h)return -1.5;const i=y*w+x;return M[i]?HH[i]:-1.5};
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x;if(!M[i])continue;
  if(o.Lf)L=o.Lf(x,y);
  const gx=(hh(x+1,y)-hh(x-1,y))*.5,gy=(hh(x,y+1)-hh(x,y-1))*.5;
  let nx=-gx,ny=-gy,nz=1;const nl=Math.hypot(nx,ny,nz);nx/=nl;ny/=nl;nz/=nl;
  const dif=Math.max(0,nx*L[0]+ny*L[1]+nz*L[2]);
  const hx=L[0],hy=L[1],hz=L[2]+1,hl=Math.hypot(hx,hy,hz);
  const spc=Math.pow(Math.max(0,(nx*hx+ny*hy+nz*hz)/hl),spw);
  let v=amb+dif*kd*(1-amb)+spc*ks;
  if(o.v)v=o.v(x+.5,y+.5,v,D[i]);
  const dc=o.decor?o.decor(x+.5,y+.5,{v,D:D[i],nx,ny}):null;
  let col;
  if(typeof dc==='string')col=rgb(dc);
  else{const rr=dc?dc:o.ramp,ln=rr.length;col=rgb(rr[clamp(Math.round(v*(ln-1)+bay(x,y)*dith),0,ln-1)]);
   const rd=o.Rf?o.Rf(x,y):rd0,face=nx*rd[0]+ny*rd[1];
   if(rimC&&D[i]<rimW&&face>.3){const m=D[i]<1.5?.85:.5;col=[lerp(col[0],rimC[0],m),lerp(col[1],rimC[1],m),lerp(col[2],rimC[2],m)]}
   else if(o.ol!==false&&D[i]<1.05)col=ramp[0]}
  const j=i*4;d[j]=col[0];d[j+1]=col[1];d[j+2]=col[2];d[j+3]=255}
 c.x.putImageData(im,0,0);
 return{c,w,h,M,D,px:o.px||0,py:o.py||0}
}
/* 금 가는 균열(붉은 각성용 / 황금 붕괴용) 5단계 */
function cracks(sp,seed,cnt,len){
 const{w,h,M,D}=sp,N=w*h,ord=new Float32Array(N).fill(-1);let mx=1,rs=(seed*9301+49297)>>>0;
 const rnd=()=>{rs=(Math.imul(rs,1664525)+1013904223)>>>0;return rs/4294967296};
 const walk=(x,y,a,L,o0,dep)=>{for(let s=0;s<L;s++){a+=(rnd()-.5)*.8;x+=Math.cos(a);y+=Math.sin(a);const xi=x|0,yi=y|0;if(xi<0||yi<0||xi>=w||yi>=h)return;const i=yi*w+xi;if(!M[i]||D[i]<1.6)return;const o=o0+s;if(ord[i]<0||ord[i]>o)ord[i]=o;if(o>mx)mx=o;if(dep<2&&rnd()<.07)walk(x,y,a+(rnd()<.5?1:-1)*(.5+rnd()*.7),(L-s)*.6|0,o,dep+1)}};
 for(let k=0;k<cnt;k++){let x=0,y=0,tr=0;do{x=rnd()*w;y=rnd()*h;tr++}while(tr<400&&!(M[(y|0)*w+(x|0)]&&D[(y|0)*w+(x|0)]>3));const a=rnd()*TAU;walk(x,y,a,len,0,0);walk(x,y,a+3.1,len*.7|0,0,0)}
 const set=(core,hot,edge)=>{const out=[];for(let s=1;s<=5;s++){const c=mk(w,h),im=c.x.createImageData(w,h),d=im.data,lim=mx*s/5;
  const put=(i,col)=>{const q=rgb(col);d[i*4]=q[0];d[i*4+1]=q[1];d[i*4+2]=q[2];d[i*4+3]=255};
  const on=i=>ord[i]>=0&&ord[i]<=lim;
  for(let i=0;i<N;i++)if(on(i)){const x=i%w,y=(i/w)|0;for(const[dx,dy]of[[1,0],[-1,0],[0,1],[0,-1]]){const xx=x+dx,yy=y+dy;if(xx<0||yy<0||xx>=w||yy>=h)continue;const j=yy*w+xx;if(M[j]&&!on(j)&&d[j*4+3]===0)put(j,edge)}}
  for(let i=0;i<N;i++)if(on(i))put(i,ord[i]>lim-5?hot:core);
  c.x.putImageData(im,0,0);out.push(c)}return out};
 sp.cr=set('#ff4636','#ffd2a0','#5a0a14');sp.cg=set('#ffe07a','#ffffff','#8a5a12');return sp
}
function tint(src,col){const c=mk(src.width,src.height);c.x.drawImage(src,0,0);c.x.globalCompositeOperation='source-in';c.x.fillStyle=col;c.x.fillRect(0,0,c.width,c.height);return c}

/* ---------- 부위 그림 ---------- */
const SP={};
function buildBoss(){
 const RIMB='#eef4ff',AO={ramp:NX,rim:RIMB,amb:.07,ks:.55,sp:18,L:[-.5,-.68,.55]};
 // 투구: 새까만 얼굴 + 붉은 V 눈매 + 볼 가리개
 const FACE=[[13,27],[35,27],[34,40],[29,49],[24,52],[19,49],[14,40]];
 SP.helm=cracks(shade(48,60,{...AO,px:24,py:58,R:6,
  mask:(x,y)=>inPoly(x,y,[[9,24],[13,13],[24,8],[35,13],[39,24],[40,38],[36,48],[29,55],[24,58.5],[19,55],[12,48],[8,38]])||tri(x,y,[8,29],[.5,49],[13,43])||tri(x,y,[40,29],[47.5,49],[35,43]),
  h:(x,y)=>{const ax=Math.abs(x-24);return(ax<1.4&&y<26?1.6:0)+(y>23.5&&y<26.5&&ax<15?1.4:0)+(ax<1.2&&y>44?1:0)},
  decor:(x,y,i)=>{const ax=Math.abs(x-24);
   if(inPoly(x,y,FACE)){for(const s of[-1,1]){const d=segD(x,y,24+s*3,34.6,24+s*10.5,29.8)[0];if(d<.55)return'#ffd8c8';if(d<1.25)return'#ff2a22';if(d<2)return'#4a0408'}
    return(y>42&&ax<6&&((x|0)%3===0))?'#0c0814':'#010003'}
   if(y>24&&y<25.8&&ax<15)return GOLD;if(i.D<1.8&&y>45)return DGOLD;return null}}),3,3,16);
 // 투구와 한 몸인 가시 왕관(흑철 가시 + 금테)
 const cc=x=>2.2*((x-24)/16)**2,SPK=[[6,9,2.3],[12,15,2.7],[18,11,2.3],[24,23,3.2],[30,11,2.3],[36,15,2.7],[42,9,2.3]];
 SP.crown=shade(48,30,{...AO,px:24,py:27,R:2.4,
  mask:(x,y)=>{const c=cc(x);if(Math.abs(x-24)<17.5&&y>20+c&&y<27+c)return true;for(const[sx,hg,w]of SPK){const b=20.5+cc(sx);if(tri(x,y,[sx-w,b],[sx+w,b],[sx,b-hg]))return true}return false},
  decor:(x,y)=>{const c=cc(x);if(Math.hypot(x-24,y-23.6-cc(24))<2.3)return Math.hypot(x-23.4,y-23)<.8?'#ffd0d0':'#e01a2e';
   for(const sx of[12,36])if(Math.hypot(x-sx,y-24-cc(sx))<1.3)return'#a8102a';
   if(Math.abs(x-24)<17.5&&y>20+c&&y<27+c)return GOLD;for(const[sx,hg]of SPK)if(Math.abs(x-sx)<1.2&&y<20.5+cc(sx)-hg+4)return RIMB;return null}});
 // 뿔(왼쪽)
 const horn=flip=>{const P=[];for(let i=0;i<=40;i++){const t=i/40,u=1-t;const bx=u*u*u*32+3*u*u*t*6+3*u*t*t*0+t*t*t*9,byy=u*u*u*40+3*u*u*t*40+3*u*t*t*12+t*t*t*1;P.push([flip?36-bx:bx,byy,t])}
  return shade(36,46,{px:flip?4:32,py:40,R:3,ramp:NX,rim:RIMB,amb:.07,L:[flip?.4:-.4,-.7,.6],
   mask:(x,y)=>{for(const p of P){if(Math.hypot(x-p[0],y-p[1])<4.6*(1-p[2])+.5)return true}return false},
   h:(x,y)=>{let bt=0,bd=1e9;for(const p of P){const d=Math.hypot(x-p[0],y-p[1]);if(d<bd){bd=d;bt=p[2]}}return .8*Math.sin(bt*44)}})};
 SP.hornL=horn(false);SP.hornR=horn(true);
 // 목을 감싸는 높은 깃
 SP.collar=shade(60,34,{...AO,px:30,py:30,R:5,
  mask:(x,y)=>inPoly(x,y,[[4,32],[1,6],[10,15],[13,0],[20,13],[24,19],[36,19],[40,13],[47,0],[50,15],[59,6],[56,32]]),
  h:(x,y)=>Math.abs(Math.abs(x-30)-15)<1?-1.2:0,
  decor:(x,y,i)=>(i.D<1.6&&y<22)?DGOLD:null});
 // 겹친 V 흉갑
 SP.torso=cracks(shade(80,66,{...AO,px:40,py:62,R:10,
  mask:(x,y)=>inPoly(x,y,[[3,12],[16,4],[30,2],[40,7],[50,2],[64,4],[77,12],[71,30],[60,48],[55,65.5],[25,65.5],[20,48],[9,30]]),
  h:(x,y)=>{let a=0;const ax=Math.abs(x-40),s=y+ax*.55;for(const c of[25,55]){const p=((x-c)/15)**2+((y-20)/13)**2;if(p<1)a+=2.6*(1-p)}
   if(s>40)a+=((s-40)%8)/8*1.8-(((s-40)%8)<.9?1.4:0);if(ax<1.1&&y<40)a-=1;const cr=Math.hypot(x-40,y-30);if(cr<7)a-=2.6;else if(cr<9.5)a+=1.3;return a},
  decor:(x,y,i)=>{const ax=Math.abs(x-40),s=y+ax*.55,cr=Math.hypot(x-40,y-30);if(cr<6.8)return'#0a0306';if(cr<9.5)return GOLD;if(i.D<2.4&&y<15)return GOLD;
   if(s>40&&((s-40)%8)>7.1)return DGOLD;if(Math.abs(cr-14.5)<.55&&y<40){const a=Math.atan2(y-30,x-40);if(((a*3.2+10)%1)<.55)return'#8a1424'}return null}}),11,7,34);
 // 찢긴 전투 치마(위는 판금, 아래는 진홍 천)
 const inArm=(x,y)=>y>=7&&inPoly(x,y,[[9,7],[75,7],[80,24],[4,24]]);
 SP.tas=cracks(shade(84,62,{...AO,px:42,py:2,R:4,
  mask:(x,y)=>{if(y<7.5)return x>10&&x<74;if(inArm(x,y))return!(y>14&&Math.abs(x-42)<3);const k=(x/6)|0;if(Math.abs(x-42)>34+(y-20)*.3||(hash(k*11)<.3&&x%6<1.2))return false;return y<52+16*hash(k*7+3)-5*h2(x|0,9)},
  h:(x,y)=>(y<7?1:0)+(Math.abs(y-15)<.8?-1.4:0)+(inArm(x,y)?1.5:Math.sin(x*.9)*.8),
  decor:(x,y,i)=>{if(Math.hypot(x-42,y-3.6)<2)return'#ff3b4a';if(Math.abs(x-42)<6&&y<8)return GOLD;if(y<6.8)return LEATH;if(inArm(x,y))return(i.D<2&&y>19)?DGOLD:null;return CR}}),21,4,18);
 // 다리·육중한 장화
 SP.thigh=cracks(shade(28,42,{...AO,px:14,py:3,R:5,
  mask:(x,y)=>segD(x,y,14,4,14,30)[0]<12-segD(x,y,14,4,14,30)[1]*2||ell(x,y,14,33,9,7.5),
  h:(x,y)=>(ell(x,y,14,33,7,6)?1.6:0)+(Math.abs(y-18)<.8?-1.2:0)}),31,2,14);
 SP.shin=cracks(shade(34,54,{...AO,px:17,py:3,R:5,
  mask:(x,y)=>segD(x,y,17,4,17,34)[0]<10.5-segD(x,y,17,4,17,34)[1]*1.4||ell(x,y,17,42,15,8)||(y>42&&y<50.5&&x>1&&x<33),
  h:(x,y)=>(y>36&&Math.abs(y-42)<.7?-1:0)+(Math.abs(x-17)<1&&y<34?.8:0),
  decor:(x,y)=>(y>4&&y<6.5)||(y>35.5&&y<37.5)?DGOLD:(y>49?'#05030a':null)}),41,2,14);
 // 두툼한 판금 팔
 SP.uarm=cracks(shade(24,40,{...AO,px:12,py:4,R:5,
  mask:(x,y)=>segD(x,y,12,4,12,27)[0]<9.5||ell(x,y,12,30,10,8),
  h:(x,y)=>(ell(x,y,12,30,8,6)?1.5:0)+(Math.abs(y-14)<.8||Math.abs(y-20)<.8?-1.2:0)}),51,2,12);
 SP.farm=cracks(shade(34,48,{...AO,px:17,py:4,R:5,
  mask:(x,y)=>{const s=segD(x,y,17,4,17,24);return s[0]<8+s[1]*3.6||ell(x,y,17,32,12,9.6)||(y>37&&y<43&&[10,15,20,25].some(k=>Math.abs(x-k)<1.7-(y-37)*.25))},
  h:(x,y)=>(Math.abs(y-27)<.8?-1.3:0)+(y>30&&Math.abs((x-4)%5-2.5)<.6?-.6:0),
  decor:(x,y)=>(y>21&&y<25.5)?GOLD:(y>38?OBS:null)}),61,2,12);
 // 다층 가시 견갑(그림의 +x가 바깥쪽)
 const pau=flip=>shade(70,62,{...AO,px:flip?56:14,py:30,R:13,bulge:.8,
  mask:(xx,y)=>{const x=flip?70-xx:xx;return ell(x,y,32,32,27,15)||ell(x,y,37,42,24,9)||ell(x,y,41,50,18,6)||tri(x,y,[15,24],[26,19],[11,1])||tri(x,y,[28,18],[38,18],[39,0])||tri(x,y,[42,20],[52,25],[63,4])||tri(x,y,[53,29],[56,40],[69.5,27])},
  h:(xx,y)=>{const x=flip?70-xx:xx;return(ell(x,y,37,42,24,9)?1.8:0)+(ell(x,y,41,50,18,6)?1.8:0)},
  decor:(xx,y,i)=>{const x=flip?70-xx:xx,e=[((x-32)/27)**2+((y-32)/15)**2,((x-37)/24)**2+((y-42)/9)**2,((x-41)/18)**2+((y-50)/6)**2];
   if(e[0]>1&&e[1]>1&&e[2]>1)return i.D<1.3?RIMB:OBS;for(let j=2;j>=0;j--)if(e[j]<=1){if(e[j]>.72&&y>[32,42,50][j])return GOLD;break}
   if([[22,30],[32,27],[42,30]].some(p=>Math.hypot(x-p[0],y-p[1])<1.3))return'#e8bf62';return null}});
 SP.pauR=cracks(pau(false),71,4,22);SP.pauL=cracks(pau(true),81,4,22);
 // 폭 2배 룬 대검
 const bw=y=>y<100?12.4-((y%14)<2?1.8:0):12.4*(128-y)/28,inBlade=(x,y)=>y>=26&&y<128&&Math.abs(x-25)<bw(y);
 SP.sword=cracks(shade(50,130,{px:25,py:13,R:4,ramp:NX,rim:RIMB,amb:.08,ks:.75,sp:14,
  mask:(x,y)=>ell(x,y,25,4,4.5,4.5)||(x>21.5&&x<28.5&&y>6&&y<19.5)||inPoly(x,y,[[0,15],[10,20.5],[40,20.5],[50,15],[46,25],[31,28.5],[19,28.5],[4,25]])||inBlade(x,y),
  h:(x,y)=>inBlade(x,y)?(Math.abs(x-25)<3.4&&y<104?-1.8:0)+(2-Math.abs(x-25)*.15):0,
  decor:(x,y,i)=>{if(Math.hypot(x-25,y-23)<2.7)return Math.hypot(x-24.3,y-22.3)<.9?'#ffd0d0':'#d01a30';
   if(y<6.5||(y>14&&y<29&&!inBlade(x,y)))return DGOLD;if(y>=6.5&&y<=19.5)return((y|0)%3===0)?'#4a2c22':LEATH;
   if(inBlade(x,y)){if(Math.abs(x-25)<3.2&&y>30&&y<104)return'#16050c';if(i.D<1.8)return RIMB}return null}}),91,5,30);
 SP.swordRed=tint(SP.sword.c,'#ff3a2a');
 // 룬 글자(홈 안, 9칸마다 한 글자)
 {const c=mk(50,130),im=c.x.createImageData(50,130),d=im.data;for(let y=32;y<102;y++){const ry=(y-32)%9;if(ry<1||ry>7)continue;for(let x=23;x<28;x++){if(!(x===25||h2(Math.abs(x-25),((y-32)/9|0)*13+ry)>.45))continue;const j=(y*50+x)*4,q=rgb(x===25?'#ff6a4a':'#c0141e');d[j]=q[0];d[j+1]=q[1];d[j+2]=q[2];d[j+3]=255}}c.x.putImageData(im,0,0);SP.rune={c,w:50,h:130,px:25,py:13}}
 // 각성 칼날 날개(깃 하나 = 칼날, 밑동이 아래)
 SP.wing=shade(18,100,{...AO,px:9,py:96,R:3,ks:.8,
  mask:(x,y)=>{const hw=y<22?7*(y-2)/20:7-(y-22)*.035;return y>2&&y<98&&Math.abs(x-9-(y-60)**2/900)<hw},
  decor:(x,y,i)=>{if(y>86)return DGOLD;if(Math.abs(x-9-(y-60)**2/900)<.9&&y>12)return y%7<4?'#ff3a2a':'#8a0c18';return i.D<1.5?RIMB:null}});
 // 넓게 흐르는 진홍 망토
 SP.cape=shade(290,150,{px:145,py:2,R:10,ramp:CR,rim:'#d84a52',amb:.05,
  mask:(x,y)=>{const hw=30+y*.8;if(Math.abs(x-145)>hw)return false;const yb=124+16*fbm(x*.06,3,9,3)-((h2((x/10)|0,7)>.6)?26*(1-Math.abs(((x%10)-5)/5)):0);return y<=yb},
  h:(x,y)=>3*Math.sin((x-145)/(5+y*.06)),kd:.85,
  decor:(x,y,i)=>(i.D<2.2&&y>40)?DGOLD:null});
 // 왕좌
 SP.throne=shade(230,220,{px:115,py:218,R:7,ramp:OBS,rim:'#c9b4ff',amb:.12,
  mask:(x,y)=>{const dx=x-115,ax=Math.abs(dx);if(ax<52&&y>8+Math.pow(ax/52,1.6)*62&&y<152)return true;
   if(ax<58&&y>=146&&y<218)return true;
   for(const s of[-1,1]){const d=Math.abs(dx-s*80);if(d<8&&y>Math.max(40,4+d*3.6)&&y<130)return true;
    for(let k=0;k<3;k++)if(tri(x,y,[115+s*48,62+k*30],[115+s*48,78+k*30],[115+s*(96+k*6),22+k*30]))return true}
   if(ax>=50&&ax<100&&y>126&&y<140)return true;if(Math.hypot(ax-99,y-132)<7.5)return true;if(ax>85&&ax<97&&y>=138&&y<218)return true;return false},
  h:(x,y)=>{const ax=Math.abs(x-115);return(ax<40&&y>30+Math.pow(ax/40,1.6)*50&&y<146?-2.5:0)+(ax<46&&y>164&&y<210?-2:0)+(y>145&&y<152&&ax<58?1.5:0)+(ax>85&&ax<97&&((y|0)%14<2)?-1:0)},
  v:(x,y,v)=>y>146?v*(1.05-(y-146)/150):v,
  decor:(x,y,i)=>{const ax=Math.abs(x-115);if(Math.hypot(x-115,y-24)<4.5)return Math.hypot(x-114,y-23)<1.6?'#ffb0b0':'#c0122a';
   if(Math.hypot(x-115,y-186)<5)return Math.hypot(x-114,y-185)<1.6?'#ffb0b0':'#a8102a';
   if(ax<38&&y>32+Math.pow(ax/38,1.6)*50&&y<146)return CAPE;if(ax<54&&y>=147&&y<158)return CAPE;
   if(i.D<2.2)return DGOLD;if(ax<46&&ax>43.5&&y>164&&y<210)return DGOLD;return null}});
}
function buildHero(){
 SP.hhead=shade(12,14,{px:6,py:13,R:2.2,ramp:HAIR,rim:'#ffffff',L:[-.3,-.8,.5],
  mask:(x,y)=>ell(x,y,6,6.6,4.9,5.1)||tri(x,y,[1.2,6],[2.6,.8],[4.9,3.6])||tri(x,y,[4,2.6],[6.6,-.6],[8.3,2.7])||tri(x,y,[7.2,3.2],[11.2,.6],[10.9,6.2])||tri(x,y,[.3,8.5],[1.9,5.6],[2.8,11])||tri(x,y,[11.7,8.6],[10.1,5.6],[9.2,11])||(y>10.4&&y<13.8&&Math.abs(x-6)<1.8),
  h:x=>.5*Math.sin(x*1.7),decor:(x,y)=>(y>11&&Math.abs(x-6)<1.8)?'#e2ad84':null});
 SP.hbody=shade(16,20,{px:8,py:1,R:3,ramp:HCAPE,rim:'#d8f0ff',
  mask:(x,y)=>inPoly(x,y,[[3.5,0],[12.5,0],[14.6,3],[15.7,19.6],[.3,19.6],[1.4,3]]),
  h:x=>.9*Math.sin(x*1.25),decor:(x,y)=>(y<2.2||y>17.9)?GOLD:(Math.abs(x-8)+Math.abs(y-8)<2.2?GOLD:null)});
 SP.hleg=shade(5,12,{px:2.5,py:0,R:1.6,ramp:PANTS,mask:(x,y)=>x>.3&&x<4.7,decor:(x,y)=>y>7?BOOT:null});
 SP.harm=shade(4,11,{px:2,py:1,R:1.5,ramp:TUNIC,mask:(x,y)=>x>.2&&x<3.8,decor:(x,y)=>y>8.2?BOOT:null});
 const sw=r=>shade(5,28,{px:2.5,py:5,R:1.2,ramp:r,ol:false,ks:.8,
  mask:(x,y)=>(y<4.4&&Math.abs(x-2.5)<1)||(y>=4.2&&y<6.3)||(y>=6.3&&y<27.6&&Math.abs(x-2.5)<(y<23?1.6:1.6*(27.6-y)/4.6)),
  decor:(x,y)=>y<1.3?GOLD:y<4.4?LEATH:y<6.3?GOLD:null});
 SP.hsword=sw(BLADE);SP.hswordG=sw(GBLADE);
}
/* ---------- 배경 그림 ---------- */
let SKY,FAR,FOG,VIG,PIL=[],BAN,BRZ;
function buildWorld(){
 SKY=mk(W,H);{const im=SKY.x.createImageData(W,H),d=im.data;for(let y=0;y<H;y++)for(let x=0;x<W;x++){const k=Math.min(1,y/Y0);let r=lerp(5,44,k*k),g=lerp(3,26,k*k),b=lerp(14,84,k);const n=fbm(x*.012,y*.03,3,4),neb=sm(.5,.85,n)*(1-k*.4);r+=neb*44;g+=neb*12;b+=neb*64;const s=h2(x,y);if(s>.9972&&y<Y0-10){const v=110+(s*1e4%1)*120;r=g=b=v}const j=(y*W+x)*4,dq=bay(x,y)*6;d[j]=r+dq;d[j+1]=g+dq;d[j+2]=b+dq;d[j+3]=255}SKY.x.putImageData(im,0,0)}
 const CX=450,CY=74;
 FAR=shade(900,240,{R:4,ramp:FARR,rim:'#8a74d8',amb:.2,ks:.15,
  mask:(x,y)=>{const dx=x-CX;const roof=4+30*vn(x*.035,1,2)+(Math.abs(dx)<120?8:0);if(y<roof)return false;
   const r=Math.hypot(dx,y-CY);if(r<94){const a=Math.atan2(y-CY,dx);if(r>85)return!(a>-1.25&&a<-.75&&r<90);const br=a>-1.3&&a<.3;if(br)return false;if(r<12)return false;if(Math.abs(r-30)<2.3||Math.abs(r-60)<1.7)return true;const sa=((a/TAU*16)%1+1)%1;return Math.min(sa,1-sa)*TAU/16*r<1.5&&r>30}
   for(const cw of[270,170,630,730,75,825]){const dd=Math.abs(x-cw);if(dd<24){const top=88-Math.sqrt(Math.max(0,48*48-(dd+24)**2));if(y>top&&y<198){return dd<1.6||Math.abs(y-130)<1.5}}}
   return true},
  h:(x,y)=>{let a=0;for(const p of[220,120,680,780,370,530])if(Math.abs(x-p)<11)a+=2.5;if(Math.abs(y-204)<3)a+=2;if(y>210&&((x%56)<4))a+=1.5;return a},
  Lf:(x,y)=>nrm([CX-x,CY-y,70]),Rf:(x,y)=>{const v=nrm([CX-x,CY-y,0.0001]);return[v[0],v[1]]},
  v:(x,y,v)=>v*(.3+.7*Math.exp(-Math.hypot(x-CX,(y-CY)*1.3)/230)),
  decor:(x,y)=>{if(y>212){const ax=((x%56)+56)%56;if(ax>8&&ax<48&&y>226-Math.sqrt(Math.max(0,400-(ax-28)**2))*.6)return'#030208'}if(h2(x|0,y|0)>.992)return'#030208';return null}});
 FOG=mk(256,64);{const im=FOG.x.createImageData(256,64),d=im.data;for(let y=0;y<64;y++)for(let x=0;x<256;x++){const n=fbm(x*.035,y*.09,7,4),v=Math.sin(PI*y/64)**1.4*sm(.35,.8,n);const j=(y*256+x)*4;d[j]=190;d[j+1]=170;d[j+2]=255;d[j+3]=v*255}FOG.x.putImageData(im,0,0)}
 VIG=mk(W,H);{const g=VIG.x.createRadialGradient(W/2,H*.48,H*.32,W/2,H*.5,H*.95);g.addColorStop(0,'rgba(2,1,8,0)');g.addColorStop(1,'rgba(2,1,8,.82)');VIG.x.fillStyle=g;VIG.x.fillRect(0,0,W,H)}
 const pil=(seed,flip,broken)=>{const sp=shade(26,320,{px:13,py:320,R:6,ramp:STONE,rim:'#9a86e0',rd:[flip?-1:1,-.25],L:[flip?-.55:.55,-.45,.7],
  mask:(x,y)=>{const top=broken?320*(1-broken)+16*vn(x*.45,seed,seed):0;if(y<top)return false;if(y>304)return Math.abs(x-13)<13;if(y>294)return Math.abs(x-13)<11.6;if(!broken&&y<24)return Math.abs(x-13)<(y<9?12.8:10.6);return Math.abs(x-13)<8.6},
  h:(x,y)=>(Math.abs(x-13)<8.6&&y>24&&y<294?-1*Math.abs(Math.cos((x-13)*.95)):0)-((y%46)<1.2?1.3:0),
  decor:(x,y)=>{if(h2(x|0,(y|0)+seed*977)>.986)return STONE[0];if(seed%2&&Math.abs(x-13)<1&&((y|0)%38)<13&&y>130&&y<230)return'#8d5cff';return null}});
  sp.fog=tint(sp.c,'#2a2050');return sp};
 PIL=[pil(1,0,0),pil(2,0,.62),pil(3,1,0),pil(4,1,.5),pil(5,0,.78),pil(6,1,.7)];
 BAN=shade(20,76,{px:10,py:0,R:3,ramp:CAPE,rim:'#e08ab0',
  mask:(x,y)=>{const yb=64+8*vn(x*.4,2,5)-(Math.abs(x-10)<3?-6:0);return y<yb&&x>1&&x<19&&!(y>40&&h2((x/2)|0,(y/3)|0)>.86)},
  h:x=>Math.sin(x*.9)*.8,
  decor:(x,y)=>{if(x<3||x>17||y<3)return DGOLD;if(tri(x,y,[5,30],[15,30],[10,22])||(y>29&&y<33&&x>5&&x<15)||tri(x,y,[5,30],[7,24],[8,30])||tri(x,y,[15,30],[13,24],[12,30]))return GOLD;return null}});
 BRZ=shade(16,42,{px:8,py:42,R:2.5,ramp:STONE,rim:'#c6a6ff',
  mask:(x,y)=>ell(x,y,8,5,7.6,3.8)||(y>5&&y<38&&Math.abs(x-8)<1.8)||(y>=36&&Math.abs(x-8)<6-(y-36)*.3)||tri(x,y,[2,42],[8,34],[14,42]),
  decor:(x,y)=>y<3.4&&ell(x,y,8,3.6,6,1.5)?'#f0d0ff':null});
}

/* ---------- 타임라인 ---------- */
function track(K,t){if(t<=K[0].t)return K[0].p;const l=K.length-1;if(t>=K[l].t)return K[l].p;let i=0;while(i<l&&K[i+1].t<=t)i++;const a=K[i],b=K[i+1],k=(E[b.e]||E.io)((t-a.t)/(b.t-a.t)||0);return mix(a.p,b.p,k)}
function mix(a,b,k){const o={};for(const key in a){const va=a[key],vb=b[key]===undefined?va:b[key];o[key]=Array.isArray(va)?[lerp(va[0],vb[0],k),lerp(va[1],vb[1],k)]:(typeof va==='number'?lerp(va,vb,k):(k<.5?va:vb))}return o}
// 보스 자세
const BB={px:0,py:-76,lean:0,bow:0,hx:0,hy:0,ha:0,A:[-56,-74],B:[50,-80],sw:.9,ss:1,clip:400,back:0,cape:0,fA:[-18,-6],fB:[18,-6],eye:1,core:1};
const bp=(o,b=BB)=>Object.assign({},b,o);
const KNEEL=bp({py:-46,bow:1,hy:6,A:[-6,-66],B:[6,-66],sw:0,clip:3,eye:0,core:.15,cape:-.3,fA:[-24,-6],fB:[24,-8]});
const IDLE=bp({}),IDLE2=bp({core:2});
const P={
 K2:bp({bow:.55,hy:2,eye:1,core:.7},KNEEL),
 RISE:bp({py:-70,bow:.25,hy:2,A:[-6,-86],B:[6,-86],sw:0,clip:3,core:.9}),
 PULL:bp({py:-78,bow:-.1,A:[-34,-124],B:[-18,-120],sw:-.35}),
 ROAR:bp({py:-78,bow:-.45,hy:-3,A:[-82,-122],B:[82,-126],sw:2.25,cape:1}),
 OVER:bp({py:-82,bow:-.2,lean:.05,A:[-42,-170],B:[-26,-166],sw:PI-.5,ss:.85,back:1,cape:.6}),
 OVER2:bp({py:-84,bow:-.25,lean:.06,A:[-46,-176],B:[-30,-172],sw:PI-.42,ss:.82,back:1,cape:.7}),
 SLAMF:bp({py:-62,bow:.55,hy:4,A:[-2,-96],B:[8,-94],sw:PI,ss:-1.28,cape:-.4,fA:[-24,-6],fB:[22,-6]}),
 SLAM:bp({py:-62,bow:.55,hy:4,A:[-2,-96],B:[8,-94],sw:0,ss:1.28,cape:-.4,fA:[-24,-6],fB:[22,-6]}),
 SWW:bp({lean:-.12,py:-74,A:[66,-110],B:[48,-116],sw:-1.62,cape:.4}),
 SWM:bp({py:-70,bow:.2,A:[0,-96],B:[12,-98],sw:0,ss:1.35}),
 SWE:bp({lean:.14,py:-72,A:[-72,-100],B:[-46,-104],sw:1.75,cape:.3}),
 STAG:bp({lean:-.08,bow:-.35,py:-74,hy:-3,ha:-.1,A:[-66,-82],B:[62,-96],sw:1.05}),
 HUNCH:bp({py:-62,bow:.6,hy:3,A:[-30,-94],B:[30,-94],sw:.45,cape:-.3,core:1.6}),
 HUNCH2:bp({py:-60,bow:.7,hy:4,A:[-26,-90],B:[26,-90],sw:.4,cape:-.35,core:1.8}),
 ROAR2:bp({py:-80,bow:-.5,hy:-5,A:[-90,-140],B:[90,-140],sw:2.4,cape:1.3,core:2}),
 DGW1:bp({lean:-.1,bow:-.1,A:[60,-170],B:[42,-166],sw:PI+.62,ss:.9,back:1,core:2,cape:.5}),
 DGS1F:bp({lean:.12,bow:.3,py:-70,A:[-54,-94],B:[-34,-98],sw:3.89,ss:-1.12,core:2}),
 DGS1:bp({lean:.12,bow:.3,py:-70,A:[-54,-94],B:[-34,-98],sw:.75,ss:1.12,core:2}),
 DGW2:bp({lean:.1,bow:-.1,A:[-60,-166],B:[-42,-170],sw:PI-.62,ss:.9,back:1,core:2,cape:.5}),
 DGS2F:bp({lean:-.12,bow:.3,py:-70,A:[54,-94],B:[34,-98],sw:2.39,ss:-1.12,core:2}),
 DGS2:bp({lean:-.12,bow:.3,py:-70,A:[54,-94],B:[34,-98],sw:-.75,ss:1.12,core:2}),
 PLW:bp({py:-86,bow:-.25,A:[-4,-176],B:[8,-174],sw:0,ss:.9,cape:.7,core:2}),
 PLS:bp({py:-60,bow:.55,hy:4,A:[-4,-82],B:[8,-82],sw:0,clip:3,core:2,cape:-.3}),
 KN2:bp({py:-52,bow:.42,hy:1,lean:.06,A:[-38,-64],B:[34,-60],sw:.22,clip:3,core:2.3,fA:[-24,-6],fB:[22,-8],cape:-.2}),
 FALL:bp({py:-58,bow:-.4,hy:-5,ha:.12,lean:-.05,A:[-64,-84],B:[60,-92],sw:.9,clip:3,core:2.6,cape:.4})
};
const BK=[];const bk=(t,p,e='io')=>BK.push({t,p,e});
bk(0,KNEEL);bk(2.65,KNEEL);bk(3.15,P.K2,'o3');bk(3.95,P.RISE,'io');bk(4.18,P.PULL,'o3');bk(4.4,P.ROAR,'o3');bk(4.95,P.ROAR);bk(5.5,IDLE,'io');
bk(6.2,IDLE);bk(6.85,P.OVER,'o3');bk(7.0,P.OVER2,'io');bk(7.12,P.SLAMF,'i3');bk(7.125,P.SLAM,'lin');bk(7.6,P.SLAM);bk(8.25,IDLE,'io');
bk(8.8,IDLE);bk(9.32,P.SWW,'o3');bk(9.43,P.SWM,'i3');bk(9.56,P.SWE,'o3');bk(9.95,P.SWE);bk(10.5,IDLE,'io');
bk(10.66,IDLE);bk(10.85,P.STAG,'o3');bk(11.15,P.HUNCH,'io');bk(11.75,P.HUNCH2,'io');bk(11.98,P.ROAR2,'o5');bk(12.4,P.ROAR2);
bk(12.95,P.DGW1,'o3');bk(13.1,P.DGS1F,'i3');bk(13.105,P.DGS1,'lin');bk(13.3,P.DGS1);bk(13.42,P.DGW2,'o3');bk(13.56,P.DGS2F,'i3');bk(13.565,P.DGS2,'lin');bk(13.9,P.DGS2);bk(14.5,IDLE2,'io');
bk(15.1,IDLE2);bk(15.5,P.PLW,'o3');bk(15.7,P.PLS,'i3');bk(16.95,P.PLS);bk(17.35,P.KN2,'o3');bk(19.2,P.KN2);bk(19.9,P.FALL,'o3');bk(T,P.FALL);

// 공격(타격) 목록 — 피해량은 합이 정확히 1,000,000이 되게 나눔
const MAXHP=1000000;
let HITS=[];/* 본게임: 실제 타격이 들어올 때마다 채워요 */
const KILL=19.12,STOPS=[];
function ft(t){return t}

// 검사 자세
const HP0={x:-.1,z:HZ,y:0,lean:0,aR:-.35,aL:.35,sr:-2.2,ss:1,cr:0,run:0,cape:.35,gold:0};
const HK=[];let lastA=-.35;
function hk(t,o,e='io'){const prev=HK.length?HK[HK.length-1].p:HP0,p=Object.assign({},prev,o);
 if('aR'in o){p.aR=o.aR+TAU*Math.round((lastA-o.aR)/TAU)}if('dA'in o){p.aR=lastA+o.dA;delete p.dA}lastA=p.aR;HK.push({t,p,e})}
const AP={x:.05,z:3.35};
function slash(th,dir){if(dir>0){hk(th-.09,{aR:-2.5,sr:0,lean:-.06,cr:.15},'o3');hk(th+.06,{dA:-2.8,lean:.1,cr:.3},'o3')}else{hk(th-.09,{aR:1.1,sr:0,lean:.06,cr:.15},'o3');hk(th+.06,{dA:3.1,lean:-.1,cr:.3},'o3')}}
function rise(th){hk(th-.1,{aR:.4,sr:0,cr:.5},'o3');hk(th+.07,{dA:-3.4,cr:0,lean:-.05},'o3')}
hk(0,{run:1,cape:1,lean:.1,aR:-.7,sr:-.2,aL:.5});hk(2.25,{});hk(2.55,{run:0,cr:.7,aR:-1,sr:-1.1,aL:.8,cape:1.2},'o3');
hk(3.1,{cr:.25,aR:-.35,sr:-2.2,aL:.35,cape:.4,lean:0});hk(4.3,{});hk(4.5,{cr:.55,aL:-.9,aR:-.7,cape:1.3},'o3');hk(5.0,{cr:.25,aL:.35,aR:-.35,cape:.4});
hk(5.08,{});hk(5.26,{...AP,lean:.1,cr:.2,aR:-2.5,sr:0,cape:1},'o3');slash(5.38,1);slash(5.62,-1);slash(5.88,1);
hk(6.15,{z:3.1,y:.25,cr:.1,lean:-.05},'o3');hk(6.45,{x:-.1,z:HZ,y:0,cr:.3,aR:-.35,sr:-2.2,lean:0,cape:.5});
hk(6.8,{});hk(7.15,{x:-1.15,z:2.9,cr:.75,cape:1});hk(7.35,{cr:.35});hk(7.5,{...AP,cr:.2,lean:.1,aR:-2.5,sr:0},'o3');
slash(7.62,1);slash(7.82,-1);slash(8.02,1);rise(8.32);hk(8.62,{z:3.1,y:.2},'o3');hk(8.95,{x:-.1,z:HZ,y:0,cr:.3,aR:-.35,sr:-2.2,lean:0});
hk(9.2,{cr:.65},'o3');hk(9.5,{y:1.15,z:3.05,cr:.25,aR:-2.6,sr:0,cape:1.4},'o3');hk(9.66,{y:1.2});hk(9.81,{dA:-2.8,y:1.05,z:3.2},'o3');
hk(9.98,{y:0,z:3.35,x:.05,cr:.7},'i3');slash(10.12,-1);slash(10.32,1);rise(10.62);hk(10.9,{cr:.2});hk(11.7,{cr:.45,aL:-.2});hk(11.98,{});
hk(12.3,{x:-.1,z:2.55,cr:.75,lean:-.08,aL:-.9,aR:-.8,sr:-1.6,cape:1.4},'o3');hk(12.7,{z:HZ,cr:.3,lean:0,aL:.35,aR:-.35,sr:-2.2,cape:.5});
hk(12.9,{});hk(13.08,{x:.95,z:2.85,cr:.6,cape:1},'o3');hk(13.36,{});hk(13.52,{x:-.75,z:2.85,cr:.6},'o3');hk(13.8,{cr:.3});
hk(13.9,{...AP,cr:.2,lean:.1,aR:-2.5,sr:0},'o3');slash(13.98,1);slash(14.13,-1);slash(14.28,1);slash(14.43,-1);slash(14.6,1);rise(14.92);
hk(15.2,{z:3.1,y:.2},'o3');hk(15.45,{x:-.1,z:HZ,y:0,cr:.4,aR:-.35,sr:-2.2});hk(15.72,{cr:.6});hk(15.92,{x:-1.05,z:2.6,y:.7,cr:.2},'o3');hk(16.1,{y:0,cr:.55},'i3');
hk(16.22,{...AP,cr:.2,aR:-2.5,sr:0},'o3');slash(16.32,1);slash(16.52,-1);slash(16.72,1);rise(17.02);
hk(17.3,{x:-.1,z:2.95,y:.35,cr:.1},'o3');hk(17.55,{z:HZ,y:0,cr:.45,aR:-.6,sr:-1.8},'i3');
hk(18.45,{cr:1,aR:-.9,sr:-1.35,aL:.9,cape:1.3,lean:.04,gold:1});hk(18.6,{});
hk(19.0,{x:0,z:3.45,y:1.75,cr:0,aR:-2.75,sr:0,aL:-.4,cape:1.6,lean:-.05},'o3');hk(19.3,{z:3.52,y:1.4,dA:-2.85,lean:.12},'o5');
hk(19.85,{y:1.25,dA:-.15},'lin');hk(20.25,{x:0,z:3.2,y:0,cr:.85,dA:-.1},'i3');hk(20.8,{cr:.3,aR:-.35,sr:-2.2,aL:.35,cape:.6,lean:0,gold:0});
hk(22.9,{});hk(23.1,{run:.55,z:3.25});hk(23.55,{run:.55,z:3.45},'lin');hk(23.75,{run:0,cr:.15});hk(24.35,{aR:-PI,sr:0,aL:.2,cape:1,cr:0},'back');hk(T,{});
const ROLLS=[[6.82,7.15,-1],[13.36,13.52,1]],SPINS=[[9.62,9.84]];

/* ---------- 상태 ---------- */
function camIntro(t){return t<2.45?-10*(1-E.o3(t/2.45)):0}
function bossPose0(t){const p=Object.assign({},track(BK,ft(t)));const br=Math.sin(t*1.7);p.py+=br*1.2;p.hy+=br*.6;
 for(const h of HITS){const d=LT-h.t;if(d>=0&&d<.4&&h.c<2)p.lean+=(h.c?.06:.025)*Math.exp(-d*10)*(h.i%2?1:-1)}
 if(t>11&&t<20.9)p.px+=Math.sin(t*31)*.4*sm(10.9,11.9,t)*(1-sm(12,12.6,t))*3;return p}
const SHK=[[4.4,3,.8],[7.12,5,.55],[11.98,4,.9],[13.1,2.5,.25],[13.56,2.5,.25],[15.7,3,.3],[15.86,4,.5],[19.12,2,.35],[20.9,5,.8],[21.92,1,.2],[2.45,1.5,.3]].concat(HITS.filter(h=>h.c===1).map(h=>[h.t,2,.2]));
const FLS=HITS.filter(h=>h.c===1).map(h=>[h.t,.13,.16,'255,250,235']).concat([[7.12,.12,.3,'255,150,100'],[19.12,.3,.5,'255,232,160'],[20.9,.42,.9,'255,222,150'],[22.1,.16,1.4,'255,244,210']]);
const ERUPT=[[-.75,2.6],[.15,2.4],[.95,2.75]];
function state(t){
 const st={t};const hp=heroPose(LT);st.hero=hp;
 st.cz=camIntro(t)+.35*sm(17.6,19.1,t)*(1-sm(20.1,20.9,t))+.55*E.io(sm(22.6,T,t));
 st.cx=.1*Math.sin(t*.35)+(t>2.5?hp.x*.2:0);
 st.fs=18/(18-st.cz);
 st.aw=sm(10.95,11.95,t)*(1-sm(20.9,21.6,t));
 st.gs=sm(17.55,17.85,t)*(1-sm(19.95,20.35,t));
 st.moon=E.io(sm(21.7,24.2,t));st.warm=sm(21.9,24.6,t);
 st.dead=t>=20.9;
 let sx=0,sy=0;for(const[a,amp,d,lv]of SHK.concat(SHKL)){const e=(lv?LT:t)-a;if(e>=0&&e<d){const k=amp*(1-e/d)**2*(RM?.3:1);sx+=Math.sin(e*55+a*3)*k;sy+=Math.cos(e*47+a*7)*k*.8}}st.sh=[Math.round(sx),Math.round(sy)];
 let fl=0,fc='255,255,255';for(const[a,pk,d,c,lv]of FLS.concat(FLSL)){const e=(lv?LT:t)-a;if(e>=0&&e<d){const v=pk*(1-e/d)**2;if(v>fl){fl=v;fc=c}}}st.fl=fl;st.fc=fc;
 st.bs=F/(ZB-st.cz)/42;const bz=ZB-st.cz;st.bx=W/2+(0-st.cx)*F/bz;st.by=Y0+HC*F/bz;
 return st}
const proj=(st,x,y,z)=>{const zz=z-st.cz,s=F/zz;return[W/2+(x-st.cx)*s,Y0+(HC-y)*s,s]};
const bossPt=(st,p)=>[st.bx+p[0]*st.bs,st.by+p[1]*st.bs];

/* ---------- 그리기 ---------- */
let cv=null,dctx=null;
const SC=mk(W,H),g=SC.x;
const BW=420,BH=340,RX=210,RY=326,BC=mk(BW,BH),HCV=mk(64,72),TMP=mk(64,72);
let CRK=0,GCRK=0;
function put(cx,sp,x,y,a=0,sx=1,sy=1){cx.save();cx.translate(Math.round(x),Math.round(y));if(a)cx.rotate(a);if(sx!==1||sy!==1)cx.scale(sx,sy);cx.drawImage(sp.c,-sp.px,-sp.py);if(sp.cr){if(CRK>0)cx.drawImage(sp.cr[CRK-1],-sp.px,-sp.py);if(GCRK>0)cx.drawImage(sp.cg[GCRK-1],-sp.px,-sp.py)}cx.restore()}
function ik(S,Tg,l1,l2,side){let dx=Tg[0]-S[0],dy=Tg[1]-S[1],d=Math.hypot(dx,dy);const md=l1+l2-.01;if(d>md){dx*=md/d;dy*=md/d;d=md}if(d<1e-3)d=1e-3;
 const th=Math.atan2(dy,dx),al=Math.acos(clamp((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1));
 const e1=[S[0]+Math.cos(th+al)*l1,S[1]+Math.sin(th+al)*l1],e2=[S[0]+Math.cos(th-al)*l1,S[1]+Math.sin(th-al)*l1];
 const El=(side<0?e1[0]<e2[0]:e1[0]>e2[0])?e1:e2,Hd=[S[0]+dx,S[1]+dy];
 return{E:El,H:Hd,a1:Math.atan2(El[1]-S[1],El[0]-S[0])-PI/2,a2:Math.atan2(Hd[1]-El[1],Hd[0]-El[0])-PI/2}}
function rig(p){const L=p.lean,tS=1-.14*p.bow,W0=[p.px,p.py-2],at=v=>add(W0,rot(v,L));
 const SA=at([-29,-50*tS]),SB=at([29,-50*tS]),NK=at([0,-57*tS]),HD=[NK[0]+p.hx,NK[1]+p.hy+9*p.bow];
 const A=ik(SA,p.A,28,30,-1),B=ik(SB,p.B,28,30,1);const tip=add(A.H,rot([0,115*p.ss],p.sw));
 return{L,tS,W0,SA,SB,NK,HD,HA:p.ha+L*.6,hS:1-.08*Math.max(0,p.bow),A,B,core:at([0,-32*tS]),tip}}
function capeDraw(cx,P0,p,t){const sp=SP.cape,c=sp.c,w=sp.w,h=sp.h,b=p.cape,st=LITE?2:1;
 for(let r=0;r<h;r+=st){const k=r/h,off=Math.sin(t*1.7+r*.05)*k*(3+4*Math.max(0,b))+Math.sin(t*2.9+r*.13)*k*1.3,sx=1.04+(.1+.2*b)*k,y=P0[1]+r-(b>0?b*k*k*16:0);if(y>2)break;
  cx.drawImage(c,0,r,w,st,Math.round(P0[0]-sp.px*sx+off),Math.round(y),Math.round(w*sx),st)}}
function bossDraw(p,t,o){const cx=BC.x;cx.setTransform(1,0,0,1,0,0);cx.clearRect(0,0,BW,BH);cx.translate(RX+(o.trem||0),RY);
 CRK=o.crk|0;GCRK=o.gcrk|0;const r=rig(p);
 // 각성 날개: 칼날 6쌍이 안쪽부터 차례로 펼쳐짐
 const wg=o.wg||0;if(wg>0)for(let i=5;i>=0;i--){const e=E.back(clamp((wg*1.7-i*.13)/.5));if(e<=0)continue;cx.globalAlpha=Math.min(1,e*2);
  for(const s of[-1,1]){const b=add(r.NK,rot([s*(6+i*2),12+i*3],r.L));put(cx,SP.wing,b[0],b[1],r.L+s*(lerp(.06,.16+i*.27,e)+Math.sin(t*1.6+i*.7)*.03*e),s,(1.4-i*.1)*lerp(.5,1,e))}}
 cx.globalAlpha=1;
 capeDraw(cx,[r.NK[0],r.NK[1]+2],p,t);
 for(const k of[-1,1]){const hip=[p.px+k*19,p.py+4],f=k<0?p.fA:p.fB,q=ik(hip,[f[0]+k*17,f[1]],30,38,k);put(cx,SP.thigh,hip[0],hip[1],q.a1,1.2,1);put(cx,SP.shin,q.E[0],q.E[1],q.a2,1.2,1)}
 put(cx,SP.tas,r.W0[0],r.W0[1],r.L*.6,1.13,1);put(cx,SP.torso,r.W0[0],r.W0[1],r.L,1.32,r.tS);
 const sword=()=>{const H=r.A.H,cl=p.clip<300;if(cl){cx.save();cx.beginPath();cx.rect(-RX,-RY,BW,RY+p.clip);cx.clip()}
  if(o.ghosts&&!LITE)for(const gh of o.ghosts){cx.globalAlpha=gh.a;cx.save();cx.translate(Math.round(gh.H[0]),Math.round(gh.H[1]));cx.rotate(gh.sw);cx.scale(1,gh.ss);cx.drawImage(SP.swordRed,-SP.sword.px,-SP.sword.py);cx.restore()}cx.globalAlpha=1;
  put(cx,SP.sword,H[0],H[1],p.sw,1,p.ss);const rg=.2+.8*(o.aw||0);cx.globalCompositeOperation='lighter';cx.globalAlpha=rg;put(cx,SP.rune,H[0],H[1],p.sw,1,p.ss);cx.globalAlpha=1;cx.globalCompositeOperation='source-over';if(cl)cx.restore()};
 if(p.back>.5)sword();
 for(const[S,q]of[[r.SA,r.A],[r.SB,r.B]]){put(cx,SP.uarm,S[0],S[1],q.a1);put(cx,SP.farm,q.E[0],q.E[1],q.a2)}
 put(cx,SP.pauR,r.SB[0],r.SB[1],r.L+r.B.a1*.16);put(cx,SP.pauL,r.SA[0],r.SA[1],r.L+r.A.a1*.16);
 put(cx,SP.collar,r.NK[0],r.NK[1]+4,r.L);
 const hp=(v)=>add(r.HD,rot([v[0],v[1]*r.hS],r.HA));
 let q=hp([-13,-27]);put(cx,SP.hornL,q[0],q[1],r.HA);q=hp([13,-27]);put(cx,SP.hornR,q[0],q[1],r.HA);
 put(cx,SP.helm,r.HD[0],r.HD[1],r.HA,1,r.hS);
 if(!o.noCrown){q=hp([0,-36]);put(cx,SP.crown,q[0],q[1],r.HA)}
 if(p.back<=.5){sword();put(cx,SP.farm,r.A.E[0],r.A.E[1],r.A.a2)}
 cx.setTransform(1,0,0,1,0,0);
 if(o.aw>0){cx.globalCompositeOperation='source-atop';const gr=cx.createLinearGradient(0,RY-60,0,RY-220);gr.addColorStop(0,`rgba(255,40,30,${.17*o.aw})`);gr.addColorStop(1,'rgba(255,40,30,0)');cx.fillStyle=gr;cx.fillRect(0,0,BW,BH);cx.globalCompositeOperation='source-over'}
 if(o.gold>0){cx.globalCompositeOperation='source-atop';cx.fillStyle=`rgba(255,214,110,${o.gold})`;cx.fillRect(0,0,BW,BH);cx.globalCompositeOperation='source-over'}
 if(o.flash>0){cx.globalCompositeOperation='source-atop';cx.fillStyle=`rgba(255,248,240,${o.flash})`;cx.fillRect(0,0,BW,BH);cx.globalCompositeOperation='source-over'}
 CRK=GCRK=0;r.eyes=[hp([-6,-25]),hp([6,-25])];return r}
function heroDraw(p,t){const x=HCV.x;x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,64,72);x.translate(32,66);
 if(p.rot){x.translate(0,-16);x.rotate(p.rot);x.translate(0,16)}
 const cr=p.cr,run=p.run,ph=t*13,lift=[Math.max(0,Math.sin(ph))*run,Math.max(0,-Math.sin(ph))*run],bob=-Math.abs(Math.sin(ph))*1.3*run+cr*3.2;
 const hip=-12+bob,shY=hip-10.5,aR=p.aR-.35*Math.sin(ph)*run,aL=p.aL+.5*Math.sin(ph)*run,SR=[5.2+p.lean*3,shY],SL=[-5.2+p.lean*3,shY];
 const HR=[SR[0]-Math.sin(aR)*8.6,SR[1]+Math.cos(aR)*8.6];
 put(x,p.gold>.5?SP.hswordG:SP.hsword,HR[0],HR[1],aR+p.sr,1,p.ss);
 put(x,SP.hleg,-2.6,hip,-.08-cr*.35,1,1-.45*lift[0]-cr*.22);put(x,SP.hleg,2.6,hip,.08+cr*.35,1,1-.45*lift[1]-cr*.22);
 const b=SP.hbody,amp=p.cape;for(let r=0;r<b.h;r++){const k=r/b.h,off=Math.round(Math.sin(t*12+r*.5)*k*amp*1.6+Math.sin(t*5)*k*amp*.6),sx=1+.18*amp*k;x.drawImage(b.c,0,r,b.w,1,Math.round(p.lean*3-b.px*sx+off),Math.round(shY-1+r),Math.round(b.w*sx),1)}
 put(x,SP.harm,SL[0],SL[1],aL);put(x,SP.harm,SR[0],SR[1],aR);
 put(x,SP.hhead,p.lean*4,shY+.5,p.lean*.5);
 return{HR,tip:[HR[0]-Math.sin(aR+p.sr)*22*p.ss,HR[1]+Math.cos(aR+p.sr)*22*p.ss]}}
function heroScr(st,p){const[sx,sy,s]=proj(st,p.x,p.y,p.z);return{sx,sy,s,hs:s/61.8,gy:Y0+HC*s}}
function heroBlit(st,p,alpha=1,tc=null){if(SKIN){const sr=skinBlit(st,p,alpha,tc);if(sr)return sr}const hr=heroDraw(p,p.t),q=heroScr(st,p),src=tc?(TMP.x.clearRect(0,0,64,72),TMP.x.globalCompositeOperation='source-over',TMP.x.drawImage(HCV,0,0),TMP.x.globalCompositeOperation='source-atop',TMP.x.fillStyle=tc,TMP.x.fillRect(0,0,64,72),TMP.x.globalCompositeOperation='source-over',TMP):HCV;
 g.globalAlpha=alpha;g.drawImage(src,Math.round(q.sx-32*q.hs),Math.round(q.sy-66*q.hs),Math.round(64*q.hs),Math.round(72*q.hs));g.globalAlpha=1;
 const m=(v)=>[q.sx+v[0]*q.hs,q.sy+v[1]*q.hs];return{q,hand:m(hr.HR),tip:m(hr.tip),chest:m([0,-22])}}

function glow(x,y,r,col,a){if(a<=0||r<=0)return;const gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,`rgba(${col},${a})`);gr.addColorStop(1,`rgba(${col},0)`);g.fillStyle=gr;g.fillRect(x-r,y-r,r*2,r*2)}
function floorPoly(st,cx,cz,r,n=28){g.beginPath();for(let i=0;i<=n;i++){const a=i/n*TAU,q=proj(st,cx+Math.cos(a)*r,0,cz+Math.sin(a)*r*.9);i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1])}}

const FH=H-Y0,FIMG=new ImageData(W,FH);
function drawFloor(st){const d=FIMG.data,cz=st.cz,cxw=st.cx,aw=st.aw,warm=st.warm,step=LITE?2:1,t=st.t;
 const fogC=[lerp(40,120,warm),lerp(28,92,warm),lerp(84,86,warm)];
 const Ls=st.lights;
 for(let yy=1;yy<=FH;yy+=step){const z=HC*F/yy,wz=z+cz,fog=clamp(1-Math.exp(-z*.075))*.93,inv=z/F,gro=clamp(1.25-z/10),refY=Math.exp(-yy/70),gw=.035+z*.004;
  for(let x=0;x<W;x++){const wx=(x-240)*inv+cxw,ax=Math.abs(wx);
   const u=wx*.8+.5,v=wz*.8,tx=Math.floor(u),tz=Math.floor(v),fx=u-tx,fz=v-tz,hv=h2(tx,tz);
   let base=.72+hv*.36;if(fx<gw||fz<gw*1.6)base*=lerp(1,.42,gro);
   if(hv>.8){const c=Math.abs(fx-fz*(hv*3-1.9)-.3);if(c<.02+z*.002)base*=.5}
   base*=.9+.18*h2((wx*9)|0,(wz*9)|0)*gro;
   let r=30*base,gg=25*base,b=54*base;
   if(ax<.82&&wz<ZB-.15&&wz>-14){if(vn(wx*2.3,wz*2.3,5)<.7){const sh=.85+hv*.2;if(ax>.66){const s2=((wz*3)|0)%2===0;r=(s2?112:86)*sh;gg=(s2?76:56)*sh;b=(s2?34:26)*sh}else{const pt=Math.abs(((wz*1.4+ax*1.4)%1+1)%1-.5)<.05;r=(pt?96:64)*sh;gg=(pt?24:11)*sh;b=(pt?34:26)*sh}}}
   let lr=0,lg=0,lb=0;for(const L of Ls){const dx=wx-L.x,dz=wz-L.z,q=L.k/(1+(dx*dx+dz*dz)*L.f);lr+=L.r*q;lg+=L.g*q;lb+=L.b*q}
   const ex=(x-240)/(12+yy*.9),rf=Math.exp(-ex*ex)*refY*(.45+.9*warm);
   r=r*(1+lr*.006)+lr*.22+rf*lerp(150,255,warm);gg=gg*(1+lg*.006)+lg*.22+rf*lerp(120,226,warm);b=b*(1+lb*.006)+lb*.22+rf*lerp(230,170,warm);
   if(warm>0){r+=warm*22;gg+=warm*14;b-=warm*6}
   r=lerp(r,fogC[0],fog);gg=lerp(gg,fogC[1],fog);b=lerp(b,fogC[2],fog);
   const dq=bay(x,yy)*7;r=((r+dq)/6|0)*6;gg=((gg+dq)/6|0)*6;b=((b+dq)/6|0)*6;
   let j=((yy-1)*W+x)*4;d[j]=r;d[j+1]=gg;d[j+2]=b;d[j+3]=255;if(step===2&&yy<FH){j+=W*4;d[j]=r;d[j+1]=gg;d[j+2]=b;d[j+3]=255}}}
 g.putImageData(FIMG,0,Y0+1)}

function drawEclipse(st){const t=st.t,fs=st.fs,ex=W/2-st.cx*2,ey=Y0-(Y0-50)*fs,R=52*fs,aw=st.aw,warm=st.warm,mo=st.moon;st.ecl=[ex,ey,R];
 g.globalCompositeOperation='lighter';
 const c1=warm>0?`255,${Math.round(lerp(200,236,warm))},${Math.round(lerp(140,190,warm))}`:'255,200,140',c2=aw>0?`${Math.round(lerp(170,255,aw))},${Math.round(lerp(80,30,aw))},${Math.round(lerp(255,60,aw))}`:'170,80,255';
 glow(ex,ey,R*3.8,c2,.22+aw*.08-warm*.1);glow(ex,ey,R*2.2,c1,.38+warm*.5);
 if(warm>0)glow(ex,ey,R*6,'255,226,170',.35*warm);
 const nR=LITE?14:26;for(let i=0;i<nR;i++){const a=i/nR*TAU+Math.sin(t*.13+i)*.05+t*.015,len=R*(.3+.55*hash(i*7+1)+.15*Math.sin(t*.7+i*1.3))*(1+warm*.6),w=.06+.05*hash(i*3);
  g.fillStyle=aw>.3?`rgba(255,${Math.round(150-aw*80)},${Math.round(120-aw*60)},${.16+.1*hash(i)})`:`rgba(255,226,180,${.16+.12*hash(i)})`;g.beginPath();g.moveTo(ex+Math.cos(a-w)*R,ey+Math.sin(a-w)*R);g.lineTo(ex+Math.cos(a)*(R+len),ey+Math.sin(a)*(R+len));g.lineTo(ex+Math.cos(a+w)*R,ey+Math.sin(a+w)*R);g.fill()}
 g.lineWidth=2;g.strokeStyle=aw>.3?`rgba(255,${Math.round(220-aw*120)},${Math.round(190-aw*120)},.95)`:'rgba(255,244,214,.95)';g.beginPath();g.arc(ex,ey,R+1,0,TAU);g.stroke();
 g.lineWidth=2;g.strokeStyle=aw>.3?'rgba(255,70,40,.55)':'rgba(255,170,90,.5)';g.beginPath();g.arc(ex,ey,R+3.5,0,TAU);g.stroke();
 g.globalCompositeOperation='source-over';
 if(mo>0||warm>0){g.fillStyle='#fffaf0';g.beginPath();g.arc(ex,ey,R*.99,0,TAU);g.fill()}
 if(mo<1){const mx=ex+mo*R*2.3,my=ey+mo*R*.7;g.globalAlpha=1-sm(.7,1,mo);g.fillStyle='#06040c';g.beginPath();g.arc(mx,my,R,0,TAU);g.fill();g.lineWidth=1;g.strokeStyle='#1c1432';g.beginPath();g.arc(mx,my,R-2,0,TAU);g.stroke();g.globalAlpha=1;
  const dr=sm(21.6,21.95,t)*(1-sm(22.2,22.9,t));if(dr>0){const px=ex-R*.82,py=ey-R*.58;g.globalCompositeOperation='lighter';glow(px,py,R*1.4,'255,250,230',.75*dr);g.fillStyle=`rgba(255,255,255,${dr})`;g.fillRect(px-R*.9*dr,py,R*1.8*dr,1);g.fillRect(px,py-R*.6*dr,1,R*1.2*dr);g.globalCompositeOperation='source-over'}}}
function drawFar(st){const fs=st.fs,[ex,ey]=st.ecl;g.drawImage(FAR.c,Math.round(ex-450*fs),Math.round(ey-74*fs),Math.round(900*fs),Math.round(240*fs));
 const gr=g.createLinearGradient(0,Y0-80,0,Y0+2);gr.addColorStop(0,'rgba(50,34,100,0)');gr.addColorStop(1,`rgba(${Math.round(lerp(56,140,st.warm))},${Math.round(lerp(40,104,st.warm))},${Math.round(lerp(110,96,st.warm))},.85)`);g.fillStyle=gr;g.fillRect(0,Y0-80,W,82)}
function drawRays(st){if(LITE)return;const[ex,ey]=st.ecl,t=st.t,w=st.warm;g.globalCompositeOperation='lighter';
 for(let i=0;i<7;i++){const a=PI/2+(i-3)*.2+Math.sin(t*.2+i)*.04,wd=.035+hash(i*5)*.03,len=330;const al=(.04+.03*hash(i))*(1-w)+w*(.1+.06*hash(i));
  g.fillStyle=w>.1?`rgba(255,224,160,${al})`:`rgba(190,160,255,${al})`;g.beginPath();g.moveTo(ex,ey);g.lineTo(ex+Math.cos(a-wd)*len,ey+Math.sin(a-wd)*len);g.lineTo(ex+Math.cos(a+wd)*len,ey+Math.sin(a+wd)*len);g.fill()}
 g.globalCompositeOperation='source-over'}
function drawFog(st,y,h,a,sp){if(a<=0)return;const off=((st.t*sp+st.cx*40)%256+256)%256;g.globalAlpha=a;for(let x=-off;x<W;x+=256)g.drawImage(FOG,Math.round(x),y,256,h);g.globalAlpha=1}
function pillarObjs(){const o=[];for(let k=0;k<10;k++){const z=-9+k*2.35;for(const s of[-1,1]){o.push({k:'p',x:s*3.4,z,v:(k*2+(s>0?1:0))%6,s,ban:k%2===0});o.push({k:'p',x:s*5.7,z:z+1.15,v:(k+3+(s>0?1:0))%6,s})}}
 for(const z of[-5.6,-1.1,3.1,7.2])for(const s of[-1,1])o.push({k:'b',x:s*2.3,z,s});return o}
const OBJS=pillarObjs();
function drawPillar(st,o){const zz=o.z-st.cz;if(zz<.42)return;const s=F/zz,sx=W/2+(o.x-st.cx)*s,base=Y0+HC*s,sp=PIL[o.v],sc=.62*s/26,ww=26*sc,hh=320*sc;
 if(sx+ww<0||sx-ww>W)return;const X=Math.round(sx-ww/2),Y=Math.round(base-hh),Wd=Math.max(1,Math.round(ww)),Hd=Math.round(hh);
 g.drawImage(sp.c,X,Y,Wd,Hd);const fog=clamp(1-Math.exp(-zz*.075))*.9;if(fog>.02){g.globalAlpha=fog;g.drawImage(sp.fog,X,Y,Wd,Hd);g.globalAlpha=1}
 if(o.ban){const bw=20*sc*1.1,bh=76*sc*1.1,bx=sx-o.s*ww*.05-bw/2,by=Y0+(HC-6.4)*s;const sw=Math.sin(st.t*1.3+o.z)*.04;g.save();g.translate(Math.round(bx+bw/2),Math.round(by));g.transform(1,0,sw,1,0,0);g.drawImage(BAN.c,Math.round(-bw/2),0,Math.round(bw),Math.round(bh));if(fog>.02){g.globalAlpha=fog*.9;g.fillStyle='#2a2050';g.globalCompositeOperation='source-atop';g.globalCompositeOperation='source-over'}g.restore();g.globalAlpha=1}}
function drawBrazier(st,o){const zz=o.z-st.cz;if(zz<.5)return;const s=F/zz,sx=W/2+(o.x-st.cx)*s,base=Y0+HC*s,sc=s/42*1.25;if(sx<-40||sx>W+40)return;
 g.drawImage(BRZ.c,Math.round(sx-8*sc),Math.round(base-42*sc),Math.max(1,Math.round(16*sc)),Math.round(42*sc));
 const fy=base-40*sc,t=st.t,fl=1+.12*Math.sin(t*9+o.z)+.08*Math.sin(t*23+o.x);g.globalCompositeOperation='lighter';
 glow(sx,fy-6*sc,26*sc*fl,st.warm>.5?'255,190,110':'170,90,255',.28);
 const n=LITE?5:10;for(let i=0;i<n;i++){const ph=(t*1.7+hash(i*13+(o.z*7|0)))%1,yy=fy-ph*22*sc,xx=sx+Math.sin(t*7+i*2.1+o.z)*2.2*sc*(1-ph),rr=Math.max(1,(1-ph)*4.4*sc);
  g.fillStyle=ph<.22?'#fbefff':ph<.5?'#c890ff':'#6d2fd6';g.globalAlpha=(1-ph)*.9;g.fillRect(Math.round(xx-rr/2),Math.round(yy-rr/2),Math.round(rr),Math.round(rr))}
 g.globalAlpha=1;g.globalCompositeOperation='source-over'}
function drawThrone(st){const z=ZB+1.6,zz=z-st.cz,s=F/zz,sc=s/42,sx=W/2-st.cx*s,base=Y0+(HC-.36)*s;
 // 단상 계단
 for(let k=0;k<3;k++){const w=2.9-k*.45,z0=ZB+.35+k*.4,z1=ZB+3.2,y0=k*.12,y1=(k+1)*.12;const a=proj(st,-w,y0,z0),b=proj(st,w,y0,z0),c=proj(st,w,y1,z0),d=proj(st,-w,y1,z0),e=proj(st,w,y1,z1),f=proj(st,-w,y1,z1);
  g.fillStyle='#120d24';g.beginPath();g.moveTo(a[0],a[1]);g.lineTo(b[0],b[1]);g.lineTo(c[0],c[1]);g.lineTo(d[0],d[1]);g.fill();
  g.fillStyle=k===2?'#2a2048':'#211a3c';g.beginPath();g.moveTo(d[0],d[1]);g.lineTo(c[0],c[1]);g.lineTo(e[0],e[1]);g.lineTo(f[0],f[1]);g.fill();
  g.fillStyle='rgba(214,170,90,.55)';g.fillRect(Math.round(d[0]),Math.round(d[1]),Math.round(c[0]-d[0]),1)}
 g.drawImage(SP.throne.c,Math.round(sx-115*sc),Math.round(base-218*sc),Math.round(230*sc),Math.round(220*sc));
 const fog=clamp(1-Math.exp(-zz*.075))*.6;g.globalAlpha=fog;g.fillStyle='rgba(42,32,80,.5)';g.globalAlpha=1;
 g.globalCompositeOperation='lighter';glow(sx,base-194*sc,9*sc,'255,60,60',.4+.4*st.aw);g.globalCompositeOperation='source-over'}

// 파편(보스 붕괴)
let SNAP=null,SNAPG=null,SHARDS=[],SNAPR=null;
function makeSnap(){if(SNAP)return;const p=bossPose(20.88),r=bossDraw(p,20.88,{aw:0,wg:1,gcrk:5,noCrown:1,gold:.25});SNAPR=r;SNAP=mk(BW,BH);SNAP.x.drawImage(BC,0,0);SNAPG=tint(SNAP,'#ffd66a');
 const d=SNAP.x.getImageData(0,0,BW,BH).data,cs=LITE?12:8;SHARDS=[];
 for(let y=0;y<BH;y+=cs)for(let x=0;x<BW;x+=cs){let n=0;for(let yy=y;yy<Math.min(BH,y+cs);yy+=2)for(let xx=x;xx<Math.min(BW,x+cs);xx+=2)if(d[(yy*BW+xx)*4+3])n++;if(n<3)continue;
  const i=SHARDS.length,c=[x+cs/2-RX,y+cs/2-RY],dx=c[0]-r.core[0],dy=c[1]-r.core[1],dl=Math.hypot(dx,dy)||1,sp=50+150*hash(i*3+1)+70*(1-Math.min(1,dl/220));
  SHARDS.push({sx:x,sy:y,cs,c,vx:dx/dl*sp*(.7+hash(i)*.6),vy:dy/dl*sp*.6-40-110*hash(i*5+2),av:(hash(i*7)-.5)*14,fy:-2+hash(i*11)*22,del:hash(i*13)*.12})}}
function drawShards(st,t){makeSnap();const dt0=t-20.9;if(dt0<0)return;const G=300,bs=st.bs;
 for(const s of SHARDS){const dt=dt0-s.del;if(dt<0){continue}const vy=s.vy,y0=s.c[1];const A=.5*G,B=vy,C=y0-s.fy;let tc=(-B+Math.sqrt(Math.max(0,B*B-4*A*C)))/(2*A);if(!(tc>0))tc=0;const te=Math.min(dt,tc);
  const x=s.c[0]+s.vx*te+(dt>tc?s.vx*.15*(1-Math.exp(-(dt-tc)*4)):0),y=dt>tc?s.fy:y0+vy*te+.5*G*te*te,ang=s.av*te;const a=clamp(1-(dt-1.1)/.9);if(a<=0)continue;
  const P=bossPt(st,[x,y]),sz=s.cs*bs;g.save();g.translate(Math.round(P[0]),Math.round(P[1]));g.rotate(ang);g.globalAlpha=a;g.drawImage(SNAP,s.sx,s.sy,s.cs,s.cs,-sz/2,-sz/2,sz,sz);
  const ga=clamp(1-dt*1.4)*a;if(ga>0){g.globalAlpha=ga;g.drawImage(SNAPG,s.sx,s.sy,s.cs,s.cs,-sz/2,-sz/2,sz,sz)}g.restore()}
 g.globalAlpha=1}
function crownPos(t){const r=SNAPR,c0=add(r.HD,rot([0,-36*r.hS],r.HA)),dt=t-20.9,G=320,vx=46,vy=-170,fy=16;
 const A=.5*G,tc=(-vy+Math.sqrt(vy*vy-4*A*(c0[1]-fy)))/(2*A);
 if(dt<tc)return{x:c0[0]+vx*dt,y:c0[1]+vy*dt+.5*G*dt*dt,a:-dt*7};
 const d2=dt-tc,bx=c0[0]+vx*tc,bt=.34;if(d2<bt){const k=d2/bt;return{x:bx+vx*.25*d2,y:fy-4*12*k*(1-k)*1,a:-tc*7+(d2/bt)*(.35+tc*7- (Math.round(tc*7/TAU)*TAU))}}
 return{x:bx+vx*.25*bt,y:fy,a:.35}}

/* ---------- 효과 ---------- */
function slashArc(cx,cy,r,a0,a1,head,tail,w,col,core){if(head<=tail)return;const n=18;g.beginPath();
 for(let i=0;i<=n;i++){const k=i/n,a=lerp(a0,a1,lerp(tail,head,k)),rr=r;g.lineTo(cx+Math.cos(a)*rr,cy+Math.sin(a)*rr)}
 for(let i=n;i>=0;i--){const k=i/n,a=lerp(a0,a1,lerp(tail,head,k)),th=w*Math.pow(Math.sin(PI*clamp(k*.92+.04)),.7)*(.3+.7*k);g.lineTo(cx+Math.cos(a)*(r-th),cy+Math.sin(a)*(r-th))}
 g.closePath();g.fillStyle=col;g.fill();if(core){g.strokeStyle=core;g.lineWidth=1;g.beginPath();for(let i=0;i<=n;i++){const k=i/n,a=lerp(a0,a1,lerp(tail,head,k));g.lineTo(cx+Math.cos(a)*r,cy+Math.sin(a)*r)}g.stroke()}}
function sparks(x,y,dt,n,seed,col,spd,life){if(dt<0||dt>life)return;const k=dt/life;for(let i=0;i<n;i++){const a=hash(seed*31+i)*TAU,v=spd*(.4+.6*hash(seed*17+i*3)),dd=v*(1-Math.exp(-dt*5))/5,px=x+Math.cos(a)*dd,py=y+Math.sin(a)*dd+dt*dt*60,L=Math.max(1,3*(1-k));
 g.strokeStyle=col;g.globalAlpha=1-k;g.lineWidth=1;g.beginPath();g.moveTo(px,py);g.lineTo(px-Math.cos(a)*L*2,py-Math.sin(a)*L*2);g.stroke()}g.globalAlpha=1}
function ring(st,cx,cz,dt,dur,maxR,col,w=2){if(dt<0||dt>dur)return;const k=dt/dur;g.strokeStyle=`rgba(${col},${(1-k)*.8})`;g.lineWidth=w;floorPoly(st,cx,cz,maxR*E.o3(k));g.stroke()}
function debris(st,x0,y0,dt,n,seed,scale){if(dt<0||dt>1.4)return;for(let i=0;i<n;i++){const a=-PI*(.15+.7*hash(seed+i*3)),v=(60+90*hash(seed+i*7))*scale,vx=Math.cos(a)*v*(hash(seed+i)<.5?-1:1),vy=Math.sin(a)*v,G=380*scale,tl=-2*vy/G,te=Math.min(dt,tl),x=x0+vx*te,y=y0+vy*te+.5*G*te*te;
 const al=clamp(1.4-dt);g.globalAlpha=al;const s=Math.max(1,Math.round((2+hash(seed+i*5)*2)*scale));g.fillStyle='#2a2140';g.fillRect(Math.round(x),Math.round(y),s,s);g.fillStyle='#8a7ab8';g.fillRect(Math.round(x),Math.round(y),s,1)}g.globalAlpha=1}
function dust(x,y,dt,n,seed,sc,col='150,130,200'){if(dt<0||dt>1)return;for(let i=0;i<n;i++){const a=hash(seed+i)*PI+PI,dd=(10+22*hash(seed+i*3))*sc*E.o3(dt),r=(3+5*dt)*sc;glow(x+Math.cos(a)*dd*1.6,y+Math.sin(a)*dd*.35,r,col,.25*(1-dt))}}
function embers(st,t){const n=LITE?22:64,pt=t<17.6?t:t<20.2?17.6+(t-17.6)*.18:17.6+2.6*.18+(t-20.2),aw=st.aw,warm=st.warm,gs=st.gs;g.globalCompositeOperation='lighter';
 for(let i=0;i<n;i++){const sp=10+hash(i+99)*24,x=((hash(i)*W+Math.sin(pt*.5+i)*14+pt*6)%W+W)%W,y=H-((pt*sp+hash(i+7)*H*1.4)%(H*1.4)),fl=.5+.5*Math.sin(pt*8+i*3);if(y<0)continue;
  const big=hash(i*3)>.8;g.globalAlpha=.35+.55*fl;g.fillStyle=warm>.4?(i%3?'#ffe2a0':'#fff6e0'):aw>.4?(i%2?'#ff4a32':'#ffb070'):(i%3?'#ff9a4a':'#c98bff');if(gs>.5)g.fillStyle='#d8d0c8';g.fillRect(Math.round(x),Math.round(y),big?2:1,big?2:1)}
 g.globalAlpha=1;g.globalCompositeOperation='source-over'}

/* ---------- 한 장면 그리기 ---------- */
let LAST={};
function render(t){
 TEX=t;const st=state(t);const hp=st.hero;
 g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';
 g.drawImage(SKY,0,0);
 if(!LITE){g.fillStyle='#fff';for(let i=0;i<14;i++){const a=.5+.5*Math.sin(t*(1+hash(i))*2+i*4);g.globalAlpha=a*.8;g.fillRect((hash(i*9)*W)|0,(hash(i*5)*Y0*.8)|0,1,1)}g.globalAlpha=1}
 drawEclipse(st);drawFar(st);drawRays(st);if(!LITE)drawFog(st,Y0-44,52,.28*(1-st.warm*.6),4);
 // 바닥 빛
 const bp=bossPose(t);const coreK=(bp.core||1)*(st.dead?0:1);
 st.lights=[];for(const o of OBJS)if(o.k==='b'&&o.z-st.cz>.3)st.lights.push({x:o.x,z:o.z,r:150,g:70,b:255,k:1.1*(1-st.warm*.4),f:1.5});
 st.lights.push({x:0,z:ZB-.5,r:255,g:30,b:30,k:(.25+st.aw*1.1)*coreK,f:.5});
 for(const h of HITS){const d=LT-h.t;if(d>=0&&d<.35){const k=(1-d/.35)*(h.c===2?2.4:h.c?1.4:.7);st.lights.push({x:.05,z:3.6,r:h.c===2?255:150,g:h.c===2?210:220,b:h.c===2?120:255,k,f:1.2})}}
 if(t>17.6&&t<20.5)st.lights.push({x:hp.x,z:hp.z,r:255,g:200,b:90,k:1.3*sm(17.6,18.4,t)*(1-sm(19.9,20.5,t)),f:1.4});
 if(t>20.2&&t<22.5)st.lights.push({x:0,z:ZB,r:255,g:210,b:110,k:2.6*sm(20.2,20.9,t)*(1-sm(21,22.5,t)),f:.35});
 drawFloor(st);
 // 바닥 장식(그림자·예고·균열)
 const bsc=proj(st,0,0,ZB);
 if(!st.dead){g.fillStyle='rgba(4,2,10,.55)';g.beginPath();g.ellipse(bsc[0],bsc[1]-2,70*st.bs,12*st.bs,0,0,TAU);g.fill()}
 drawThrone(st);
 g.globalCompositeOperation='lighter';
 // 공격 예고 원
 const tel=(a,b,x,z,r)=>{if(t<a||t>b)return;const k=(t-a)/(b-a);g.fillStyle=`rgba(255,40,40,${.12+.18*k})`;floorPoly(st,x,z,r*(.6+.4*k));g.fill();g.strokeStyle=`rgba(255,90,70,${.5+.4*k})`;g.lineWidth=1;floorPoly(st,x,z,r);g.stroke()};
 tel(6.3,7.12,-.1,2.85,.75);tel(8.85,9.43,0,3.1,1.6);tel(12.5,13.1,-.7,3,.7);tel(13.3,13.56,.7,3,.7);for(const[x,z]of ERUPT)tel(15.45,15.86,x,z,.42);
 // 균열
 const fiss=(t0,x0,z0,n,len,seed,dur,col)=>{const dt=t-t0;if(dt<0||dt>dur)return;const a=(1-dt/dur);g.strokeStyle=`rgba(${col},${.85*a})`;g.lineWidth=1;for(let i=0;i<n;i++){let ang=hash(seed+i)*TAU,x=x0,z=z0;g.beginPath();let q=proj(st,x,0,z);g.moveTo(q[0],q[1]);const L=len*Math.min(1,dt*6);for(let s=0;s<6;s++){ang+=(hash(seed+i*9+s)-.5)*.9;x+=Math.cos(ang)*L/6;z+=Math.sin(ang)*L/6*.8;q=proj(st,x,0,z);g.lineTo(q[0],q[1])}g.stroke()}};
 fiss(7.12,-.1,2.95,7,1.2,11,1.6,'255,120,60');fiss(15.7,0,3.6,9,1.6,31,2.2,'255,50,40');for(const[x,z]of ERUPT)fiss(15.86,x,z,4,.5,77+x*9|0,1.4,'255,80,50');
 ring(st,0,ZB-.2,t-4.4,.9,3.2,'210,170,255');ring(st,-.1,2.9,t-7.12,.6,1.6,'255,170,110');ring(st,0,ZB-.2,t-11.98,1,3.6,'255,60,50',3);ring(st,0,3.6,t-15.7,.5,1.4,'255,90,60');ring(st,0,ZB-.2,t-20.9,1.1,4,'255,220,140',3);
 g.globalCompositeOperation='source-over';
 // 깊이 정렬된 물체들
 const objs=[];for(const o of OBJS)objs.push(o);
 objs.push({k:'boss',z:ZB});objs.push({k:'hero',z:hp.z});if(t>=20.9)objs.push({k:'crown',z:ZB-.4});
 objs.sort((a,b)=>b.z-a.z);
 let BR=null,HR=null;
 for(const o of objs){
  if(o.k==='p')drawPillar(st,o);else if(o.k==='b')drawBrazier(st,o);
  else if(o.k==='boss'){if(!st.dead){
    let ghosts=null;const sv=Math.abs(bossPose(t-.03).sw-bp.sw)+Math.abs(bossPose(t-.03).ss-bp.ss);
    if(sv>.25){ghosts=[];for(let k=1;k<=4;k++){const q=bossPose(t-k*.025),r=rig(q);ghosts.push({H:r.A.H,sw:q.sw,ss:q.ss,a:.38/k})}}
    let flash=0;for(const h of HITS){const d=LT-h.t;if(d>=0&&d<.07&&h.c<2)flash=Math.max(flash,(h.c?.3:.2)*(1-d/.07))}
    const crk=Math.round(5*sm(10.85,11.9,t)),gc=Math.round(5*sm(19.15,20.85,t));const trem=t>20.15?Math.round(Math.sin(t*60)*1.2*sm(20.15,20.8,t)):0;
    BR=bossDraw(bp,t,{aw:st.aw,wg:sm(10.95,11.95,t),crk,gcrk:gc,flash,ghosts,trem,gold:.35*sm(20.2,20.85,t)});
    g.drawImage(BC,Math.round(st.bx-RX*st.bs),Math.round(st.by-RY*st.bs),Math.round(BW*st.bs),Math.round(BH*st.bs));
   }else drawShards(st,t)}
  else if(o.k==='crown'){makeSnap();const c=crownPos(t),P=bossPt(st,[c.x,c.y]),bs=st.bs;g.fillStyle='rgba(4,2,10,.5)';g.beginPath();g.ellipse(P[0],bossPt(st,[0,16])[1]+2,14*bs,3*bs,0,0,TAU);g.fill();g.save();g.translate(Math.round(P[0]),Math.round(P[1]));g.rotate(c.a);g.scale(bs,bs);g.drawImage(SP.crown.c,-24,-15);g.restore();
   if(t>23){const k=.5+.5*Math.sin((t-23)*2.2);g.globalCompositeOperation='lighter';glow(P[0]+6*bs,P[1]-6*bs,8*bs,'255,236,170',.5*k);g.globalCompositeOperation='source-over'}}
  else if(o.k==='hero'){if(st.gs<.02)HR=drawHeroAll(st,hp,LT)}
 }
 // 보스 빛(눈·코어)
 if(BR){g.globalCompositeOperation='lighter';const e=bp.eye*(1+.2*st.aw);
  if(e>0){for(const ep of BR.eyes){const P=bossPt(st,ep);glow(P[0],P[1],7*st.bs*(1+st.aw*.6),'255,40,30',.85*e);g.fillStyle=`rgba(255,${Math.round(230-st.aw*80)},200,${e})`;g.fillRect(Math.round(P[0]-1),Math.round(P[1]),2,1)}
   if(st.aw>.2&&!LITE){for(let k=1;k<=5;k++){const q=bossPose(t-k*.035),r=rig(q);for(const v of[[-6,-25],[6,-25]]){const P=bossPt(st,add(r.HD,rot([v[0],v[1]*r.hS],r.HA)));g.fillStyle=`rgba(255,40,30,${.35*st.aw*(1-k/6)})`;g.fillRect(Math.round(P[0]-1),Math.round(P[1]),2,1)}}}}
  const C=bossPt(st,BR.core),pul=.8+.2*Math.sin(t*5);const ck=Math.min(2.6,bp.core);
  glow(C[0],C[1],(10+ck*7)*st.bs*pul,'255,50,40',.55+.1*ck);g.fillStyle='#ffd8c0';g.fillRect(Math.round(C[0]-1),Math.round(C[1]-1),2,2);g.fillStyle='#ff3a2a';g.fillRect(Math.round(C[0]-3*st.bs),Math.round(C[1]),Math.round(6*st.bs),1);g.fillRect(Math.round(C[0]),Math.round(C[1]-3*st.bs),1,Math.round(6*st.bs));
  if(st.aw>0){glow(C[0],C[1]+10,90*st.bs,'255,30,30',.18*st.aw);}
  if(t>20.15){const k=sm(20.15,20.85,t);for(let i=0;i<9;i++){const a=hash(i*7)*TAU+t*.4,L=(60+80*hash(i))*k*st.bs;g.fillStyle=`rgba(255,226,150,${.3*k})`;g.beginPath();g.moveTo(C[0],C[1]);g.lineTo(C[0]+Math.cos(a-.05)*L,C[1]+Math.sin(a-.05)*L);g.lineTo(C[0]+Math.cos(a+.05)*L,C[1]+Math.sin(a+.05)*L);g.fill()}glow(C[0],C[1],60*k*st.bs,'255,220,140',.5*k)}
  g.globalCompositeOperation='source-over'}
 // 보스 검 궤적(붉은 부채꼴)
 if(!st.dead&&!LITE){const pts=[];for(let k=0;k<10;k++){const q=bossPose(t-k*.014),r=rig(q);pts.push([bossPt(st,r.A.H),bossPt(st,r.tip)])}
  let sp=0;for(let k=1;k<pts.length;k++)sp+=Math.hypot(pts[k][1][0]-pts[k-1][1][0],pts[k][1][1]-pts[k-1][1][1]);
  if(sp>60){g.globalCompositeOperation='lighter';for(let k=1;k<pts.length;k++){const a=(1-k/pts.length)*.55*clamp((sp-60)/80);g.fillStyle=st.aw>.3?`rgba(255,60,40,${a})`:`rgba(255,120,90,${a*.8})`;const[p0,q0]=pts[k-1],[p1,q1]=pts[k];g.beginPath();g.moveTo(lerp(p0[0],q0[0],.35),lerp(p0[1],q0[1],.35));g.lineTo(q0[0],q0[1]);g.lineTo(q1[0],q1[1]);g.lineTo(lerp(p1[0],q1[0],.35),lerp(p1[1],q1[1],.35));g.fill()}g.globalCompositeOperation='source-over'}}
 // 충격·파편
 const bf=bossPt(st,[0,0]);
 debris(st,bossPt(st,[-4,40])[0],bossPt(st,[0,40])[1],t-7.12,LITE?8:18,5,st.bs);dust(bossPt(st,[-4,40])[0],bossPt(st,[0,40])[1],t-7.12,6,3,st.bs);
 dust(bf[0],bf[1],t-4.4,8,9,st.bs*1.5);dust(bf[0],bf[1],t-11.98,8,19,st.bs*1.6,'255,80,70');
 for(const[x,z]of ERUPT){const q=proj(st,x,0,z),dt=t-15.86;if(dt>=0&&dt<.7){const k=dt/.7,h=(90*(1-k*k))*q[2]/50,w=6*q[2]/50*(1-k*.5);g.globalCompositeOperation='lighter';const gr=g.createLinearGradient(0,q[1]-h,0,q[1]);gr.addColorStop(0,'rgba(255,60,40,0)');gr.addColorStop(1,`rgba(255,${Math.round(120-60*k)},70,${.9*(1-k)})`);g.fillStyle=gr;g.fillRect(Math.round(q[0]-w),Math.round(q[1]-h),Math.round(w*2),Math.round(h));glow(q[0],q[1],20*q[2]/50,'255,60,40',.5*(1-k));g.globalCompositeOperation='source-over'}debris(st,q[0],q[1],dt,LITE?4:9,x*50|0,q[2]/55)}
 // 타격 효과
 if(st.gs<.02)hitFx(st,LT);
 // 앞 안개
 if(!LITE)drawFog(st,H-80,80,.16*(1-st.warm*.5),-7);
 embers(st,AMB);
 // 각성 붉은 기운
 if(st.aw>0){g.globalCompositeOperation='lighter';g.fillStyle=`rgba(90,0,8,${.16*st.aw*(.85+.15*Math.sin(t*2.4))})`;g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over'}
 // 승리의 햇빛
 if(st.warm>0){g.globalCompositeOperation='lighter';const[ex,ey]=st.ecl;for(let i=0;i<(LITE?3:6);i++){const x0=ex+(i-2.5)*38+Math.sin(t*.4+i)*6,w0=10+hash(i*3)*14,a=st.warm*(.07+.05*hash(i));const gr=g.createLinearGradient(0,ey,0,H);gr.addColorStop(0,`rgba(255,236,180,${a*1.6})`);gr.addColorStop(1,`rgba(255,200,120,${a*.4})`);g.fillStyle=gr;g.beginPath();g.moveTo(x0-w0*.3,ey);g.lineTo(x0+w0*.3,ey);g.lineTo(x0+w0*2.2+(i-2.5)*30,H);g.lineTo(x0-w0*.6+(i-2.5)*30,H);g.fill()}
  if(!LITE)for(let i=0;i<40;i++){const x=(hash(i*3)*W+Math.sin(t*.3+i)*10)%W,y=(hash(i*7)*H+t*(3+hash(i)*4))%H,a=st.warm*(.3+.4*Math.sin(t*2+i));if(a>0){g.fillStyle=`rgba(255,240,200,${a})`;g.fillRect(x|0,y|0,1,1)}}
  g.fillStyle=`rgba(60,34,8,${.1*st.warm})`;g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over'}
 g.globalAlpha=1-st.warm*.45;g.drawImage(VIG,0,0);g.globalAlpha=1;
 // 흑백 슬로모션 + 황금 일격
 if(st.gs>.01){const im=g.getImageData(0,0,W,H),d=im.data,k=st.gs;for(let i=0;i<d.length;i+=4){const l=d[i]*.3+d[i+1]*.59+d[i+2]*.11,v=l*.92+6;d[i]=lerp(d[i],v,k);d[i+1]=lerp(d[i+1],v*1.01,k);d[i+2]=lerp(d[i+2],v*1.1,k)}g.putImageData(im,0,0);
  HR=drawHeroAll(st,hp,LT);hitFx(st,LT)}
 if(t>17.6&&t<20.6)goldFx(st,t,HR);
 if(st.fl>0){g.globalCompositeOperation='lighter';g.fillStyle=`rgba(${st.fc},${st.fl})`;g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over'}
 // 화면 흔들림 적용
 dctx.setTransform(1,0,0,1,0,0);dctx.imageSmoothingEnabled=false;
 if(st.sh[0]||st.sh[1]){const p=4;dctx.drawImage(SC,-p+st.sh[0],-p+st.sh[1],W+p*2,H+p*2)}else dctx.drawImage(SC,0,0);
 LAST={st,BR,HR,bp};frames++;return st}
function drawHeroAll(st,hp,t){
 const q0=heroScr(st,hp);g.fillStyle='rgba(4,2,10,.55)';g.beginPath();g.ellipse(q0.sx,q0.gy,9*q0.hs*(1-Math.min(hp.y,1.5)*.3),2.6*q0.hs,0,0,TAU);g.fill();
 const pv=heroPose(t-.035),qa=heroScr(st,pv),spd=Math.hypot(qa.sx-q0.sx,qa.sy-q0.sy)+Math.abs(pv.aR-hp.aR)*8;
 if(!LITE&&(spd>3.5||hp.gold>.3)){const gold=hp.gold>.3;for(let k=4;k>=1;k--){const pk=heroPose(t-k*.03*(gold?2:1));heroBlit(st,pk,(gold?.32:.26)*(1-k/5),gold?'#ffcf50':'#5ab8ff')}}
 if(hp.gold>.05){const qq=heroScr(st,hp);g.globalCompositeOperation='lighter';glow(qq.sx,qq.sy-20*qq.hs,40*qq.hs,'255,200,90',.45*hp.gold);g.globalCompositeOperation='source-over';
  for(const[dx,dy]of[[1,0],[-1,0],[0,1],[0,-1]]){const s2={...st,cx:st.cx-dx/F*(hp.z-st.cz)};}}
 const r=heroBlit(st,hp);
 g.globalCompositeOperation='lighter';glow(r.tip[0],r.tip[1],(hp.gold>.3?14:6)*r.q.hs,hp.gold>.3?'255,210,110':'140,210,255',hp.gold>.3?.7:.35);g.globalCompositeOperation='source-over';
 return r}
function hitFx(st,t){
 for(const h of HITS){const d=LT-h.t;if(d<-.12||d>.6)continue;const hp=heroPose(h.t),q=heroScr(st,hp),C=[q.sx,q.sy-24*q.hs],P=bossPt(st,[h.px,h.py]);
  if(h.c<2){const dir=(HITS.indexOf(h)%2?-1:1),big=h.c===1,rr=(big?34:26)*q.hs*1.3,a0=dir>0?-.55:-2.6,a1=dir>0?-3.9:-.1;
   const k=clamp((t-(h.t-.09))/.15),tl=clamp((t-(h.t-.09))/.26);const fade=clamp(1-(d-.06)/.12);
   if(fade>0&&k>0){g.globalCompositeOperation='lighter';g.globalAlpha=fade;slashArc(C[0],C[1]-rr*.25,rr,a0,a1,E.o3(k),E.i2(tl),(big?9:6)*q.hs,big?'rgba(255,200,110,.75)':'rgba(110,190,255,.7)',big?'rgba(255,250,220,.95)':'rgba(235,250,255,.95)');if(!LITE){g.globalAlpha=fade*.35;slashArc(C[0],C[1]-rr*.25,rr*1.12,a0,a1,E.o3(clamp(k-.12)),E.i2(clamp(tl-.12)),(big?7:5)*q.hs,big?'rgba(255,140,60,.6)':'rgba(70,120,255,.6)')}g.globalAlpha=1;g.globalCompositeOperation='source-over'}
   if(d>=0){g.globalCompositeOperation='lighter';if(d<.09){const s=(big?16:9)*(1-d/.09)*st.bs+2;g.fillStyle='rgba(255,255,240,.95)';g.fillRect(Math.round(P[0]-s),Math.round(P[1]),Math.round(s*2),1);g.fillRect(Math.round(P[0]),Math.round(P[1]-s*.6),1,Math.round(s*1.2));glow(P[0],P[1],s*1.6,big?'255,200,120':'150,210,255',.6)}
    sparks(P[0],P[1],d,big?(LITE?8:18):(LITE?4:9),h.i+3,big?'#ffd890':'#bfe6ff',big?140:90,.4);
    if(big&&d<.4){g.strokeStyle=`rgba(255,220,150,${.7*(1-d/.4)})`;g.lineWidth=1;g.beginPath();g.arc(P[0],P[1],6+d*120,0,TAU);g.stroke()}g.globalCompositeOperation='source-over'}}}
}
function goldFx(st,t,HR){const hp=st.hero,q=heroScr(st,hp);g.globalCompositeOperation='lighter';
 // 모이는 황금 입자
 if(t<18.75){const tgt=HR?HR.tip:[q.sx,q.sy-20];for(let i=0;i<(LITE?18:44);i++){const s0=17.65+hash(i*3)*.5,k=clamp((t-s0)/.55);if(k<=0||k>=1)continue;const a=hash(i*7)*TAU,r0=50+hash(i*11)*70,rr=r0*(1-E.i3(k)),x=tgt[0]+Math.cos(a)*rr,y=tgt[1]+Math.sin(a)*rr*.7;g.fillStyle=`rgba(255,${200+(i%3)*20},120,${.4+.6*k})`;g.fillRect(Math.round(x),Math.round(y),i%4?1:2,i%4?1:2);
  const x2=tgt[0]+Math.cos(a)*(rr+8),y2=tgt[1]+Math.sin(a)*(rr+8)*.7;g.strokeStyle=`rgba(255,210,120,${.25*k})`;g.beginPath();g.moveTo(x,y);g.lineTo(x2,y2);g.stroke()}}
 // 황금 초승달 일격 + 갈라지는 선
 const C=bossPt(st,LAST.BR?LAST.BR.core:[0,-110]);
 const k=clamp((t-18.98)/.3),fade=1-sm(19.5,20.0,t);if(k>0&&fade>0){g.globalAlpha=fade;slashArc(C[0]-18,C[1]-6,92*st.bs,-1.0,2.5,E.o5(k),E.i2(clamp((t-18.98)/.5)),18*st.bs,'rgba(255,196,80,.8)','rgba(255,252,230,1)');slashArc(C[0]-18,C[1]-6,104*st.bs,-1.0,2.5,E.o5(clamp(k-.1)),E.i2(clamp((t-19.0)/.5)),9*st.bs,'rgba(255,140,40,.45)');g.globalAlpha=1}
 const lk=clamp((t-19.06)/.12),la=1-sm(20.75,20.95,t);if(lk>0&&la>0){const p1=[C[0]+80*st.bs,C[1]-110*st.bs],p2=[C[0]-90*st.bs,C[1]+120*st.bs],e=[lerp(p1[0],p2[0],lk),lerp(p1[1],p2[1],lk)],wd=1+3*sm(20.1,20.85,t);
  g.strokeStyle=`rgba(255,200,90,${.55*la})`;g.lineWidth=wd+3;g.beginPath();g.moveTo(p1[0],p1[1]);g.lineTo(e[0],e[1]);g.stroke();g.strokeStyle=`rgba(255,255,236,${la})`;g.lineWidth=Math.max(1,wd*.6);g.beginPath();g.moveTo(p1[0],p1[1]);g.lineTo(e[0],e[1]);g.stroke()}
 const bd=t-19.12;if(bd>=0&&bd<1.4){for(let i=0;i<(LITE?16:40);i++){const a=hash(i*5+1)*TAU,v=(20+70*hash(i*9))*(1-Math.exp(-bd*2.2)),x=C[0]+Math.cos(a)*v*st.bs*1.6,y=C[1]+Math.sin(a)*v*st.bs;g.fillStyle=`rgba(255,${210+(i%3)*15},120,${1-bd/1.4})`;g.fillRect(Math.round(x),Math.round(y),i%5?1:2,1)}glow(C[0],C[1],70*st.bs,'255,214,120',.6*(1-bd/1.4))}
 g.globalCompositeOperation='source-over'}

/* ---------- 화면 글자(피해 숫자) ---------- */
let fx=null,fctx=null;
function drawNumbers(t){const w=fx.width,h=fx.height,k=w/W;fctx.clearRect(0,0,w,h);if(!LAST.st)return;const st=LAST.st;
 for(const hh of HITS){const d=t-hh.t,life=hh.c===2?2.2:hh.c?1.1:.8;if(d<0||d>life)continue;
  const P=bossPt(st,[hh.px,hh.py]),side=hh.i%2?1:-1;let x=(P[0]+(hh.c?34:16+(hh.i%3)*6)*side)*k,y=(P[1]-4)*k;const rise=E.o3(Math.min(1,d/life))*(hh.c===2?10:18)*k,a=clamp(1-(d-life*.65)/(life*.35));
  const pop=hh.c?1+.6*Math.exp(-d*18):1+.25*Math.exp(-d*20);let sz=(hh.c===2?24:hh.c?13.5:8.5)*k*pop;
  if(hh.c===2){x=W*.5*k;y=H*.25*k}
  fctx.globalAlpha=a;fctx.textAlign='center';fctx.textBaseline='alphabetic';fctx.lineJoin='round';
  if(hh.c){fctx.font=`${Math.round(sz*.42)}px "Warhaven","DNF Blade",sans-serif`;fctx.lineWidth=Math.max(2,sz*.09);fctx.strokeStyle='#2a0604';fctx.fillStyle=hh.c===2?'#fff2c0':'#ffb46a';const lab=hh.c===2?'결정타!':'치명타!';fctx.strokeText(lab,x,y-rise-sz*.95);fctx.fillText(lab,x,y-rise-sz*.95)}
  fctx.font=`${Math.round(sz)}px "DNF Blade","Warhaven",sans-serif`;fctx.lineWidth=Math.max(2,sz*.16);fctx.strokeStyle=hh.c?'#3a0c02':'#160a2c';fctx.strokeText(fmt(hh.d),x,y-rise);
  if(hh.c){const gr=fctx.createLinearGradient(0,y-rise-sz,0,y-rise);gr.addColorStop(0,'#fffbe6');gr.addColorStop(.5,'#ffd45e');gr.addColorStop(1,'#ff8a2a');fctx.fillStyle=gr}else fctx.fillStyle='#ffffff';
  fctx.fillText(fmt(hh.d),x,y-rise)}
 fctx.globalAlpha=1}

/*@live*/
/* ---------- 본게임 연결: 실제 전투 값(남은 체력·피해·치명타·시간)으로 장면을 움직여요 ----------
   PH(장면 단계): intro(입장·기상, 전투 시간 멈춤) → fight(실제 전투, 보스 동작 5.5~10.5초 반복)
   → awk(실제 체력 50% 이하: 각성 10.66초부터, 이후 12.95~16.95초 반복) → fin(승리: 황금 일격·붕괴·승리) / lose(패배: 멈춤)
   LT = 이 장면이 시작된 뒤 흐른 게임 시간(배속 포함), TEX = 예시 연출표의 시각 */
let LT=0,TEX=0,AMB=0,frames=0,PH=null,HKL=[],hitN=0,sdir=1,MV=0,RUN=0,HPv=1,HPm=1,HPlag=1,lastDraw=0,el=null,raf=0,finCb=null,spdF=()=>1,lastSz='';
const SHKL=[],FLSL=[],FIN0=17.3,FIN_END=25.6,HB=Object.assign({},HP0,{cr:.25});
function trL(x){return HKL.length?track(HKL,x):HB}
function hkL(t,o,e='io'){while(HKL.length&&HKL[HKL.length-1].t>=t-1e-4)HKL.pop();const prev=HKL.length?HKL[HKL.length-1].p:HB,la=prev.aR,p=Object.assign({},prev,o);
 if('aR'in o)p.aR=o.aR+TAU*Math.round((la-o.aR)/TAU);if('dA'in o){p.aR=la+o.dA;delete p.dA}HKL.push({t,p,e})}
function heroPose(x){let p;
 if(PH&&PH.scr){const tt=PH.ex0+(x-PH.lt0);p=Object.assign({},track(HK,tt));p.z+=camIntro(tt);p.rot=0;
  for(const[a,b,s]of ROLLS)if(tt>=a&&tt<b)p.rot=s*TAU*E.io((tt-a)/(b-a));for(const[a,b]of SPINS)if(tt>=a&&tt<b)p.rot=-TAU*E.io((tt-a)/(b-a))}
 else{p=Object.assign({},trL(x));const k=E.io(clamp(MV));p.x=lerp(-.1,AP.x,k);p.z=lerp(HZ,AP.z,k);p.run=RUN?1:0;if(RUN){p.cape=1;p.lean=.1}p.rot=0}
 p.t=x;return p}
function bossPose(t){const L=PH&&PH.loop;if(L&&t>L[1]-.5&&t<=L[1]+1e-6)return mix(bossPose0(t),bossPose0(L[0]),sm(L[1]-.5,L[1],t));return bossPose0(t)}
function tEx(){if(!PH)return 0;let x=PH.ex0+(LT-PH.lt0);const L=PH.loop;if(L&&x>L[1])x=L[0]+(x-L[0])%(L[1]-L[0]);return x}
function setPh(o){PH=o;if(el){el.dataset.ph=o.k;el.querySelector('.skip').hidden=!(o.k==='intro'||o.k==='fin')}}
function step(dt){LT+=dt;
 for(let i=HITS.length-1;i>=0;i--)if(HITS[i].t<LT-2.6)HITS.splice(i,1);
 for(const A of[SHKL,FLSL])for(let i=A.length-1;i>=0;i--)if(A[i][0]<LT-1)A.splice(i,1);
 while(HKL.length>2&&HKL[1].t<LT-1.2)HKL.shift()}
function lay(){const st=el.querySelector('.st'),W0=el.clientWidth,H0=el.clientHeight,key=W0+'x'+H0;if(key===lastSz)return;lastSz=key;
 let w=W0,h=w*9/16;if(h>H0){h=H0;w=h*16/9}st.style.width=Math.round(w)+'px';st.style.height=Math.round(h)+'px';
 const dpr=Math.min(2,devicePixelRatio||1);fx.width=Math.max(1,Math.round(w*dpr));fx.height=Math.max(1,Math.round(h*dpr))}
const fmtS=n=>(Math.round(n*10)/10).toFixed(1);
/* ---------- 학생 캐릭터(v1.20.7): 1~99층 탑과 같은 그림·착장으로 기사 대신 그려요 ----------
   SKIN은 index.html의 t100Skin()이 도전마다 새로 만들어 넘겨요: walk(칸)=뒷모습 서기·걷기, slash(칸)=베기 6칸, sword()=장착 검, hands=베기 칸의 손 자리.
   자세(위치·점프·웅크림·기울기·구르기·팔과 검 각도·황금)는 원래 연출표 그대로예요. 몸은 팔 방향에 가장 가까운 베기 칸(달릴 땐 걷기 칸),
   검은 연출표의 각도로 돌려 그 칸의 손에 쥐어요. 그림이 아직 없거나 오류가 나면 그 장면만 원래 기사로 그려서 전투는 그대로 이어져요. */
let SKIN=null,SKE=0;
const SCW=128,SCH=112,SOX=64,SOY=96,US=.85,SWL=49,SHX=37,SHY=27,SCV=mk(SCW,SCH),STMP=mk(SCW,SCH),SWC=new Map();
/* 검 그림은 한 번만 작게 만들어 두고(저사양), 황금 검과 검끝 길이도 같이 */
function skinSword(im){if(!im||!(im.naturalWidth||im.width))return null;let s=SWC.get(im);if(s)return s;
 const n=SWL,c=mk(n,n);c.x.imageSmoothingEnabled=true;c.x.drawImage(im,0,0,n,n);
 let far=n*.7;try{const d=c.x.getImageData(0,0,n,n).data;far=n*.3;for(let y=0;y<n*.79;y++)for(let x=0;x<n;x++)if(d[(y*n+x)*4+3]>60)far=Math.max(far,Math.hypot(x+.5-n*.5,y+.5-n*.79))}catch(e){}
 const gc=mk(n,n);gc.x.drawImage(c,0,0);gc.x.globalCompositeOperation='source-atop';gc.x.fillStyle='rgba(255,204,84,.78)';gc.x.fillRect(0,0,n,n);
 gc.x.globalCompositeOperation='lighter';gc.x.globalAlpha=.35;gc.x.drawImage(c,0,0);
 s={c,gc,n,len:far};if(SWC.size>4)SWC.clear();SWC.set(im,s);return s}
const nA=a=>((a%TAU)+TAU+PI)%TAU-PI;
function skinPick(p){
 if(p.run>.3){const fi=6+(Math.floor(p.t*9*Math.max(.6,p.run))%4),f=SKIN.walk(fi);return f?{f,bob:fi%2?-1:0,a:.9}:null}
 const A=p.aR+PI/2;let bi=0,bd=9;for(let i=0;i<5;i++){const h=SKIN.hands[i],d=Math.abs(nA(Math.atan2(h[1]-SHY,h[0]-SHX)-A));if(d<bd){bd=d;bi=i}}
 const a=nA(p.aR+p.sr+PI),f=SKIN.slash(bi)||SKIN.walk(5);if(!f)return null;return{f,bob:0,a,front:f.front!==undefined?f.front:a>=-.15}}
function skinDraw(p){const k=skinPick(p);if(!k)return null;const f=k.f,x=SCV.x,sw=skinSword(SKIN.sword());
 x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,SCW,SCH);x.imageSmoothingEnabled=false;x.translate(SOX,SOY);
 if(p.rot){x.translate(0,-21);x.rotate(p.rot);x.translate(0,21)}
 const cr=clamp(p.cr||0,0,1.2);x.transform(1,0,-(p.lean||0)*.3,1,0,0);x.scale(1+.04*cr,1-.1*cr);x.translate(0,k.bob);
 const X=-f.fx,Y=-f.fy,hd=[X+f.hand[0],Y+f.hand[1]],[rear,cloth,top]=f.ov||[];
 const blade=()=>{if(!sw)return;x.save();x.translate(hd[0],hd[1]);x.rotate(k.a);x.imageSmoothingEnabled=true;x.drawImage(sw.c,-sw.n*.5,-sw.n*.79);
  const gk=clamp((p.gold||0)*1.4);if(gk>0){x.globalAlpha=gk;x.drawImage(sw.gc,-sw.n*.5,-sw.n*.79);x.globalAlpha=1}x.restore()};
 const wg=SKIN.wing&&SKIN.wing(LT);if(wg)x.drawImage(wg.im,wg.x,wg.y,wg.w,wg.h);/* 불사조·은하수 날개: 몸·검 뒤 */
 if(!k.front)blade();
 if(rear)x.drawImage(rear,X+f.ox,Y+f.oy);
 x.drawImage(f.im,f.x,0,f.w,f.h,X,Y,f.w,f.h);
 if(cloth)x.drawImage(cloth,X+f.ox,Y+f.oy);if(top)x.drawImage(top,X+f.ox,Y+f.oy);
 if(k.front)blade();
 const M=x.getTransform(),mp=v=>[M.a*v[0]+M.c*v[1]+M.e-SOX,M.b*v[0]+M.d*v[1]+M.f-SOY],L=sw?sw.len:22/US;
 x.setTransform(1,0,0,1,0,0);
 return{HR:mp(hd),tip:mp([hd[0]+Math.sin(k.a)*L,hd[1]-Math.cos(k.a)*L])}}
/* 🔥 불꽃 신발: 탑처럼 두 발밑에서 작은 불티가 올라가요(시간으로만 정해서 저장할 것 없음, 저사양은 적게) */
const FLC=['#fff6c8','#ffe05a','#ffc23a','#ff9a1f','#ff6a12','#e8400c'];
function skinFlame(q,k,p){const n=LITE?4:9,sp=p.run>.3?2.2:1.5;g.save();g.globalCompositeOperation='lighter';
 for(let i=0;i<n;i++){const ph=(LT*sp+hash(i*7+3))%1,s=i%2?1:-1,x=q.sx+(s*3+(hash(i*5+1)-.5)*3)*k,y=q.sy-1-ph*13*k,z=ph<.35?2:1;
  g.globalAlpha=ph<.55?1:1-(ph-.55)/.45;g.fillStyle=FLC[Math.min(5,1+(ph*5|0))];g.fillRect(Math.round(x),Math.round(y),z,z)}
 g.restore()}
/* 🐾 펫·오라(v1.20.8): SKIN.fx는 index.html의 t100Fx(대장간 그림). 진짜 몸에만 한 번(잔상 tc엔 없음), 0=몸 뒤 1=몸 앞.
   오류가 나면 이번 도전은 펫·오라만 끄고 전투·캐릭터는 그대로 */
function skinFx(ph,o){if(!SKIN||!SKIN.fx)return;g.save();try{SKIN.fx(g,ph,o)}catch(e){console.error(e);SKIN.fx=null}g.restore();g.globalAlpha=1;g.globalCompositeOperation='source-over'}
function skinBlit(st,p,alpha,tc){let hr=null;try{hr=skinDraw(p)}catch(e){console.error(e);if(++SKE>3)SKIN=null;return null}if(!hr)return null;
 const q=heroScr(st,p),k=q.hs*US;let src=SCV;
 if(tc){const t=STMP.x;t.clearRect(0,0,SCW,SCH);t.globalCompositeOperation='source-over';t.drawImage(SCV,0,0);t.globalCompositeOperation='source-atop';t.fillStyle=tc;t.fillRect(0,0,SCW,SCH);t.globalCompositeOperation='source-over';src=STMP}
 const fo=!tc&&SKIN.fx?{x:q.sx,y:q.sy,gy:q.gy,u:k,t:LT,run:p.run||0}:null;if(fo)skinFx(0,fo);
 g.globalAlpha=alpha;g.drawImage(src,Math.round(q.sx-SOX*k),Math.round(q.sy-SOY*k),Math.round(SCW*k),Math.round(SCH*k));g.globalAlpha=1;
 if(fo)skinFx(1,fo);
 if(!tc&&SKIN.flame)skinFlame(q,k,p);
 const m=v=>[q.sx+v[0]*k,q.sy+v[1]*k];return{q,hand:m(hr.HR),tip:m(hr.tip),chest:m([0,-26])}}
function hud(){const q=s=>el.querySelector(s),t=TEX,k=PH.k;
 let ban=null;
 if(k==='intro'){if(t>=.35&&t<=2.5)ban=[.35,2.5,'시험의 탑 · 최상층','100층 · 종말의 왕좌',''];else if(t>=4.2&&t<=5.25)ban=[4.2,5.25,'100층의 주인','종말의 왕 녹스','']}
 else if(k==='awk'&&t>=10.85&&t<=12.45)ban=[10.85,12.45,'체력 50% 돌파','각성 · 분노의 왕관','red'];
 else if(k==='fin'&&t>=17.62&&t<=18.95)ban=[17.62,18.95,'시간이 느려진다','황금 일격',''];
 const bn=q('.bn');if(ban){const o=clamp(Math.min((t-ban[0])/.25,(ban[1]-t)/.35));bn.style.opacity=o;if(bn.dataset.k!==ban[3]){bn.dataset.k=ban[3];bn.className='bn'+(ban[4]?' '+ban[4]:'');q('.bn small').textContent=ban[2];q('.bn b').textContent=ban[3]}}else bn.style.opacity=0;
 const hb=q('.hp'),show=(k==='intro'&&t>4.5)||k==='fight'||k==='awk'||k==='lose'||(k==='fin'&&t<21.6)||(k==='done'&&false);hb.style.opacity=show?1:0;
 const hp=Math.max(0,HPv);HPlag=Math.max(hp,HPlag-(HPm*.6)*.016);if(HPlag<hp)HPlag=hp;
 q('.hp .fill').style.width=(hp/HPm*100)+'%';q('.hp .lag').style.width=(Math.min(HPm,HPlag)/HPm*100)+'%';q('.hp span').textContent=hp>0?fmt(hp)+' / '+fmt(HPm):'격파';
 hb.classList.toggle('aw',(k==='awk'||k==='fin')&&hp>0||k==='awk');
 const vo=k==='fin'||k==='done'?clamp((t-24.1)/.6):0,v=q('.vic');v.style.opacity=vo;v.style.transform=`translateY(${(1-E.o3(vo))*12}px)`;
 v.querySelectorAll('.chip').forEach((c,i)=>c.classList.toggle('on',t>24.7+i*.3))}
function draw(force){if(!el||!el.isConnected)return;const now=performance.now();if(!force&&LITE&&now-lastDraw<31)return;lastDraw=now;
 try{lay();TEX=tEx();AMB=PH.scr?TEX:(LT%17);render(TEX);drawNumbers(LT);hud();frames++}catch(e){console.error(e)}}
function toFight(){HKL=[];setPh({k:'fight',scr:false,ex0:5,lt0:LT,loop:[5.5,10.5]});draw(true)}
const CSS=`.t100{position:absolute;inset:0;z-index:6;background:#05030c;overflow:hidden;color:#efe9ff;font-family:"Warhaven",sans-serif;-webkit-user-select:none;user-select:none}
.t100 .st{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);container-type:size;overflow:hidden}
.t100 canvas{position:absolute;inset:0;width:100%;height:100%;display:block}.t100 .g{image-rendering:pixelated}.t100 .fx{pointer-events:none}
.t100 .gt{background:linear-gradient(#fffbe6,#ffd45e 48%,#e08a1e 53%,#ffd27a);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:#ffd45e}
.t100 .bn{position:absolute;left:0;right:0;top:24cqh;display:flex;flex-direction:column;align-items:center;gap:.7cqh;padding:1.8cqh 0 2cqh;opacity:0;pointer-events:none;background:linear-gradient(90deg,transparent 6%,rgba(8,4,20,.6) 28%,rgba(8,4,20,.6) 72%,transparent 94%)}
.t100 .bn small{font-size:clamp(9px,1.4cqw,18px);letter-spacing:.38em;color:#ecca8c;text-shadow:0 2px 0 #12081f}
.t100 .bn b{font-family:"DNF Blade",sans-serif;font-weight:400;font-size:clamp(20px,5.8cqw,72px);line-height:1.08;letter-spacing:.06em;background:linear-gradient(#fffbe6,#ffd45e 48%,#e08a1e 53%,#ffd27a);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 3px 0 #2b0f02)}
.t100 .bn.red b{background:linear-gradient(#fff2ec,#ff7a5e 46%,#c4141f 54%,#ff6a50);-webkit-background-clip:text;background-clip:text}.t100 .bn.red small{color:#ff9d8a}
.t100 .hp{position:absolute;left:50%;bottom:8cqh;width:min(60cqw,700px);transform:translateX(-50%);opacity:0;transition:opacity .4s;pointer-events:none}
.t100 .hp .nm{display:flex;align-items:baseline;gap:1cqw;margin-bottom:.8cqh}.t100 .hp i{font-style:normal;font-size:clamp(8px,1.15cqw,15px);color:#bfaaf0;letter-spacing:.14em}
.t100 .hp b{font-size:clamp(11px,2cqw,26px);color:#fff;text-shadow:0 2px 0 #12061c,0 0 12px rgba(255,80,80,.5)}
.t100 .hp em{font-style:normal;font-size:clamp(8px,1.2cqw,15px);color:#fff;background:linear-gradient(#ff5a4a,#a3101d);padding:.25cqh .9cqw;border-radius:3px;display:none}.t100 .hp.aw em{display:inline}
.t100 .hp span{margin-left:auto;font-family:"DNF Blade",sans-serif;font-size:clamp(9px,1.3cqw,17px);color:#f5e3c0;text-shadow:0 2px 0 #12061c}
.t100 .hp .bar{position:relative;height:clamp(8px,1.55cqw,20px);background:linear-gradient(#0c0614,#1c0c24);border:2px solid #cfa04c;box-shadow:0 0 0 1px #2a1406,0 4px 16px rgba(0,0,0,.7)}
.t100 .hp .bar i{position:absolute;left:0;top:0;bottom:0;width:100%}.t100 .hp .lag{background:linear-gradient(#fff6d6,#e9b65a)}
.t100 .hp .fill{background:linear-gradient(#ff8a6e,#e3263c 42%,#8e0b22)}.t100 .hp.aw .fill{background:linear-gradient(#ffb08a,#ff3424 40%,#7e0614)}
.t100 .hp .bar:after{content:"";position:absolute;left:50%;top:-4px;bottom:-4px;width:2px;margin-left:-1px;background:#ffe08a}
.t100 .vic{position:absolute;left:5cqw;top:26cqh;display:flex;flex-direction:column;align-items:flex-start;gap:1.3cqh;opacity:0;pointer-events:none}
.t100 .vic small{font-size:clamp(9px,1.4cqw,18px);letter-spacing:.38em;color:#ffe6ae}
.t100 .vic .w1{font-family:"DNF Blade",sans-serif;font-size:clamp(28px,8cqw,100px);line-height:1;filter:drop-shadow(0 4px 0 #3a1a04)}
.t100 .vic .w2{font-size:clamp(11px,2cqw,26px);color:#fff;text-shadow:0 2px 0 #2a1306}
.t100 .vic .chips{display:flex;gap:.9cqw;flex-wrap:wrap}.t100 .chip{font-size:clamp(9px,1.35cqw,18px);padding:.7cqh 1.3cqw;border:1px solid rgba(255,215,130,.6);background:rgba(28,14,10,.62);border-radius:999px;color:#fff3d0;opacity:0;transform:translateY(8px);transition:opacity .4s,transform .4s}
.t100 .chip b{font-family:"DNF Blade",sans-serif;font-weight:400;color:#ffd45e;margin-left:.4em}.t100 .chip.on{opacity:1;transform:none}
.t100 .skip{position:absolute;right:12px;bottom:26px;z-index:2;font:700 13px "Warhaven",sans-serif;padding:6px 12px;border-radius:9px;border:1px solid rgba(255,215,130,.55);background:rgba(18,10,34,.85);color:#ffe9a8;cursor:pointer}
.t100[data-ph=done] .fx,.t100[data-ph=done] .skip{display:none}`;
function start(host,o){end();o=o||{};LITE=!!o.lite;spdF=o.spd||(()=>1);SKIN=o.hero&&typeof o.hero.walk==='function'?o.hero:null;SKE=0;SWC.clear();
 if(!document.getElementById('t100css')){const s=document.createElement('style');s.id='t100css';s.textContent=CSS;document.head.appendChild(s)}
 el=document.createElement('div');el.className='t100';el.setAttribute('aria-hidden','true');
 el.innerHTML='<div class="st"><canvas class="g" width="480" height="270"></canvas><canvas class="fx"></canvas><div class="bn"><small></small><b></b></div>'+
  '<div class="hp"><div class="nm"><i>100층의 주인</i><b>종말의 왕 녹스</b><em>각성</em><span></span></div><div class="bar"><i class="lag"></i><i class="fill"></i></div></div>'+
  '<div class="vic"><small>시험의 탑 · 100층</small><div class="w1 gt">100층 정복!</div><div class="w2">종말의 왕좌를 무너뜨렸어요</div><div class="chips"><span class="chip">남은 시간<b class="c1"></b></span><span class="chip">결정타<b class="c2"></b></span></div></div></div>'+
  '<button class="skip" type="button" hidden>연출 건너뛰기 ▶▶</button>';
 host.appendChild(el);cv=el.querySelector('.g');dctx=cv.getContext('2d');dctx.imageSmoothingEnabled=false;fx=el.querySelector('.fx');fctx=fx.getContext('2d');
 el.querySelector('.skip').addEventListener('click',e=>{e.stopPropagation();skip()});
 LT=0;HITS.length=0;SHKL.length=0;FLSL.length=0;HKL=[];hitN=0;sdir=1;MV=0;RUN=0;lastSz='';SNAP=null;finCb=null;
 HPm=Math.max(1,+o.max||1);HPv=Math.min(HPm,+o.hp||HPm);HPlag=HPv;
 setPh({k:'intro',scr:true,ex0:0,lt0:0});draw(true);return API}
function skip(){if(!PH)return;if(PH.k==='intro')toFight();else if(PH.k==='fin'){PH.lt0=LT-(FIN_END-FIN0);finish()}}
function finish(){cancelAnimationFrame(raf);raf=0;LT=PH.lt0+(FIN_END-FIN0);setPh({k:'done',scr:true,ex0:FIN0,lt0:PH.lt0});draw(true);const cb=finCb;finCb=null;if(cb)cb()}
function end(){cancelAnimationFrame(raf);raf=0;finCb=null;if(el)el.remove();el=null;PH=null;SKIN=null;SWC.clear()}
const API={
 start:(h,o)=>start(h,o),
 /* 입장 연출 중이면 true(전투 시간·이동·공격을 멈춤). 끝나면 false를 돌려주고 실제 전투로 넘어가요 */
 intro(dt){if(!el||!PH||PH.k!=='intro')return false;if(!el.isConnected){end();return false}step(dt);if(tEx()>=5){toFight();return false}draw();return true},
 frame(dt,s){if(!el||!PH||!(PH.k==='fight'||PH.k==='awk'))return;MV=s.mv;RUN=s.run;HPv=s.hp;HPm=Math.max(1,s.max);
  if(PH.k==='fight'&&HPv>0&&HPv<=HPm/2)setPh({k:'awk',scr:false,ex0:10.66,lt0:LT,loop:[12.95,16.95]});step(dt);draw()},
 swing(dur,cr){if(!PH||PH.scr)return;const now=LT,th=now+Math.max(.03,dur*.16),cur=trL(now);while(HKL.length&&HKL[HKL.length-1].t>now-1e-4)HKL.pop();HKL.push({t:now,p:Object.assign({},cur),e:'lin'});
  const pre=Math.max(now+.01,th-.09);
  if(cr){hkL(pre,{aR:.4,sr:0,cr:.5},'o3');hkL(th+.07,{dA:-3.4,cr:0,lean:-.05},'o3')}
  else if(sdir>0){hkL(pre,{aR:-2.5,sr:0,lean:-.06,cr:.15},'o3');hkL(th+.06,{dA:-2.8,lean:.1,cr:.3},'o3')}
  else{hkL(pre,{aR:1.1,sr:0,lean:.06,cr:.15},'o3');hkL(th+.06,{dA:3.1,lean:-.1,cr:.3},'o3')}
  sdir=-sdir;hkL(th+.07+Math.max(.1,dur*.45),{aR:-.35,sr:-2.2,lean:0,cr:.25})},
 hit(d,cr,hp){if(!el||!PH)return;if(hp!=null)HPv=hp;if(PH.scr&&PH.k!=='intro')return;const i=hitN++;HITS.push({t:LT,c:cr?1:0,d,i,px:(hash(i*7+1)-.5)*46,py:-96-hash(i*13+2)*46});
  if(cr){SHKL.push([LT,2,.2,1]);FLSL.push([LT,.13,.16,'255,250,235',1])}},
 /* 승리: 보상은 이미 확정된 뒤예요. 황금 일격(실제 마지막 피해)·붕괴·승리를 보여 주고 cb(결과 창) */
 finale(d,left,cb){if(!el)return false;HPv=0;finCb=cb;HITS.length=0;setPh({k:'fin',scr:true,ex0:FIN0,lt0:LT});
  HITS.push({t:LT+(19.12-FIN0),c:2,d:Math.max(1,Math.round(d||0)),i:hitN++,px:0,py:-110});
  el.querySelector('.c1').textContent=fmtS(Math.max(0,left))+'초';el.querySelector('.c2').textContent=fmt(Math.max(1,d||0));
  try{makeSnap()}catch(e){}
  let last=performance.now();const lp=now=>{raf=0;if(!el||!el.isConnected||!PH||PH.k!=='fin'){finCb=null;return}const dt=Math.min(.05,(now-last)/1000)*(spdF()||1);last=now;step(dt);
   if(tEx()>=FIN_END){finish();return}draw();raf=requestAnimationFrame(lp)};raf=requestAnimationFrame(lp);return true},
 lose(){if(!el||!PH)return;cancelAnimationFrame(raf);raf=0;setPh({k:'lose',scr:false,ex0:TEX,lt0:LT});RUN=0;draw(true)},
 end,get ph(){return PH?PH.k:''},get on(){return !!(el&&el.isConnected)}};
let built=false;
window.Tower100={make(){if(!built){buildBoss();buildHero();buildWorld();built=true}return API}};
})();
