/* The Gym Wellness Letter — shared behaviour: full-page popups, tabs, #hash links, routine timer */
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const pad=n=>String(n).padStart(2,"0");

/* ---------- popups ---------- */
function openSheet(id){const d=document.getElementById(id);if(!d)return;$$("dialog[open]").forEach(x=>{if(x!==d)x.close()});if(!d.open)d.showModal();document.documentElement.classList.add("locked");d.querySelector(".sheet-body").scrollTop=0;const pg=d.querySelector(".page");if(pg&&pg._pagerReset)pg._pagerReset()}
$$("[data-open]").forEach(b=>b.addEventListener("click",()=>openSheet(b.dataset.open)));
/* shown in the phone-width column on a wide screen (assets/frame.js): the landscape poster is handed to the outer page, which shows it large */
if(window.top!==window.self)document.addEventListener("click",e=>{
  const b=e.target.closest&&e.target.closest("[data-zoom]"),d=b&&document.getElementById(b.dataset.open),i=d&&d.querySelector(".poster-view img");
  if(!i)return;e.stopPropagation();e.preventDefault();
  try{window.parent.postMessage({gcPoster:i.src,alt:i.alt},location.origin)}catch(err){}
},true);
/* a miniature that enlarges into its popup (the issue poster) */
$$("[data-zoom]").forEach(b=>b.addEventListener("click",()=>{
  const d=document.getElementById(b.dataset.open),v=d&&d.querySelector(".poster-view"),i=b.querySelector("img");
  if(!v||!i||!v.animate||matchMedia("(prefers-reduced-motion: reduce)").matches)return;
  const a=i.getBoundingClientRect(),z=v.getBoundingClientRect();
  v.animate([{transformOrigin:"0 0",transform:`translate(${a.left-z.left}px,${a.top-z.top}px) scale(${a.width/z.width})`},{transformOrigin:"0 0",transform:"none"}],{duration:420,easing:"cubic-bezier(.2,.8,.2,1)"});
}));
/* the phone's back button closes the open page instead of leaving the letter */
let hist=false;
const _open=openSheet;openSheet=function(id){const was=$$("dialog[open]").length;_open(id);if(!was&&$$("dialog[open]").length&&!hist){try{history.pushState({gcSheet:1},"");hist=true}catch(e){}}};
addEventListener("popstate",()=>{if(hist){hist=false;$$("dialog[open]").forEach(x=>x.close())}});
$$("dialog.sheet").forEach(d=>{
  d.addEventListener("close",()=>{if(!$$("dialog[open]").length){document.documentElement.classList.remove("locked");if(hist){hist=false;try{history.back()}catch(e){}}}});
  d.querySelectorAll("[data-close],[data-close2]").forEach(b=>b.addEventListener("click",()=>d.close()));
  d.addEventListener("click",e=>{if(e.target===d)d.close()});
});

/* ---------- pages inside a popup: long content is split into slides that are swiped sideways ----------
   A new slide starts at each numbered part, each sub-heading and the upload panel. Popups with a single block stay as they are. */
