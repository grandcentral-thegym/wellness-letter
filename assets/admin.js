/* The Gym Wellness Letter — operator view (/admin/).
   The password is sent to the sheet script and checked there (script property ADMIN_KEY).
   It is kept only in this page's memory: closing or reloading the page logs out. */
(()=>{
const API=window.GC_API,$=s=>document.querySelector(s);
const esc=t=>{const d=document.createElement("div");d.textContent=t??"";return d.innerHTML};
let key="",data=null,tab="members",q="";
const msg=(t,c)=>{const m=$("#aMsg");m.className="msg"+(c?" "+c:"");m.textContent=t};

async function load(){
  const r=await fetch(API,{method:"POST",headers:{"Content-Type":"text/plain;charset=utf-8"},body:JSON.stringify({action:"admin",key})});
  return r.json();
}
$("#aLogin").addEventListener("submit",async e=>{e.preventDefault();
  key=$("#aKey").value;if(!key)return msg("비밀번호를 입력해 주세요.","err");
  const b=e.target.querySelector(".btn");b.disabled=true;msg("확인하는 중입니다.");
  try{const j=await load();
    if(!j.ok){key="";msg(j.error||"들어가지 못했습니다.","err")}
    else if(!j.members){key="";msg("시트 코드가 예전 버전입니다. 새 버전으로 배포해 주세요.","err")}
    else{data=j;$("#aKey").value="";$("#aLogin").hidden=true;$("#aBody").hidden=false;draw()}
  }catch(err){key="";msg("연결하지 못했습니다. 잠시 후 다시 시도해 주세요.","err")}
  b.disabled=false});

const table=(head,rows,link)=>rows.length?`<div class="tbl"><table><thead><tr>${head.map(h=>`<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${
  rows.map(r=>`<tr>${r.map((c,i)=>`<td>${i===link&&c?`<a href="${esc(c)}" target="_blank" rel="noopener">사진 보기</a>`:esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`:`<p class="empty">아직 기록이 없습니다.</p>`;
const hit=r=>!q||r.some(c=>String(c).toLowerCase().includes(q));

/* download what is on screen as a CSV file that opens in Excel */
function csv(name,head,rows){
  const body=[head].concat(rows).map(r=>r.map(c=>`"${String(c??"").replace(/"/g,'""')}"`).join(",")).join("\r\n");
  const a=document.createElement("a");a.href=URL.createObjectURL(new Blob(["﻿"+body],{type:"text/csv;charset=utf-8"}));a.download=name+".csv";a.click();URL.revokeObjectURL(a.href)}

function draw(){
  const ms=Object.keys(data.months),tenants=new Set(data.members.map(m=>m[2]));
  $("#aStats").innerHTML=`<div><dt>회원</dt><dd>${data.members.length}<small>명</small></dd></div><div><dt>참여 입주사</dt><dd>${tenants.size}<small>곳</small></dd></div><div><dt>인증</dt><dd>${ms.reduce((a,m)=>a+data.months[m].count,0)}<small>건</small></dd></div>`;
  $("#aTabs").innerHTML=[["members","회원"]].concat(ms.map(m=>[m,+m.slice(5)+"월 챌린지"])).map(([k,l])=>`<button type="button" role="tab" aria-selected="${k===tab}" data-k="${k}">${l}</button>`).join("");
  const tools=`<div class="adm-tools"><input class="inp" id="aQ" placeholder="이름·입주사·번호로 찾기" value="${esc(q)}"><button type="button" class="btn ghost" id="aCsv">엑셀로 받기</button><button type="button" class="btn ghost" id="aRe">새로고침</button></div>`;
  let top="",exp;
  if(tab==="members"){
    const by={};data.members.forEach(m=>by[m[2]]=(by[m[2]]||0)+1);
    top=`<h3 class="sub-h">입주사별 회원</h3>${table(["입주사","회원 수"],Object.entries(by).sort((a,b)=>b[1]-a[1]))}<h3 class="sub-h">회원 목록</h3>`;
  }else top=`<h3 class="sub-h">${esc(data.months[tab].title)} · 현황</h3>`;
  $("#aView").innerHTML=top+tools+`<div id="aRows"></div>`;
  /* only the tables are redrawn while typing: the search box itself must stay in place,
     otherwise Korean input breaks apart into separate letters (ㄱㅣㅁ) */
  function rows(){
    if(tab==="members"){const head=["등록 시간","이름","입주사","휴대폰"],r=data.members.slice().reverse().filter(hit);
      $("#aRows").innerHTML=table(head,r);exp=["회원",head,r]}
    else{const M=data.months[tab],r=M.rows.filter(hit),rec=M.recent.filter(hit);
      $("#aRows").innerHTML=table(M.head,r)+`<h3 class="sub-h">최근 인증 (최대 50건)</h3>`+table(["시간","이름","입주사","구분","값","사진","확인","휴대폰"],rec,5);exp=[tab+" 챌린지",M.head,r]}
  }
  rows();
  $("#aAt").textContent=data.at+" 기준 · 인증 사진은 The Gym 구글 계정으로 로그인한 상태에서 열립니다.";
  $("#aTabs").querySelectorAll("button").forEach(b=>b.addEventListener("click",()=>{tab=b.dataset.k;q="";draw()}));
  $("#aQ").addEventListener("input",e=>{q=e.target.value.trim().toLowerCase();rows()});
  $("#aCsv").addEventListener("click",()=>csv(...exp));
  $("#aRe").addEventListener("click",async()=>{try{const j=await load();if(j.ok){data=j;draw()}}catch(e){}});
}
})();
