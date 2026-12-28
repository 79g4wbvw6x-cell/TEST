// Mandat Zéro, le film : tout est calculé en direct. FILM.draw(t) dessine l'instant t (secondes).
window.FILM=(()=>{
const T=THREE,PI=Math.PI,{sin,cos,min,max,abs,floor,exp,hypot}=Math;
const cl=(x,a=0,b=1)=>min(b,max(a,x)),mix=(a,b,k)=>a+(b-a)*k,ss=(a,b,x)=>{const u=cl((x-a)/(b-a));return u*u*(3-2*u)},sss=(a,b,x)=>{const u=cl((x-a)/(b-a));return u*u*u*(u*(u*6-15)+10)};
const v3=(x,y,z)=>new T.Vector3(x,y,z),mixv=(a,b,k)=>a.clone().lerp(b,k);
let sd=7;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
const DUR=48,RB=.45,N=34,T0=16,HOP=.5,HY=60,KH=5,FIN=T0+(N-1)*HOP; // FIN = 32.5 : arrivée en haut
const POSE=37;                                  // la bille prend sa place, tout s'allume
// ---------- bruit
const NZ=256,nz=(()=>{const g=new Float32Array(NZ*NZ),o=new Uint8Array(NZ*NZ*4);
  for(let c=0;c<4;c++){g.fill(0);let am=1,tot=0;for(let p=4<<(c>1?1:0);p<=128;p*=2){const G=new Float32Array(p*p).map(rnd);for(let y=0;y<NZ;y++)for(let x=0;x<NZ;x++){const u=x/NZ*p,v=y/NZ*p,i=floor(u),j=floor(v),a=u-i,b=v-j,f=a*a*(3-2*a),h=b*b*(3-2*b),q=(m,n)=>G[(n%p)*p+m%p];g[y*NZ+x]+=am*mix(mix(q(i,j),q(i+1,j),f),mix(q(i,j+1),q(i+1,j+1),f),h)}tot+=am;am*=.52}
    let lo=9,hi=-9;for(const v of g){lo=min(lo,v);hi=max(hi,v)}for(let i=0;i<g.length;i++)o[i*4+c]=(g[i]-lo)/(hi-lo)*255}
  return o})();
const noise=new T.DataTexture(nz,NZ,NZ,T.RGBAFormat);noise.wrapS=noise.wrapT=T.RepeatWrapping;noise.magFilter=T.LinearFilter;noise.minFilter=T.LinearMipmapLinearFilter;noise.generateMipmaps=true;noise.needsUpdate=true;
function tex(f,srgb){const n=512,d=new Uint8Array(n*n*4),q=(x,y,c)=>nz[(((y%NZ)+NZ)%NZ*NZ+((x%NZ)+NZ)%NZ)*4+c]/255;for(let y=0;y<n;y++)for(let x=0;x<n;x++){const c=f(x/2|0,y/2|0,q,x,y);for(let k=0;k<3;k++)d[(y*n+x)*4+k]=cl(c[k])*255;d[(y*n+x)*4+3]=255}const t=new T.DataTexture(d,n,n);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=8;if(srgb)t.colorSpace=T.SRGBColorSpace;t.needsUpdate=true;return t}
const marbre=tex((x,y,q)=>{const w=q(x,y,0)*40|0,a=abs(q(x+w,y+w,1)-.5),v=1-exp(-a*26),f=q(x*2,y*2,2);const l=.80+.13*f-.26*(1-v)*q(x+90,y+31,3);return[l,l*.985,l*.955]},true);
const brosse=tex((x,y,q,X)=>{const l=.45+.35*nz[((X*7)%256)*4]/255+.2*q(x,y,1);return[l,l,l]});
// ---------- ciel
const G0=`uniform vec3 uz,uh,ug,us;uniform float usk,uet,ut;uniform sampler2D no;
vec3 ciel(vec3 d,float net){float y=max(d.y,0.);vec3 c=mix(uh,uz,1.-exp(-y*4.2));float a=max(dot(normalize(vec3(d.x,0.,d.z)+1e-5),vec3(0.,0.,-1.)),0.);
 c+=ug*(1.-.62*usk)*pow(a,5.)*exp(-y*6.5);float m=max(dot(d,normalize(us)),0.);c+=ug*usk*(.42*pow(m,30.)+1.6*pow(m,260.));
 if(net>.5){c+=vec3(1.,.82,.55)*usk*26.*smoothstep(.99955,.99972,m);
  vec2 p=d.xz/(d.y+.12);float n=texture2D(no,p*.045+ut*.0004).r*.6+texture2D(no,p*vec2(.16,.07)).g*.4;c=mix(c,mix(uh,ug,.45)*1.05,smoothstep(.55,.85,n)*smoothstep(.02,.22,d.y)*.55*usk);}
 return c;}`;
const U={uz:{value:v3(0,0,0)},uh:{value:v3(0,0,0)},ug:{value:v3(0,0,0)},us:{value:v3(.12,.1,-1)},usk:{value:0},uet:{value:1},ut:{value:0},no:{value:noise}};
const shader=(vs,fs,u={},o={})=>new T.ShaderMaterial(Object.assign({vertexShader:vs,fragmentShader:fs,uniforms:Object.assign({},U,u)},o));
const cielV='varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}';
const dome=new T.Mesh(new T.SphereGeometry(500,48,32),shader(cielV,G0+'varying vec3 d;void main(){gl_FragColor=vec4(ciel(normalize(d),1.),1.);}',{},{side:T.BackSide,depthWrite:false}));dome.frustumCulled=false;dome.renderOrder=-10;
const sc=new T.Scene();sc.add(dome);sc.fog=new T.FogExp2(0,.0045);
const envS=new T.Scene(),domeE=new T.Mesh(dome.geometry,shader('varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',G0+'varying vec3 d;void main(){vec3 n=normalize(d);vec3 c=ciel(n,0.);if(n.y<0.)c=mix(uh*.45,uz*.4,min(1.,-n.y*3.));gl_FragColor=vec4(c,1.);}',{},{side:T.BackSide}));envS.add(domeE);
// ---------- matières
const std=(c,r,m,o={})=>new T.MeshStandardMaterial(Object.assign({color:c,roughness:r,metalness:m},o));
const NUIT=std(0x26345e,.42,.75,{roughnessMap:brosse}),OR=std(0xe0a04a,.26,1),PIE=std(0xffffff,.42,0,{map:marbre}),PIE2=std(0xf3ece0,.5,0,{map:marbre}),SOM=std(0x141b2d,.35,.6);
const lum=(c,k)=>new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(k),toneMapped:false,fog:false});
const ombre=(o,c=true,r=true)=>{o.castShadow=c;o.receiveShadow=r;return o},add=o=>(sc.add(o),o);
// ---------- la porte
function arc(r0,r1,h,bas=-2){const s=new T.Shape();s.moveTo(r0,bas);s.lineTo(r1,bas);s.lineTo(r1,h);s.absarc(0,h,r1,0,PI,false);s.lineTo(-r1,bas);s.lineTo(-r0,bas);s.lineTo(-r0,h);s.absarc(0,h,r0,PI,0,true);s.lineTo(r0,bas);return s}
const ext=(s,d,b=.08,cs=64)=>{const g=new T.ExtrudeGeometry(s,{depth:d,bevelEnabled:b>0,bevelSize:b,bevelThickness:b,bevelSegments:3,curveSegments:cs});return g};
const porte=add(new T.Group()),HP=19;
{let r=5;const R=[[.9,2.2],[.9,3.0],[.9,3.8]];for(const[e,d]of R){const m=ombre(new T.Mesh(ext(arc(r,r+e,HP),d,.10),NUIT));m.position.z=-d/2;porte.add(m);r+=e+.22}
 const f=ombre(new T.Mesh(ext(arc(r,r+.16,HP),4.6,.05),OR));f.position.z=-2.3;porte.add(f);r+=.34;
 for(let i=0;i<7;i++){const m=ombre(new T.Mesh(ext(arc(r,r+.22,HP),3.6,.05),NUIT));m.position.z=-1.8;porte.add(m);r+=.46}
 const c=ombre(new T.Mesh(ext(arc(r,r+2.0,HP),5.4,.16),NUIT));c.position.z=-2.7;porte.add(c);
 const fd=ombre(new T.Mesh(ext(arc(5.1,r+.3,HP),1.2,0),SOM));fd.position.z=-.6;porte.add(fd);
 for(const s of[-1,1]){const g=ombre(new T.Mesh(ext((()=>{const q=new T.Shape();q.moveTo(s*.05,-2);q.lineTo(s*5,-2);q.lineTo(s*5,15);q.lineTo(s*.05,15);return q})(),.5,.05),NUIT));g.position.z=-.3;porte.add(g);
  for(let i=0;i<5;i++){const b=ombre(new T.Mesh(new T.BoxGeometry(.16,14,.24),NUIT));b.position.set(s*(.9+i*.85),7.4,.36);porte.add(b)}
  const p=ombre(new T.Mesh(new T.CylinderGeometry(.09,.09,5,20),OR));p.position.set(s*.42,6,.75);porte.add(p)}
 const li=ombre(new T.Mesh(new T.BoxGeometry(10,.5,1.6),OR));li.position.set(0,15.2,.2);porte.add(li)}