function paginate(page){
  if(page.querySelector(".rx")||page.closest(".teaser-body")||page.classList.contains("mag"))return; /* the article reads straight down */
  const head=page.querySelector(":scope>.pg-head"),kids=[...page.children].filter(k=>k!==head);
  const starts=k=>k.matches("h3.sub-h, section.part, #cert");
  let groups=[],cur=null;
  kids.forEach(k=>{if(!cur||starts(k)){cur=[];groups.push(cur)}cur.push(k)});
  /* a sub-heading left alone (it introduces numbered parts) joins the slide after it */
  groups=groups.reduce((a,g)=>{const p=a[a.length-1];if(p&&p.length===1&&p[0].matches("h3.sub-h"))p.push(...g);else a.push(g);return a},[]);
  if(groups.length<2)return;
  const nav=document.createElement("div"),track=document.createElement("div");nav.className="pg-nav";track.className="pg-track";
  groups.forEach(g=>{const s=document.createElement("section");s.className="pg-slide";g.forEach(k=>s.appendChild(k));track.appendChild(s)});
  nav.innerHTML=`<button type="button" class="pg-prev" aria-label="이전 장">‹</button><span class="pg-dots">${groups.map(()=>"<i></i>").join("")}</span><span class="pg-count"></span><button type="button" class="pg-next" aria-label="다음 장">›</button>`;
  page.append(nav,track);
  const slides=[...track.children],dots=[...nav.querySelectorAll(".pg-dots i")],sb=page.closest(".sheet-body");
  let at=-1;
  const go=i=>track.scrollTo({left:slides[Math.max(0,Math.min(slides.length-1,i))].offsetLeft-track.offsetLeft,behavior:"smooth"});
  function sync(){
    const i=Math.max(0,Math.min(slides.length-1,Math.round(track.scrollLeft/(track.clientWidth||1))));
    track.style.height=slides[i].offsetHeight+"px"; /* the page is only as tall as the slide being read */
    if(i===at)return;
    if(at!==-1&&sb){const top=nav.offsetTop-12;if(sb.scrollTop>top)sb.scrollTo({top,behavior:"smooth"})}
    at=i;dots.forEach((d,k)=>d.classList.toggle("on",k===i));
    nav.querySelector(".pg-count").textContent=pad(i+1)+" / "+pad(slides.length);
    nav.querySelector(".pg-prev").disabled=i===0;nav.querySelector(".pg-next").disabled=i===slides.length-1;
  }
  nav.querySelector(".pg-prev").addEventListener("click",()=>go(at-1));
  nav.querySelector(".pg-next").addEventListener("click",()=>go(at+1));
  dots.forEach((d,k)=>d.addEventListener("click",()=>go(k)));
  let t;track.addEventListener("scroll",()=>{clearTimeout(t);t=setTimeout(sync,60)});
  new ResizeObserver(sync).observe(track);slides.forEach(s=>new ResizeObserver(sync).observe(s));
  page._pagerReset=()=>{track.scrollLeft=0;sync()};
}
$$("dialog.sheet .page").forEach(paginate);
/* bring an element's slide into view (used by "인증하러 가기") */
window.GC_reveal=el=>{const s=el&&el.closest(".pg-slide");if(s){const tr=s.parentElement;tr.scrollTo({left:s.offsetLeft-tr.offsetLeft})}};

/* ---------- tabs ---------- */
function showTab(box,key){
  box.querySelectorAll(".tabs [data-tab]").forEach(t=>{const on=t.dataset.tab===key;t.setAttribute("aria-selected",on?"true":"false");t.tabIndex=on?0:-1});
  box.querySelectorAll(".tp").forEach(p=>p.hidden=p.dataset.tp!==key);
  const sb=box.closest(".sheet-body");if(sb)sb.scrollTop=0;
}
$$(".tabbed").forEach(box=>{
  const tabs=[...box.querySelectorAll(".tabs [data-tab]")];
  tabs.forEach((t,i)=>{
    const p=box.querySelector(`.tp[data-tp="${t.dataset.tab}"]`);
    t.type="button";t.id="tab-"+t.dataset.tab;t.tabIndex=t.getAttribute("aria-selected")==="true"?0:-1;
    if(p){p.id="tp-"+t.dataset.tab;t.setAttribute("aria-controls",p.id);p.setAttribute("aria-labelledby",t.id)}
    t.addEventListener("click",()=>showTab(box,t.dataset.tab));
    t.addEventListener("keydown",e=>{const d=e.key==="ArrowRight"?1:e.key==="ArrowLeft"?-1:0;if(!d)return;e.preventDefault();const n=tabs[(i+d+tabs.length)%tabs.length];showTab(box,n.dataset.tab);n.focus()});
  });
  box.querySelectorAll("[data-goto]").forEach(t=>t.addEventListener("click",()=>showTab(box,t.dataset.goto)));
});

/* ---------- #hash opens a page, e.g. …/2027-01/#challenge ---------- */
function fromHash(){const h=location.hash.slice(1);if(h&&document.getElementById("dlg-"+h))openSheet("dlg-"+h)}
addEventListener("hashchange",fromHash);setTimeout(fromHash,0);

