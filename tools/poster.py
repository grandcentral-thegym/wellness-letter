#!/usr/bin/env python3
"""Printable A4 landscape poster for an issue (for the stand at The Gym).

    python3 tools/poster.py 2027-01 OUT_DIR

Writes OUT_DIR/poster-2027-01.html; print it to PDF at A4 landscape with backgrounds on.
Only the January issue is laid out so far.
"""
import base64, io, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import art
import qrcode

ROOT = HERE.parent
URL = "https://grandcentral-thegym.github.io/wellness-letter/"
MARK = (HERE / "gc-mark.svg.txt").read_text(encoding="utf8")
WORD = (HERE / "gc-word.svg.txt").read_text(encoding="utf8")


def qr_data():
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, box_size=12, border=2)
    q.add_data(URL); q.make(fit=True)
    buf = io.BytesIO(); q.make_image(fill_color="#16181A", back_color="white").save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def img_data(name):
    return "data:image/jpeg;base64," + base64.b64encode((ROOT / "assets" / "img" / name).read_bytes()).decode()


MOVES = ["제자리 걷기", "어깨 돌리기", "가슴 열기", "옆구리 스트레칭", "발목 돌리기", "뒤꿈치 들기", "무릎 들어 올리기", "스쿼트", "가볍게 걷기", "호흡 정리"]

CSS = """
@page{size:A4 landscape;margin:0}
*{box-sizing:border-box}
html,body{margin:0}
body{width:1123px;height:794px;background:#FBFAF8;color:#16181A;font-family:"Noto Sans KR",sans-serif;font-weight:300;font-size:11.5px;line-height:1.7;word-break:keep-all;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.sheet{width:1123px;height:794px;padding:26px 34px 22px;display:grid;grid-template-rows:auto minmax(0,1fr) auto auto;gap:14px;overflow:hidden}
.lbl{font-family:"Jost",sans-serif;font-weight:400;font-size:9px;letter-spacing:.22em;text-transform:uppercase;color:#74726D}
.serif{font-family:"Noto Serif KR",serif}
header{display:grid;grid-template-columns:1fr auto 1fr;align-items:end;border-bottom:1px solid #16181A;padding-bottom:12px}
.brand{display:flex;align-items:center;gap:12px}
.brand .gc-mark{width:17px;height:auto;color:#16181A}.brand .gc-word{width:118px;height:auto;color:#16181A}
.mast{text-align:center}
.mast b{display:block;font-family:"Jost",sans-serif;font-weight:400;font-size:25px;letter-spacing:.38em;padding-left:.38em;line-height:1.1}
.meta{display:flex;gap:16px;justify-content:flex-end}
main{display:grid;grid-template-columns:292px minmax(0,1fr) 236px;gap:22px;min-height:0}
.photo{position:relative;overflow:hidden;background:#111}
.photo img,.photo svg.plate{width:100%;height:100%;object-fit:cover;display:block}
.photo::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(12,14,18,.1) 30%,rgba(12,14,18,.86) 100%)}
.photo div{position:absolute;left:20px;right:18px;bottom:20px;z-index:1;color:#fff;display:grid;gap:8px}
.photo .lbl{color:rgba(255,255,255,.8)}
.photo .tag{font-family:"Jost",sans-serif;font-size:19px;letter-spacing:.3em;text-transform:uppercase}
.photo h1{margin:0;font-family:"Noto Serif KR",serif;font-weight:300;font-size:23px;line-height:1.45}
.photo p{margin:0;font-size:11px;color:rgba(255,255,255,.9)}
.topic{display:grid;grid-template-rows:auto repeat(3,minmax(0,1fr)) auto;gap:0;min-height:0}
.topic>h2{margin:2px 0 8px;font-family:"Noto Serif KR",serif;font-weight:400;font-size:19px;line-height:1.4}
.it{display:grid;grid-template-columns:22px minmax(0,1fr) 196px;gap:12px;align-items:center;border-top:1px solid #DEDBD4;padding:7px 0}
.it .n{font-family:"Jost",sans-serif;font-size:11px;color:#A07E4F;letter-spacing:.08em;align-self:start;padding-top:3px}
.it h3{margin:0 0 3px;font-family:"Noto Serif KR",serif;font-weight:400;font-size:14.5px;line-height:1.4}
.it p{margin:0;color:#3A3D40;font-size:11px;line-height:1.65}
.it svg{width:100%;height:auto;display:block}
.tips{border-top:1px solid #16181A;padding-top:8px;display:grid;grid-template-columns:auto repeat(3,1fr);gap:14px;align-items:baseline}
.tips b{font-weight:500}.tips span{color:#74726D;font-size:10.5px;display:block}
aside{background:#16181A;color:#F4F1EA;padding:20px 18px 18px;display:grid;grid-template-rows:auto auto auto 1fr auto;gap:10px;min-height:0}
aside .lbl{color:rgba(244,241,234,.6)}
aside h2{margin:0;font-family:"Noto Serif KR",serif;font-weight:400;font-size:18px;line-height:1.4}
aside .big{font-family:"Jost",sans-serif;font-weight:300;font-size:50px;line-height:1}
aside .big small{font-size:13px;letter-spacing:.12em;color:rgba(244,241,234,.7);margin-left:6px}
aside p{margin:0;font-size:10.8px;color:rgba(244,241,234,.82);line-height:1.6}
.qr{background:#fff;padding:9px;display:grid;grid-template-columns:96px 1fr;gap:10px;align-items:center;color:#16181A;align-self:end}
.qr img{width:96px;height:96px;display:block}
.qr b{font-family:"Noto Serif KR",serif;font-weight:400;font-size:13px;display:block;line-height:1.4}
.qr span{font-size:9.6px;color:#74726D;line-height:1.5;display:block;margin-top:3px}
aside dl{margin:0;display:grid;gap:4px;border-top:1px solid rgba(244,241,234,.22);padding-top:9px}
aside dl div{display:grid;grid-template-columns:62px 1fr;gap:8px;font-size:10.4px}
aside dt{color:rgba(244,241,234,.6)}aside dd{margin:0}
.routine{border-top:1px solid #16181A;border-bottom:1px solid #DEDBD4;padding:9px 0 8px;display:grid;grid-template-columns:150px minmax(0,1fr);gap:16px;align-items:center}
.routine h2{margin:4px 0 4px;font-family:"Noto Serif KR",serif;font-weight:400;font-size:16px;line-height:1.4}
.routine p{margin:0;font-size:10.5px;color:#74726D;line-height:1.55}
.moves{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:4px}
.moves div{display:grid;justify-items:center;gap:1px;text-align:center}
.moves svg{width:100%;max-width:66px;height:auto}
.moves i{font-style:normal;font-family:"Jost",sans-serif;font-size:9px;color:#A07E4F;letter-spacing:.1em}
.moves span{font-size:9.6px;line-height:1.3}
footer{display:flex;justify-content:space-between;align-items:baseline;gap:20px;font-size:10px;color:#74726D}
footer b{font-weight:400;color:#16181A}
"""