const DEDANS=lum(0xffa04a,1.6),ded=new T.Mesh(new T.ShapeGeometry((()=>{const q=new T.Shape();q.moveTo(-5,15.4);q.lineTo(5,15.4);q.lineTo(5,HP);q.absarc(0,HP,5,0,PI,false);return q})(),64),DEDANS);ded.position.z=-.4;porte.add(ded);
const fente=new T.Mesh(new T.PlaneGeometry(.1,15),lum(0xffa04a,3));fente.position.set(0,7.5,-.1);porte.add(fente);
// ascenseur
const asc=new T.Group();porte.add(asc);for(const s of[-1,1]){const p=ombre(new T.Mesh(new T.CylinderGeometry(.13,.13,20,24),OR));p.position.set(s*2.5,9,3.2);porte.add(p)}
{const p=ombre(new T.Mesh(new T.CylinderGeometry(2.3,2.1,.35,64),OR));asc.add(p);const h=new T.Mesh(new T.CircleGeometry(1.9,48),lum(0xffb060,2.2));h.rotation.x=PI/2;h.position.y=-.2;asc.add(h)}
const PERLE=std(0xf6efe4,.3,.1,{emissive:0x9fb4ff,emissiveIntensity:.25}),autres=[0,1,2].map(i=>{const m=ombre(new T.Mesh(new T.SphereGeometry(.62,48,32),PERLE));m.position.set((i-1)*1.35,.8,i==1?-.5:.35);asc.add(m);return m});
// ---------- l'escalier
const AN=i=>PI/2-2*PI*i/(N-1),RA=i=>mix(25,13.2,ss(0,1,i/(N-1))),YM=i=>mix(1,HY,i/(N-1));
const mg=(()=>{const s=new T.Shape(),w=2.1,d=1.45,q=.18;s.moveTo(-w+q,-d);s.lineTo(w-q,-d);s.quadraticCurveTo(w,-d,w,-d+q);s.lineTo(w,d-q);s.quadraticCurveTo(w,d,w-q,d);s.lineTo(-w+q,d);s.quadraticCurveTo(-w,d,-w,d-q);s.lineTo(-w,-d+q);s.quadraticCurveTo(-w,-d,-w+q,-d);const g=ext(s,.42,.05,8);g.rotateX(-PI/2);g.translate(0,-.47,0);const u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*.16,u.getY(i)*.16);return g})();
const marches=add(ombre(new T.InstancedMesh(mg,PIE,N)));marches.frustumCulled=false;
const lg=new T.BoxGeometry(4.0,.07,2.75);const lis=add(new T.InstancedMesh(lg,new T.MeshBasicMaterial({color:0xffffff,fog:true}),N));lis.frustumCulled=false;lis.setColorAt(0,new T.Color(1,1,1));
const fr=x=>{const u=cl(x);return u===1?1:1-Math.pow(1-u,4)*cos(u*7)};
const sortie=(i,t)=>fr((t-(T0+i*HOP-min(2.9,1.55+i*.16)))/1.35);
const M4=new T.Matrix4(),QQ=new T.Quaternion(),UP=v3(0,1,0),UN=v3(1,1,1),CO=new T.Color();
// ---------- l'hémicycle dans le ciel
const hem=add(new T.Group());hem.position.y=HY;
const anneau=(r0,r1,h,y,m,b=.05)=>{const s=new T.Shape();s.absarc(0,0,r1,0,PI,false);s.absarc(0,0,r0,PI,0,true);const g=ext(s,h-2*b,b,96);g.rotateX(-PI/2);g.translate(0,y+b,0);const u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*.12,u.getY(i)*.12);const o=ombre(new T.Mesh(g,m));hem.add(o);return o};
{const d=ombre(new T.Mesh(new T.CylinderGeometry(12,12,.6,128),PIE2));d.position.y=-.3;hem.add(d);const g=ombre(new T.Mesh(new T.CylinderGeometry(12.12,12.12,.16,128),OR));g.position.y=-.36;hem.add(g);
 const P=[];for(let i=0;i<=24;i++){const a=i/24*PI/2;P.push(new T.Vector2(11.4*cos(a)+.001,-.6-7*sin(a)))}const b=ombre(new T.Mesh(new T.LatheGeometry(P.reverse(),96),PIE2));hem.add(b)}
