#!/usr/bin/env python3
"""Printable A4 landscape poster for an issue (for the stand at The Gym).

    python3 tools/poster.py 2027-01 OUT_DIR

Writes OUT_DIR/poster-2027-01.html; print it to PDF at A4 landscape with backgrounds on.
January and February are laid out so far.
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
main{display:grid;grid-template-columns:352px minmax(0,1fr) 184px;gap:22px;min-height:0}
.photo{position:relative;overflow:hidden;background:#111}
.photo img,.photo svg.plate{width:100%;height:100%;object-fit:cover;display:block}
.photo::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(12,14,18,.04) 24%,rgba(12,14,18,.6) 54%,rgba(12,14,18,.9) 100%)}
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
aside{background:#16181A;color:#F4F1EA;padding:18px 15px 16px;display:grid;grid-template-rows:auto auto auto auto 1fr;gap:12px;min-height:0}
aside .lbl{color:rgba(244,241,234,.6)}
aside h2{margin:0;font-family:"Noto Serif KR",serif;font-weight:400;font-size:16px;line-height:1.4}
aside .big{font-family:"Jost",sans-serif;font-weight:300;font-size:44px;line-height:1}
aside .big small{font-size:13px;letter-spacing:.12em;color:rgba(244,241,234,.7);margin-left:6px}
aside p{margin:0;font-size:10.8px;color:rgba(244,241,234,.82);line-height:1.6}
.qr{display:grid;grid-template-columns:62px 1fr;gap:10px;align-items:center;color:#F4F1EA;align-self:end;border-top:1px solid rgba(244,241,234,.22);padding-top:14px}
.qr img{width:62px;height:62px;display:block;background:#fff;padding:4px;box-sizing:border-box}
.qr b{font-family:"Noto Serif KR",serif;font-weight:400;font-size:13px;display:block;line-height:1.4}
.qr span{font-size:9.6px;color:rgba(244,241,234,.7);line-height:1.5;display:block;margin-top:3px}
aside dl{margin:0;display:grid;gap:4px;border-top:1px solid rgba(244,241,234,.22);padding-top:9px}
aside dl div{display:grid;grid-template-columns:50px 1fr;gap:6px;font-size:10.2px}
aside dt{color:rgba(244,241,234,.6)}aside dd{margin:0}
.routine{border-top:1px solid #16181A;border-bottom:1px solid #DEDBD4;padding:9px 0 8px;display:grid;grid-template-columns:150px minmax(0,1fr);gap:16px;align-items:center}
.routine h2{margin:4px 0 4px;font-family:"Noto Serif KR",serif;font-weight:400;font-size:16px;line-height:1.4}
.routine p{margin:0;font-size:10.5px;color:#74726D;line-height:1.55}
.moves{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:4px}
.moves div{display:grid;justify-items:center;gap:1px;text-align:center}
.moves svg{width:100%;max-width:66px;height:auto}
.moves i{font-style:normal;font-family:"Jost",sans-serif;font-size:9px;color:#A07E4F;letter-spacing:.1em}
.moves span{font-size:9.6px;line-height:1.3}
footer{display:grid;gap:5px;font-size:9.8px;color:#74726D}
footer .f1{display:flex;justify-content:space-between;align-items:baseline;gap:14px;white-space:nowrap}
footer .op{margin:0;text-align:center;font-family:"Jost",sans-serif;font-size:9px;letter-spacing:.2em;text-transform:uppercase;color:#A3A09A}
footer b{font-weight:400;color:#16181A}
"""