/* ---------- routine timer (only on issues that define window.ROUTINE) ---------- */
(()=>{const R=window.ROUTINE;if(!R||!$("#rxSteps"))return;
 const STEPS=R.steps,SEC=R.sec||30,TOTAL=SEC*STEPS.length;
 /* each move is listed with its drawing when the issue provides one */
 $("#rxSteps").innerHTML=STEPS.map((x,i)=>`<li class="${x.fig?"has-fig":""}"><span class="m"><i class="rx-no">${pad(i+1)}</i>${x.fig?`<span class="rx-fig">${x.fig}</span>`:""}<span class="rx-sec">${SEC}<small>sec</small></span></span><div><b>${x.t}</b><ul>${x.mv.map(m=>`<li>${m}</li>`).join("")}</ul></div></li>`).join("");
 /* the moves sit side by side and are swiped; the list follows the timer to the current move */
 const list=$("#rxSteps");let shown=-1;
 const center=(i,smooth)=>{const li=list.children[i];if(li)list.scrollTo({left:li.offsetLeft-list.offsetLeft-(list.clientWidth-li.clientWidth)/2,behavior:smooth?"smooth":"auto"})};
 const by=d=>list.scrollBy({left:d*(list.children[0].clientWidth+10),behavior:"smooth"});
 if($("#rxPrev")){$("#rxPrev").addEventListener("click",()=>by(-1));$("#rxFwd").addEventListener("click",()=>by(1))}
 $("#rxSeg").innerHTML=STEPS.map(()=>`<i style="flex:1"><b></b></i>`).join("");
 let left=TOTAL,run=false,tick=null,last=0,ac=null,wl=null;
 const stepAt=()=>Math.min(STEPS.length,Math.floor((TOTAL-left)/SEC));
 const mmss=v=>{v=Math.max(0,Math.ceil(v));return pad(Math.floor(v/60))+":"+pad(v%60)};
 function draw(){const si=stepAt();$("#rxClock").textContent=mmss(left);
   $("#rxStep").textContent=left<=0?"Complete · 오늘의 루틴을 마쳤습니다":(run||left<TOTAL)?`Step ${si+1} of ${STEPS.length}`:"Ready";
   [...$("#rxSeg").children].forEach((seg,i)=>{seg.firstChild.style.width=Math.max(0,Math.min(1,(TOTAL-left-i*SEC)/SEC))*100+"%"});
   [...$("#rxSteps").children].forEach((li,i)=>{li.classList.toggle("on",(run||left<TOTAL)&&i===si&&left>0);li.classList.toggle("done",i<si)});
   $("#rxGo").textContent=left<=0?"다시 하기":run?"일시정지":left<TOTAL?"이어서":"타이머 시작";
   /* the drawing of the current move, large, above the clock */
   const cur=Math.min(si,STEPS.length-1);
   const f=$("#rxFig");if(f&&f.dataset.i!==String(cur)){f.dataset.i=cur;f.innerHTML=STEPS[cur].fig||""}
   if(shown!==cur){if(shown!==-1||cur>0)center(cur,true);shown=cur}}
 /* step-change cue: short beep + vibration, so the screen need not be watched while moving */
 function cue(end){
   try{navigator.vibrate&&navigator.vibrate(end?[200,100,200]:200)}catch(e){}
   try{if(!ac)return;const o=ac.createOscillator(),g=ac.createGain();o.frequency.value=end?660:880;g.gain.value=.15;o.connect(g);g.connect(ac.destination);o.start();o.stop(ac.currentTime+(end?.5:.2))}catch(e){}}
 function loop(){const now=performance.now(),was=stepAt();left-=(now-last)/1000;last=now;if(left<=0){left=0;stop();cue(true);document.dispatchEvent(new CustomEvent("gc-routine-done"))}else if(stepAt()!==was)cue();draw()}
 function start(){if(left<=0)left=TOTAL;run=true;last=performance.now();tick=setInterval(loop,250);
   try{const AC=window.AudioContext||window.webkitAudioContext;if(AC){ac=ac||new AC();ac.resume()}}catch(e){}
   try{navigator.wakeLock&&navigator.wakeLock.request("screen").then(l=>{wl=l}).catch(()=>{})}catch(e){}
   draw()}
 function stop(){run=false;clearInterval(tick);try{wl&&wl.release()}catch(e){}wl=null;draw()}
 $("#rxGo").addEventListener("click",()=>run?stop():start());
 $("#rxReset").addEventListener("click",()=>{stop();left=TOTAL;draw()});
 $("#rxNext").addEventListener("click",()=>{const si=stepAt();if(si>=STEPS.length)return;left=TOTAL-(si+1)*SEC;if(left<=0){left=0;stop()}draw()});
 draw();})();