def heart_plate():
    """Cover artwork for the heart-health issue: a fine-line heart on a dial, crossed by a pulse trace."""
    import math
    ticks = "".join(
        f'<line x1="{150+math.cos(a)*r1:.1f}" y1="{168+math.sin(a)*r1:.1f}" x2="{150+math.cos(a)*126:.1f}" y2="{168+math.sin(a)*126:.1f}" stroke="{c}" stroke-width="{w}"/>'
        for k in range(60)
        for a, r1, c, w in [(math.radians(k * 6 - 90), 118 if k % 5 == 0 else 122, "#A07E4F" if k % 5 == 0 else "rgba(255,255,255,.22)", 1 if k % 5 == 0 else .6)])
    heart = "M150 232 C 78 180, 80 108, 118 108 C 136 108, 150 122, 150 138 C 150 122, 164 108, 182 108 C 220 108, 222 180, 150 232 Z"
    ecg = "M-10 172 H70 q6 -9 12 0 h12 l5 7 l9 -58 l9 80 l6 -29 h14 q10 -16 20 0 H310"
    return f"""<svg class="plate" viewBox="0 0 300 440" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<defs><radialGradient id="pg" cx="50%" cy="38%" r="75%"><stop offset="0" stop-color="#2b2f38"/><stop offset=".55" stop-color="#15181e"/><stop offset="1" stop-color="#0b0d11"/></radialGradient>
<linearGradient id="eg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".25" stop-color="#fff" stop-opacity=".9"/><stop offset=".8" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<rect width="300" height="440" fill="url(#pg)"/>
<g fill="none"><circle cx="150" cy="168" r="134" stroke="rgba(255,255,255,.08)"/><circle cx="150" cy="168" r="100" stroke="rgba(255,255,255,.07)"/><circle cx="150" cy="168" r="160" stroke="rgba(255,255,255,.05)"/></g>
{ticks}
<path d="{heart}" fill="rgba(160,126,79,.10)" stroke="#A07E4F" stroke-width="1.3" stroke-linejoin="round"/>
<path d="{heart}" fill="none" stroke="rgba(255,255,255,.28)" stroke-width=".6" transform="translate(150 168) scale(1.12) translate(-150 -168)"/>
<path d="{ecg}" fill="none" stroke="url(#eg)" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>
<circle cx="204" cy="172" r="2.6" fill="#C9A46B"/>
<text x="150" y="26" text-anchor="middle" font-family="Jost,sans-serif" font-size="7.5" letter-spacing="2.6" fill="rgba(255,255,255,.6)">RESTING HEART RATE · 60 – 100 BPM</text>
</svg>"""