const RG=[.62,.98,1.34],HG=[.35,.95,1.55];RG.forEach((R,j)=>{anneau((R-.17)*KH,(R+.18)*KH+(j<2?.6:.5),HG[j]+.0,0,PIE);anneau((R-.176)*KH,(R-.170)*KH,.05,HG[j]-.02,OR,.01)});
{const n=15;for(let i=0;i<n;i++){const a=PI*i/(n-1),x=10.4*cos(a),z=-10.4*sin(a);const c=ombre(new T.Mesh(new T.CylinderGeometry(.34,.40,8.4,40),PIE));c.position.set(x,4.2,z);hem.add(c);for(const[y,h,r]of[[.2,.4,.56],[8.3,.35,.55]]){const b=ombre(new T.Mesh(new T.CylinderGeometry(r,r,h,40),y<1?PIE:OR));b.position.set(x,y,z);hem.add(b)}}
 anneau(9.7,11.1,1.0,8.45,PIE,.08);anneau(9.6,11.2,.14,9.45,OR,.03)}
const places=[];RG.forEach((R,j)=>{const n=[7,9,11][j],g=[3,7,1][j];for(let q=0;q<n;q++){const a=PI*q/(n-1);places.push({x:-R*cos(a)*KH,z:-R*sin(a)*KH,y:HG[j],or:q==g,moi:j==0&&q==3})}});
const MOI=places.find(p=>p.moi);
{const cg=new T.TorusGeometry(.6,.07,16,64);cg.rotateX(PI/2);for(const p of places){const c=ombre(new T.Mesh(cg,OR));c.position.set(p.x,p.y+.03,p.z);hem.add(c);
  p.mat=new T.MeshStandardMaterial({color:0xe9e2d6,roughness:.35,emissive:p.or?0xff9a20:0xffdca0,emissiveIntensity:0});if(!p.moi){p.o=ombre(new T.Mesh(new T.SphereGeometry(.52,48,32),p.mat));p.o.position.set(p.x,p.y+.45,p.z);hem.add(p.o)}
  p.d=hypot(p.x-MOI.x,p.z-MOI.z)}
 }
const vide=new T.Mesh((()=>{const g=new T.RingGeometry(.50,.60,64);g.rotateX(-PI/2);return g})(),lum(0xffa030,1));vide.position.set(MOI.x,MOI.y+.02,MOI.z);hem.add(vide);
// ---------- la bille
const BM=lum(0xffc070,1),bille=add(new T.Mesh(new T.SphereGeometry(RB,64,48),BM)),bl=add(new T.PointLight(0xffb060,60,60,2));
function pas(t){return (t-T0)/HOP}
function pos(t){
  if(t<T0-HOP)return v3(0,RB+.04*sin(t*2.1)*ss(1,2,t),29+ (t>14?0:0));
  const u=pas(t),A=v3(0,RB,29),pt=i=>i<0?A:v3(cos(AN(i))*RA(i),YM(i)+RB,sin(AN(i))*RA(i));
  if(u<N-1){const i=floor(u),f=u-i,a=pt(i),b=pt(i+1),k=i<0?f:f;let p;if(i<0)p=mixv(a,b,k);else{const an=mix(AN(i),AN(i+1),k),r=mix(RA(i),RA(i+1),k);p=v3(cos(an)*r,mix(a.y,b.y,k),sin(an)*r)}p.y+=4*(i<0?1.5:1.15)*f*(1-f);return p}
  const D=v3(0,HY+RB,13.2),E=v3(0,HY+RB,1.2),F=v3(MOI.x,HY+MOI.y+.45,MOI.z);
  if(t<POSE-.7){return mixv(D,E,sss(FIN,POSE-.7,t))}
  const f=cl((t-(POSE-.7))/.7),p=mixv(E,F,f);p.y+=4*1.3*f*(1-f);return p}
const lisse=(t,w=.5)=>{const p=v3(0,0,0);let s=0;for(let i=-4;i<=4;i++){const k=exp(-i*i/6);p.addScaledVector(pos(t+i*w/4),k);s+=k}return p.multiplyScalar(1/s)};
// ---------- caméra
const CAM=[ // t, position, visée
 [0,[.5,.62,32.6],[0,.95,20]],[2.8,[.9,.8,36.0],[0,1.8,20]],[5.2,[2.0,1.5,46],[0,7.5,0]],[8.2,[3.2,2.2,57],[0,13.6,0]],[11.8,[-3.6,2.4,55],[0,13.8,0]],[14.6,[-3.4,1.9,50],[0,10.5,6]],[16.4,[-2.6,2.0,49],[0,8.5,12]]];
