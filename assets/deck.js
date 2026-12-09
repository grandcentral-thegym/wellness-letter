/* The Gym Wellness Letter — the front page as pages in a row.
   Moved by a swipe (or a drag with the mouse), the arrows, the tabs, or the left and right keys. */
(()=>{
const track=document.getElementById("deck"),nav=document.getElementById("dkNav");
if(!track||!nav)return;
const slides=[...track.children],tabs=[...nav.querySelectorAll(".dk-tabs button")];
const prev=nav.querySelector(".dk-prev"),next=nav.querySelector(".dk-next"),count=nav.querySelector(".dk-count");
const pad=n=>String(n).padStart(2,"0"),clamp=i=>Math.max(0,Math.min(slides.length-1,i));
const calm=matchMedia("(prefers-reduced-motion:reduce)").matches;
let at=-1,d0=null,moved=false;
const left=i=>slides[i].offsetLeft-track.offsetLeft;
function go(i,quick){
  i=clamp(i);track.scrollTo({left:left(i),behavior:quick||calm?"auto":"smooth"});
  /* a new page starts at its top */
  const main=nav.parentElement,y=main.getBoundingClientRect().top+scrollY;if(i!==at&&scrollY>y)scrollTo({top:y,behavior:"auto"});
}
function sync(){
  let i=0,best=1e9;slides.forEach((s,k)=>{const d=Math.abs(left(k)-track.scrollLeft);if(d<best){best=d;i=k}});
  track.style.height=slides[i].offsetHeight+"px"; /* the page is only as tall as the one being read */
  if(i===at)return;at=i;
  tabs.forEach((t,k)=>{t.classList.toggle("on",k===i);t.setAttribute("aria-selected",k===i?"true":"false")});
  if(tabs[i]&&tabs[i].scrollIntoView)tabs[i].parentElement.scrollTo({left:tabs[i].offsetLeft-tabs[i].parentElement.offsetLeft-20,behavior:"smooth"});
  count.textContent=pad(i+1)+" / "+pad(slides.length);prev.disabled=i===0;next.disabled=i===slides.length-1;
}
prev.addEventListener("click",()=>go(at-1));next.addEventListener("click",()=>go(at+1));
tabs.forEach((t,k)=>t.addEventListener("click",()=>go(k)));
document.querySelectorAll("[data-dk]").forEach(b=>b.addEventListener("click",()=>go(+b.dataset.dk)));
let t;track.addEventListener("scroll",()=>{clearTimeout(t);t=setTimeout(sync,60)});
new ResizeObserver(sync).observe(track);slides.forEach(s=>new ResizeObserver(sync).observe(s));
/* a turned or resized screen keeps the page that was open */
addEventListener("resize",()=>{if(at>=0&&!d0)track.scrollLeft=left(at)});
addEventListener("keydown",e=>{
  if(e.key!=="ArrowLeft"&&e.key!=="ArrowRight")return;
  if(document.querySelector("dialog[open],.aw-over")||/INPUT|TEXTAREA|SELECT/.test((e.target||{}).tagName||""))return;
  go(at+(e.key==="ArrowRight"?1:-1));
});
/* mouse: drag the page sideways (touch screens swipe natively) */
track.addEventListener("pointerdown",e=>{if(e.pointerType!=="mouse"||e.button!==0||e.target.closest(".today,.td-nav"))return;d0={x:e.clientX,l:track.scrollLeft};moved=false});
addEventListener("pointermove",e=>{if(!d0)return;const dx=e.clientX-d0.x;if(!moved&&Math.abs(dx)>8){moved=true;track.classList.add("drag")}if(moved)track.scrollLeft=d0.l-dx});
addEventListener("pointerup",e=>{if(!d0)return;const dx=e.clientX-d0.x,was=moved;d0=null;
  if(!was)return;track.classList.remove("drag");go(Math.abs(dx)>60?at+(dx<0?1:-1):at);setTimeout(()=>{moved=false},0)});
track.addEventListener("click",e=>{if(moved){e.preventDefault();e.stopPropagation()}},true);
track.addEventListener("dragstart",e=>e.preventDefault());
window.GC_deck=go;
sync();
})();
