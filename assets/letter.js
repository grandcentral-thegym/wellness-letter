/* The Gym Wellness Letter — shared behaviour: full-page popups, tabs, #hash links, routine timer */
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const pad=n=>String(n).padStart(2,"0");

/* ---------- popups ---------- */
function openSheet(id){const d=document.getElementById(id);if(!d)return;$$("dialog[open]").forEach(x=>{if(x!==d)x.close()});if(!d.open)d.showModal();document.documentElement.classList.add("locked");d.querySelector(".sheet-body").scrollTop=0}
$$("[data-open]").forEach(b=>b.addEventListener("click",()=>openSheet(b.dataset.open)));
$$("dialog.sheet").forEach(d=>{
  d.addEventListener("close",()=>{if(!$$("dialog[open]").length)document.documentElement.classList.remove("locked")});
  d.querySelector("[data-close]").addEventListener("click",()=>d.close());
  d.addEventListener("click",e=>{if(e.target===d)d.close()});
});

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
 function loop(){const now=performance.now(),was=stepAt();left-=(now-last)/1000;last=now;if(left<=0){left=0;stop();cue(true)}else if(stepAt()!==was)cue();draw()}
 function start(){if(left<=0)left=TOTAL;run=true;last=performance.now();tick=setInterval(loop,250);
   try{const AC=window.AudioContext||window.webkitAudioContext;if(AC){ac=ac||new AC();ac.resume()}}catch(e){}
   try{navigator.wakeLock&&navigator.wakeLock.request("screen").then(l=>{wl=l}).catch(()=>{})}catch(e){}
   draw()}
 function stop(){run=false;clearInterval(tick);try{wl&&wl.release()}catch(e){}wl=null;draw()}
 $("#rxGo").addEventListener("click",()=>run?stop():start());
 $("#rxReset").addEventListener("click",()=>{stop();left=TOTAL;draw()});
 $("#rxNext").addEventListener("click",()=>{const si=stepAt();if(si>=STEPS.length)return;left=TOTAL-(si+1)*SEC;if(left<=0){left=0;stop()}draw()});
 draw();})();
