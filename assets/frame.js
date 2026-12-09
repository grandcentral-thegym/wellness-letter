/* The Gym Wellness Letter — one layout on every screen.
   The letter is laid out for a phone. On a wider screen this script (first thing in <head>) stops the page and shows
   the very same address inside a phone-width column, so a desktop visitor sees exactly what a phone shows.
   The one exception is the issue poster: a landscape sheet, which the column hands to this outer page to show large. */
(()=>{
if(window.top!==window.self||innerWidth<=640)return; /* already inside the column, or a phone */
try{window.stop()}catch(e){}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const title=document.title||"The Gym 웰니스 레터";
document.documentElement.innerHTML=`<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${esc(title)}</title>
<style>
html,body{margin:0;height:100%;background:#E9E6E0}
body{display:grid;justify-items:center}
iframe{width:430px;max-width:100%;height:100dvh;border:0;background:#FBFAF8;box-shadow:0 0 0 1px #DEDBD4,0 30px 80px -30px rgba(22,24,26,.35)}
#pz{position:fixed;inset:0;z-index:5;background:rgba(18,20,24,.86);display:grid;grid-template-rows:minmax(0,1fr) auto;justify-items:center;align-items:center;gap:14px;padding:24px}
#pz[hidden]{display:none}
#pz img{max-width:100%;max-height:100%;min-height:0;object-fit:contain;background:#fff;box-shadow:0 20px 60px rgba(0,0,0,.5)}
#pz p{margin:0;display:flex;gap:18px;align-items:center;font:14px/1 "Noto Sans KR",sans-serif}
#pz a{color:#F4F1EA}
#pz button{appearance:none;border:1px solid #F4F1EA;background:none;color:#F4F1EA;padding:9px 26px;font:inherit;cursor:pointer}
</style></head><body><iframe src="${esc(location.href)}" title="${esc(title)}"></iframe>
<div id="pz" hidden role="dialog" aria-label="포스터 크게 보기"><img alt=""><p><a target="_blank" rel="noopener">PDF로 열기</a><button type="button">닫기</button></p></div></body>`;
const pz=document.getElementById("pz"),close=()=>{pz.hidden=true};
addEventListener("message",e=>{
  if(e.origin!==location.origin||!e.data||!e.data.gcPoster)return;
  const u=new URL(e.data.gcPoster,location.href);if(u.origin!==location.origin)return;
  pz.querySelector("img").src=u.href;pz.querySelector("img").alt=String(e.data.alt||"");
  pz.querySelector("a").href=u.href.replace(/\.jpg$/,".pdf");pz.hidden=false;pz.querySelector("button").focus()});
pz.addEventListener("click",e=>{if(e.target===pz||e.target.closest("button"))close()});
addEventListener("keydown",e=>{if(e.key==="Escape")close()});
/* narrowed to a phone's width: show the page itself again */
addEventListener("resize",()=>{if(innerWidth<=640)location.reload()});
})();
