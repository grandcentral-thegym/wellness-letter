/* The Gym Wellness Letter — challenge proof upload.
   window.CERT (set per issue by tools/build.py) = {url, month, type:"sum"|"pair"|"count", unit, goal, label, photo}
   Sends name · tenant · value · photo to the Google Sheet backend (apps_script/Code.gs) and shows the member's own progress. */
(()=>{
const C=window.CERT,box=document.getElementById("cert");
if(!C||!C.url||!box)return;
const KEY="gc-me";
const q=s=>box.querySelector(s);
const esc=t=>{const d=document.createElement("div");d.textContent=t??"";return d.innerHTML};
const fmt=n=>(Math.round(n*10)/10).toLocaleString("ko-KR",{maximumFractionDigits:1});
let me=null;try{me=JSON.parse(localStorage.getItem(KEY)||"null")}catch(e){}
/* member registered at the entry gate (assets/gate.js): name · tenant · phone are used as-is and cannot be edited here */
let member=null;try{member=JSON.parse(localStorage.getItem("gc-member")||"null")}catch(e){}
if(member&&member.name&&member.tenant)me={name:member.name,tenant:member.tenant};else member=null;
let st=null,busy=false;

box.innerHTML=`
  <h3>인증하기</h3>
  <div id="cProg" hidden></div>
  <div class="join">
    <div class="row" id="cWho">
      <input class="inp" id="cName" placeholder="성함" autocomplete="name" maxlength="20" aria-label="성함">
      <input class="inp" id="cTenant" placeholder="입주사" autocomplete="organization" maxlength="40" aria-label="입주사">
    </div>
    <p class="small" id="cMe" hidden></p>
    ${C.type==="pair"?`<label class="clab">측정 구분<select class="inp" id="cKind"><option value="시작">시작 측정</option><option value="최종">최종 측정</option></select></label>`:""}
    ${C.type!=="count"?`<label class="clab">${esc(C.label)}<input class="inp" id="cVal" type="number" step="0.1" min="0" inputmode="decimal" placeholder="예: ${C.type==="sum"?"5.2":"18.4"}"></label>`:""}
    <label class="file"><input type="file" id="cFile" accept="image/*" capture="environment"><span id="cFileName">${C.photo?"인증 사진 찍기 · 고르기":"사진 추가 (선택)"}</span></label>
    <button class="btn" type="button" id="cSend">${C.type==="count"?"오늘 실천 완료":"인증 올리기"}</button>
    <p class="msg" id="cMsg" aria-live="polite"></p>
    <p class="small">성함·입주사·인증 기록은 챌린지 운영과 리워드 안내에만 사용합니다.</p>
  </div>`;

function msg(t,cls){const m=q("#cMsg");m.className="msg"+(cls?" "+cls:"");m.textContent=t}
function drawMe(){
  const has=!!(me&&me.name&&me.tenant);
  q("#cWho").hidden=has;q("#cMe").hidden=!has;
  if(has)q("#cMe").innerHTML=`${esc(me.name)} · ${esc(me.tenant)}`+(member?"":` <button type="button" class="linkbtn" id="cEdit">바꾸기</button>`);
  const e=q("#cEdit");if(e)e.addEventListener("click",()=>{q("#cName").value=me.name;q("#cTenant").value=me.tenant;me=null;st=null;drawMe();drawProg()});
}
function drawProg(){
  window.GC_ST=st;document.dispatchEvent(new CustomEvent("gc-status")); /* the front page shows the same progress */
  const p=q("#cProg");
  if(!st){p.hidden=true;return}
  p.hidden=false;let big="",sub="",pct=0;
  if(st.type==="sum"){big=`${fmt(st.total||0)}<small>/ ${st.goal} ${esc(st.unit)}</small>`;pct=(st.total||0)/st.goal;
    sub=(st.total||0)>=st.goal?"완주하셨습니다. 축하드립니다.":`${fmt(st.goal-(st.total||0))} ${esc(st.unit)} 남았습니다 · 인증 ${st.count}회`}
  else if(st.type==="pair"){const a=st.first,b=st.last;
    big=a==null?"–":b==null?`${fmt(a)}<small>${esc(st.unit)} 시작</small>`:`${b-a>0?"+":""}${fmt(b-a)}<small>${esc(st.unit)}</small>`;
    pct=a!=null&&b!=null?(a-b)/st.goal:0;
    sub=a==null?"시작 측정을 먼저 올려 주세요.":b==null?"월말 전에 최종 측정을 올려 주세요.":`시작 ${fmt(a)} → 최종 ${fmt(b)} ${esc(st.unit)}${a-b>=st.goal?" · 목표 달성":""}`}
  else{big=`${st.count||0}<small>/ ${st.goal} ${esc(st.unit)}</small>`;pct=(st.count||0)/st.goal;
    sub=(st.count||0)>=st.goal?"목표를 채우셨습니다. 축하드립니다.":st.today?"오늘 체크 완료. 내일 또 만나요.":`${st.goal-(st.count||0)}회 남았습니다`;
    q("#cSend").disabled=!!st.today}
  p.innerHTML=`<dl class="kv" style="grid-template-columns:1fr"><div><dt>나의 기록</dt><dd>${big}</dd></div></dl><div class="bar"><i style="width:${Math.max(0,Math.min(1,pct))*100}%"></i></div><p class="small">${sub}</p>${rankLine(st)?`<p class="cert-rank">${rankLine(st)}</p>`:""}`;
}
/* where I stand among the members taking part (only my own place and the number of members: no names) */
function rankLine(s){
  if(!s||!s.riders)return "";
  const who=`함께하는 회원 ${s.riders}명`;
  if(!s.rank)return who;
  const gap=s.rank===1?"가장 앞서 계십니다":typeof s.gap==="number"&&s.gap>0?`앞 순위까지 ${fmt(s.gap)} ${esc(s.unit)}`:"";
  return `현재 ${s.rank}위${gap?" · "+gap:""} · ${who}`;
}
window.GC_rankLine=rankLine;
/* records that could not be sent (no signal in the lift, for example) wait on this device and go up the next time the letter is opened.
   Each record carries a key so the backend never counts the same one twice. */
const PK="gc-pending";
const rdP=()=>{try{return JSON.parse(localStorage.getItem(PK)||"[]")}catch(e){return []}};
const wrP=a=>{try{localStorage.setItem(PK,JSON.stringify(a));return true}catch(e){return false}};
const post=b=>fetch(C.url,{method:"POST",headers:{"Content-Type":"text/plain;charset=utf-8"},body:JSON.stringify(b)}).then(r=>r.json());
let flushing=false;
async function flush(){
  if(flushing)return;flushing=true;
  try{for(const it of rdP()){
    let j;try{j=await post(it)}catch(e){break}
    wrP(rdP().filter(x=>x.key!==it.key));
    if(j&&j.ok&&it.month===C.month){st=j;drawProg();msg("보관해 둔 기록을 올렸습니다.","ok");document.dispatchEvent(new CustomEvent("gc-cert-done"))}
    else if(j&&!j.ok&&it.month===C.month)msg("보관해 둔 기록을 올리지 못했습니다: "+(j.error||""),"err");
  }}finally{flushing=false}
}
async function load(){
  if(!me)return;
  try{const r=await fetch(`${C.url}?action=status&month=${encodeURIComponent(C.month)}&name=${encodeURIComponent(me.name)}&tenant=${encodeURIComponent(me.tenant)}${member?"&phone="+encodeURIComponent(member.phone):""}`);
    const j=await r.json();if(j.ok){st=j;drawProg()}}catch(e){}
}
/* shrink the photo in the browser before upload: longest side 1280px, JPEG */
function shrink(file){return new Promise((res,rej)=>{
  const url=URL.createObjectURL(file),img=new Image();
  img.onload=()=>{const k=Math.min(1,1280/Math.max(img.width,img.height)),c=document.createElement("canvas");
    c.width=Math.round(img.width*k);c.height=Math.round(img.height*k);c.getContext("2d").drawImage(img,0,0,c.width,c.height);
    URL.revokeObjectURL(url);res(c.toDataURL("image/jpeg",.72))};
  img.onerror=()=>{URL.revokeObjectURL(url);rej(new Error("image"))};img.src=url})}

q("#cFile").addEventListener("change",e=>{const f=e.target.files[0];q("#cFileName").textContent=f?f.name:(C.photo?"인증 사진 찍기 · 고르기":"사진 추가 (선택)")});
q("#cSend").addEventListener("click",async()=>{
  if(busy)return;
  const name=me?me.name:q("#cName").value.trim(),tenant=me?me.tenant:q("#cTenant").value.trim();
  if(!name||!tenant)return msg("성함과 입주사를 모두 입력해 주세요.","err");
  const body={month:C.month,name,tenant,key:Date.now().toString(36)+"-"+Math.random().toString(36).slice(2,8)};if(member)body.phone=member.phone;
  if(C.type!=="count"){const v=parseFloat(q("#cVal").value);if(!isFinite(v)||v<=0)return msg("숫자로 입력해 주세요. 예: 5.2","err");body.value=v}
  if(C.type==="pair")body.kind=q("#cKind").value;
  const f=q("#cFile").files[0];
  if(C.photo&&!f)return msg("인증 사진을 올려 주세요.","err");
  busy=true;q("#cSend").disabled=true;msg("올리는 중입니다. 잠시만 기다려 주세요.");
  try{
    if(f)body.photo=await shrink(f);
    /* text/plain keeps this a simple request, which the Apps Script web app accepts without a CORS preflight */
    let j;
    try{j=await post(body)}
    catch(e){ /* no answer from the backend: keep the record and send it later */
      const a=rdP();a.push(body);
      if(wrP(a)){if(q("#cVal"))q("#cVal").value="";q("#cFile").value="";q("#cFileName").textContent=C.photo?"인증 사진 찍기 · 고르기":"사진 추가 (선택)";
        msg("연결이 고르지 않아 기록을 보관해 두었습니다. 다음에 레터를 여실 때 자동으로 올려 드립니다.","ok");busy=false;q("#cSend").disabled=false;return}
      throw e}
    if(!j.ok)msg(j.error||"올리지 못했습니다. 잠시 후 다시 시도해 주세요.","err");
    else{me={name,tenant};try{localStorage.setItem(KEY,JSON.stringify(me))}catch(e){}
      st=j;if(q("#cVal"))q("#cVal").value="";q("#cFile").value="";q("#cFileName").textContent=C.photo?"인증 사진 찍기 · 고르기":"사진 추가 (선택)";
      drawMe();drawProg();msg("인증이 올라갔습니다. 수고하셨습니다.","ok");document.dispatchEvent(new CustomEvent("gc-cert-done"))}
  }catch(e){msg("올리지 못했습니다. 연결 상태를 확인하고 다시 시도해 주세요.","err")}
  busy=false;if(!(st&&st.type==="count"&&st.today))q("#cSend").disabled=false;
});
drawMe();load().then(flush);
})();