def january():
    figs = "".join(f'<div>{f}<i>{i:02d}</i><span>{n}</span></div>' for i, (f, n) in enumerate(zip(art.ROUTINE_JAN, MOVES), 1))
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>The Gym Wellness Letter · 2027년 1월호 포스터</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500&family=Noto+Serif+KR:wght@300;400;500&family=Noto+Sans+KR:wght@300;400;500&display=swap">
<style>{CSS}</style></head><body><div class="sheet">
<header>
  <div class="brand">{MARK}{WORD}</div>
  <div class="mast"><b>THE GYM</b><span class="lbl">Wellness Letter</span></div>
  <div class="meta"><span class="lbl">No. 01</span><span class="lbl">January 2027</span><span class="lbl">Heart Health</span></div>
</header>
<main>
  <section class="photo">{heart_plate()}
    <div><span class="lbl">This Month&#8217;s Topic</span><span class="tag">Heart Health</span>
    <h1>새해 첫 웰니스 습관,<br>심장을 깨우는<br>움직임에서 시작합니다</h1>
    <p>거창한 목표보다 매일의 작은 움직임이 겨울철 심혈관 건강을 지킵니다.</p></div>
  </section>
  <section class="topic">
    <h2>겨울철 심혈관 건강, 매일의 움직임이 지킵니다</h2>
    <div class="it"><span class="n">01</span><div><h3>추운 겨울, 심장은 더 많은 일을 합니다</h3><p>기온이 낮아지면 혈관이 수축하고 혈압이 상승해 심장의 부담이 커집니다. 고혈압, 당뇨병, 이상지질혈증이 있으신 분은 겨울철 관리에 각별히 유의해 주세요.</p></div>{art.vessel()}</div>
    <div class="it"><span class="n">02</span><div><h3>오래 앉아 있는 습관, 심혈관 건강의 적신호</h3><p>장시간 앉아 있는 생활과 신체활동 부족은 혈액순환과 대사 건강에 좋지 않습니다. 업무 중 틈틈이 몸을 움직이는 습관이 중요합니다.</p></div>{art.sit_to_move()}</div>
    <div class="it"><span class="n">03</span><div><h3>일주일 150분, 심장을 위한 유산소 운동</h3><p>세계보건기구(WHO)는 성인에게 주당 150~300분의 중강도 유산소 신체활동을 권장합니다. 체력에 맞추어 조금씩 늘려 가세요.</p></div>{art.week_150()}</div>
    <div class="tips"><span class="lbl">Daily Tip</span>
      <div><b>점심 후 10분 걷기</b><span>식사 후 가볍게 10분</span></div>
      <div><b>계단 이용하기</b><span>엘리베이터 대신 계단</span></div>
      <div><b>주 3회 유산소 운동</b><span>트레드밀 · 실내 자전거</span></div>
    </div>
  </section>
  <aside>
    <span class="lbl">January Challenge</span>
    <h2>2027 New Year<br>Running Challenge</h2>
    <div><span class="big">50<small>KM</small></span><p style="margin-top:8px">한 달간 트레드밀 누적 50km, 새해 첫 목표를 함께 완주합니다. 걷기도 포함됩니다.</p></div>
    <div class="qr"><img src="{qr_data()}" alt="웰니스 레터 QR 코드"><div><b>QR로 레터 열기</b><span>건강 정보 전문, 5분 루틴 타이머, 챌린지 인증까지 레터에서 진행합니다.</span></div></div>
    <dl>
      <div><dt>기록 인증</dt><dd>1월 1일 ~ 25일</dd></div>
      <div><dt>시상</dt><dd>누적 거리 1~3위 · 완주자 추첨 5명</dd></div>
      <div><dt>결과 발표</dt><dd>2월 5일</dd></div>
    </dl>
  </aside>
</main>
<section class="routine">
  <div><span class="lbl">Trainer&#8217;s Prescription</span><h2>심장을 깨우는<br>하루 5분 순환 루틴</h2><p>10가지 동작 · 동작별 30초<br>편안한 호흡을 유지하며 진행합니다.</p></div>
  <div class="moves">{figs}</div>
</section>
<footer>
  <span><b>GX</b> 화 서킷 트레이닝 · 목 폼롤러 스트레칭 12:10 – 12:30 GX룸 &nbsp;|&nbsp; <b>운영</b> 평일 06:30 – 22:00 (Break Time 10–11시, 15–16시) · 문의 02-6411-6154</span>
  <span><b>다음 호</b> 2월 · 과일은 건강식품일까요? &nbsp;|&nbsp; Operated by Haevichi Hotels &amp; Resorts</span>
</footer>
</div></body></html>"""


if __name__ == "__main__":
    issue, out = sys.argv[1], pathlib.Path(sys.argv[2])
    if issue != "2027-01":
        sys.exit("Only 2027-01 is laid out so far.")
    out.mkdir(parents=True, exist_ok=True)
    (out / f"poster-{issue}.html").write_text(january(), encoding="utf8")
    print(out / f"poster-{issue}.html")
