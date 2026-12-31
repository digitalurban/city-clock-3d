"""Look through every shape in the finished city, not the code, for the faults that are easy to miss by eye:
   flags that are stiff boards on a pole, and heads that have no eyes. Run: python3 tools/audit.py"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); import stage
JS = r"""()=>{
 const S=cityClock.scene||cityClock.SCENE, out={boards:[],heads:[],meshes:0,parts:0}, poles=[], plates=[], heads=[], eyes=[], hair=[];
 S.updateMatrixWorld(true); const V=new S.position.constructor();
 S.traverse(m=>{ if(!m.isMesh||!m.geometry||!m.geometry.attributes.position||m.userData.folk) return; const g=m.geometry,P=g.attributes.position,I=g.index,n=I?I.count:P.count; if(n>3e6||n<12) return; out.meshes++;
  const id=new Map(), par=[], key=i=>Math.round(P.getX(i)*2000)+','+Math.round(P.getY(i)*2000)+','+Math.round(P.getZ(i)*2000), find=a=>{while(par[a]!==a)a=par[a]=par[par[a]];return a}, vi=new Int32Array(P.count);
  for(let i=0;i<P.count;i++){const k=key(i);let a=id.get(k);if(a==null){a=par.length;par.push(a);id.set(k,a)}vi[i]=a}
  for(let t=0;t+2<n;t+=3){const a=find(vi[I?I.getX(t):t]),b=find(vi[I?I.getX(t+1):t+1]),c=find(vi[I?I.getX(t+2):t+2]);par[b]=a;par[find(c)]=a}
  const B=new Map(),C=g.attributes.color; for(let i=0;i<P.count;i++){const r=find(vi[i]);let b=B.get(r);if(!b){b=[1e9,1e9,1e9,-1e9,-1e9,-1e9,0,i];B.set(r,b)}const x=P.getX(i),y=P.getY(i),z=P.getZ(i);b[0]=Math.min(b[0],x);b[1]=Math.min(b[1],y);b[2]=Math.min(b[2],z);b[3]=Math.max(b[3],x);b[4]=Math.max(b[4],y);b[5]=Math.max(b[5],z);b[6]++}
  const ins=m.isInstancedMesh; const M=m.matrixWorld, sc=V.setFromMatrixScale(M).x;
  for(const b of B.values()){out.parts++;const w=(b[3]-b[0])*sc,h=(b[4]-b[1])*sc,d=(b[5]-b[2])*sc,c=[(b[0]+b[3])/2,(b[1]+b[4])/2,(b[2]+b[5])/2];V.set(...c).applyMatrix4(M);const q={x:V.x,y:V.y,z:V.z,w,h,d,n:b[6],ins,vis:m.visible,col:C?[C.getX(b[7]),C.getY(b[7]),C.getZ(b[7])].map(v=>Math.round(v*255)):m.material.color&&m.material.color.getHexString(),name:(o=>{const a=[];for(;o&&a.length<4;o=o.parent)a.push(o.name||o.type+(o.count!=null?'#'+o.count:'')+(o.visible?'':'(hidden)'));return a.join('<')})(m)};
   if(Math.max(w,d)<0.24&&h>1.0) poles.push(q); else if(h>0.14&&h<1.4&&Math.max(w,d)>0.25&&Math.max(w,d)<2.6&&Math.min(w,d)<0.09&&b[6]<=40) plates.push(q);
   if(b[6]>60&&h>0.15&&h<0.4&&w/h>0.6&&w/h<1.35&&d/h>0.6&&d/h<1.35&&C){const s=q.col;if(s[0]>60&&s[0]>s[1]*1.12&&s[1]>s[2]*1.1&&s[0]<250) heads.push(q)}
   if(b[6]>30&&h>0.12&&h<0.45&&w<0.5&&d<0.5)hair.push(q);if(h>0.008&&h<0.09&&w<0.09&&d<0.09&&C&&q.col[0]>200&&q.col[1]>190&&q.col[2]>170) eyes.push(q)}
 });
 for(const p of plates){const L=Math.max(p.w,p.d)/2;const o=poles.find(o=>{const r=Math.hypot(o.x-p.x,o.z-p.z),top=o.y+o.h/2;return r>L*0.7&&r<L*1.35&&top-(p.y+p.h/2)<0.6&&top-(p.y+p.h/2)>-0.15&&p.y-p.h/2>o.y});if(o)out.boards.push([p.x,p.y,p.z,p.w,p.h,p.d,JSON.stringify(p.col),p.vis].map(v=>typeof v==='number'?+v.toFixed(2):v))}
 for(const p of heads){if(hair.some(e=>e!==p&&Math.hypot(e.x-p.x,e.z-p.z)<0.07&&e.y-p.y>-0.02&&e.y-p.y<0.16&&e.w>p.w*0.8&&e.w<p.w*1.6&&JSON.stringify(e.col)!==JSON.stringify(p.col))&&!eyes.some(e=>Math.abs(e.x-p.x)<p.h&&Math.abs(e.y-p.y)<p.h&&Math.abs(e.z-p.z)<p.h))out.heads.push([p.x,p.y,p.z,p.h,p.n,JSON.stringify(p.col),p.name].map(v=>typeof v==='number'?+v.toFixed(2):v))}
 return out}"""
if __name__ == '__main__':
    st = stage.Stage(); g = st.open('2027,5,20,12,17,30', (500, 400), 1, '', 'clear', film=True); g.set_default_timeout(0); g.evaluate("__step(6,false,50)")
    # sit in one of everything first, so that the insides are there to look at too
    for f in ("cars.find(c=>c.bus&&!c.hop&&c.active)", "HOP4.c", "cars.find(c=>c.type==='taxi'&&c.active)", "cars.find(c=>c.type==='car'&&c.active&&c.id%3===0)", "trains[0]", "HELIS&&cityClock.HELIS[0]"):
        print(f[:30], g.evaluate("f=>{try{window.__cine=false;const C=cityClock,c=eval('C.'+f);C.startDriving({kind:C.trains.includes(c)?'train':c.air?'sail':'car',ref:c},c.air?undefined:2);__step(3,true,33);return !!C.CAB.on}catch(e){return String(e)}}", f))
    o = g.evaluate(JS); print(o['meshes'], 'meshes', o['parts'], 'parts'); print('STIFF BOARDS ON POLES', len(o['boards'])); [print(' ', b) for b in o['boards']]; print('HEADS WITHOUT EYES', len(o['heads'])); [print(' ', b) for b in o['heads'][:80]]; print(g.errs); st.close()