function cle(t){let i=0;while(i<CAM.length-2&&t>CAM[i+1][0])i++;const a=CAM[i],b=CAM[i+1],p=CAM[max(0,i-1)],n=CAM[min(CAM.length-1,i+2)],h=b[0]-a[0],u=cl((t-a[0])/h);
  const he=(q)=>v3(...[0,1,2].map(k=>{const A=a[q][k],B=b[q][k],ma=i?(B-p[q][k])/(b[0]-p[0]):0,mb=i<CAM.length-2?(n[q][k]-A)/(n[0]-a[0]):0,u2=u*u,u3=u2*u;return(2*u3-3*u2+1)*A+(u3-2*u2+u)*h*ma+(-2*u3+3*u2)*B+(u3-u2)*h*mb}));return[he(1),he(2)]}
function monte(t){const u=cl(pas(t),0,N-1),a=AN(u),r=RA(u),y=YM(u),b=a+.42,R=r+mix(17,15,ss(14,32,u));return[v3(cos(b)*R,y+mix(1.4,5.2,ss(0,20,u)),sin(b)*R),v3(cos(a-.22)*r*.80,y+4.2,sin(a-.22)*r*.80)]}
function camera(t){let c=cle(t);const m=monte(t),k=sss(15.2,19.0,t);let p=mixv(c[0],m[0],k),q=mixv(c[1],m[1],k);
  const h1=[v3(0,HY+6.2,20.5),v3(0,HY+1.6,-2)],h2=[v3(0,HY+4.6,13.5),v3(0,HY+1.0,-3.4)],k1=sss(30.2,34.2,t),k2=sss(33.6,37.4,t);p.lerp(mixv(h1[0],h2[0],k2),k1);q.lerp(mixv(h1[1],h2[1],k2),k1);
  const k3=sss(38.0,42.6,t),an=mix(Math.atan2(p.y-HY,p.z+3.4),PI/2-.004,k3),di=mix(hypot(p.y-HY,p.z+3.4),37,k3);if(k3>0){p=v3(0,HY+sin(an)*di,-3.4*(1-k3)+cos(an)*di+k3*(-1.0));q.lerp(v3(0,HY,-1.0),k3)}
  return[p,q]}
