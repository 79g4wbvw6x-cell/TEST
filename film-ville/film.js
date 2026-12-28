// Mandat Zéro, « La fenêtre » : une ville dont les immeubles sont des mots. FILM.draw(t) dessine l'instant t.
window.FILM=(()=>{
const T=THREE,PI=Math.PI,{sin,cos,min,max,abs,floor,exp,hypot}=Math;
const cl=(x,a=0,b=1)=>min(b,max(a,x)),mix=(a,b,k)=>a+(b-a)*k,ss=(a,b,x)=>{const u=cl((x-a)/(b-a));return u*u*(3-2*u)},s5=(a,b,x)=>{const u=cl((x-a)/(b-a));return u*u*u*(u*(u*6-15)+10)},v3=(x,y,z)=>new T.Vector3(x,y,z);
let sd=11;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
const DUR=40,L0=240,EC=11,HB=60;
// ---------- les mots, du haut vers le bas de l'affiche : texte, instant où il sort de terre, couleur du toit
const MOTS=[['SANS',13,1],['PISTON',-9,0],['SANS',17,1],['ÉTIQUETTE',17.5,0],['GRATUIT',19.5,1],['MISSIONS',22,0]];
{let z=0;for(const m of MOTS){const w=[...m[0]].reduce((a,c)=>a+LETTRES[c][0],0);m.s=L0/w;m.h=710*m.s;m.acc=/É/.test(m[0])?170*m.s:0;z+=m.acc;m.z0=z;m.z1=z+m.h;z=m.z1+EC}}
const ZP=MOTS[1].z1,DZ=-ZP;for(const m of MOTS){m.z0+=DZ;m.z1+=DZ} // z=0 : pied de PISTON
const AF=[MOTS[0].z0,MOTS[5].z1],AM=(AF[0]+AF[1])/2;
// ---------- matière des façades : fenêtres calculées, une à une
const GL=`float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}`;
const U={t:{value:0},al:{value:0},px:{value:1}};
function facade(col,o={}){const m=new T.MeshStandardMaterial(Object.assign({color:col,roughness:.62,metalness:.05},o));m.userData.u={on:{value:0},hh:{value:HB},to:{value:0}};
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U,m.userData.u);
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec3 f;varying vec3 vf;varying vec3 vw;').replace('#include <begin_vertex>',`#include <begin_vertex>
   vf=f;
   #ifdef USE_INSTANCING
   vec3 sc_=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));vf.x=abs(normal.x)>.5?position.z*sc_.z:position.x*sc_.x;vf.x+=instanceMatrix[3].x*3.+instanceMatrix[3].z*7.;vf.y=(position.y+.5)*sc_.y;vf.z=sc_.y;
   #endif
   vw=normal;`);
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
   varying vec3 vf;varying vec3 vw;uniform float t,al,on,to,hh;${GL}`).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
   if(abs(vw.y)<.5){vec2 c=vec2(3.6,4.),q=vf.xy/c,id=floor(q),p=fract(q)-.5;vec2 fw=fwidth(vf.xy)/c;float net=clamp(1.4-max(fw.x,fw.y)*2.2,0.,1.);
    float r=h1(id),r2=h1(id+7.7),lit=step(r,al*(.35+.65*on));vec2 d=vec2(.31,.33)-abs(p-vec2(0.,.02));float a=clamp(min(d.x/fw.x,d.y/fw.y)+.5,0.,1.);float b=clamp(min((d.x+.05)/fw.x,(d.y+.05)/fw.y)+.5,0.,1.);
    float haut=step(vf.y,vf.z-3.)*step(3.,vf.y);a*=haut;b*=haut;float croix=smoothstep(.0,fw.x*1.5,abs(p.x)-.012);
    vec3 cw=mix(vec3(1.,.50,.17),vec3(1.,.74,.42),r2);if(r2>.93)cw=vec3(.55,.75,1.);float inte=(.55+.9*fract(r*91.))*(1.-.45*smoothstep(-.3,.3,p.y))*(.75+.25*smoothstep(.0,.25,abs(p.x-.1+.2*r2)));
    vec3 e=cw*inte*lit*a*croix*mix(1.5,.85,smoothstep(.02,.0,max(fw.x,fw.y)))+vec3(.004,.008,.020)*a*(1.-lit)*(1.+3.*smoothstep(-.3,.3,p.y+p.x*.5));vec3 moy=vec3(1.,.60,.27)*al*(.25+.75*on)*.26*haut;
    diffuseColor.rgb*=mix(1.,mix(1.,.07,a)*mix(1.,.75,b-a),net);totalEmissiveRadiance+=mix(moy,e,net);
    totalEmissiveRadiance+=vec3(1.,.52,.20)*(.030+.10*on)*exp(-vf.y*.16);
   }else if(vw.y>.5){totalEmissiveRadiance+=diffuseColor.rgb*to;}`)};return m}
// ---------- une lettre = un immeuble
function lettre(c,k,H){const sp=new T.ShapePath();let p0=null;for(const[o,a]of LETTRES[c][1]){const q=a&&a.map(p=>[p[0]*k,p[1]*k]);if(o=='M'){sp.moveTo(...q[0]);p0=q[0]}else if(o=='L'){sp.lineTo(...q[0])}else if(o=='C')sp.bezierCurveTo(...q[0],...q[1],...q[2]);else if(o=='Q'){for(let i=0;i<q.length-1;i++){const e=i==q.length-2?q[i+1]:[(q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2];sp.quadraticCurveTo(...q[i],...e)}}else if(o=='Z')sp.currentPath.closePath()}
 const F=sp.toShapes(true),P=[],N=[],E=[],I=[];let trous=[];
 for(const f of F){const g=f.extractPoints(28);for(const[b,C]of[[1,g.shape],...g.holes.map(h=>[-1,h])]){const A=T.ShapeUtils.area(C)>0?C.slice():C.slice().reverse();if(b<0)trous.push(A.slice());if(b<0)A.reverse();
   let s=0;const n=A.length,lis=i=>{const a=A[(i-1+n)%n],q=A[i%n],e=A[(i+1)%n];return[a,q,e]};
   for(let i=0;i<n;i++){const a=A[i],e=A[(i+1)%n],dx=e.x-a.x,dy=e.y-a.y,l=hypot(dx,dy);if(l<1e-4)continue;const nx=dy/l,ny=-dx/l,v=P.length/3;
     // normale adoucie dans les courbes
     const nm=j=>{const o=A[(j-1+n)%n],q=A[j%n],r=A[(j+1)%n],ax=q.x-o.x,ay=q.y-o.y,bx=r.x-q.x,by=r.y-q.y,la=hypot(ax,ay)||1,lb=hypot(bx,by)||1;if((ax*bx+ay*by)/(la*lb)<.9)return[nx,ny];const mx=ay/la+by/lb,my=-ax/la-bx/lb,m=hypot(mx,my);return[mx/m,my/m]},n1=nm(i),n2=nm(i+1);
     P.push(a.x,0,-a.y,e.x,0,-e.y,e.x,H,-e.y,a.x,H,-a.y);N.push(n1[0],0,-n1[1],n2[0],0,-n2[1],n2[0],0,-n2[1],n1[0],0,-n1[1]);E.push(s,0,H,s+l,0,H,s+l,H,H,s,H,H);I.push(v,v+1,v+2,v,v+2,v+3);s+=l}}
  const G=new T.ShapeGeometry(f,28),gp=G.attributes.position,v=P.length/3;for(let i=0;i<gp.count;i++){P.push(gp.getX(i),H,-gp.getY(i));N.push(0,1,0);E.push(0,H,H)}const ix=G.index.array;for(let i=0;i<ix.length;i++)I.push(v+ix[i])}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('f',new T.Float32BufferAttribute(E,3));g.setIndex(I);return{g,trous}}
const sc=new T.Scene(),cam=new T.PerspectiveCamera(50,9/16,.1,60000);sc.fog=new T.FogExp2(0x0a1128,.0006);
let COUR=null;
for(const[i,m]of MOTS.entries()){m.g=[];let x=-L0/2;[...m[0]].forEach((c,j)=>{const H=HB*(i==1?1:.8+.35*rnd()),{g,trous}=lettre(c,m.s,H),mat=[facade(0x223056),null];const M=mat[0];M.side=T.FrontSide;
  const roof=facade(m[2]?0xd8bc7a:0xf7f3ea,{roughness:.8});g.clearGroups();const nI=g.index.count,n=g.attributes.normal;let k=0;for(k=0;k<nI;k+=3)if(n.getY(g.index.getX(k))>.5)break;
  // murs puis toits, sur deux matières
  const W=[],Rr=[];for(let q=0;q<nI;q+=3)(n.getY(g.index.getX(q))>.5?Rr:W).push(g.index.getX(q),g.index.getX(q+1),g.index.getX(q+2));g.setIndex([...W,...Rr]);g.addGroup(0,W.length,0);g.addGroup(W.length,Rr.length,1);
  const o=new T.Mesh(g,[M,roof]);o.castShadow=o.receiveShadow=true;o.position.set(x,0,m.z1);sc.add(o);m.g.push({o,M,roof,H,j,x:x+LETTRES[c][0]*m.s/2});
  if(i==1&&c=='O'){const t=trous[0],X=t.map(p=>p.x),Y=t.map(p=>p.y);COUR={x:x+(min(...X)+max(...X))/2,z:m.z1-(min(...Y)+max(...Y))/2,n:m.z1-max(...Y),s:m.z1-min(...Y)}}
  x+=LETTRES[c][0]*m.s})}
// ---------- le reste de la ville
const PAS=30,VI=[];for(let i=-46;i<=46;i++)for(let j=-46;j<=46;j++){const x=i*PAS,z=AM+j*PAS;if(abs(x)<L0/2+14&&z>AF[0]-26&&z<AF[1]+22)continue;if(hypot(x,z-AM)>1380||rnd()<.05)continue;const k=rnd();if(k<.45){VI.push([x,z,22,22])}else if(k<.75){VI.push([x-5.8,z,10.4,22],[x+5.8,z,10.4,22])}else VI.push([x,z-5.8,22,10.4],[x,z+5.8,22,10.4])}
const bg=new T.BoxGeometry(1,1,1);bg.setAttribute('f',new T.Float32BufferAttribute(new Float32Array(72),3));const VM=facade(0x1a2544,{roughness:.8}),ville=new T.InstancedMesh(bg,VM,VI.length);{const M=new T.Matrix4();VI.forEach(([x,z,a,b],i)=>{const h=9+34*Math.pow(rnd(),2.2);M.makeScale(a,h,b).setPosition(x,h/2,z);ville.setMatrixAt(i,M)})}ville.castShadow=ville.receiveShadow=true;ville.frustumCulled=false;sc.add(ville);
const REMP=MOTS.map((m,i)=>{if(i==1)return null;const a=m.z0-m.acc-EC/2,b=m.z1+EC/2,n=max(1,Math.round((b-a)/27)),dz=(b-a)/n,L=[];for(let j=0;j<n;j++)for(let q=-4;q<=4;q++){const x=q*PAS,w=22,h=9+30*Math.pow(rnd(),2);if(rnd()<.5)L.push([x,a+dz*(j+.5),w,dz-7,h]);else L.push([x-5.8,a+dz*(j+.5),10.4,dz-7,h],[x+5.8,a+dz*(j+.5),10.4,dz-7,h*.8])}
 const o=new T.InstancedMesh(bg,VM,L.length);o.castShadow=o.receiveShadow=true;o.frustumCulled=false;o.L=L;sc.add(o);return o});
function remp(i,k){const o=REMP[i];if(!o||o.k===k)return;o.k=k;o.visible=k<1;const M=new T.Matrix4();o.L.forEach(([x,z,a,b,h],q)=>{const e=ss(0,1,k*1.5-.5*((q*37%11)/11)),H=h*(1-e)+.02;M.makeScale(a,H,b).setPosition(x,H/2,z);o.setMatrixAt(q,M)});o.instanceMatrix.needsUpdate=true}
// ---------- le sol : rues, lampadaires, voitures, lumière au pied des mots
const GT=1024,GW=420,gc=document.createElement('canvas');gc.width=gc.height=GT;
{const c=gc.getContext('2d'),k=GT/GW;c.fillStyle='#000';c.fillRect(0,0,GT,GT);const forme=()=>{for(const m of MOTS){let x=-L0/2;for(const ch of m[0]){c.beginPath();for(const[o,a]of LETTRES[ch][1]){const q=a&&a.map(p=>[(x+p[0]*m.s+GW/2)*k,(m.z1-p[1]*m.s-AM+GW/2)*k]);if(o=='M')c.moveTo(...q[0]);else if(o=='L')c.lineTo(...q[0]);else if(o=='C')c.bezierCurveTo(...q[0],...q[1],...q[2]);else if(o=='Q'){for(let i=0;i<q.length-1;i++){const e=i==q.length-2?q[i+1]:[(q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2];c.quadraticCurveTo(...q[i],...e)}}else c.closePath()}c.fill('evenodd');x+=LETTRES[ch][0]*m.s}}};
 c.fillStyle='#f00';c.filter='blur(9px)';forme();c.filter='none'}
const GTX=new T.CanvasTexture(gc);GTX.colorSpace=T.NoColorSpace;GTX.anisotropy=8;GTX.flipY=false;
const sol=new T.Mesh(new T.PlaneGeometry(60000,60000).rotateX(-PI/2),new T.MeshStandardMaterial({color:0x141c36,roughness:.9}));sol.receiveShadow=true;
const SU={g:{value:GTX},on:{value:new Float32Array(6)},zb:{value:MOTS.map(m=>new T.Vector2(m.z0-m.acc-EC/2,m.z1+EC/2))},alt:{value:1}};
sol.material.onBeforeCompile=s=>{Object.assign(s.uniforms,U,SU);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vw;').replace('#include <begin_vertex>','#include <begin_vertex>\nvw=position;');
 s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
 varying vec3 vw;uniform sampler2D g;uniform float on[6];uniform vec2 zb[6];uniform float t,al,alt;${GL}
 float pt(vec2 p,float r){float f=length(fwidth(p))*.7+1e-3;return smoothstep(r+f,max(r-f,0.),length(p))*min(1.,r*r/(f*f)*2.+.06);}`).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
 vec2 w=vw.xz;vec2 u=(w-vec2(0.,${AM.toFixed(3)}))/${GW.toFixed(1)}+.5;bool aff=abs(w.x)<${(L0/2+14).toFixed(1)}&&w.y>${(AF[0]-26).toFixed(1)}&&w.y<${(AF[1]+22).toFixed(1)};vec3 e=vec3(0.);
 float ka=0.;if(aff){for(int i=0;i<6;i++)if(w.y>zb[i].x&&w.y<=zb[i].y)ka=on[i];float b=texture2D(g,u).r;e+=vec3(1.,.50,.17)*b*ka*.8;}
 if(ka<.99){vec3 e0=e;e=vec3(0.);vec2 q=(w-vec2(0.,${AM.toFixed(3)}))/${PAS.toFixed(1)};vec2 r=(fract(q)-.5);vec2 id=floor(q);float R=length(w-vec2(0.,${AM.toFixed(3)}));
  // rues : milieu des cases ; une lampe tous les 10
  float rue=max(smoothstep(.13,.0,abs(r.x)),smoothstep(.13,.0,abs(r.y)));e+=vec3(1.,.50,.18)*rue*.10*al;
  vec2 a=vec2(abs(r.x)*${PAS.toFixed(1)}-2.6,(fract(q.y*3.)-.5)*10.),b=vec2((fract(q.x*3.)-.5)*10.,abs(r.y)*${PAS.toFixed(1)}-2.6);e+=vec3(1.,.58,.24)*(pt(a,.5)+pt(b,.5))*2.2*al;
  for(int k=0;k<2;k++){float s=k==0?1.:-1.;float hx=h1(vec2(id.x,3.+s)),hy=h1(vec2(id.y,9.+s));vec2 c1=vec2(r.x*${PAS.toFixed(1)}-s*1.1,(fract(q.y*.34+hx*9.-s*t*(.10+.08*hx))-.5)*88.),c2=vec2((fract(q.x*.34+hy*9.+s*t*(.10+.08*hy))-.5)*88.,r.y*${PAS.toFixed(1)}-s*1.1);vec3 cc=k==0?vec3(1.,.93,.80):vec3(1.,.10,.05);e+=cc*(pt(c1*vec2(1.,.45),.42)+pt(c2*vec2(.45,1.),.42))*2.6*al;}
  e*=exp(-R*.00125);if(aff){float bz=0.;for(int i=0;i<6;i++)if(i!=1)bz=max(bz,step(zb[i].x,w.y)*step(w.y,zb[i].y));e*=max(0.,1.-ka*2.)*.5;}e+=e0;}
 totalEmissiveRadiance+=e*alt;`)};sc.add(sol);
// ---------- la fenêtre
const fen=new T.Group();sc.add(fen);
{const W=3.0,H=3.7,z=COUR.n+.02;fen.position.set(COUR.x,22,z);
 const c=document.createElement('canvas');c.width=900;c.height=1110;const g=c.getContext('2d');let a=g.createRadialGradient(610,330,20,560,480,900);a.addColorStop(0,'#ffe6b0');a.addColorStop(.14,'#ffc06a');a.addColorStop(.5,'#e5823a');a.addColorStop(1,'#8f3d1c');g.fillStyle=a;g.fillRect(0,0,900,1110);
 g.fillStyle='rgba(110,44,18,.42)';g.fillRect(60,150,190,16);g.fillRect(60,330,190,16);[[70,34,130],[108,26,150],[138,30,118],[174,44,140]].forEach(([x,w,h])=>g.fillRect(x,150-h*.72,w,h*.72));[[76,40,120],[120,28,150],[190,34,110]].forEach(([x,w,h])=>g.fillRect(x,330-h*.8,w,h*.8));
 // la personne : assise dans l'embrasure, dos au montant, un genou relevé
 g.strokeStyle=g.fillStyle='#1b1220';g.lineCap=g.lineJoin='round';const tr=(P,w0,w1)=>{const n=60;for(let i=0;i<=n;i++){const u=i/n,q=k=>{const a=P.length==3?(1-u)*(1-u)*P[0][k]+2*u*(1-u)*P[1][k]+u*u*P[2][k]:P[0][k]+(P[1][k]-P[0][k])*u;return a};g.beginPath();g.arc(q(0),q(1),mix(w0,w1,u),0,7);g.fill()}};
 tr([[226,1010],[172,850],[258,662]],112,84);tr([[258,662],[250,720],[310,790]],84,58);tr([[214,640],[260,612],[318,628]],40,34);      // buste
 tr([[262,612],[300,540]],36,34);g.save();g.translate(322,470);g.rotate(.10);g.beginPath();g.ellipse(0,0,78,96,0,0,7);g.fill();g.beginPath();g.moveTo(66,-46);g.bezierCurveTo(82,-22,82,-8,100,18);g.bezierCurveTo(102,28,88,30,86,36);g.bezierCurveTo(94,46,88,56,84,60);g.bezierCurveTo(88,84,66,98,30,92);g.lineTo(0,0);g.closePath();g.fill();g.beginPath();g.ellipse(-26,-26,88,90,.2,0,7);g.fill();g.beginPath();g.ellipse(-104,-66,42,40,0,0,7);g.fill();g.restore();      // tête, chignon
 tr([[250,1020],[450,900],[566,742]],84,56);tr([[566,742],[620,900],[640,1030]],54,36);tr([[640,1050],[740,1066]],32,22);      // genou relevé
 tr([[250,1050],[520,1066],[880,1062]],70,50);      // jambe allongée
 tr([[296,700],[372,800],[470,742]],50,36);tr([[470,742],[545,712],[600,722]],34,22);      // bras posé sur le genou
 const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;const v=new T.Mesh(new T.PlaneGeometry(W,H),new T.MeshBasicMaterial({map:tx,fog:false}));v.position.z=.12;fen.add(v);fen.v=v;
 const cm=new T.MeshStandardMaterial({color:0x2c3a63,roughness:.5}),b=(w,h,d,x,y,zz)=>{const m=new T.Mesh(new T.BoxGeometry(w,h,d),cm);m.position.set(x,y,zz);m.castShadow=m.receiveShadow=true;fen.add(m)};
 b(.24,H+.48,.7,-W/2-.12,0,.32);b(.24,H+.48,.7,W/2+.12,0,.32);b(W+.48,.24,.7,0,H/2+.12,.32);b(W+1.0,.26,1.15,0,-H/2-.13,.5);b(.07,H,.10,.98,0,.20);b(W,.07,.10,0,1.12,.20)
 const pl=new T.PointLight(0xffa24a,60,26,1.8);pl.position.set(0,0,1.6);fen.add(pl);fen.pl=pl}
// ---------- la France, la nuit
const FK=700,fr=(()=>{const n=FRANCE.length,p=new Float32Array(n*3),a=new Float32Array(n*2);FRANCE.forEach((q,i)=>{p.set([q[0]*FK,20,-q[1]*FK],i*3);a.set([q[2],rnd()],i*2)});const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('a',new T.BufferAttribute(a,2));
 const m=new T.ShaderMaterial({uniforms:{k:{value:0},px:U.px,t:U.t,w:{value:0}},transparent:true,depthWrite:false,depthTest:false,blending:T.AdditiveBlending,vertexShader:'attribute vec2 a;uniform float k,px,t,w;varying float v;varying vec3 c;void main(){vec4 m=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;float d=length(position.xz)/4500.;float o=smoothstep(d*.9,d*.9+.25,w);gl_PointSize=max(1.5,(1.3+pow(a.x,3.)*2.6)*px/1920.*1.9);v=k*o*(.35+a.x*.75)*(.85+.15*sin(t*3.+a.y*60.))*(1.+1.5*exp(-pow((w-d*.9-.12)*9.,2.)));c=mix(vec3(1.,.55,.2),vec3(1.,.86,.62),a.y*.6);}',fragmentShader:'varying float v;varying vec3 c;void main(){float r=length(gl_PointCoord-.5)*2.;if(r>1.)discard;gl_FragColor=vec4(c*v*(exp(-r*r*5.)*.7+exp(-r*r*30.)*1.2),1.);}'});
 const o=new T.Points(g,m);o.frustumCulled=false;o.renderOrder=9;sc.add(o);return o})();
// ---------- lumières
const lune=new T.DirectionalLight(0x9db8ff,1.5);lune.castShadow=true;lune.shadow.mapSize.set(4096,4096);lune.shadow.bias=-.0008;lune.shadow.normalBias=.4;sc.add(lune,lune.target);const ciel=new T.HemisphereLight(0x6f8fe0,0x1b1a33,.75);sc.add(ciel);
// ---------- caméra : elle ne coupe jamais
const X0=COUR.x,Zn=COUR.n,CLE=[ // t, position, visée
 [0,[X0,22,Zn+4.6],[X0,22.05,Zn]],[2.6,[X0,22,Zn+6.6],[X0,22.1,Zn]],[6.2,[X0+.5,31,Zn+23.5],[X0,24,Zn]],[8.0,[X0,88,Zn+27],[X0,18,Zn+9]],[10.4,[2,590,52],[0,0,-30]],[12.6,[0,560,44],[0,0,-32]],
 [14.6,[-34,560,250],[0,10,-46]],[16.6,[-52,560,262],[0,8,-26]],[18.8,[44,570,330],[0,5,42]],[21.0,[58,570,372],[0,5,84]],[23.4,[-14,650,372],[0,0,AM+46]],[26.0,[0,700,AM+60],[0,0,AM+14]],[27.4,[0,800,AM+22],[0,0,AM]]];
const he=(q,t)=>{let i=0;while(i<CLE.length-2&&t>CLE[i+1][0])i++;const a=CLE[i],b=CLE[i+1],p=CLE[max(0,i-1)],n=CLE[min(CLE.length-1,i+2)],h=b[0]-a[0],u=cl((t-a[0])/h);return v3(...[0,1,2].map(k=>{const y=q==1&&k==1,g=x=>y?Math.log(x[q][k]):x[q][k],A=g(a),B=g(b),sl=(m,o,r)=>{const d1=(g(o)-g(m))/(o[0]-m[0]),d2=(g(r)-g(o))/(r[0]-o[0]);return d1*d2<=0?0:2*d1*d2/(d1+d2)},ma=i?sl(p,a,b):0,mb=i<CLE.length-2?sl(a,b,n):(y?.12:0),u2=u*u,u3=u2*u,r=(2*u3-3*u2+1)*A+(u3-2*u2+u)*h*ma+(-2*u3+3*u2)*B+(u3-u2)*h*mb;return y?exp(r):r}))};
const HF=19200;function camera(t){if(t<=27.4)return[he(1,t),he(2,t)];const k=s5(26.6,32.2,t),k0=s5(26.6,32.2,27.4),u=(k-k0)/(1-k0),y=800*Math.pow(HF/800,u),d=ss(27.4,31,t);return[v3(0,y,mix(AM+22,-280,d)+ (1-d)*0),v3(0,0,mix(AM,-300,d))]}
// ---------- textes et logo
const TX=[[.7,2.9,['Tu as entre','16 et 25 ans.'],1580],[3.4,6.4,['Et des idées pour','changer les choses.'],1590],[9.6,12.7,['Mais on te dit','qu’il faut un'],470],[14.0,16.5,['Nous, on a construit','l’inverse.'],1560],[19.7,21.6,['Pas de parti.','Pas de cotisation.'],1560],[22.4,25.2,['Tu fais des missions.','À chacune, tu avances.'],1590],[28.6,31.6,['Avec ou sans réseau.','Partout en France.'],240]];
const cvs=()=>{const c=document.createElement('canvas');c.width=1080;c.height=1920;return c},tc=cvs(),tg=tc.getContext('2d'),ttx=new T.CanvasTexture(tc),lc=cvs(),lg=lc.getContext('2d'),ltx=new T.CanvasTexture(lc);for(const x of[ttx,ltx]){x.generateMipmaps=false;x.minFilter=T.LinearFilter;x.colorSpace=T.NoColorSpace}let cur=-1;
function ecrit(i){if(cur===i)return;cur=i;tg.clearRect(0,0,1080,1920);const[,,L,y]=TX[i];tg.textAlign='center';tg.textBaseline='middle';for(const p of[0,1]){tg.shadowColor=p?'rgba(5,9,24,.6)':'rgba(5,9,24,.85)';tg.shadowBlur=p?12:80;tg.fillStyle='#f7f3ea';L.forEach((l,k)=>{let s=116;tg.font=s+'px MZserif';while(tg.measureText(l).width>950)tg.font=(--s)+'px MZserif';tg.fillText(l,540,y+k*128)})}ttx.needsUpdate=true}
const LX=130,LY=610,LW=820,LK=LW/578.8,PTS=[];[[9.5,5,2],[16.5,9,6],[23.5,13,3]].forEach(([r,n,g])=>{for(let i=0;i<n;i++){const a=PI*i/(n-1);PTS.push([LX+(289.42-4.705*r*cos(a))*LK,LY+(146.09-4.705*r*sin(a))*LK,i==g])}});const RP=2.45*4.705*LK;
const DEP=(()=>{const C=FRANCE.filter(q=>q[2]>1.15),O=[];while(O.length<27){let b=null,bd=-1;for(let i=0;i<60;i++){const c=C[floor(rnd()*C.length)],d=O.length?min(...O.map(o=>hypot(o[0]-c[0],o[1]-c[1]))):1;if(d>bd){bd=d;b=c}}O.push(b)}const o=O.slice().sort((a,b)=>a[0]-b[0]),R=PTS.map((p,i)=>i).sort((a,b)=>PTS[a][0]-PTS[b][0]),r=[];R.forEach((i,k)=>r[i]=o[k]);return r})();
// ---------- rendu
let R,RT,B=[],qs,qc,qm,Hh=0;const fs=(f,u)=>new T.ShaderMaterial({vertexShader:'varying vec2 u;void main(){u=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:f,uniforms:u,depthTest:false,depthWrite:false});
const mBr=fs('varying vec2 u;uniform sampler2D s;uniform vec2 p;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec3 a=min(texture2D(s,u+(vec2(i==0||i==2?-.5:.5,i<2?-.5:.5))*p*2.).rgb,vec3(8.));float l=max(a.r,max(a.g,a.b));c+=a*smoothstep(.6,1.6,l);}gl_FragColor=vec4(c*.25,1.);}',{s:{value:null},p:{value:new T.Vector2()}});
const mBl=fs('varying vec2 u;uniform sampler2D s;uniform vec2 p;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-7;i<=7;i++){float k=exp(-float(i*i)/18.);c+=texture2D(s,u+float(i)*p).rgb*k;w+=k;}gl_FragColor=vec4(c/w,1.);}',{s:{value:null},p:{value:new T.Vector2()}});
const mCo=fs(`varying vec2 u;uniform sampler2D s,b0,b1,b2,tx,lo;uniform float ta,la,nv,nr,g,pa;uniform vec4 pt[27];
 vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
 void main(){vec3 c=texture2D(s,u).rgb+texture2D(b0,u).rgb*.20+texture2D(b1,u).rgb*.16+texture2D(b2,u).rgb*.16;c=aces(c*1.25);c=pow(c,vec3(1./2.2));vec2 v=(u-.5)*vec2(.85,1.);c*=1.-.42*pow(dot(v,v)*2.,1.4);c=mix(c,vec3(.0785,.106,.1765),nv);c*=nr;
 vec4 a=texture2D(tx,u);c=mix(c,a.rgb/max(a.a,1e-3),a.a*ta);vec2 P=vec2(u.x,1.-u.y)*vec2(1080.,1920.);float f=fwidth(P.y);for(int i=0;i<27;i++){float d=length(P-pt[i].xy);vec3 k=pt[i].w>.5?vec3(.847,.737,.478):vec3(.969,.953,.918);c+=k*exp(-d*d/(pt[i].z*pt[i].z*7.))*.35*pa*(1.-nv);c=mix(c,k,clamp((pt[i].z-d)/f+.5,0.,1.)*pa);}
 a=texture2D(lo,u);c=mix(c,a.rgb/max(a.a,1e-3),a.a*la);c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+g)*43758.5453)-.5)/255.;gl_FragColor=vec4(c,1.);}`,{s:{value:null},b0:{value:null},b1:{value:null},b2:{value:null},tx:{value:ttx},lo:{value:ltx},ta:{value:0},la:{value:0},nv:{value:0},nr:{value:1},g:{value:0},pa:{value:0},pt:{value:PTS.map(()=>new T.Vector4())}});
function init(canvas){R=new T.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:!!FILM.capture,powerPreference:'high-performance',logarithmicDepthBuffer:false});R.outputColorSpace=T.LinearSRGBColorSpace;R.toneMapping=T.NoToneMapping;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;qs=new T.Scene();qc=new T.OrthographicCamera(-1,1,1,-1,0,1);qm=new T.Mesh(new T.PlaneGeometry(2,2),mBr);qm.frustumCulled=false;qs.add(qm)}
function taille(h){h=Math.round(h/16)*16;if(h===Hh)return;Hh=h;const w=Math.round(h*9/16);R.setPixelRatio(1);R.setSize(w,h,false);RT?.dispose();RT=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,samples:4});B.forEach(b=>b.forEach(x=>x.dispose()));B=[4,8,24].map(d=>[0,1].map(()=>new T.WebGLRenderTarget(w/d|0,h/d|0,{type:T.HalfFloatType})))}
const passe=(m,t)=>{qm.material=m;R.setRenderTarget(t);R.render(qs,qc)};
const pousse=u=>u<=0?0:u>=1?1:1-Math.pow(1-u,3.2)*cos(u*5.2);
function draw(t){t=cl(t,0,DUR);const[cp,cq]=camera(t);U.t.value=t;U.px.value=Hh;const vie=ss(13,24,t);U.al.value=mix(.10,.30,ss(6,11,t))+.32*vie;
 MOTS.forEach((m,i)=>remp(i,Math.round(cl((t-m[1]+.75)/.9)*60)/60));
 MOTS.forEach((m,i)=>{let tot=0;for(const l of m.g){const a=i==1?1:pousse((t-m[1]-l.j*.07)/1.25);l.o.scale.y=max(.001,a);l.o.visible=a>0&&t<31.4;const on=i==1?mix(.0,1,ss(13,15,t)):ss(.2,1,a);l.M.userData.u.on.value=on;l.roof.userData.u.to.value=i==1?mix(.05,.30,ss(13.2,15,t))+.10*ss(8.5,10.4,t):.42*ss(.1,.8,a)+.5*(a>0?exp(-max(0,t-m[1]-l.j*.07)*2.2):0);tot+=i==1?mix(.35,1,ss(13,15,t))*ss(5,9,t):ss(0,.6,a)*(1+1.2*exp(-max(0,t-m[1])*2))}SU.on.value[i]=tot/m.g.length});
 const alt=cp.y;sc.fog.density=.0009/(1+alt/260);sc.fog.color.setRGB(.018,.032,.085);sc.background=new T.Color(.012,.022,.06);
 const E=alt<90?70:360,c=alt<90?v3(X0,0,Zn+10):v3(0,0,AM*ss(12,18,t)-(1-ss(12,18,t))*30);lune.target.position.copy(c);lune.position.copy(c).add(v3(-.42,.80,.40).multiplyScalar(500));const o=lune.shadow.camera;if(o.right!==E){o.left=o.bottom=-E;o.right=o.top=E;o.near=100;o.far=1100;o.updateProjectionMatrix()}lune.intensity=mix(.55,1.55,ss(5,9.5,t));ciel.intensity=mix(.45,.8,ss(4,9,t));
 const al=ss(.05,.35,t)*(1+.9*exp(-Math.pow((t-.35)*5,2)));fen.v.material.color.setScalar(1.05*al);fen.pl.intensity=70*al;fen.visible=alt<900;
 const loin=ss(2200,9000,alt);ville.visible=alt<7000;SU.alt.value=1-ss(2600,7000,alt);sol.visible=alt<9000;fr.visible=t>27.6;fr.material.uniforms.k.value=ss(1500,6000,alt)*(1-ss(33.0,34.2,t));fr.material.uniforms.w.value=mix(0,1.6,ss(28.6,32.4,t));
 cam.near=alt<90?.1:alt<2000?20:200;cam.far=alt<2000?9000:60000;cam.updateProjectionMatrix();cam.position.copy(cp);cam.up.set(0,1,0);if(abs(cp.x-cq.x)+abs(cp.z-cq.z)<alt*.01)cam.up.set(0,0,-1);cam.lookAt(cq);cam.updateMatrixWorld();
 R.setRenderTarget(RT);R.render(sc,cam);
 mBr.uniforms.s.value=RT.texture;mBr.uniforms.p.value.set(1/RT.width,1/RT.height);passe(mBr,B[0][0]);let src=B[0][0].texture;for(const[a,c]of B){mBl.uniforms.s.value=src;mBl.uniforms.p.value.set(1.2/a.width,0);passe(mBl,c);mBl.uniforms.s.value=c.texture;mBl.uniforms.p.value.set(0,1.2/a.height);passe(mBl,a);src=a.texture}
 const u=mCo.uniforms;u.s.value=RT.texture;u.b0.value=B[0][0].texture;u.b1.value=B[1][0].texture;u.b2.value=B[2][0].texture;let ta=0;TX.forEach((x,n)=>{if(t>=x[0]&&t<=x[1]){ecrit(n);ta=ss(x[0],x[0]+.3,t)*(1-ss(x[1]-.3,x[1],t))}});u.ta.value=ta;
 PTS.forEach((p,i)=>{const d=DEP[i],q=v3(d[0]*FK,20,-d[1]*FK).project(cam),a=[(q.x*.5+.5)*1080,(.5-q.y*.5)*1920],k=s5(32.3+(i%9)*.05,34.4+(i%9)*.05,t),b=sin(k*PI)*(i%2?1:-1)*90;u.pt.value[i].set(mix(a[0],p[0],k)+b*.6,mix(a[1],p[1],k)-abs(b),mix(5,RP,ss(.1,1,k))*ss(31.4,32.2,t),p[2]?1:0)});u.pa.value=t>31.4?1:0;
 u.nv.value=ss(33,34.6,t);u.la.value=ss(34.5,35.2,t);u.nr.value=ss(-.05,.1,t);u.g.value=t%1;passe(mCo,null)}
async function polices(b=''){await Promise.all([['MZserif','serif-r.ttf'],['MZital','serif.ttf'],['MZsans','geist6.ttf']].map(async([n,f])=>{try{const x=new FontFace(n,`url(${b}${f})`);await x.load();document.fonts.add(x)}catch(e){}}));cur=-1;
 const im=new Image();im.src=LOGO;await im.decode();lg.clearRect(0,0,1080,1920);lg.drawImage(im,LX,LY,LW,LW*301.2/578.8);lg.textAlign='center';lg.fillStyle='#f7f3ea';lg.font='80px MZserif';lg.fillText('Ta première mission :',540,1240);lg.fillText('clique sur le compte.',540,1336);ltx.needsUpdate=true}
return{init,taille,draw,polices,DUR,get h(){return Hh}}})();