def heart_plate():
    """Cover artwork for the heart-health issue: an anatomical heart in fine line, on a dial, with a pulse trace behind it."""
    import math
    cx, cy = 150, 150
    ticks = "".join(
        f'<line x1="{cx+math.cos(a)*r1:.1f}" y1="{cy+math.sin(a)*r1:.1f}" x2="{cx+math.cos(a)*128:.1f}" y2="{cy+math.sin(a)*128:.1f}" stroke="{c}" stroke-width="{w}"/>'
        for k in range(60)
        for a, r1, c, w in [(math.radians(k * 6 - 90), 120 if k % 5 == 0 else 124, "#A07E4F" if k % 5 == 0 else "rgba(255,255,255,.2)", 1 if k % 5 == 0 else .6)])
    ecg = "M-10 196 H40 q6 -8 12 0 h10 l4 6 l8 -44 l8 62 l5 -24 H310"
    W, B, F = "rgba(255,255,255,.86)", "#C9A46B", "#171a20"
    def tube(x, top, bot):  # a branch of the aortic arch
        return f'<path d="M{x-5} {bot} V{top} M{x+5} {bot} V{top}" /><ellipse cx="{x}" cy="{top}" rx="5" ry="2"/>'
    return f"""<svg class="plate" viewBox="0 0 300 440" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<defs><radialGradient id="pg" cx="50%" cy="34%" r="75%"><stop offset="0" stop-color="#2b2f38"/><stop offset=".55" stop-color="#15181e"/><stop offset="1" stop-color="#0b0d11"/></radialGradient>
<linearGradient id="eg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".2" stop-color="#fff" stop-opacity=".55"/><stop offset=".8" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<rect width="300" height="440" fill="url(#pg)"/>
<g fill="none"><circle cx="{cx}" cy="{cy}" r="136" stroke="rgba(255,255,255,.08)"/><circle cx="{cx}" cy="{cy}" r="104" stroke="rgba(255,255,255,.06)"/></g>
{ticks}
<path d="{ecg}" fill="none" stroke="url(#eg)" stroke-width="1.2" stroke-linejoin="round" stroke-linecap="round"/>
<g transform="translate(33 8) scale(.78)" fill="{F}" stroke="{W}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round">
  <!-- aorta: ascending, arch with three branches, descending behind -->
  <path d="M126 134 C 120 100, 130 68, 160 62 C 190 58, 206 78, 206 106 L206 150 L182 150 L182 110 C 182 94, 174 86, 165 87 C 155 88, 150 104, 152 130 Z"/>
  <g>{tube(146, 48, 68)}{tube(162, 44, 63)}{tube(178, 48, 66)}</g>
  <!-- superior vena cava -->
  <path d="M98 140 V84 M118 134 V84"/><ellipse cx="108" cy="84" rx="10" ry="3.2"/>
  <path d="M99 140 V86 H117 V134 Z" stroke="none"/><path d="M98 140 V84 M118 134 V84" fill="none"/>
  <!-- pulmonary trunk crossing in front of the aorta -->
  <path d="M134 156 C 140 132, 168 118, 206 108 L216 130 C 190 136, 176 146, 170 160 Z"/>
  <ellipse cx="211" cy="119" rx="4.5" ry="11.5" transform="rotate(-22 211 119)"/>
  <!-- right atrium -->
  <path d="M118 136 C 100 118, 74 130, 76 156 C 77 172, 86 184, 98 190 L124 160 Z"/>
  <!-- left atrial appendage -->
  <path d="M194 140 C 212 130, 232 144, 226 166 C 222 176, 212 178, 204 172 Z"/>
  <!-- ventricles -->
  <path d="M106 146 C 86 162, 82 196, 98 226 C 114 254, 150 274, 178 282 C 200 264, 228 226, 226 186 C 225 164, 214 148, 198 142 C 170 132, 130 132, 106 146 Z"/>
  <!-- coronary arteries -->
  <g fill="none" stroke="{B}" stroke-width="1.6">
    <path d="M168 138 C 162 180, 166 232, 176 276"/>
    <path d="M165 168 C 180 176, 194 192, 204 214"/><path d="M165 200 C 154 210, 146 224, 142 242"/><path d="M168 232 C 180 238, 190 248, 194 258"/>
    <path d="M112 146 C 98 170, 102 204, 122 234"/><path d="M102 184 C 118 190, 130 202, 138 218"/>
  </g>
  <!-- contour shading -->
  <g fill="none" stroke="rgba(255,255,255,.26)" stroke-width=".8">
    <path d="M214 176 C 216 212, 200 246, 182 268"/><path d="M206 168 C 208 206, 196 236, 184 254"/>
    <path d="M96 204 C 106 230, 128 250, 152 262"/><path d="M84 150 C 82 162, 86 172, 92 178"/>
    <path d="M136 100 C 136 84, 146 72, 160 70"/><path d="M196 96 V146"/>
  </g>
</g>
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
  <section class="photo"><img src="{img_data('tg-window.jpg')}" alt="" style="object-position:80% 50%">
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
    <dl>
      <div><dt>기록 인증</dt><dd>1월 1일 ~ 25일</dd></div>
      <div><dt>리워드</dt><dd>완주자 중 추첨<br>3인 증정</dd></div>
      <div><dt>결과 발표</dt><dd>2월 5일</dd></div>
    </dl>
    <div class="qr"><img src="{qr_data()}" alt="웰니스 레터 QR 코드"><div><b>QR로 레터 열기</b><span>건강 정보, 5분 루틴 타이머, 챌린지 인증까지 레터에서 만나 보세요.</span></div></div>
  </aside>
</main>
<section class="routine">
  <div><span class="lbl">Trainer&#8217;s Prescription</span><h2>심장을 깨우는<br>하루 5분 순환 루틴</h2><p>10가지 동작 · 동작별 30초<br>편안한 호흡을 유지하며 진행합니다.</p></div>
  <div class="moves">{figs}</div>
</section>
<footer>
  <div class="f1"><span><b>GX</b> 화 밴드 펑셔널 컨디셔닝 · 목 폼롤러 스트레칭 12:10–12:30 (회당 최대 5명)</span><span><b>운영</b> 평일 06:30–22:00 · Break Time 10–11시, 15–16시 · 문의 02-6411-6154</span><span><b>다음 호</b> 2월 · 다이어트, 왜 번번이 실패할까요?</span></div>
  <p class="op">Operated by Haevichi Hotels &amp; Resorts</p>
</footer>
</div></body></html>"""


