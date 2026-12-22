// Le film sans image. Chaque image est du bruit parfaitement uniforme.
// Dans la forme, le bruit défile d'un côté ; autour, de l'autre. Seul le mouvement dessine.
function MZFilm(W,H,toile){
 const N=512,B=[0,1].map(s=>{let a=s*7919+12345,o=new Uint8Array(N*N);for(let i=0;i<N*N;i++){a^=a<<13;a^=a>>>17;a^=a<<5;o[i]=(a>>>9)&1}return o});
 const c=toile(W,H),x=c.getContext('2d',{willReadFrequently:true}),pt=W<H,U=Math.min(W,H*.8);
 const S=[];[5,9,13].forEach((n,r)=>{for(let k=0;k<n;k++){const a=Math.PI-Math.PI*k/(n-1);S.push([(9.5+7*r)*Math.cos(a),-(9.5+7*r)*Math.sin(a),r,k])}});
 const G=[];{const R=[];let s=0;for(let i=0;i<5;i++){R.push(.4+.6*i/4);s+=R[i]}R.forEach((r,i)=>{const n=Math.round(61*r/s);for(let k=0;k<n;k++){const a=Math.PI-Math.PI*k/(n-1);G.push([r*Math.cos(a),-r*Math.sin(a),i,k/(n-1)])}})}
 const li=(a,b,v)=>{v=Math.min(1,Math.max(0,(v-a)/(b-a)));return v*v*(3-2*v)};
 const el=v=>{v=Math.min(1,Math.max(0,v));return v==1?1:1-Math.pow(2,-9*v)*Math.cos(v*9)};
 const rond=(X,Y,r)=>{if(r>.3){x.beginPath();x.arc(X,Y,r,0,7);x.fill()}};
 const mot=(s,X,Y,h,l=.92*W)=>{x.font=`900 ${h}px Geist,Arial Black,Arial,sans-serif`;const w=x.measureText(s).width;if(w>l)x.font=`900 ${h*l/w}px Geist,Arial Black,Arial,sans-serif`;x.fillText(s,X,Y)};
 const cx=W/2,cy=H*.44;
 const SC=[
  // le compte monte
  [105,t=>{const n=Math.round(348*li(6,62,t));mot(String(n),cx,cy,U*.5);if(t>66)mot('PLACES',cx,cy+U*.34,U*.19*li(66,76,t))}],
  // l'hémicycle se remplit, siège par siège
  [130,t=>{const R=U*.46;G.forEach(([a,b,i,u])=>{const p=el((t-8-i*7-Math.abs(u-.5)*50)/22),w=1+.22*Math.sin(t*.16-i*.8);rond(cx+a*R,cy+R*.45+b*R,R*.066*p*w)})}],
  // le piston tombe, les lettres sautent
  [115,t=>{const h=U*.27;mot('SANS',cx,cy-h*.62,h*1.05*el((t-4)/22));const p=li(74,96,t);x.save();x.translate(cx,cy+h*.55);x.rotate(p*.5);x.translate(0,p*p*H*.8);mot('PISTON',0,0,h*1.15*el((t-22)/22));x.restore()}],
  // l'oeil
  [125,t=>{const R=U*.4,o=li(5,28,t)*(1-(t>70&&t<82?Math.sin((t-70)/12*Math.PI):0))*(1-li(108,122,t)),dx=Math.sin(t*.07)*R*.34;if(o<.02)return;x.beginPath();x.moveTo(cx-R,cy);x.quadraticCurveTo(cx,cy-R*1.15*o,cx+R,cy);x.quadraticCurveTo(cx,cy+R*1.15*o,cx-R,cy);x.fill();x.save();x.clip();x.globalCompositeOperation='destination-out';rond(cx+dx,cy,R*.36);x.globalCompositeOperation='source-over';rond(cx+dx,cy,R*.17);x.restore()}],
  // la phrase
  [135,t=>{const h=U*.23;['ON NE TE','VOIT QUE','SI TU','BOUGES'].forEach((s,i)=>{const p=el((t-6-i*15)/20);mot(s,cx+(i==3&&t>75?Math.sin((t-75)*.33)*U*.05:0),cy+(i-1.5)*h*1.02,h*Math.max(.01,p))})}],
  // le logo
  [185,t=>{const k=U*.0175,y0=cy+k*4;S.forEach(([a,b,r,n],i)=>{const p=el((t-4-r*8-n*2.2)/26),f=1-li(168,184,t);rond(cx+a*k*(2-p),y0+b*k*(2-p),2.75*k*p*f)});if(t>58&&t<172){mot('MANDAT',cx,y0+k*13,k*11.5*el((t-58)/24));mot('ZÉRO',cx,y0+k*24.5,k*11.5*el((t-68)/24))}}]];
 const D=[];let T=0;SC.forEach(s=>{D.push(T);T+=s[0]});
 const A=(255<<24)|(0x48<<16)|(0x2E<<8)|0x1E,P=(255<<24)|(0xB4<<16)|(0xC6<<8)|0xD0;
 let vu=-1,m;
 function masque(t){let s=SC.length-1;while(D[s]>t)s--;x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,W,H);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.save();SC[s][1](t-D[s]);x.restore();return x.getImageData(0,0,W,H).data}
 return{duree:T,police(){vu=-1},masque,
  image(t,o){ // o : Uint32Array RVBA
   if(t!=vu){m=masque(t);vu=t}
   const q=N-1,d=t;for(let y=0,i=0;y<H;y++){const a=((y+d)&q)*N,b=((y-d+N*64)&q)*N;for(let X=0;X<W;X++,i++)o[i]=(m[i*4+3]>127?B[0][a+((X+d)&q)]:B[1][b+(X&q)])?P:A}}};
}
if(typeof module!='undefined')module.exports=MZFilm;
