/* The Gym Wellness Letter — opening sequence and the completion certificate.
   The certificate is drawn on a canvas in the browser from the member's own record (window.GC_ST, filled by cert.js);
   nothing is sent anywhere. It appears by itself the first time the goal is reached and stays reachable from the today row. */
(()=>{
const $=s=>document.querySelector(s);
const get=k=>{try{return JSON.parse(localStorage.getItem(k)||"null")}catch(e){return null}};

/* ---------- opening sequence: the head script decided whether it plays (class "intro-on") ---------- */
const intro=$("#intro"),root=document.documentElement;
if(intro&&root.classList.contains("intro-on")){
  const off=()=>root.classList.remove("intro-on");
  intro.addEventListener("animationend",e=>{if(e.animationName==="introOut")off()});
  intro.addEventListener("click",off);setTimeout(off,4600);
}

/* ---------- certificate ---------- */
const I=window.GC_ISSUE,CH=window.GC_CH;
if(!I||!CH)return;
const fmt=n=>(Math.round(n*10)/10).toLocaleString("ko-KR",{maximumFractionDigits:1});
/* the record line once the goal is reached, or null */
function achieved(st){
  if(!st)return null;
  if(st.type==="sum")return (st.total||0)>=st.goal?{rec:`${fmt(st.total)} ${st.unit}`,goal:`목표 ${st.goal} ${st.unit}`}:null;
  if(st.type==="pair"){const a=st.first,b=st.last;return a!=null&&b!=null&&a-b>=st.goal?{rec:`−${fmt(a-b)} ${st.unit}`,goal:`목표 −${st.goal} ${st.unit}`}:null}
  return (st.count||0)>=st.goal?{rec:`${st.count}${st.unit}`,goal:`목표 ${st.goal}${st.unit}`}:null;
}
window.GC_achieved=()=>achieved(window.GC_ST);

const W=1080,H=1440,INK="#16181A",BRASS="#A07E4F",MUTED="#74726D";
/* text with letter-spacing, centred on x (canvas letterSpacing is not available everywhere) */
function spaced(c,t,x,y,sp){const ws=[...t].map(ch=>c.measureText(ch).width),tot=ws.reduce((a,b)=>a+b,0)+sp*(t.length-1);let cx=x-tot/2;c.textAlign="left";[...t].forEach((ch,i)=>{c.fillText(ch,cx,y);cx+=ws[i]+sp});c.textAlign="center"}
function markImage(){return new Promise(res=>{
  const svg=document.querySelector(".top .gc-mark");if(!svg)return res(null);
  const s=svg.outerHTML.replace(/currentColor/g,INK).replace("<svg ",'<svg xmlns="http://www.w3.org/2000/svg" width="96" height="134" ');
  const im=new Image();im.onload=()=>res(im);im.onerror=()=>res(null);im.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(s)})}
async function draw(a,m){
  try{await document.fonts.ready}catch(e){}
  const cv=document.createElement("canvas");cv.width=W;cv.height=H;const c=cv.getContext("2d");
  c.fillStyle="#FBFAF8";c.fillRect(0,0,W,H);
  c.strokeStyle=INK;c.lineWidth=2;c.strokeRect(44,44,W-88,H-88);
  c.strokeStyle=BRASS;c.lineWidth=1;c.strokeRect(58,58,W-116,H-116);
  c.textAlign="center";c.textBaseline="alphabetic";
  const mk=await markImage();if(mk)c.drawImage(mk,W/2-24,132,48,67);
  c.fillStyle=INK;c.font='400 22px "Jost",sans-serif';spaced(c,"GRAND CENTRAL",W/2,248,9);
  c.fillStyle=MUTED;c.font='400 15px "Jost",sans-serif';spaced(c,"THE GYM · WELLNESS LETTER",W/2,282,6);
  c.fillStyle=BRASS;c.font='400 19px "Jost",sans-serif';spaced(c,"CERTIFICATE OF ACHIEVEMENT",W/2,392,9);
  c.fillStyle=INK;c.font='300 60px "Noto Serif KR",serif';c.fillText("완주 인증서",W/2,478);
  c.strokeStyle=INK;c.lineWidth=1;c.beginPath();c.moveTo(W/2-60,522);c.lineTo(W/2+60,522);c.stroke();
  c.fillStyle=MUTED;c.font='300 26px "Noto Sans KR",sans-serif';c.fillText(m.tenant,W/2,618);
  c.fillStyle=INK;c.font='400 84px "Noto Serif KR",serif';c.fillText(m.name+" 님",W/2,722);
  c.fillStyle="#3A3D40";c.font='300 28px "Noto Sans KR",sans-serif';
  c.fillText("위 회원님은 The Gym 웰니스 챌린지",W/2,826);
  c.fillText(`‘${CH.name}’의 목표를 달성하셨기에`,W/2,872);
  c.fillText("이 증서를 드립니다.",W/2,918);
  /* the record */
  c.strokeStyle="#DEDBD4";c.beginPath();c.moveTo(250,972);c.lineTo(W-250,972);c.moveTo(250,1110);c.lineTo(W-250,1110);c.stroke();
  c.fillStyle=MUTED;c.font='400 15px "Jost",sans-serif';spaced(c,"RECORD",W/2,1008,7);
  c.fillStyle=INK;c.font='300 64px "Jost",sans-serif';c.fillText(a.rec,W/2,1072);
  c.fillStyle=MUTED;c.font='300 20px "Noto Sans KR",sans-serif';c.fillText(a.goal,W/2,1100);
  /* date, seal, issuer */
  const d=new Date(new Date().toLocaleString("en-US",{timeZone:"Asia/Seoul"}));
  c.fillStyle=INK;c.font='300 24px "Noto Sans KR",sans-serif';c.fillText(`${d.getFullYear()}년 ${d.getMonth()+1}월 ${d.getDate()}일`,W/2,1172);
  const sx=W/2,sy=1262,g=c.createRadialGradient(sx-20,sy-24,6,sx,sy,66);g.addColorStop(0,"#E9CF96");g.addColorStop(.55,"#B8903C");g.addColorStop(1,"#8A6424");
  c.fillStyle=g;c.beginPath();c.arc(sx,sy,62,0,Math.PI*2);c.fill();
  c.strokeStyle="rgba(255,255,255,.35)";c.lineWidth=2;c.beginPath();c.arc(sx,sy,54,0,Math.PI*2);c.stroke();
  c.fillStyle="#3A2A0E";c.font='500 17px "Jost",sans-serif';spaced(c,"THE GYM",sx,sy+2,4);
  c.font='400 9px "Jost",sans-serif';spaced(c,I.month.toUpperCase(),sx,sy+20,2.5);
  c.fillStyle=MUTED;c.font='400 14px "Jost",sans-serif';spaced(c,"GRAND CENTRAL THE GYM · OPERATED BY HAEVICHI HOTELS & RESORTS",W/2,1366,2.5);
  return cv;
}

let open=false;
async function show(){
  if(open)return;const a=achieved(window.GC_ST),m=get("gc-member");
  if(!a||!m||!m.name)return;open=true;
  const cv=await draw(a,m),url=cv.toDataURL("image/png"),name=`TheGym_Certificate_${I.id}.png`;
  const o=document.createElement("div");o.className="aw-over";o.setAttribute("role","dialog");o.setAttribute("aria-label","완주 인증서");
  o.innerHTML=`<div class="aw-stage"><img alt="${m.name.replace(/[<>&"]/g,"")} 님의 ${CH.name.replace(/[<>&"]/g,"")} 완주 인증서"><div class="aw-seal" aria-hidden="true"><div><b>THE GYM</b><span>COMPLETED</span></div></div></div>
    <div class="aw-acts"><a class="solid" download="${name}">이미지로 저장</a><button type="button" data-share hidden>공유하기</button><button type="button" data-x>닫기</button></div>`;
  o.querySelector("img").src=url;o.querySelector("a").href=url;
  const close=()=>{o.remove();open=false;removeEventListener("keydown",esc)},esc=e=>{if(e.key==="Escape")close()};
  o.addEventListener("click",e=>{if(e.target===o||e.target.closest("[data-x]"))close()});addEventListener("keydown",esc);
  /* phones: hand the image to the share sheet (messenger, photos) */
  cv.toBlob(b=>{if(!b)return;const f=new File([b],name,{type:"image/png"});
    try{o.querySelector("a").href=URL.createObjectURL(b)}catch(e){}
    if(navigator.canShare&&navigator.canShare({files:[f]})){const s=o.querySelector("[data-share]");s.hidden=false;s.addEventListener("click",()=>navigator.share({files:[f],title:"The Gym 완주 인증서"}).catch(()=>{}))}},"image/png");
  document.body.appendChild(o);
}
window.GC_showAward=show;

/* the first time the goal is reached on this device, the certificate presents itself */
const SEEN="gc-award-"+I.id;
document.addEventListener("gc-status",()=>{
  const go=$("#tdGo");if(go)go.textContent=achieved(window.GC_ST)?"완주 인증서 보기":"인증하러 가기";
  if(!achieved(window.GC_ST))return;
  let seen=false;try{seen=!!localStorage.getItem(SEEN)}catch(e){}
  if(seen)return;
  try{localStorage.setItem(SEEN,"1")}catch(e){}
  setTimeout(show,root.classList.contains("intro-on")?4000:500);
});
})();