CSS_M = """
@page{size:540px 1150px;margin:0}
*{box-sizing:border-box}
html,body{margin:0}
body{width:540px;height:1150px;background:#FBFAF8;color:#16181A;font-family:"Noto Sans KR",sans-serif;font-weight:300;font-size:13px;line-height:1.65;word-break:keep-all;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.sheet{width:540px;height:1150px;padding:20px 24px 16px;display:grid;grid-template-rows:auto 330px auto auto auto auto;gap:12px;overflow:hidden}
.lbl{font-family:"Jost",sans-serif;font-weight:400;font-size:10px;letter-spacing:.22em;text-transform:uppercase;color:#74726D}
header{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #16181A;padding-bottom:10px}
.brand{display:flex;align-items:center;gap:10px}
.brand .gc-mark{width:15px;height:auto;color:#16181A}.brand .gc-word{width:104px;height:auto;color:#16181A}
.mast{text-align:right;display:grid;gap:1px}
.mast b{font-family:"Jost",sans-serif;font-weight:400;font-size:17px;letter-spacing:.34em;line-height:1.1}
.photo{position:relative;overflow:hidden;background:#111}
.photo svg.plate{width:100%;height:100%;display:block}
.photo::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(12,14,18,.9) 0,rgba(12,14,18,.55) 46%,rgba(12,14,18,0) 70%)}
.photo div{position:absolute;left:22px;width:250px;top:0;bottom:0;z-index:1;color:#fff;display:grid;gap:9px;align-content:center}
.photo .lbl{color:rgba(255,255,255,.8)}
.photo .tag{font-family:"Jost",sans-serif;font-size:20px;letter-spacing:.3em;text-transform:uppercase}
.photo h1{margin:0;font-family:"Noto Serif KR",serif;font-weight:300;font-size:24px;line-height:1.45}
.photo p{margin:0;font-size:12px;color:rgba(255,255,255,.9)}
.topic>h2{margin:0 0 6px;font-family:"Noto Serif KR",serif;font-weight:400;font-size:18px;line-height:1.4}
.it{display:grid;grid-template-columns:20px minmax(0,1fr) 132px;gap:10px;align-items:center;border-top:1px solid #DEDBD4;padding:8px 0}
.it .n{font-family:"Jost",sans-serif;font-size:12px;color:#A07E4F;letter-spacing:.08em;align-self:start;padding-top:2px}
.it h3{margin:0 0 2px;font-family:"Noto Serif KR",serif;font-weight:400;font-size:14.5px;line-height:1.4}
.it p{margin:0;color:#3A3D40;font-size:12px;line-height:1.55}
.it svg{width:100%;height:auto;display:block}
.ch{background:#16181A;color:#F4F1EA;padding:14px 18px;display:grid;grid-template-columns:auto minmax(0,1fr);gap:18px;align-items:center}
.ch .lbl{color:rgba(244,241,234,.6)}
.ch .big{font-family:"Jost",sans-serif;font-weight:300;font-size:56px;line-height:1}
.ch .big small{font-size:14px;letter-spacing:.12em;color:rgba(244,241,234,.7);margin-left:5px}
.ch h2{margin:2px 0 4px;font-family:"Noto Serif KR",serif;font-weight:400;font-size:16px;line-height:1.35}
.ch p{margin:0;font-size:11.5px;color:rgba(244,241,234,.82);line-height:1.55}
.routine{display:grid;gap:6px}
.routine .hd{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid #DEDBD4;padding-bottom:5px}
.routine h2{margin:0;font-family:"Noto Serif KR",serif;font-weight:400;font-size:16px}
.moves{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px 4px}
.moves div{display:grid;justify-items:center;text-align:center}
.moves svg{width:100%;max-width:58px;height:auto}
.moves span{font-size:11px;line-height:1.3}
.moves i{font-style:normal;font-family:"Jost",sans-serif;font-size:10px;color:#A07E4F;margin-right:4px}
footer{border-top:1px solid #16181A;padding-top:8px;font-size:11px;color:#74726D;display:grid;gap:1px;text-align:center}
footer b{font-weight:400;color:#16181A}
"""


