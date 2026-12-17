/* The Gym Wellness Letter — the issue's front page after entry:
   personal greeting, and the dark "today" panel (my challenge progress · next GX class · tip of the day). */
(()=>{
const $=s=>document.querySelector(s);
const esc=t=>{const d=document.createElement("div");d.textContent=t??"";return d.innerHTML};
const fmt=n=>(Math.round(n*10)/10).toLocaleString("ko-KR",{maximumFractionDigits:1});
let m=null;try{m=JSON.parse(localStorage.getItem("gc-member")||"null")}catch(e){}
const L=window.GC_nowLine?window.GC_nowLine():{hello:"",open:"",ch:""};

/* greeting */
const hello=$("#hello");
if(hello){hello.innerHTML=`<b>${m&&m.name?`<button type="button" class="who-btn" id="whoBtn" aria-label="멤버 카드 보기">${esc(m.name)} 님</button>, `:""}${esc(L.hello)}</b><span>${esc(L.open)}</span>`;
  const w=$("#whoBtn");if(w)w.addEventListener("click",()=>window.GC_showCard&&window.GC_showCard())} /* tapping the name shows the member card */

/* phone: the editor's note shows its first paragraph until "더 읽기" is pressed; the bottom bar's 홈 returns to the top */
const more=$("#noteMore");if(more)more.addEventListener("click",()=>{
  const box=more.closest(".ednote"),open=box.classList.toggle("open");
  more.textContent=open?"여는 글 접기":"여는 글 더 읽기";more.setAttribute("aria-expanded",open);
  if(!open)box.scrollIntoView({block:"nearest",behavior:"smooth"}); /* folding returns to the start of the note */
});
const home=$("#tabHome");if(home)home.addEventListener("click",()=>{if(window.GC_deck)window.GC_deck(0);scrollTo({top:0,behavior:"smooth"})});

/* tip of the day: one of this issue's tips, changing daily */
const tips=window.GC_TIPS||[],tip=$("#tdTip");
if(tip&&tips.length){const t=tips[Math.floor(Date.now()/864e5)%tips.length];tip.querySelector("b").textContent=t[0];tip.querySelector("span:last-child").textContent=t[1]}

/* next GX class (Seoul time): the month's Tuesday and Thursday programmes (window.GC_GX), 12:10–12:30 */
const gx=$("#tdGx");
if(gx){const GX=window.GC_GX||{2:"서킷 트레이닝",4:"폼롤러 스트레칭"},DAY=["일","월","화","수","목","금","토"];
  const k=new Date(new Date().toLocaleString("en-US",{timeZone:"Asia/Seoul"})),t=k.getHours()*60+k.getMinutes();
  let d=k.getDay(),add=0;if(!(GX[d]&&t<750)){do{d=(d+1)%7;add++}while(!GX[d])}
  gx.querySelector("b").textContent=GX[d];
  gx.querySelector("span:last-child").textContent=(add===0?(t>=730?"지금 진행 중":"오늘"):add===1?"내일":DAY[d]+"요일")+" 12:10 – 12:30"+(GX.cap?" · 최대 "+GX.cap+"명":"");}

/* my challenge: filled from the sheet by cert.js (window.GC_ST), with the countdown from GC_CH */
function drawCh(){
  const box=$("#tdCh");if(!box)return;
  const st=window.GC_ST,C=window.GC_CERT||{},v=$("#tdChV"),bar=$("#tdChBar"),s=$("#tdChS");
  let big="–",pct=0;
  if(st&&st.type==="sum"){big=`${fmt(st.total||0)}<small>/ ${st.goal} ${esc(st.unit)}</small>`;pct=(st.total||0)/st.goal}
  else if(st&&st.type==="pair"){const a=st.first,b=st.last;
    big=a==null?`0<small>/ −${st.goal} ${esc(st.unit)}</small>`:b==null?`${fmt(a)}<small>${esc(st.unit)} 시작</small>`:`${b-a>0?"+":""}${fmt(b-a)}<small>${esc(st.unit)}</small>`;
    pct=a!=null&&b!=null?(a-b)/st.goal:0}
  else if(st){big=`${st.count||0}<small>/ ${st.goal} ${esc(st.unit)}</small>`;pct=(st.count||0)/st.goal}
  else if(C.goal)big=`0<small>/ ${C.type==="pair"?"−":""}${C.goal} ${esc(C.unit||"")}</small>`;
  v.innerHTML=big;bar.style.width=Math.max(0,Math.min(1,pct))*100+"%";
  s.textContent=pct>=1?"목표를 달성하셨습니다":(L.ch||"").split(" · ").pop()||"";
  const r=$("#tdChR");if(r)r.textContent=window.GC_rankLine?window.GC_rankLine(st):"";
}
document.addEventListener("gc-status",drawCh);drawCh();
const go=$("#tdGo");
/* straight to the proof form inside the challenge page */
const toCert=()=>{openSheet("dlg-challenge");setTimeout(()=>{const c=document.getElementById("cert");if(c&&window.GC_reveal)window.GC_reveal(c)},350)};
if(go)go.addEventListener("click",()=>{if(window.GC_achieved&&window.GC_achieved()&&window.GC_showAward)return window.GC_showAward();toCert()});
const ic=$("#idxCert");if(ic)ic.addEventListener("click",toCert);
})();
