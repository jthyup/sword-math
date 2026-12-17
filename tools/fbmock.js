// 테스트용 가짜 Firebase (localStorage에 공유 저장, 보안 규칙 흉내)
(()=>{
  const K='__fbmock_store';
  const load=()=>{try{return JSON.parse(localStorage.getItem(K))||{users:{},docs:{}}}catch(e){return {users:{},docs:{}}}};
  const persist=st=>localStorage.setItem(K,JSON.stringify(st));
  let st=load();
  const TEACHER='donnie05124@gmail.com';
  const listeners=new Set();const authCbs=[];
  const fire=()=>setTimeout(()=>listeners.forEach(f=>f()),5);
  window.addEventListener('storage',e=>{if(e.key==='__fbmock_store'){st=load();fire()}});
  const err=c=>Object.assign(new Error(c),{code:c});
  const mkAuth=(name)=>({name,currentUser:null});
  const auths={};
  const FAPP={initializeApp:(cfg,name='[DEFAULT]')=>({name})};
  const setUser=(a,u)=>{a.currentUser=u;if(a.name==='[DEFAULT]')authCbs.forEach(cb=>setTimeout(()=>cb(u),0))};
  const FA={
    getAuth:app=>auths[app.name]||(auths[app.name]=mkAuth(app.name)),
    onAuthStateChanged:(a,cb)=>{authCbs.push(cb);setTimeout(()=>cb(a.currentUser),10);return()=>{}},
    createUserWithEmailAndPassword:async(a,email,pw)=>{st=load();if(st.users[email])throw err('auth/email-already-in-use');const uid='u'+Math.random().toString(36).slice(2,9);st.users[email]={uid,pw};persist(st);const u={uid,email,providerData:[{providerId:'password'}],delete:async()=>{st=load();delete st.users[email];persist(st)}};setUser(a,u);return {user:u}},
    signInWithEmailAndPassword:async(a,email,pw)=>{st=load();const r=st.users[email];if(!r||r.pw!==pw)throw err('auth/invalid-credential');const u={uid:r.uid,email,providerData:[{providerId:'password'}]};setUser(a,u);return {user:u}},
    signOut:async a=>setUser(a,null),
    GoogleAuthProvider:function(){},
    signInWithPopup:async a=>{const email=window.__googleEmail||TEACHER;const u={uid:'g_'+email,email,providerData:[{providerId:'google.com'}]};setUser(a,u);return {user:u}}
  };
  const cur=()=>(auths['[DEFAULT]']||{}).currentUser;
  const isT=()=>{const u=cur();return u&&u.email===TEACHER&&u.providerData[0].providerId==='google.com'};
  const staff=()=>{const u=cur();if(!u||u.providerData[0].providerId!=='google.com')return null;const d=st.docs['sm_teachers/'+u.uid];return d&&d.status==='approved'?d:null};
  const allowed=(path,op,data)=>{
    const [col,id]=path.split('/');const u=cur();
    if(col==='sm_schools'){return op==='read'||isT()}
    if(col==='sm_pv'){return op==='read'||isT()||!!staff()}
    if(col==='sm_settings'){if(op==='read')return true;if(isT())return true;const s=staff();if(!s)return false;const sc=s.school||'main';return id===(sc==='main'?`c${s.grade}_${s.cls}`:`s${sc}_c${s.grade}_${s.cls}`)}
    if(col==='sm_teachers'){if(op==='read')return isT()||(!!u&&u.uid===id);if(op==='delete')return isT();return isT()||(!!u&&u.uid===id&&data&&data.status==='pending')}
    if(col==='sm_lessons'){if(op==='read')return !!u;if(isT())return true;const s=staff();if(!s)return false;const sc=s.school||'main';return id===(sc==='main'?`c${s.grade}_${s.cls}`:`s${sc}_c${s.grade}_${s.cls}`)}
    if(col==='sm_feedback'){if(isT())return true;if(op==='create'||(op==='update'&&!st.docs[path]))return !!u&&!!staff()&&data.uid===u.uid&&data.status==='new';return false}
    if(col==='sm_tplay'){return !!u&&u.uid===id&&(isT()||!!staff())}
    if(col==='sm_top'&&u&&(isT()||staff())&&op!=='read'&&op!=='delete'){const tp=st.docs['sm_tplay/'+u.uid],s=staff(),d=st.docs[path];return !!tp&&data.uid===u.uid&&data.best<=(tp.best||0)&&data.nick===(tp.nick||'')&&(isT()||(s.school||'main')===id)&&(!d||data.best>d.best)}
    if(col==='sm_top'){if(isT())return true;if(op==='delete')return false;const s=staff();if(op==='read'&&s)return (s.school||'main')===id;if(!u)return false;const me=st.docs['sm_students/'+u.uid];if(!me||(me.school||'main')!==id)return false;if(op==='read')return true;const d=st.docs[path];return data.uid===u.uid&&Number.isInteger(data.best)&&data.nick===(me.nick||'')&&data.best<=(me.best||0)&&(!d||data.best>d.best)}
    if(col==='sm_sos'){const s=staff(),d=st.docs[path];const cls=x=>!!s&&!!x&&x.sc===(s.school||'main')&&x.g===s.grade&&x.c===s.cls;
      if(op==='read')return isT()||(!!u&&u.uid===id)||(d?cls(d):!!s);if(op==='delete')return isT()||(!!u&&u.uid===id)||cls(d);return !!u&&u.uid===id}
    if(col==='sm_msg'){const s=staff(),d=st.docs[path],ok=x=>isT()||(!!s&&!!x&&x.sc===(s.school||'main')&&x.g===s.grade&&x.c===s.cls);
      if(op==='read')return (!!u&&u.uid===id)||(d?ok(d):(isT()||!!s));
      if(op==='delete')return !!d&&ok(d);
      if(ok(data))return true;
      if(op==='update'&&u&&u.uid===id&&d){const me=st.docs['sm_students/'+id];if(me&&me.blk)return false;const ks=Object.keys(data).filter(k=>JSON.stringify(data[k])!==JSON.stringify(d[k]));if(!ks.every(k=>['m','su','tu'].includes(k)))return false;
        if(JSON.stringify(data.m)===JSON.stringify(d.m))return true;const l=data.m[data.m.length-1];return l.f==='s'&&String(l.t).length<=100&&(data.tu||0)<=(d.tu||0)+1}
      return false}
    if(col==='sm_appeal'){if(isT())return true;const s=staff(),d=st.docs[path];
      if(op==='read'||op==='delete'){if(s)return !!d&&d.sc===(s.school||'main')&&d.g===s.grade&&d.c===s.cls||(op==='read'&&!d);return op==='read'&&!!u&&u.uid===id}
      if(op==='create'){const me=st.docs['sm_students/'+id];return !!u&&u.uid===id&&!!me&&!!me.blk&&!d}return false}
    if(col==='sm_blog'){if(isT())return true;if(op==='create')return !!u&&data.u===u.uid;return false}
    if(col==='sm_bug'){if(isT())return true;if(op!=='create'||!u)return false;const me=st.docs['sm_students/'+u.uid];
      const a=data.assist;
      const result=a===undefined?data.st==='new':a&&Object.keys(a).every(k=>['topic','answer','solved'].includes(k))
        &&['tower','ward','boss','cos','frag','ticket'].includes(a.topic)&&typeof a.answer==='string'&&a.answer.length>0&&a.answer.length<=300
        &&typeof a.solved==='boolean'&&data.st===(a.solved?'done':'new');
      return !!me&&!me.blk&&data.u===u.uid&&new RegExp('^'+u.uid+'_[0-9]+$').test(id)&&result&&['q','forge','boss','tower','screen','etc'].includes(data.cat)
        &&Object.keys(data).every(k=>['u','n','sc','g','c','no','cat','tx','tab','v','t','sk','ua','q','err','bl','st','lg','assist'].includes(k))&&(data.lg===undefined||(Array.isArray(data.lg)&&data.lg.length<=20))
        &&String(data.tx).length<=100&&String(data.n).length<=20&&String(data.ua).length<=120&&String(data.bl).length<=80&&Array.isArray(data.q)&&data.q.length<=3&&Array.isArray(data.err)&&data.err.length<=5}
    if(col==='sm_boss'){if(isT())return true;const sid=d=>{const sc=d.school||'main';return (sc==='main'?'':`s${sc}_`)+`c${d.grade}_${d.cls}`};
      const s=staff();if(s){return op==='read'&&id.startsWith(sid(s)+'_w')}
      if(!u)return false;const me=st.docs['sm_students/'+u.uid];if(!me||!id.startsWith(sid(me)+'_w'))return false;if(op==='read')return true;if(op==='delete')return false;
      const old=st.docs[path];const ks=Object.keys(data);if(!ks.every(k=>['k','hp','dmg','by','last','lastN','killedAt'].includes(k)))return false;
      if(!old)return Number.isInteger(data.dmg)&&data.dmg<=100000;
      if(old.killedAt)return false;if(data.hp!==old.hp||data.k!==old.k)return false;if(!(data.dmg>old.dmg&&data.dmg<=old.dmg+100000))return false;
      const ch=Object.keys(data.by).filter(k=>JSON.stringify(data.by[k])!==JSON.stringify((old.by||{})[k]));return ch.every(k=>k===u.uid)}
    if(col==='sm_rank'){
      const set=st.docs['sm_settings/class'];
      if(op==='read'){if(isT())return true;const d=st.docs[path],qs=window.__mockQSchool;const sc=d?d.school:qs;const s=staff();if(s)return sc!==undefined&&sc===(s.school||'main');if(!u||(set&&set.ranking===false))return false;const me=st.docs['sm_students/'+u.uid];return sc!==undefined&&sc===((me&&me.school)||'main')}
      if(op==='delete'){const s=staff(),d=st.docs[path];return isT()||(!!u&&u.uid===id)||(!!s&&d&&d.school===(s.school||'main')&&d.grade===s.grade&&d.cls===s.cls)}
      if(isT()&&data&&Object.keys(data).every(k=>k==='school'))return true;
      if(data&&data.t===true&&u&&u.uid===id&&(isT()||staff())){const tp=st.docs['sm_tplay/'+u.uid],s=staff();return !!tp&&data.best<=(tp.best||0)&&data.nick===(tp.nick||'')&&(isT()||data.school===(s.school||'main'))}
      return !!u&&u.uid===id&&data&&typeof data.nick==='string'&&data.nick.length>0&&data.nick.length<=8&&Number.isInteger(data.best)&&data.uid===u.uid;
    }
    if(col==='sm_students'){
      const s=staff(),d=st.docs[path],mine=!!s&&(id==='x'||(d&&d.school===(s.school||'main')&&d.grade===s.grade&&d.cls===s.cls));
      if(op==='read')return !!u&&(u.uid===id||isT()||mine);
      if(op==='delete')return isT()||mine;
      if(isT()||mine)return true;
      if(op==='create'&&s&&data&&(data.school||'main')===(s.school||'main')&&data.grade===s.grade&&data.cls===s.cls)return true;
      if(!u||u.uid!==id)return false;
      if(d&&d.blk&&op!=='create')return false;
      if(op==='create'){const s=st.docs['sm_settings/class'];if(s&&s.signup===false)return false;const sc=data&&data.school||'main';if(sc!=='main'&&!st.docs['sm_schools/'+sc])return false;const cid=sc==='main'?`c${data.grade}_${data.cls}`:`s${sc}_c${data.grade}_${data.cls}`,cd=st.docs['sm_settings/'+cid];if(cd&&cd.signup===false)return false}
      if(op!=='create'&&d&&data&&data.school!==undefined&&(data.school||'main')!==(d.school||'main'))return false;
      return true;
    }
    return false;
  };
  const runQ=q=>{let rows=Object.entries(st.docs).filter(([k])=>k.startsWith(q.col+'/'));
    for(const c of q.cs||[]){if(c.t==='w')rows=rows.filter(([,v])=>v[c.f]!==undefined&&(c.op==='>'?v[c.f]>c.v:v[c.f]==c.v));
      if(c.t==='o')rows=rows.filter(([,v])=>v[c.f]!==undefined).sort((a,b)=>c.d==='desc'?b[1][c.f]-a[1][c.f]:a[1][c.f]-b[1][c.f]);
      if(c.t==='l')rows=rows.slice(0,c.n)}return rows};
  const snap=(path,data)=>({id:path.split('/').pop(),exists:()=>data!==undefined,data:()=>data&&JSON.parse(JSON.stringify(data))});
  const FF={
    serverTimestamp:()=>new Date().toISOString(),
    getFirestore:()=>({}),
    doc:(db,col,id)=>({path:col+'/'+id}),
    collection:(db,col)=>({col}),
    query:(c,...cs)=>({col:c.col,cs}),orderBy:(f,d)=>({t:'o',f,d}),limit:n=>({t:'l',n}),where:(f,op,v)=>({t:'w',f,op,v}),
    getCountFromServer:async q=>{st=load();if(!allowed(q.col+'/x','read'))throw err('permission-denied');return {data:()=>({count:runQ(q).length})}},
    getDocs:async q=>{st=load();window.__mockQSchool=((q.cs||[]).find(c=>c.t==='w'&&c.f==='school')||{}).v;const ok0=isT()||allowed(q.col+'/x','read');window.__mockQSchool=undefined;if(!ok0)throw err('permission-denied');return {docs:runQ(q).map(([k,v])=>snap(k,v))}},
    getDoc:async r=>{st=load();if(!allowed(r.path,'read'))throw err('permission-denied');return snap(r.path,st.docs[r.path])},
    setDoc:async(r,d,o)=>{st=load();const op=st.docs[r.path]?'update':'create';if(!allowed(r.path,op,d))throw err('permission-denied');const dm=(x,y)=>{const out={...(x&&typeof x==='object'&&!Array.isArray(x)?x:{})};for(const k in y){const v=y[k];out[k]=v&&typeof v==='object'&&!Array.isArray(v)&&out[k]&&typeof out[k]==='object'&&!Array.isArray(out[k])?dm(out[k],v):v}return out};st.docs[r.path]=o&&o.merge?dm(st.docs[r.path]||{},JSON.parse(JSON.stringify(d))):JSON.parse(JSON.stringify(d));persist(st);fire()},
    increment:n=>({__inc:n}),
    updateDoc:async(r,d)=>{st=load();const old=st.docs[r.path];if(!old)throw err('not-found');const nd=JSON.parse(JSON.stringify(old));
      for(const k in d){const ps=k.split('.');let o=nd;for(let i=0;i<ps.length-1;i++){o[ps[i]]=o[ps[i]]&&typeof o[ps[i]]==='object'?o[ps[i]]:{};o=o[ps[i]]}const last=ps[ps.length-1],v=d[k];o[last]=v&&v.__inc!==undefined?(+o[last]||0)+v.__inc:v}
      if(!allowed(r.path,'update',nd))throw err('permission-denied');st.docs[r.path]=nd;persist(st);fire()},
    runTransaction:async(db,fn)=>{if(window.__txFail)throw Object.assign(new Error('unavailable'),{code:'unavailable'});const tx={get:async r=>FF.getDoc(r),set:(r,d,o)=>{tx._w.push([r,d,o])},_w:[]};const out=await fn(tx);for(const [r,d,o] of tx._w)await FF.setDoc(r,d,o);return out},
    deleteDoc:async r=>{st=load();if(!allowed(r.path,'delete'))throw err('permission-denied');delete st.docs[r.path];persist(st);fire()},
    onSnapshot:(ref,next,onErr)=>{
      const f=()=>{st=load();
        if(ref.path){if(!allowed(ref.path,'read')){onErr&&onErr(err('permission-denied'));return}next(snap(ref.path,st.docs[ref.path]))}
        else{if(ref.cs){window.__mockQSchool=(ref.cs.find(c=>c.t==='w'&&c.f==='school')||{}).v;const ok=allowed(ref.col+'/x','read');window.__mockQSchool=undefined;if(!ok){onErr&&onErr(err('permission-denied'));return}next({docs:runQ(ref).map(([k,v])=>snap(k,v))});return}
          if(!isT()&&!allowed(ref.col+'/x','read')){onErr&&onErr(err('permission-denied'));return}const docs=Object.keys(st.docs).filter(k=>k.startsWith(ref.col+'/')).map(k=>snap(k,st.docs[k]));next({docs})}};
      listeners.add(f);setTimeout(f,15);return()=>listeners.delete(f)}
  };
  window.__fbMock={FAPP,FA,FF};
})();