def january_m():
    """The same poster laid out tall, for a phone held upright."""
    figs = "".join(f'<div>{f}<span><i>{i:02d}</i>{n}</span></div>' for i, (f, n) in enumerate(zip(art.ROUTINE_JAN, MOVES), 1))
    plate = heart_plate().replace('viewBox="0 0 300 440"', 'viewBox="-190 -8 492 330"')
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>The Gym Wellness Letter · 2027년 1월호 포스터 (모바일)</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500&family=Noto+Serif+KR:wght@300;400;500&family=Noto+Sans+KR:wght@300;400;500&display=swap">
<style>{CSS_M}</style></head><body><div class="sheet">
<header>
  <div class="brand">{MARK}{WORD}</div>
  <div class="mast"><b>THE GYM</b><span class="lbl">Wellness Letter · No. 01 · January 2027</span></div>
</header>
<section class="photo">{plate}
  <div><span class="lbl">This Month&#8217;s Topic</span><span class="tag">Heart Health</span>
  <h1>새해 첫 웰니스 습관,<br>심장을 깨우는<br>움직임에서 시작합니다</h1>
  <p>거창한 목표보다 매일의 작은 움직임이 겨울철 심혈관 건강을 지킵니다.</p></div>
</section>
<section class="topic">
  <div class="it"><span class="n">01</span><div><h3>추운 겨울, 심장은 더 많은 일을 합니다</h3><p>기온이 낮아지면 혈관이 수축하고 혈압이 올라 심장의 부담이 커집니다.</p></div>{art.vessel()}</div>
  <div class="it"><span class="n">02</span><div><h3>오래 앉아 있는 습관은 적신호</h3><p>업무 중 틈틈이 몸을 움직이는 습관이 혈액순환과 대사 건강을 지킵니다.</p></div>{art.sit_to_move()}</div>
  <div class="it"><span class="n">03</span><div><h3>일주일 150분, 심장을 위한 유산소 운동</h3><p>WHO는 성인에게 주당 150~300분의 중강도 유산소 활동을 권장합니다.</p></div>{art.week_150()}</div>
</section>
<section class="ch">
  <span class="big">50<small>KM</small></span>
  <div><span class="lbl">January Challenge</span><h2>2027 New Year Running Challenge</h2>
  <p>한 달간 트레드밀 누적 50km · 걷기 포함<br>기록 인증 1월 1일 ~ 25일 · 결과 발표 2월 5일</p></div>
</section>
<section class="routine">
  <div class="hd"><h2>심장을 깨우는 하루 5분 순환 루틴</h2><span class="lbl">10 Moves · 30 sec</span></div>
  <div class="moves">{figs}</div>
</section>
<footer>
  <span><b>운영</b> 평일 06:30 – 22:00 (Break Time 10–11시, 15–16시) · 문의 02-6411-6154</span>
  <span><b>GX</b> 화 서킷 트레이닝 · 목 폼롤러 스트레칭 12:10 – 12:30 &nbsp;|&nbsp; Operated by Haevichi Hotels &amp; Resorts</span>