const cam=new T.PerspectiveCamera(50,9/16,.1,1400),camR=new T.PerspectiveCamera(50,9/16,.1,1400);
// ---------- lumières
const soleil=add(new T.DirectionalLight(0xffffff,1));soleil.castShadow=true;soleil.shadow.mapSize.set(2048,2048);Object.assign(soleil.shadow.camera,{left:-20,right:20,top:20,bottom:-20,near:1,far:140});soleil.shadow.bias=-.0006;soleil.shadow.normalBias=.05;sc.add(soleil.target);
const chaud=add(new T.PointLight(0xffa050,300,60,2));chaud.position.set(0,19,5);
// ---------- points lumineux
const PV='attribute vec4 a;attribute vec3 c;uniform float px;varying vec3 vc;varying float va;',PF='varying vec3 vc;varying float va;void main(){float r=length(gl_PointCoord-.5)*2.;float g=exp(-r*r*7.)+.6*exp(-r*r*40.);if(r>1.)discard;gl_FragColor=vec4(vc*g*va,1.);}';
function points(n,f,vs){const g=new T.BufferGeometry(),p=new Float32Array(n*3),a=new Float32Array(n*4),c=new Float32Array(n*3);for(let i=0;i<n;i++){const q=f(i);p.set(q[0],i*3);a.set(q[1],i*4);c.set(q[2],i*3)}g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('a',new T.BufferAttribute(a,4));g.setAttribute('c',new T.BufferAttribute(c,3));const o=add(new T.Points(g,shader(PV+vs,PF,{t:{value:0},px:{value:1920},k:{value:1}},{transparent:true,depthWrite:false,blending:T.AdditiveBlending})));o.frustumCulled=false;o.renderOrder=5;return o}
const PT='gl_Position=projectionMatrix*m;gl_PointSize=clamp(s*px/-m.z,1.5,px*.2);';
const etoiles=points(1600,()=>{const a=rnd()*2*PI,y=.03+.97*rnd(),r=Math.sqrt(1-y*y);return[[cos(a)*r*480,y*480,sin(a)*r*480],[rnd(),rnd()*6,.6+rnd()*rnd()*2.4,0],[.75+.25*rnd(),.85,1]]},'uniform float t,k;void main(){vec4 m=modelViewMatrix*vec4(position+vec3(cameraPosition.x,0.,cameraPosition.z),1.);vc=c;va=k*a.z*(.75+.25*sin(t*1.7+a.y));float s=1.1+a.z*.5;'+PT+'}');
const jeunes=points(1100,()=>{const a=rnd()*2*PI,r=24+300*Math.pow(rnd(),1.5);let x=cos(a)*r,z=sin(a)*r+10;if(hypot(x,z)<18||(abs(x)<13&&z>24&&z<64))z=z>24?z+70:z-40;return[[x,.35,z],[rnd()*4.5,rnd()*6,.7+rnd()*.7,0],[1,.62,.30]]},'uniform float t,k;void main(){vec3 p=position;p.y+=.08*sin(t*1.5+a.y);vec4 m=modelViewMatrix*vec4(p,1.);vc=c;va=k*1.6*a.z*smoothstep(a.x+2.4,a.x+3.6,t)*(.8+.2*sin(t*2.+a.y));float s=.95*a.z;'+PT+'}');
const lanternes=points(1500,()=>{const a=rnd()*2*PI,r=16+190*Math.pow(rnd(),1.3);return[[cos(a)*r,HY-26-rnd()*8,sin(a)*r],[rnd()*3.2,rnd()*6,.6+rnd()*.9,3+rnd()*5],[1,.60+.15*rnd(),.26]]},'uniform float t,k;void main(){float q=max(t-37.1-a.x,0.);vec3 p=position;p.y+=a.w*q*(1.+.35*q);p.x+=sin(q*.8+a.y)*1.2;p.z+=cos(q*.7+a.y)*1.2;vec4 m=modelViewMatrix*vec4(p,1.);vc=c;va=k*2.2*a.z*smoothstep(0.,.8,q);float s=1.25*a.z;'+PT+'}');
const NT=420,trainee=points(NT,()=>[[0,0,0],[rnd(),rnd()*6.28,rnd(),rnd()],[1,.66,.30]],'uniform float t,k;void main(){vec4 m=modelViewMatrix*vec4(position,1.);vc=c;va=a.x;float s=.16+.2*a.z;'+PT+'}'),TR=Array.from({length:NT},()=>[rnd(),rnd()-.5,rnd()-.5,rnd()-.5,rnd()]);
const NG=1200,gouttes=points(NG,i=>{const m=i%12,b=rnd()*2*PI,s=.4+rnd();return[[cos(AN(m))*RA(m)+cos(b)*1.9,0,sin(AN(m))*RA(m)+sin(b)*1.9],[T0+m*HOP-min(2.9,1.55+m*.16)+.15+rnd()*.35,cos(b)*2.4*s,5+rnd()*8,sin(b)*2.4*s],[.55,.72,1]]},'uniform float t,k;void main(){float q=t-a.x;vec3 p=position+vec3(a.y,a.z,a.w)*q;p.y-=9.*q*q;vec4 m=modelViewMatrix*vec4(p,1.);vc=c;va=(q>0.&&p.y>0.)?.75:0.;float s=.22;'+PT+'}');
// ---------- la mer
const RTR=new T.WebGLRenderTarget(540,960,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
const mer=add(new T.Mesh(new T.PlaneGeometry(2400,2400).rotateX(-PI/2),shader('varying vec3 w;varying vec4 c;void main(){w=(modelMatrix*vec4(position,1.)).xyz;c=projectionMatrix*viewMatrix*vec4(w,1.);gl_Position=c;}',G0+`varying vec3 w;varying vec4 c;uniform sampler2D re;uniform vec3 b;uniform vec4 on[8];uniform float t,bk;
 void main(){vec3 V=cameraPosition-w;float D=length(V);V/=D;vec2 q=w.xz;vec2 n=(texture2D(no,q*.021+vec2(t*.006,t*.004)).rg-.5)*1.+(texture2D(no,q*.083-vec2(t*.011,-t*.008)).ba-.5)*.55;n*=.055;
  float r=length(q-b.xz);n+=normalize(q-b.xz+1e-4)*sin(r*3.4-t*4.)*exp(-r*.42)*.05*bk;for(int i=0;i<8;i++){float d=length(q-on[i].xy),e=t-on[i].z;if(e>0.&&e<5.)n+=normalize(q-on[i].xy+1e-4)*sin(d*2.2-e*9.)*exp(-abs(d-e*4.)*.5-e*.8)*.11;}
  n*=1./(1.+D*.012);vec2 u=c.xy/c.w*.5+.5;u.x=1.-u.x;vec3 R=texture2D(re,clamp(u+vec2(-n.x,n.y*2.2),.002,.998),1.).rgb;float F=.05+.95*pow(1.-max(V.y,0.),4.);vec3 col=mix(uz*.7+uh*.06,R,clamp(F*1.05,0.,1.));
  col+=vec3(1.,.5,.18)*.10*exp(-r*r*.12)*bk;vec3 h=ciel(normalize(vec3(-V.x,.012,-V.z)),0.);col=mix(col,h,1.-exp(-pow(D*.0042,1.6)));gl_FragColor=vec4(col,1.);}`,{re:{value:RTR.texture},b:{value:v3(0,0,29)},on:{value:Array.from({length:8},(_,i)=>new T.Vector4(cos(AN(i))*RA(i),sin(AN(i))*RA(i),T0+i*HOP-Math.min(2.9,1.55+i*.16)+.1,0))},t:{value:0},bk:{value:1}})));
// ---------- la mer de nuages, calculée en volume
const CB=28,CH=13,cz=new T.Matrix4(),mNu=new T.ShaderMaterial({vertexShader:'varying vec2 u;void main(){u=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',depthTest:false,depthWrite:false,uniforms:Object.assign({},U,{s:{value:null},dp:{value:null},iv:{value:cz},cp:{value:v3(0,0,0)},op:{value:0},t:{value:0}}),
 fragmentShader:G0+`varying vec2 u;uniform sampler2D s,dp;uniform mat4 iv;uniform vec3 cp;uniform float op,t;
 float forme(vec2 p){return texture2D(no,p*.0040+t*.0008).r*.66+texture2D(no,p*.0125-t*.0013).g*.34;}
 float dens(vec3 p,out float b){float h=(p.y-${CB.toFixed(1)})/${CH.toFixed(1)};b=smoothstep(.22,.80,forme(p.xz))*1.05;float d=texture2D(no,p.xz*.045+vec2(p.y*.055,t*.004)).b*.6+texture2D(no,p.xz*.12+vec2(-p.y*.13,t*.007)).a*.4;return clamp((b-h)*3.2-(1.-d)*.95+.28,0.,1.)*smoothstep(0.,.12,h);}
 void main(){vec4 a=texture2D(s,u);vec4 q=iv*vec4(u*2.-1.,texture2D(dp,u).r*2.-1.,1.);vec3 V=q.xyz/q.w-cp;float D=length(V);V/=D;
  float y0=${CB.toFixed(1)},y1=${(CB+CH).toFixed(1)},ta=(y0-cp.y)/V.y,tb=(y1-cp.y)/V.y,n=max(0.,min(ta,tb)),f=min(D,max(ta,tb));if(max(ta,tb)<0.||f<=n||op<=0.){gl_FragColor=a;return;}f=min(f,900.);
  float ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),x=n,T=1.;vec3 C=vec3(0.);vec3 S=normalize(vec3(us.x,.28,us.z));float m=max(dot(V,normalize(us)),0.),sc=.45+1.4*pow(m,8.);
  vec3 bas=mix(uz*1.25,uh*.34,.5),haut=uh*.55+ug*.62+vec3(.02);
  float st=.4;x+=st*ig;
  for(int i=0;i<64;i++){if(x>f||T<.02)break;vec3 p=cp+V*x;float b,c,d=dens(p,b);st=max(.34,x*.011);if(d>.002){float h=(p.y-y0)/${CH.toFixed(1)};float o=dens(p+S*3.2,c);float li=exp(-o*1.6)*exp(-max(c-h-.2,0.)*1.7);vec3 k=mix(bas,haut,li*(.35+.65*h))+ug*sc*.30*li*(1.-d*.6);
    vec3 ho=ciel(normalize(vec3(V.x,.015,V.z)),0.);k=mix(k,ho,1.-exp(-pow(x*.0036,1.6)));float al=1.-exp(-d*st*.42*op*smoothstep(0.,6.,x));C+=T*al*k;T*=1.-al;}float pas=max(.34,x*.011);st=d>.002?pas:max(pas,abs((p.y-y0)-b*${CH.toFixed(1)})*.5-.5);x+=st;}
  gl_FragColor=vec4(a.rgb*T+C,1.);}`});
// ---------- textes
const TX=[[.9,4.4,['Tu as entre','16 et 25 ans.'],300],[5.0,7.6,['Et des idées pour','changer les choses.'],1575],[8.4,11.4,['Mais pour entrer,','il faut un piston.'],165],[12.0,14.4,['Toi, tu n’en as pas.'],190],[15.0,17.8,['Alors on a construit','des marches.'],250],[18.4,20.8,['Tu fais des missions.'],250],[21.2,23.6,['À chaque mission,','tu montes.'],250],[24.0,26.2,['Avec ou sans réseau.'],250],[26.6,28.6,['C’est gratuit.'],250],[29.0,31.2,['Et sans étiquette.'],250],[33.2,36.4,['Il reste une place.'],330],[37.6,39.8,['C’est la tienne.'],330]];
const cvs=()=>{const c=document.createElement('canvas');c.width=1080;c.height=1920;return c};
const tc=cvs(),tg=tc.getContext('2d'),ttx=new T.CanvasTexture(tc);ttx.colorSpace=T.NoColorSpace;ttx.generateMipmaps=false;ttx.minFilter=T.LinearFilter;
const lc=cvs(),lgx=lc.getContext('2d'),ltx=new T.CanvasTexture(lc);ltx.generateMipmaps=false;ltx.minFilter=T.LinearFilter;let cur=-1;
const IV='#f6f1ea',ORC='#e9b25c';
function ecrit(i){if(cur===i)return;cur=i;tg.clearRect(0,0,1080,1920);const[,,L,y]=TX[i];tg.font='118px MZserif';tg.textAlign='center';tg.textBaseline='middle';for(const p of[0,1]){tg.shadowColor=p?'rgba(4,8,22,.55)':'rgba(4,8,22,.75)';tg.shadowBlur=p?10:70;tg.fillStyle=IV;L.forEach((l,k)=>{let s=118;tg.font=s+'px MZserif';while(tg.measureText(l).width>960)tg.font=(--s)+'px MZserif';tg.fillText(l,540,y+k*128)})}ttx.needsUpdate=true}
function logo(){const c=new T.PerspectiveCamera(50,9/16,.1,1400),q=camera(46);c.position.copy(q[0]);c.lookAt(q[1]);c.updateMatrixWorld();const P=(x,y,z)=>{const v=v3(x,HY+y,z).project(c);return[(v.x*.5+.5)*1080,(.5-v.y*.5)*1920]};lgx.clearRect(0,0,1080,1920);let bas=0;
 for(const p of places){const[a,b]=P(p.x,p.y+.45,p.z),[e]=P(p.x+.525,p.y+.45,p.z);lgx.fillStyle=p.or?ORC:IV;lgx.beginPath();lgx.arc(a,b,e-a,0,7);lgx.fill();bas=max(bas,b)}
 lgx.textBaseline='alphabetic';lgx.textAlign='left';lgx.font='150px MZsans';const w=lgx.measureText('Mandat ').width;lgx.font='174px MZital';const w2=lgx.measureText('Zéro').width,x=(1080-w-w2)/2,y=bas+290;lgx.fillStyle=ORC;lgx.fillText('Zéro',x+w,y);lgx.font='150px MZsans';lgx.fillStyle=IV;lgx.fillText('Mandat ',x,y);
 lgx.textAlign='center';lgx.font='78px MZserif';lgx.fillText('Ta première mission :',540,y+190);lgx.fillText('clique sur le compte.',540,y+284);ltx.needsUpdate=true}
// ---------- rendu
let R,RT,RN,B=[],qs,qc,qm,pm,envK=-1,envT=null,Hh=0;
const fsv='varying vec2 u;void main(){u=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}';
const fs=(f,u)=>new T.ShaderMaterial({vertexShader:fsv,fragmentShader:f,uniforms:u,depthTest:false,depthWrite:false});
const mBr=fs('varying vec2 u;uniform sampler2D s;uniform vec2 p;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec3 a=texture2D(s,u+(vec2(i==0||i==2?-.5:.5,i<2?-.5:.5))*p*2.).rgb;a=min(a,vec3(14.));float l=max(a.r,max(a.g,a.b));c+=a*smoothstep(.75,1.9,l);}gl_FragColor=vec4(c*.25,1.);}',{s:{value:null},p:{value:new T.Vector2()}});
const mBl=fs('varying vec2 u;uniform sampler2D s;uniform vec2 p;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-7;i<=7;i++){float k=exp(-float(i*i)/18.);c+=texture2D(s,u+float(i)*p).rgb*k;w+=k;}gl_FragColor=vec4(c/w,1.);}',{s:{value:null},p:{value:new T.Vector2()}});
const mCo=fs(`varying vec2 u;uniform sampler2D s,b0,b1,b2,tx,lo;uniform float ta,la,nv,ex,wh,nr,g;uniform vec3 hz;
 vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
 void main(){vec3 c=texture2D(s,u).rgb;c+=texture2D(b0,u).rgb*.16+texture2D(b1,u).rgb*.13+texture2D(b2,u).rgb*.14;c=mix(c,hz,wh);c*=ex;c=aces(c);c=pow(c,vec3(1./2.2));vec2 v=(u-.5)*vec2(.85,1.);c*=1.-.55*pow(dot(v,v)*2.,1.4);float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,1.08);
 c=mix(c,vec3(.043,.062,.125)+.035*(1.-length(v)*1.6),nv);c*=nr;vec4 a=texture2D(tx,u);c=mix(c,a.rgb/max(a.a,1e-3),a.a*ta);a=texture2D(lo,u);c=mix(c,a.rgb/max(a.a,1e-3),a.a*la);
 c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+g)*43758.5453)-.5)/255.;gl_FragColor=vec4(c,1.);}`,{s:{value:null},b0:{value:null},b1:{value:null},b2:{value:null},tx:{value:ttx},lo:{value:ltx},ta:{value:0},la:{value:0},nv:{value:0},ex:{value:1},wh:{value:0},nr:{value:1},g:{value:0},hz:U.uh});
function init(canvas){R=new T.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:!!FILM.capture,powerPreference:'high-performance'});R.outputColorSpace=T.LinearSRGBColorSpace;R.toneMapping=T.NoToneMapping;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.autoClear=true;R.info.autoReset=true;pm=new T.PMREMGenerator(R);qs=new T.Scene();qc=new T.OrthographicCamera(-1,1,1,-1,0,1);qm=new T.Mesh(new T.PlaneGeometry(2,2),mBr);qm.frustumCulled=false;qs.add(qm)}
function taille(h){h=Math.round(h/16)*16;if(h===Hh)return;Hh=h;const w=Math.round(h*9/16);R.setPixelRatio(1);R.setSize(w,h,false);RT?.dispose();RT=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,samples:4,depthTexture:new T.DepthTexture(w,h,T.UnsignedIntType)});RN?.dispose();RN=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,depthBuffer:false});B.forEach(b=>b.forEach(x=>x.dispose()));B=[4,8,24].map(d=>[0,1].map(()=>new T.WebGLRenderTarget(w/d|0,h/d|0,{type:T.HalfFloatType})));RTR.setSize(w*.6|0,h*.6|0)}
const passe=(m,t)=>{qm.material=m;R.setRenderTarget(t);R.render(qs,qc)};
const C3=a=>v3(...a),CIEL=[[[.0035,.007,.026],[.016,.036,.10],[.05,.10,.26]],[[.022,.042,.17],[.36,.15,.23],[.85,.30,.20]],[[.026,.095,.36],[.36,.135,.12],[.95,.34,.10]]].map(x=>x.map(C3));
function draw(t){t=cl(t,0,DUR);
 // ciel et lumière
 const s=ss(18,26,t)+ss(26,33,t),i=min(1,floor(s)),f=s-i;U.uz.value.lerpVectors(CIEL[i][0],CIEL[i+1][0],f);U.uh.value.lerpVectors(CIEL[i][1],CIEL[i+1][1],f);U.ug.value.lerpVectors(CIEL[i][2],CIEL[i+1][2],f);U.usk.value=ss(.9,1.8,s);U.us.value.set(.16,mix(.02,.085,ss(1,2,s)),-1);U.ut.value=t;
 sc.fog.color.setRGB(U.uh.value.x,U.uh.value.y,U.uh.value.z);sc.fog.density=mix(.0052,.0030,ss(0,1,s));
 const ek=Math.round(s*30);if(ek!==envK){envK=ek;const o=envT;envT=pm.fromScene(envS,0,.1,1000);sc.environment=envT.texture;o?.dispose()}
 const j=ss(.7,1.5,s),[cp,cq]=camera(t),b=pos(t);
 soleil.color.setRGB(mix(.55,1,j),mix(.70,.72,j),mix(1,.44,j));soleil.intensity=mix(.1,1,ss(4.9,6.6,t))*mix(1.7,4.4,j)*(1-.9*sin(PI*j)*.6);const dir=v3(mix(-.55,.34,j),mix(.75,.36,j),mix(.70,-1,j)).normalize(),cib=t>30?v3(0,HY+1,0):t<15?v3(0,11,2):mixv(v3(0,11,2),lisse(t),ss(15,17,t));if(t>29)cib.lerpVectors(lisse(min(t,32)),v3(0,HY+1,0),ss(29,32,t));soleil.target.position.copy(cib);soleil.position.copy(cib).addScaledVector(dir,70);
 // bille
 const al=ss(.05,.45,t)*(1+1.8*exp(-Math.pow((t-.42)*4,2))),br=al*(1+.05*sin(t*5)),pose=t>POSE?exp(-(t-POSE)*2.2):0;bille.position.copy(b);BM.color.setRGB(3.4*br*(1+pose*2),1.75*br*(1+pose*2),.72*br*(1+pose*2));bl.position.copy(b).add(v3(0,.5,0));bl.intensity=mix(62,14,ss(.3,1.5,s))*br*(1+3*pose);
 // porte
 const L=mix(1.2,15.7,sss(8.6,12.0,t));asc.position.set(0,L,3.2);const en=sss(12.0,13.1,t);autres.forEach((m,q)=>{m.position.z=(q==1?-.5:.35)-en*4.2;m.visible=en<.98});const ou=ss(4.9,5.3,t)*(1+1.2*exp(-Math.pow(max(0,t-5.2)*1.6,2)));asc.visible=t>4.9;const nuit=mix(.12,1,ss(4.9,6.4,t));DEDANS.color.setRGB(1.9*ou,.98*ou,.42*ou);fente.material.color.setRGB(2.6*ou,1.3*ou,.5*ou);chaud.intensity=420*ou;porte.visible=t<44;
 // marches
 for(let q=0;q<N;q++){const e=sortie(q,t),y=YM(q)-(1-e)*(q<9?YM(q)+3:12);M4.makeRotationY(PI/2-AN(q)+PI/2*0);QQ.setFromRotationMatrix(M4);M4.compose(v3(cos(AN(q))*RA(q),y,sin(AN(q))*RA(q)),QQ,e<=0?v3(.001,.001,.001):UN);marches.setMatrixAt(q,M4);M4.compose(v3(cos(AN(q))*RA(q),y-.52,sin(AN(q))*RA(q)),QQ,e<=0?v3(.001,.001,.001):UN);lis.setMatrixAt(q,M4);const c=t-(T0+q*HOP),k=(c>0?.8+2.2*exp(-c*2.6):.45);lis.setColorAt(q,CO.setRGB(1.5*k,.78*k,.30*k))}
 marches.instanceMatrix.needsUpdate=lis.instanceMatrix.needsUpdate=lis.instanceColor.needsUpdate=true;marches.count=lis.count=N;marches.visible=lis.visible=t>14&&t<43;
 // hémicycle
 hem.visible=t>22;for(const p of places)if(p.o){const e=t-POSE-.10-p.d*.075,k=e>0?.95+2.2*exp(-e*3):0;p.mat.emissiveIntensity=k*(p.or?1.5:1);}
 vide.material.color.setRGB(2.4*(.65+.35*sin(t*4)),1.2*(.65+.35*sin(t*4)),.4);vide.visible=t<POSE;
 // particules
 const px=Hh/(2*Math.tan(25*PI/180));for(const o of[etoiles,jeunes,lanternes,trainee,gouttes]){o.material.uniforms.t.value=t;o.material.uniforms.px.value=px}
 etoiles.material.uniforms.k.value=(1-ss(.5,1.3,s))*ss(-1,2.5,t);jeunes.material.uniforms.k.value=1-ss(1,1.5,s);jeunes.visible=t<27;lanternes.visible=t>37;gouttes.visible=t>14&&t<25;lanternes.material.uniforms.k.value=1-ss(42,43,t);
 {const P=trainee.geometry.attributes.position.array,A=trainee.geometry.attributes.a.array;for(let q=0;q<NT;q++){const r=TR[q],per=1.5,n=floor(t/per-r[0]),nt=(n+r[0])*per,age=t-nt,o=pos(max(0,nt)),d=.25+age*.9;P[q*3]=o.x+r[1]*d;P[q*3+1]=max(.05,o.y+r[2]*d-.35*age*age);P[q*3+2]=o.z+r[3]*d;A[q*4]=nt<T0-.4||nt>POSE?0:1.5*Math.pow(1-age/per,2)}trainee.geometry.attributes.position.needsUpdate=trainee.geometry.attributes.a.needsUpdate=true;trainee.visible=t>T0-.4&&t<POSE+1.6}
 // caméra
 cam.position.copy(cp);cam.up.copy(UP);cam.lookAt(cq);cam.updateMatrixWorld();
 const co=ss(16,27,cp.y);mNu.uniforms.op.value=co;mNu.uniforms.t.value=t;
 const q=max(0,1-abs(cp.y-(CB+CH*.45))/(CH*.62));mCo.uniforms.wh.value=.30*ss(0,1,q)*(t<34?1:0);
 mer.visible=cp.y<CB+3;mer.material.uniforms.t.value=t;mer.material.uniforms.b.value.copy(b);mer.material.uniforms.bk.value=al*(1-ss(1,8,b.y));
 if(mer.visible){camR.position.set(cp.x,-cp.y,cp.z);camR.up.set(0,-1,0);camR.lookAt(cq.x,-cq.y,cq.z);camR.updateMatrixWorld();camR.projectionMatrix.copy(cam.projectionMatrix);const E=camR.projectionMatrix.elements;
  const pl=new T.Plane(v3(0,1,0),.02).applyMatrix4(camR.matrixWorldInverse.copy(camR.matrixWorld).invert()),c4=new T.Vector4(pl.normal.x,pl.normal.y,pl.normal.z,pl.constant),z=new T.Vector4((Math.sign(c4.x)+E[8])/E[0],(Math.sign(c4.y)+E[9])/E[5],-1,(1+E[10])/E[14]);c4.multiplyScalar(2/c4.dot(z));E[2]=c4.x;E[6]=c4.y;E[10]=c4.z+1;E[14]=c4.w;camR.projectionMatrixInverse.copy(camR.projectionMatrix).invert();
  mer.visible=false;R.setRenderTarget(RTR);R.render(sc,camR);mer.visible=true}
 R.setRenderTarget(RT);R.render(sc,cam);let im=RT.texture;if(co>0){const n=mNu.uniforms;n.s.value=RT.texture;n.dp.value=RT.depthTexture;n.cp.value.copy(cp);cz.multiplyMatrices(cam.matrixWorld,cam.projectionMatrixInverse);passe(mNu,RN);im=RN.texture}
 mBr.uniforms.s.value=im;mBr.uniforms.p.value.set(1/RT.width,1/RT.height);passe(mBr,B[0][0]);let src=B[0][0].texture;for(const[a,c]of B){mBl.uniforms.s.value=src;mBl.uniforms.p.value.set(1.2/a.width,0);passe(mBl,c);mBl.uniforms.s.value=c.texture;mBl.uniforms.p.value.set(0,1.2/a.height);passe(mBl,a);src=a.texture}
 const u=mCo.uniforms;u.s.value=im;u.b0.value=B[0][0].texture;u.b1.value=B[1][0].texture;u.b2.value=B[2][0].texture;let ta=0;TX.forEach((x,n)=>{if(t>=x[0]&&t<=x[1]){ecrit(n);ta=ss(x[0],x[0]+.3,t)*(1-ss(x[1]-.3,x[1],t))}});u.ta.value=ta;u.nv.value=ss(41.6,43.2,t);u.la.value=ss(42.2,43.2,t);u.ex.value=mix(1.35,.92,ss(.4,1.6,s));u.nr.value=ss(-.05,.12,t);u.g.value=t%1;passe(mCo,null)}
async function polices(b=''){const L=[['MZserif','serif-r.ttf'],['MZital','serif.ttf'],['MZsans','geist6.ttf']];await Promise.all(L.map(async([n,f])=>{try{const x=new FontFace(n,`url(${b}${f})`);await x.load();document.fonts.add(x)}catch(e){}}));cur=-1;logo()}
return{init,taille,draw,polices,DUR,POSE,T0,HOP,get h(){return Hh}}})();
