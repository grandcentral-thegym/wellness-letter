/* The Gym Wellness Letter — "오늘의 웰니스" (three small things to do today) and "이달의 퀴즈".
   The checklist lives on this device only and starts again each day (Seoul time).
   The quiz answer is sent once to the sheet backend (apps_script/Code.gs, action "quiz") when the visitor is a registered member. */
(()=>{
const $=s=>document.querySelector(s);
const esc=t=>{const d=document.createElement("div");d.textContent=t??"";return d.innerHTML};
const today=()=>new Intl.DateTimeFormat("en-CA",{timeZone:"Asia/Seoul"}).format(new Date());
const get=k=>{try{return JSON.parse(localStorage.getItem(k)||"null")}catch(e){return null}};
const put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};

/* ---------- 오늘의 웰니스 ---------- */
const box=$("#ritual");
if(box){
  const KEY="gc-ritual";
  let S=get(KEY);if(!S||S.day!==today())S={day:today()};
  const draw=()=>{
    let n=0;box.querySelectorAll("li[data-r]").forEach(li=>{const on=!!S[li.dataset.r];li.classList.toggle("on",on);if(on)n++;
      li.querySelector("button").setAttribute("aria-label",li.querySelector("span").textContent+(on?" · 완료":""))});
    $("#rtN").textContent=n;$("#rtDone").hidden=n<3};
  const mark=k=>{if(S.day!==today())S={day:today()};if(S[k])return;S[k]=1;put(KEY,S);draw()};
  /* reading: the health-information popup was opened */
  const letter=document.getElementById("dlg-letter");
  if(letter)new MutationObserver(()=>{if(letter.open)mark("read")}).observe(letter,{attributes:true,attributeFilter:["open"]});
  document.addEventListener("gc-routine-done",()=>mark("routine"));
  /* an issue whose routine has no timer: opening the routine counts */
  const rt=document.getElementById("dlg-routine");
  if(rt&&!window.ROUTINE)new MutationObserver(()=>{if(rt.open)mark("routine")}).observe(rt,{attributes:true,attributeFilter:["open"]});
  document.addEventListener("gc-cert-done",()=>mark("cert"));
  /* a daily-check challenge already ticked today (from another device) counts too */
  document.addEventListener("gc-status",()=>{const st=window.GC_ST;if(st&&st.type==="count"&&st.today)mark("cert")});
  box.querySelector('[data-r="cert"] button').addEventListener("click",()=>setTimeout(()=>{const c=document.getElementById("cert");if(c&&window.GC_reveal)window.GC_reveal(c)},350));
  draw();
}

/* ---------- the today row: arrows step through its cards on wide screens ---------- */
const row=$("#today");
if(row&&$("#tdPrev")){
  const step=d=>row.scrollBy({left:d*row.querySelector(".td").getBoundingClientRect().width,behavior:"smooth"});
  const sync=()=>{$("#tdPrev").disabled=row.scrollLeft<4;$("#tdNext").disabled=row.scrollLeft+row.clientWidth>row.scrollWidth-4};
  $("#tdPrev").addEventListener("click",()=>step(-1));$("#tdNext").addEventListener("click",()=>step(1));
  row.addEventListener("scroll",sync,{passive:true});addEventListener("resize",sync);sync();
}

/* ---------- 이달의 퀴즈 ---------- */
const Q=window.GC_QUIZ,card=$("#quizCard"),pane=$("#quizPane");
if(Q&&card&&pane){
  const KEY="gc-quiz-"+Q.issue;
  let R=get(KEY); /* {pick, ok, sent} */
  let m=get("gc-member");if(!(m&&m.name&&m.tenant&&m.phone))m=null;
  const send=()=>{
    if(!R||R.sent||!m||!Q.url)return;
    /* "issue" (not "month"): a backend that does not know the quiz yet rejects this instead of taking it for a challenge record */
    fetch(Q.url,{method:"POST",headers:{"Content-Type":"text/plain;charset=utf-8"},body:JSON.stringify({action:"quiz",issue:Q.issue,name:m.name,tenant:m.tenant,phone:m.phone,answer:Q.choices[R.pick]})})
      .then(r=>r.json()).then(j=>{if(j&&j.ok){R.sent=1;put(KEY,R)}}).catch(()=>{});
  };
  const draw=()=>{
    card.classList.toggle("done",!!R);
    card.querySelector(".qc-go").textContent=R?(R.ok?"정답을 맞히셨습니다 · 해설 다시 보기":"해설 다시 보기"):"풀어 보기";
    pane.innerHTML=`<p class="qz-q">${Q.q}</p>
      <div class="qz-opts">${Q.choices.map((c,i)=>`<button type="button" data-i="${i}" ${R?"disabled":""} class="${R?(i===Q.answer?"right":i===R.pick?"wrong":""):""}">${esc(c)}</button>`).join("")}</div>
      ${R?`<div class="qz-res" aria-live="polite"><strong>${R.ok?"정답입니다":"정답은 ‘"+esc(Q.choices[Q.answer])+"’입니다"}</strong><p>${Q.why}</p><p class="small">이달의 건강 정보에서 더 자세히 보실 수 있습니다.</p></div>`:`<p class="small" style="text-align:center;margin:0">한 번만 답하실 수 있습니다. 이달의 건강 정보를 먼저 읽어 보셔도 좋습니다.</p>`}`;
    pane.querySelectorAll("button[data-i]").forEach(b=>b.addEventListener("click",()=>{
      if(R)return;const i=+b.dataset.i;R={pick:i,ok:i===Q.answer};put(KEY,R);draw();send()}));
  };
  draw();send(); /* an answer that did not reach the sheet last time is sent again */
}
})();