</footer>
</div></body></html>"""


# ---- February: diet ----------------------------------------------------------
def _yoyo():
    A = art
    pts = [(14, 30), (60, 34), (100, 74), (132, 80), (170, 52), (210, 26), (286, 22)]
    return A.svg(300, 100, A.pl([(14, 88), (286, 88)], A.MUT, 1) + A.pl(pts, A.INK, 2.2)
                 + A.pl([(14, 30), (286, 30)], A.MUT, 1, "3 4") + A.dot(132, 80, 4, A.ACC) + A.dot(286, 22, 4, A.ACC)
                 + A.text(118, 96, "급격한 감량", 9, A.ACC) + A.text(258, 14, "요요", 9, A.ACC) + A.text(36, 24, "시작 체중", 8, A.MUT),
                 "급격히 줄인 체중은 요요로 다시 늘어납니다")


def _cycle():
    A = art
    xs, words = (40, 115, 190, 262), ("죄책감", "더 강한 제한", "폭식", "체중 변동")
    body = "".join(A.rect(x - 34, 34, 68, 28, A.TINT, "none", 14) + A.text(x, 52, w, 9.5, A.INK, "middle", 500) for x, w in zip(xs, words))
    body += "".join(A.arrow(xs[i] + 35, 48, xs[i + 1] - 36, 48, A.ACC, 1.4, 3.5) for i in range(3))
    body += A.pl([(262, 64), (262, 84), (40, 84), (40, 66)], A.ACC, 1.2, "3 3") + A.pl([(36, 70), (40, 64), (44, 70)], A.ACC, 1.2)
    return A.svg(300, 100, body, "식단을 벗어나면 죄책감, 더 강한 제한, 폭식이 반복됩니다")


def _will_habit():
    A = art
    return A.svg(300, 100, A.text(14, 34, "의지", 11, A.INK, "start", 500) + A.rect(62, 24, 224, 14, A.TINT, "none", 7) + A.rect(62, 24, 70, 14, A.MUT, "none", 7)
                 + A.text(14, 74, "습관", 11, A.INK, "start", 500) + A.rect(62, 64, 224, 14, A.TINT, "none", 7) + A.rect(62, 64, 224, 14, A.ACC, "none", 7)
                 + A.text(138, 52, "쓸수록 줄어듭니다", 8.5, A.MUT, "start") + A.text(286, 92, "쓰지 않아도 이어집니다", 8.5, A.ACC, "end"),
                 "의지는 쓸수록 줄고, 습관은 의지 없이도 이어집니다")


HABIT_ICONS = [
    '<path d="M30 10a14 14 0 1 0 10 24A16 16 0 0 1 30 10z"/>',                                   # sleep
    '<rect x="8" y="12" width="32" height="28" rx="3"/><path d="M8 20h32M16 8v8M32 8v8M15 28h4M23 28h4M31 28h3"/>',  # week
    '<path d="M24 10v30M12 40h24M10 18h28M10 18l-5 12h10zM38 18l-5 12h10z"/>',                    # balance
    '<circle cx="28" cy="10" r="3.5"/><path d="M27 15l-6 10 7 5-3 10M21 25l-7-2M28 18l8 5"/>',    # move
    '<circle cx="24" cy="25" r="15"/><path d="M24 15v10l7 4"/>',                                   # 25 minutes
]
HABITS = [("충분한 수면 취하기", "잠이 부족하면 식욕이 커집니다"), ("일주일 칼로리 정하기", "범위 안에서 생활에 맞추어"),
          ("식사와 운동의 균형", "적게 먹고 무리한 운동은 삼가기"), ("꾸준히 할 운동 찾기", "러닝 · 등산 · 수영 · 구기"),
          ("식사 시간 25분 이상", "여유 있게, 천천히")]

CSS_FEB = """
.habits{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}
.habits div{display:grid;grid-template-columns:40px minmax(0,1fr);gap:4px 10px;align-items:center}
.habits svg{width:40px;height:40px;grid-row:1 / span 2;stroke:#16181A}
.habits b{font-weight:500;font-size:12px;line-height:1.3}.habits b i{font-style:normal;font-family:"Jost",sans-serif;font-size:9.5px;color:#A07E4F;letter-spacing:.1em;margin-right:5px}
.habits span{font-size:9.8px;color:#74726D;line-height:1.35}
"""


def february():
    habits = "".join(f'<div><svg viewBox="0 0 48 48" fill="none" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ic}</svg><b><i>{i:02d}</i>{t}</b><span>{d}</span></div>'
                     for i, (ic, (t, d)) in enumerate(zip(HABIT_ICONS, HABITS), 1))
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>The Gym Wellness Letter · 2027년 2월호 포스터</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500&family=Noto+Serif+KR:wght@300;400;500&family=Noto+Sans+KR:wght@300;400;500&display=swap">
<style>{CSS}{CSS_FEB}</style></head><body><div class="sheet">
<header>
  <div class="brand">{MARK}{WORD}</div>
  <div class="mast"><b>THE GYM</b><span class="lbl">Wellness Letter</span></div>
  <div class="meta"><span class="lbl">No. 02</span><span class="lbl">February 2027</span><span class="lbl">Diet Reset</span></div>
</header>
<main>
  <section class="photo"><img src="{img_data('tg-weights.jpg')}" alt="" style="object-position:30% 50%">
    <div><span class="lbl">This Month&#8217;s Topic</span><span class="tag">Diet Reset</span>
    <h1>다이어트,<br>왜 번번이<br>실패할까요?</h1>
    <p>실패하는 이유를 짚어 보고, 잘못 알려진 상식을 바로잡아 건강한 다이어트로 안내해 드립니다.</p></div>
  </section>
  <section class="topic">
    <h2>실패하는 이유를 알면, 다르게 시작할 수 있습니다</h2>
    <div class="it"><span class="n">01</span><div><h3>왜 번번이 실패할까요?</h3><p>숫자에 집중할수록 마음이 조급해집니다. 체중은 주가처럼 급등과 급락을 반복하고, 단기간에 크게 줄인 체중에는 요요가 뒤따르기 마련입니다.</p></div>{_yoyo()}</div>
    <div class="it"><span class="n">02</span><div><h3>“이 식단만 지키면 00kg 빠집니다”</h3><p>절대적인 식단은 오히려 다이어트를 어렵게 합니다. 식단을 벗어나면 죄책감, 더 강한 제한, 폭식, 더 큰 체중 변동으로 이어집니다.</p></div>{_cycle()}</div>
    <div class="it"><span class="n">03</span><div><h3>의지보다 습관이 중요합니다</h3><p>의지는 무한하지 않으며 강박적인 식단은 의지를 빠르게 소모시킵니다. 의지를 습관으로 만드는 것이 진정한 다이어트입니다.</p></div>{_will_habit()}</div>
    <div class="tips"><span class="lbl">Daily Tip</span>
      <div><b>하루 벗어나도 괜찮습니다</b><span>다음 끼니부터 다시 시작</span></div>
      <div><b>천천히 먹기</b><span>식사 시간 25분 이상</span></div>
      <div><b>잠부터 충분히</b><span>수면이 식욕을 다스립니다</span></div>
    </div>
  </section>
  <aside>
    <span class="lbl">February Challenge</span>
    <h2>Body Reset<br>Challenge</h2>
    <div><span class="big">−2<small>KG</small></span><p style="margin-top:8px">한 달간 체지방량 2kg 감량. 인바디로 시작과 끝을 비교합니다.</p></div>
    <dl>
      <div><dt>측정</dt><dd>시작 · 최종 인바디<br>4층 측정실</dd></div>
      <div><dt>리워드</dt><dd>달성자 중 추첨<br>3인 증정</dd></div>
      <div><dt>결과 발표</dt><dd>3월 5일</dd></div>
    </dl>
    <div class="qr"><img src="{qr_data()}" alt="웰니스 레터 QR 코드"><div><b>QR로 레터 열기</b><span>건강 정보, 식단 처방, 챌린지 인증까지 레터에서 만나 보세요.</span></div></div>
  </aside>
</main>
<section class="routine">
  <div><span class="lbl">Trainer&#8217;s Prescription</span><h2>식단은<br>마라톤입니다</h2><p>의지를 습관으로 바꾸는<br>다섯 가지 방법입니다.</p></div>
  <div class="habits">{habits}</div>
</section>
<footer>
  <div class="f1"><span><b>GX</b> 화 서킷 트레이닝 · 목 밴드 펑셔널 컨디셔닝 12:10–12:30 (회당 최대 5명)</span><span><b>운영</b> 평일 06:30–22:00 · Break Time 10–11시, 15–16시 · 문의 02-6411-6154</span><span><b>다음 호</b> 3월 · 유연성, 타고나는 걸까요?</span></div>
  <p class="op">Operated by Haevichi Hotels &amp; Resorts</p>
</footer>
</div></body></html>"""


if __name__ == "__main__":
    issue, out = sys.argv[1], pathlib.Path(sys.argv[2])
    if issue not in ("2027-01", "2027-02"):
        sys.exit("Only 2027-01 and 2027-02 are laid out so far.")
    out.mkdir(parents=True, exist_ok=True)
    (out / f"poster-{issue}.html").write_text(january() if issue == "2027-01" else february(), encoding="utf8")
    if issue == "2027-01":
        (out / f"poster-{issue}-m.html").write_text(january_m(), encoding="utf8")
    print(out / f"poster-{issue}.html")
