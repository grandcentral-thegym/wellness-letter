#!/usr/bin/env python3
"""The Gym Wellness Letter — static site generator.

Run from the repository root:   python3 tools/build.py
Writes index.html and one folder per issue (2027-01/index.html …).
Each month's wording lives in the ISSUES list below; edit it there and re-run.
"""
import json
import re
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import art  # line illustrations (tools/art.py)

ROOT = pathlib.Path(__file__).resolve().parent.parent
PARTS = pathlib.Path(__file__).resolve().parent
SVG = {n: (PARTS / f"gc-{n}.svg.txt").read_text(encoding="utf8") for n in ("mark", "word", "lock")}

# Web-app address of the Google Sheet backend (apps_script/Code.gs). Empty = "준비 중" notice is shown instead.
CERT_URL = "https://script.google.com/macros/s/AKfycbxeKfHDAIoo0a49p4iZNRDnjm9G3d-OVjgv7ycw5v8mobBYGNW6bCf487Lx1edkKAWeog/exec"

# Entry gate: members pick their tenant company from a list before the letter is shown.
# The chosen tenant is remembered on the device and reused for challenge uploads.
# The list is shown 가나다 first, then ABC. Leave TENANTS empty to switch the gate off.
TENANTS = [
    "피에스에셋", "웅진프리드라이프", "MUFG", "CJ바이오사이언스", "비아트리스", "PetroChina International", "CJ웰케어",
    "법무법인(유)지평", "서민금융진흥원", "락앤락", "포스코인터내셔널", "THE SG", "절강화유코발트", "현대오일터미널",
    "현대캐피탈", "BCG", "밀러코리아", "피유코어", "발렌티노코리아", "한화라이프랩", "엔카닷컴",
]


def tenants_sorted():
    hangul = lambda n: "가" <= n[0] <= "힣"
    return sorted(TENANTS, key=lambda n: (0 if hangul(n) else 1, n.lower()))


HOURS = "평일 06:30 – 22:00"
BREAK = "10:00 – 11:00 / 15:00 – 16:00"


def pwa(up):
    # "홈 화면에 추가" puts the letter on the phone like an app: its own icon and name, opened without the browser bars.
    return (f'<meta name="theme-color" content="#14161A">\n<link rel="manifest" href="{up}manifest.webmanifest">\n'
            f'<link rel="icon" type="image/png" sizes="192x192" href="{up}assets/icon/icon-192.png">\n<link rel="apple-touch-icon" href="{up}assets/icon/apple-touch-icon.png">\n'
            '<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-capable" content="yes">\n'
            '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n<meta name="apple-mobile-web-app-title" content="The Gym">')


# The opening plays for a registered member, once a day, and never when a link points inside the page.
INTRO_JS = ('<script>(()=>{try{const m=JSON.parse(localStorage.getItem("gc-member")||"null");if(!m||!m.name||location.hash)return;'
            'if(matchMedia("(prefers-reduced-motion:reduce)").matches)return;'
            'const d=new Date().toLocaleDateString("en-CA",{timeZone:"Asia/Seoul"});if(localStorage.getItem("gc-intro")===d)return;'
            'localStorage.setItem("gc-intro",d);document.documentElement.classList.add("intro-on")}catch(e){}})();</script>\n')


def head(title, depth, guard="", frame=True, intro=""):
    up = "../" * depth
    # Wide screens use the responsive desktop layout again (the phone-width frame made the sideways rows hard to use with a mouse).
    frame = ""
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex">
{pwa(up)}
<title>{title}</title>{frame}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500&family=Noto+Serif+KR:wght@300;400;500&family=Noto+Sans+KR:wght@300;400;500&display=swap">
<link rel="stylesheet" href="{up}assets/letter.css">
<link rel="stylesheet" href="{up}assets/pager.css">
<link rel="stylesheet" href="{up}assets/gate.css">
<link rel="stylesheet" href="{up}assets/poster.css">
<link rel="stylesheet" href="{up}assets/ritual.css">
<link rel="stylesheet" href="{up}assets/award.css">
<link rel="stylesheet" href="{up}assets/deck.css">
<link rel="stylesheet" href="{up}assets/mag.css">
{guard}<script src="{up}assets/gate.js"></script>
</head>
<body>
{intro}<header class="top">{SVG['mark']}{SVG['word']}</header>
"""


FOOT = f"""
<footer class="foot"><div class="wrap">{SVG['lock']}<span>Members Only · {HOURS} · 문의 The Gym 데스크 <span style="white-space:nowrap">02-6411-6154</span></span><span>Operated by Haevichi Hotels &amp; Resorts</span></div></footer>
"""


# Phone only: a fixed bar at the bottom for the pages members open most, so the front page does not have to be scrolled.
_ic = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
TABBAR = f"""
<nav class="tabbar" aria-label="바로 가기">
  <button type="button" id="tabHome">{_ic('<path d="M4 11l8-7 8 7v8.5H4z"/><path d="M10 19.5v-5h4v5"/>')}<span>홈</span></button>
  <button type="button" data-open="dlg-letter">{_ic('<path d="M5 4.5h11.5A2.5 2.5 0 0 1 19 7v12.5H7.5A2.5 2.5 0 0 1 5 17z"/><path d="M8.5 9h7M8.5 12.5h7M8.5 16h4"/>')}<span>건강 정보</span></button>
  <button type="button" data-open="dlg-routine">{_ic('<circle cx="12" cy="13.5" r="6.5"/><path d="M12 10v3.5l2.3 1.6M9.5 3.5h5M12 3.5V7"/>')}<span>처방</span></button>
  <button type="button" data-open="dlg-challenge">{_ic('<path d="M6 21V4"/><path d="M6 5h11l-2.2 3.5L17 12H6"/>')}<span>챌린지</span></button>
  <button type="button" data-open="dlg-info">{_ic('<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5M12 7.6v.2"/>')}<span>__INFO__</span></button>
</nav>
"""


# Line drawings for the "In This Issue" tiles: one per page, in the same thin stroke as the rest of the letter.
ICONS = {
    "heart": '<path d="M12 20s-7-4.4-7-9.6A4.2 4.2 0 0 1 12 7.6a4.2 4.2 0 0 1 7 2.8C19 15.6 12 20 12 20z"/><path d="M3 12.6h5l1.5-3 2.6 5.6 1.5-2.6H21"/>',
    "timer": '<circle cx="12" cy="13.5" r="6.5"/><path d="M12 10v3.5l2.3 1.6M9.5 3.5h5M12 3.5V7"/>',
    "flag": '<path d="M6 21V4"/><path d="M6 5h11l-2.2 3.5L17 12H6"/>',
    "apple": '<path d="M12 8c-1.6-1.4-4.2-1.2-5.4.6-1.5 2.2-.9 6 1 8.6 1 1.4 2.4 2.2 4.4 1.3 2 .9 3.4.1 4.4-1.3 1.9-2.6 2.5-6.4 1-8.6C16.2 6.8 13.6 6.6 12 8z"/><path d="M12 8c0-1.8.8-3.2 2.4-4"/>',
    "meal": '<path d="M7 3.5v7.5M5 3.5v4a2 2 0 0 0 4 0v-4M7 11v9.5"/><path d="M16.5 3.5c-1.6 1.2-2.5 3.6-2.5 6.5v2.5h2.5v8"/>',
    "scale": '<rect x="4.5" y="4.5" width="15" height="15" rx="2.5"/><path d="M8.5 9.6a5 5 0 0 1 7 0M12 10l1.6-2.2"/>',
    "stretch": '<circle cx="6.5" cy="6.5" r="1.8"/><path d="M6.8 9c.6 2.8 2.6 4.6 6 5l6.2.6M12.8 14l-2.6 5.5M9.2 10.2l5.3-2.7"/>',
    "pose": '<circle cx="12" cy="6" r="1.8"/><path d="M12 8.5v5M7 19c2-.4 3.6-2 5-5.5 1.4 3.5 3 5.1 5 5.5M8 12l4 1.5 4-1.5M4.5 20.5h15"/>',
    "ruler": '<path d="M4 15.5 15.5 4l4.5 4.5L8.5 20z"/><path d="M8 11.5l1.8 1.8M10.5 9l1.8 1.8M13 6.5l1.8 1.8"/>',
    "trophy": '<path d="M8 4.5h8v4.5a4 4 0 0 1-8 0z"/><path d="M8 6H5.2c0 2.4 1.2 3.8 3 4.2M16 6h2.8c0 2.4-1.2 3.8-3 4.2M12 13v3.5M8.5 19.5h7M10 16.5h4"/>',
    "calendar": '<rect x="4.5" y="5.5" width="15" height="14" rx="1.5"/><path d="M4.5 10h15M8.5 3.5v4M15.5 3.5v4M9 14h2.5M13.5 14H15"/>',
    "dumbbell": '<path d="M4 9.5v5M7 7.5v9M17 7.5v9M20 9.5v5M7 12h10"/>',
    "next": '<circle cx="12" cy="12" r="8.5"/><path d="M10.5 8.5 14 12l-3.5 3.5"/>',
    "camera": '<path d="M4.5 8.5h3l1.4-2.2h6.2l1.4 2.2h3v10h-15z"/><circle cx="12" cy="13.2" r="3.2"/>',
    "pin": '<path d="M12 21s-6.5-6-6.5-11.2a6.5 6.5 0 0 1 13 0C18.5 15 12 21 12 21z"/><circle cx="12" cy="9.8" r="2.3"/>',
}
TILE_ICON = {"letter": "heart", "routine": "timer", "challenge": "flag", "results": "trophy", "gx": "calendar", "pt": "dumbbell", "next": "next", "info": "pin"}


# One question a month, taken from that issue's health information (answer = index into choices).
QUIZ = {
    "2027-01": dict(q="세계보건기구(WHO)가 성인에게 권장하는<br>주당 중강도 유산소 활동 시간은?", choices=["60~90분", "150~300분"], answer=1,
                    why="WHO는 성인에게 주당 150~300분의 중강도 유산소 신체활동을 권장합니다. 하루 30분씩 주 5일이면 150분입니다."),
    "2027-02": dict(q="다이어트를 오래 이어 가는 데<br>더 중요한 것은 무엇일까요?", choices=["강한 의지", "작은 습관"], answer=1,
                    why="의지는 쓸수록 줄어듭니다. 충분한 잠, 천천히 먹는 식사처럼 작은 습관을 만들면 의지를 덜 쓰고도 오래 이어 갈 수 있습니다."),
    "2027-03": dict(q="운동을 마친 뒤에 권장하는<br>스트레칭은 무엇일까요?", choices=["동적 웜업", "정적 스트레칭"], answer=1,
                    why="운동 전에는 동적 웜업, 운동 후에는 정적 스트레칭을 권장합니다. 정적 스트레칭은 한 동작당 약 10~30초 유지가 일반적입니다."),
}


# 이달의 건강 정보 reads like a magazine article: a photograph, warm headings, no diagrams.
# (hero photo, photo set between the second and third parts or None)
MAG_PHOTOS = {
    "Heart Health": (("tg-window.jpg", "도심이 내다보이는 창가의 러닝머신"), ("tg-floor.jpg", "러닝머신과 웨이트 기구가 넓게 놓인 The Gym")),
    "Diet Reset": (("tg-weights.jpg", "벤치와 케이블 머신이 놓인 The Gym 웨이트 존"), ("lounge.jpg", "창가에 노란 의자가 놓인 그린라운지")),
    "Flexibility": (("tg-studio.jpg", "짐볼과 폼롤러가 놓인 The Gym 스트레칭 공간"), ("tg-weights.jpg", "벤치와 케이블 머신이 놓인 The Gym 웨이트 존")),
}


def magazine(lbl, h2, lede, body):
    hero, mid = MAG_PHOTOS.get(lbl.split(" · ")[-1], (None, None))
    img = lambda f, cls: f'<figure class="{cls}"><img src="../assets/img/{f[0]}" alt="{f[1]}" loading="lazy"></figure>'
    body = re.sub(r'\s*<figure class="art">.*?</figure>', "", body, flags=re.S)  # no diagrams in the article
    if mid:
        parts = body.split("</section>")
        if len(parts) > 3:
            parts[1] += "</section>\n    " + img(mid, "mag-mid")
            body = "</section>".join(parts[:2]) + "".join("</section>" + x for x in parts[2:])
    title = re.sub(r"<br>", " ", h2)
    head = (f'<header class="pg-head mag-head"><p class="mag-kicker">Trainer&#8217;s Note <i>|</i> {title}</p>'
            + (img(hero, "mag-hero") if hero else "") + (f'<p class="lede">{lede}</p>' if lede else "") + "</header>")
    return head + "\n" + body


def sheet(key, lbl, title, h2, lede, body, wide=False):
    if key == "letter":
        return f"""
<dialog class="sheet" id="dlg-{key}" aria-labelledby="dlg-{key}-t">
  <div class="sheet-bar"><div><span class="lbl">{lbl}</span><strong id="dlg-{key}-t">{title}</strong></div><button type="button" class="close" data-close>닫기</button></div>
  <div class="sheet-body"><article class="page mag">
    {magazine(lbl, h2, lede, body)}
  </article></div>
</dialog>"""
    return f"""
<dialog class="sheet" id="dlg-{key}" aria-labelledby="dlg-{key}-t">
  <div class="sheet-bar"><div><span class="lbl">{lbl}</span><strong id="dlg-{key}-t">{title}</strong></div><button type="button" class="close" data-close>닫기</button></div>
  <div class="sheet-body"><div class="page{' wide' if wide else ''}">
    <header class="pg-head"><span class="lbl">{lbl}</span><h2>{h2}</h2>{f'<p class="lede">{lede}</p>' if lede else ''}</header>
{body}
  </div></div>
</dialog>"""


def dl(rows):
    out = ['    <dl class="dl">']
    for dt, b, span in rows:
        out.append(f'      <div><dt>{dt}</dt><dd><b>{b}</b>{f"<span>{span}</span>" if span else ""}</dd></div>')
    out.append("    </dl>")
    return "\n".join(out)


def plan(rows):
    out = ['    <ol class="plan">']
    for b, items in rows:
        out.append(f"      <li><div><b>{b}</b><ul>{''.join(f'<li>{i}</li>' for i in items)}</ul></div></li>")
    out.append("    </ol>")
    return "\n".join(out)


def parts(rows):
    """rows: (heading, [paragraphs]) or (heading, [paragraphs], illustration_html)."""
    out = []
    for i, row in enumerate(rows, 1):
        h, ps = row[0], row[1]
        figure = row[2] if len(row) > 2 else ""
        out.append(f'    <section class="part"><span class="no">{i:02d}</span><h3>{h}</h3>{"".join(f"<p>{p}</p>" for p in ps)}{figure}</section>')
    return "\n".join(out)


def cert():
    # Placeholder shown until CERT_URL is set; assets/cert.js replaces it with the upload form.
    return '    <div class="panel" id="cert"><p class="notice">인증 사진 올리는 곳은 준비 중입니다. 열리기 전까지는 The Gym 데스크에 사진을 보여 주세요.</p></div>'


# GX: two of the three free lunchtime programmes each month (Tuesday, Thursday), never the same pair two months running.
# January is confirmed; February and March are planned and marked as subject to change.
GX_PROG = {
    "band": ("밴드 펑셔널 컨디셔닝", "Band Functional Conditioning", "세라밴드로 코어와 어깨 주변 근육을 안정시키는 전신 복합 동작 · 6동작 × 3라운드", "NEW"),
    "circuit": ("서킷 트레이닝", "Circuit Training", "맨몸으로 진행하는 전신 서킷 트레이닝", ""),
    "roller": ("폼롤러 스트레칭", "Foam Roller", "폼롤러로 굳은 근육을 풀어 주는 이완 프로그램", ""),
}
GX_CAP = 5  # per class: the studio has bands for five


def gx(tue, thu, tentative=False):
    rows = [(day, GX_PROG[k][0] + (' <i class="gx-new">NEW</i>' if GX_PROG[k][3] else ""), f"12:10 – 12:30 · {GX_PROG[k][2]}")
            for day, k in (("화요일", tue), ("목요일", thu))]
    return sheet("gx", "GX Schedule", "GX 프로그램 안내", "GX 프로그램<br>안내",
                 f"점심시간 20분, 회당 최대 {GX_CAP}명이 함께하는 무료 프로그램입니다.",
                 "    " + art.fig(art.gx_week(GX_PROG[tue][0].split()[0], GX_PROG[thu][0].split()[0])) + "\n"
                 + f'    <p class="gx-cap"><b>회당 최대 {GX_CAP}명</b><span>정원이 한정되어 선착순으로 참여하실 수 있습니다. 수업 시작 전 GX룸에 도착해 주세요.</span></p>\n'
                 + dl(rows)
                 + '\n    <p class="small">세 가지 프로그램(밴드 펑셔널 컨디셔닝 · 서킷 트레이닝 · 폼롤러 스트레칭)이 매달 순환하며 운영됩니다. 세부 운영 방식은 The Gym 데스크 기준에 따릅니다.'
                 + (' 이달 프로그램 구성은 운영 사정에 따라 변경될 수 있습니다.' if tentative else '') + '</p>')


def pt(name, desc, winter=False):
    """PT promotion page. winter=True shows the Winter PT Reward promotion as on the in-gym POP."""
    if not winter:
        return sheet("pt", "PT Promotion", "PT 프로모션", name.replace(" PT ", "<br>PT "), desc,
                     '    <p class="small">프로모션의 기간과 혜택, 대상은 확정되는 대로 안내해 드립니다. 문의는 The Gym 데스크로 부탁드립니다.</p>')
    return sheet("pt", "The Gym · Personal Training", "Winter PT Reward", "Winter PT Reward<br>Promotion", "Move More, Reward More. " + desc,
                 "    " + art.fig(art.pt_benefits()) + "\n"
                 + dl([("대상", "입주사 전 직원", ""), ("접수", "4층 The Gym", "선착순으로 모집합니다."), ("혜택", "운동복 제공 · 회원권 증정 · 추가 세션", "")])
                 + """
    <h3 class="sub-h">프로그램과 가격</h3>
    <div class="tbl pt-tbl"><table>
      <thead><tr><th>횟수</th><th>추가 세션</th><th>가격</th></tr></thead>
      <tbody>
        <tr><td class="t">8회</td><td class="t">+ 2회</td><td class="t">616,000원</td></tr>
        <tr><td class="t">12회</td><td class="t">+ 3회</td><td class="t">924,000원</td></tr>
        <tr><td class="t">16회</td><td class="t">+ 4회</td><td class="t">1,232,000원</td></tr>
        <tr><td class="t">20회</td><td class="t">+ 5회</td><td class="t">1,540,000원</td></tr>
      </tbody>
    </table></div>
    <p class="small">가격은 VAT 포함입니다.</p>
    <h3 class="sub-h">추가 세션 안내</h3>
    <ul class="rules">
      <li>프로모션 추가 세션은 등록 고객 중 아래 내용을 달성하신 분께 제공됩니다.</li>
      <li>운동 횟수에 따른 리워드: PT 수업을 포함하여 한 달에 12회 달성 시 세션 1회, 16회 달성 시 세션 2회를 추가로 드립니다.</li>
      <li>1일 1회 The Gym 출석 및 30분 이상 운동 시 인정되며, 리워드 PT 세션은 최대 2회까지 추가로 제공됩니다.</li>
      <li>증정되는 회원권은 PT 소진 기간만큼 이용하실 수 있습니다.</li>
    </ul>
    <p class="notice">자세한 사항은 4층 The Gym 피트니스 데스크에 문의해 주시기 바랍니다.</p>""")


TEASER_ART = {
    "apple": '<path d="M60 34c-9-9-27-8-34 4-8 14-3 36 8 50 6 8 14 11 22 7 3-2 5-2 8 0 8 4 16 1 22-7 11-14 16-36 8-50-7-12-25-13-34-4z"/>'
             '<path d="M60 34c0-9 2-15 6-19"/><path d="M66 17c6-5 14-6 19-3-4 6-12 8-19 3z"/><path d="M36 44c3-6 8-9 13-10"/>',
    "scale": '<rect x="24" y="24" width="72" height="72" rx="14"/><path d="M40 52a20 20 0 0 1 40 0"/><path d="M60 52l7-11"/><path d="M44 80h32"/>',
    "stretch": '<circle cx="60" cy="26" r="7"/><path d="M60 34v26M60 60l-22 12 22 12M60 60l22 12-22 12M60 42l-16 14M60 42l16 14"/>',
}


def teaser(t):
    """Next-issue teaser: a dark, framed announcement in the manner of an invitation card."""
    qs = "".join(f'<div><i>{n}</i><span>{q}</span></div>' for n, q in zip(("I.", "II.", "III."), t["questions"]))
    return f"""    <section class="teaser"><div class="teaser-in">
      <p class="tz-brand">Grand Central · The Gym</p>
      <p class="tz-sub">Monthly Wellness Letter</p>
      <div class="tz-art"><svg viewBox="0 0 120 120" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{TEASER_ART[t["art"]]}</svg>{"<b>?</b>" if t["art"] == "apple" else ""}</div>
      <p class="tz-en">{t["en"]}</p>
      <h3>{t["title"]}</h3>
      <p class="tz-lead">{t["lead"]}</p>
      <div class="tz-q">{qs}</div>
      <p class="tz-answer">그 답은 {t["month"]}호 웰니스 레터에서 전해 드립니다.</p>
      <p class="tz-soon">Coming Soon · {t["date"]}</p>
      <p class="tz-foot">그랜드센트럴 입주사 피트니스 카드 소지 회원 대상 · {t["challenge"]}</p>
    </div></section>
"""


def nextissue(next_rows, tz=None):
    """Next-issue page. With a teaser it is the whole page; otherwise a short preview list."""
    if tz:
        title = f'{tz["month"]}호 예고'
        return f"""
<dialog class="sheet" id="dlg-next" aria-labelledby="dlg-next-t">
  <div class="sheet-bar"><div><span class="lbl">Next Issue</span><strong id="dlg-next-t">{title}</strong></div><button type="button" class="close" data-close>닫기</button></div>
  <div class="sheet-body teaser-body"><div class="page">
{teaser(tz)}  </div></div>
</dialog>"""
    return sheet("next", "Next Issue", "다음 달 예고", "다음 달 예고", "", dl(next_rows))


DESK_TEL = "02-6411-6154"


# The Gym, photographed on the floor (assets/img/tg-*.jpg, 1024×768)
PHOTOS = {
    "tg-floor.jpg": "러닝머신과 웨이트 기구가 넓게 놓인 The Gym 전경",
    "tg-weights.jpg": "벤치와 케이블 머신이 놓인 The Gym 웨이트 존",
    "tg-lane.jpg": "창가를 따라 러닝머신이 길게 늘어선 The Gym",
    "tg-window.jpg": "도심이 내다보이는 창가의 러닝머신",
    "tg-studio.jpg": "짐볼과 폼롤러가 놓인 The Gym 스트레칭 공간",
}


def guide():
    """Visitor information: slow-moving official photos, opening hours as a fine timeline, location and desk number."""
    pos = lambda t: round((t - 6.5) / 15.5 * 100, 2)  # position of an hour on the 06:30–22:00 line, in percent
    # photographs taken on the floor, shown one after another; the shower room is the official picture
    slides = [(f, PHOTOS[f]) for f in ("tg-floor.jpg", "tg-lane.jpg", "tg-weights.jpg", "tg-studio.jpg")] + [("gym-shower.jpg", "The Gym 샤워실")]
    imgs = "".join(f'<img src="../assets/img/{f}" alt="{alt}" width="1024" height="768">' for f, alt in slides)
    ticks = "".join(f'<span style="left:{pos(t)}%">{lab}</span>' for t, lab in ((6.5, "06:30"), (10, "10:00"), (11, "11:00"), (15, "15:00"), (16, "16:00"), (22, "22:00")))
    breaks = "".join(f'<i style="left:{pos(a)}%;width:{round(pos(b) - pos(a), 2)}%"></i>' for a, b in ((10, 11), (15, 16)))
    body = f"""    <div class="slides">{imgs}<span class="lbl">The Gym · Grand Central A동 4F</span></div>
    <section class="hours">
      <span class="lbl">Opening Hours</span>
      <p class="hours-big">06:30<i>—</i>22:00</p>
      <p class="hours-sub">평일 운영 · 주말 및 공휴일 휴관</p>
      <div class="hours-line" role="img" aria-label="평일 06시 30분부터 22시까지 운영하며, 10시부터 11시, 15시부터 16시는 Break Time입니다">{breaks}</div>
      <div class="hours-ticks" aria-hidden="true">{ticks}</div>
      <div class="hours-break">
        <span class="lbl">Break Time</span>
        <p class="hb-time"><b>10:00 – 11:00</b><b>15:00 – 16:00</b></p>
        <p class="hb-note">쾌적한 환경을 위한 정비 시간으로, Break Time에는 시설 이용이 제한됩니다. 회원님의 너그러운 양해를 부탁드립니다.</p>
      </div>
    </section>
"""
    return sheet("info", "Information", "이용 안내", "The Gym<br>이용 안내", "",
                 body + dl([("위치", "그랜드센트럴 A동 4층", "서울시 중구 세종대로 14"),
                            ("문의", f'<a href="tel:{DESK_TEL}">{DESK_TEL}</a>', "The Gym 데스크")]))


def results(prev, when):
    return sheet("results", "Challenge Results", "지난달 챌린지 결과", f"{prev}<br>결과 발표", "",
                 dl([("발표일", when, "웰니스 레터와 The Gym 데스크 공지를 통해 안내해 드립니다."),
                     ("리워드 수령", "The Gym 데스크", "추첨으로 당첨되신 세 분께는 개별로 연락드립니다.")])
                 + '\n    <p class="small">결과는 발표일에 이 페이지에 올라옵니다.</p>')


TIMER = """    <div class="rx">
      <div class="rx-timer">
        <span class="lbl" id="rxStep" aria-live="polite">Ready</span>
        <div class="rx-figbig" id="rxFig" aria-hidden="true"></div>
        <span class="rx-clock" id="rxClock">00:00</span>
        <div class="rx-seg" id="rxSeg"></div>
        <div class="rx-btns">
          <button class="btn" type="button" id="rxGo">타이머 시작</button>
          <button class="btn ghost" type="button" id="rxNext">다음 동작</button>
          <button class="btn ghost" type="button" id="rxReset">처음부터</button>
        </div>
      </div>
      <div class="rx-list">
        <div class="rx-nav"><span class="small">옆으로 넘겨 다음 동작을 미리 보실 수 있습니다.</span><span><button type="button" id="rxPrev" aria-label="이전 동작 보기">‹</button><button type="button" id="rxFwd" aria-label="다음 동작 보기">›</button></span></div>
        <ol class="rx-steps" id="rxSteps"></ol>
      </div>
    </div>"""

OVERVIEW = lambda name, period, goal, how: dl([
    ("프로그램명", name, ""), ("운영 기간", period, ""), ("운영 장소", "그랜드센트럴 The Gym", ""),
    ("참가 대상", "입주사 피트니스 카드 소지 회원", ""), ("달성 목표", goal, ""), ("인증 방법", how, "")])

# --------------------------------------------------------------------------- issues
# Wording follows the confirmed plan for January–March 2027 (월간 WELLNESS LETTER 제안서).
ISSUES = []

# ---- 2027-01
ISSUES.append(dict(
    gx=("band", "roller"), id="2027-01", no="01", month="January 2027", ko="1월호", theme="심혈관질환 예방", tag="Heart Health", poster=True,
    hero=("tg-lane.jpg", PHOTOS["tg-lane.jpg"]), hero2=("tg-floor.jpg", "tg-weights.jpg"),  # tg-window.jpg is the poster photograph
    ch=("1월 러닝 챌린지", "2027-01-01", "2027-01-25"),
    cert=dict(type="sum", unit="km", goal=50, label="오늘 달린 거리 (km)", photo=True),
    h1="새해 첫 웰니스 습관,<br>심장을 깨우는 움직임에서 시작합니다",
    sub="거창한 목표보다 매일의 작은 움직임이 겨울철 심혈관 건강을 지킵니다.",
    note=["새해를 맞이한 회원님들께 진심 어린 인사를 전합니다.",
          "기온이 낮아지는 겨울철에는 혈관이 수축하고 혈압이 상승하기 쉬워 심장과 혈관에 평소보다 많은 부담이 가해집니다. 갑작스러운 기온 변화와 활동량 감소 역시 심혈관 건강에 영향을 줄 수 있습니다.",
          "1월호에서는 심혈관질환의 주요 위험 요인과 함께, 바쁜 일상 속에서도 바로 실천하실 수 있는 생활 습관을 소개해 드립니다. 올해는 거창한 계획보다 하루하루 꾸준히 움직이는 습관으로 건강한 한 해를 시작해 보시기 바랍니다."],
    tips=[("점심 후 10분 걷기", "짧은 시간이라도 하루 활동량을 늘리는 데 효과적입니다."),
          ("엘리베이터 대신 계단", "무리하지 않는 속도로 생활 속 유산소 활동을 더해 보세요."),
          ("주 3회 유산소 운동", "트레드밀과 실내 자전거로 가벼운 강도에서 시작해 보세요."),
          ("하루 5분 순환 루틴", "30초씩 10가지 동작, 타이머와 함께 따라 하실 수 있습니다."),
          ("업무 중 틈틈이 움직이기", "오래 앉아 계셨다면 잠시 일어나 몸을 움직여 주세요.")],
    prizes=[("리워드", "완주자 중 추첨 · 3인 증정", "1월 25일까지 50km를 완주하신 회원 대상"),
            ("결과 발표", "2월 5일", "2월호 웰니스 레터와 The Gym 데스크 공지를 통해 안내해 드립니다.")],
    tiles=[("letter", "Wellness Insight", "겨울철 심혈관 건강,<br>매일의 움직임이 지킵니다", "이달의 건강 정보"),
           ("routine", "Trainer&#8217;s Prescription", "하루 5분<br>순환 루틴", "타이머와 함께 따라 하기"),
           ("challenge", "Wellness Challenge", "New Year<br>Running Challenge", "트레드밀 누적 50km"),
           ("gx", "GX Schedule", "GX 프로그램 안내", "화 · 목 점심 20분 · 최대 5명"),
           ("pt", "PT Promotion", "WINTER PT<br>REWARD", "운동복 · 회원권 · 추가 세션"),
           ("next", "Next Issue", "2월호 예고", "다이어트, 왜 번번이 실패할까요?"),
           ("info", "Information", "이용 안내", "운영 시간 · 위치")],
    routine=dict(sec=30, figs=art.ROUTINE_JAN, steps=[
        ("제자리 걷기", ["팔을 자연스럽게 앞뒤로 흔들며 제자리에서 가볍게 걷습니다", "천천히 체온을 올리며 시작합니다"]),
        ("어깨 돌리기", ["양쪽 어깨를 위로 올렸다가 뒤로 천천히 돌립니다", "앞뒤 방향을 번갈아 어깨 긴장을 풀어 줍니다"]),
        ("가슴 열기", ["양팔을 옆으로 활짝 벌렸다가 가슴 앞으로 모읍니다", "굽은 어깨와 가슴 주변을 부드럽게 이완합니다"]),
        ("옆구리 스트레칭", ["한쪽 팔을 머리 위로 올리고 반대쪽으로 상체를 천천히 기울입니다", "좌우를 번갈아 진행합니다"]),
        ("발목 돌리기", ["한쪽 발을 살짝 들어 발목을 안쪽과 바깥쪽으로 천천히 돌립니다", "양쪽을 번갈아 진행합니다"]),
        ("뒤꿈치 들기", ["양발을 어깨너비로 벌리고 서서 뒤꿈치를 천천히 들었다 내립니다", "종아리 근육을 활성화합니다"]),
        ("무릎 들어 올리기", ["허리를 곧게 세우고 양 무릎을 번갈아 들어 올립니다", "팔도 함께 자연스럽게 움직입니다"]),
        ("스쿼트", ["의자에 앉았다 일어나는 느낌으로 엉덩이를 뒤로 빼며 천천히 반복합니다", "하체 근육을 깨웁니다"]),
        ("가볍게 제자리 걷기", ["팔과 다리를 자연스럽게 움직이며 편안한 속도로 걷습니다", "호흡을 고르게 유지합니다"]),
        ("호흡 정리", ["걷는 속도를 천천히 줄입니다", "어깨와 종아리를 부드럽게 풀며 호흡을 정리합니다"])]),
    sheets=lambda: [
        sheet("letter", "Wellness Insight · Heart Health", "이달의 건강 정보", "겨울철 심혈관 건강,<br>매일의 움직임이 지킵니다",
              "이번 겨울, 운동하는 심장을 위한 여섯 가지 이야기입니다.",
              parts([
                  ("추운 겨울, 심장은 더 많은 일을 합니다", [
                      "기온이 낮아지면 우리 몸은 체온 유지를 위해 혈관을 수축시키며, 이 과정에서 <strong>혈압이 상승하고 심장의 부담이 커집니다.</strong>",
                      "고혈압, 당뇨병, 이상지질혈증 등 위험 요인을 가지고 계신 분이라면 겨울철 심혈관 관리에 각별히 유의하시기 바랍니다."],
                   art.fig(art.vessel())),
                  ("오래 앉아 있는 습관, 심혈관 건강의 적신호", [
                      "장시간 앉아 있는 생활과 신체활동 부족은 혈액순환과 대사 건강에 부정적인 영향을 줍니다.",
                      "사무 환경에서 오래 근무하시는 분이라면 별도의 운동 시간뿐 아니라, <strong>업무 중 틈틈이 몸을 움직이는 습관</strong>이 중요합니다."],
                   art.fig(art.sit_to_move())),
                  ("일주일 150분, 심장을 위한 유산소 운동", [
                      "걷기, 실내 자전거, 수영 등 유산소 운동은 심폐 체력을 높이고 혈압과 혈당 관리에 도움을 줍니다.",
                      "세계보건기구(WHO)는 성인에게 <strong>주당 150~300분의 중강도 유산소 신체활동</strong>을 권장합니다. 본인의 체력에 맞추어 강도와 시간을 점진적으로 늘려 가시기를 권해 드립니다."],
                   art.fig(art.week_150())),
                  ("꾸준히 움직이면 심장이 먼저 달라집니다", [
                      "규칙적인 유산소 운동을 이어 가면 심장은 한 번의 박동으로 더 많은 혈액을 보낼 수 있게 됩니다. 같은 계단을 올라도 <strong>숨이 덜 차고 회복이 빨라지는 것</strong>이 그 신호입니다.",
                      "혈압과 혈당 관리에 도움이 되고, 잠과 기분이 좋아지는 것도 꾸준히 운동하시는 분들이 가장 먼저 느끼는 변화입니다. 오늘 The Gym에 오신 것만으로 이미 시작하셨습니다."]),
                  ("내 혈관의 숫자 세 가지", [
                      "운동의 효과는 숫자로도 확인할 수 있습니다. 건강검진 결과표에서 아래 세 가지를 찾아 올해의 기준점으로 삼아 보세요. 다음 검진에서 달라진 숫자가 좋은 동기가 됩니다."],
                   dl([("혈압", "120 / 80 mmHg 미만", ""),
                       ("공복 혈당", "100 mg/dL 미만", ""),
                       ("총콜레스테롤", "200 mg/dL 미만", "")])),
                  ("겨울철 운동, 이렇게 시작하세요", [
                      "추운 날에는 <strong>준비운동을 평소보다 길게</strong> 하여 몸을 천천히 데워 주세요. 이번 호의 5분 순환 루틴이 좋은 시작입니다.",
                      "강도는 <strong>대화는 할 수 있지만 노래를 부르기는 어려운 정도</strong>면 충분합니다. 무리해서 한 번 하는 것보다 가볍게 자주 하는 편이 심장에 더 좋습니다.",
                      "운동 중 가슴이 조이거나 평소와 다르게 숨이 차고 어지러우면 바로 멈추고 The Gym 직원에게 알려 주세요."])])
              + '\n    <h3 class="sub-h">Daily Tip · 일상 속 실천 3가지</h3>\n    ' + art.fig(art.tips3()) + '\n'
              + dl([("점심 후 10분 걷기", "식사 후 가볍게 10분", "짧은 시간이라도 하루 활동량을 늘리는 데 효과적입니다."),
                    ("계단 이용하기", "엘리베이터 대신 계단", "무리하지 않는 속도로 생활 속 유산소 활동을 더할 수 있습니다."),
                    ("주 3회 유산소 운동", "트레드밀 · 실내 자전거", "The Gym에서 꾸준히 심폐 체력을 관리해 보세요. 가벼운 강도에서 시작해 점진적으로 늘려 갑니다.")])
              + '\n    <p class="small">출처: 세계보건기구(WHO) 신체활동 지침, 질병관리청 「자기혈관 숫자알기」</p>'),
        sheet("routine", "Trainer&#8217;s Prescription", "하루 5분 순환 루틴", "심장을 깨우는<br>하루 5분 순환 루틴",
              "총 10가지 동작, 동작별 30초입니다. 편안한 호흡을 유지하며 진행해 주세요.",
              TIMER
              + '\n    <p class="notice">가슴 통증, 어지럼증, 심한 숨 가쁨이 느껴지실 경우 즉시 중단하시고, 심혈관 관련 질환이 있으신 분은 전문의와 상담 후 참여해 주시기 바랍니다.</p>', wide=True),
        sheet("challenge", "Wellness Challenge", "New Year Running Challenge", "2027 New Year<br>Running Challenge",
              "한 달간 트레드밀 누적 50km, 새해 첫 목표를 함께 완주합니다.",
              '    <div class="goal"><span class="n">50<small>KM</small></span><p>1월 25일까지 트레드밀 누적 거리 50km를 채우면 완주입니다. 걷기도 포함됩니다.</p></div>\n    '
              + art.fig(art.track(50, "km", [10, 20, 30, 40, 50])) + "\n"
              + OVERVIEW("2027 New Year Running Challenge", "2027년 1월 (기록 마감 1월 25일)", "한 달간 트레드밀 누적 러닝(걷기 포함) 거리 50km 달성", "트레드밀 종료 화면(날짜 · 거리 표시) 사진을 레터에 올려 누적 기록 관리")
              + '\n    <h3 class="sub-h">진행 일정</h3>\n'
              + plan([("참가 신청 · 1월 1일부터", ["The Gym 데스크에서 성함과 소속 입주사를 기재하고 신청합니다", "등록을 마친 회원은 레터에서 챌린지에 참여합니다"]),
                      ("기록 인증 · 1월 1일~25일", ["운동을 마친 뒤 트레드밀 화면의 날짜와 누적 거리가 보이도록 촬영합니다", "아래 인증하기에서 사진과 거리를 올립니다"]),
                      ("달성 확인 · 1월 26일~말일", ["인증 기록을 기준으로 개인별 누적 거리를 집계합니다", "50km 이상 달성 시 완주로 인정합니다"]),
                      ("결과 발표 · 2월 5일", ["2월호 웰니스 레터와 The Gym 데스크 공지를 통해 수상자를 안내해 드립니다"])])
              + '\n    <h3 class="sub-h">인증 사진 예시</h3>\n    ' + art.fig(art.treadmill_screen())
              + "\n" + cert()
              + '\n    <h3 class="sub-h">리워드</h3>\n'
              + dl([("증정 방식", "완주자 중 추첨 · 3인 증정", "1월 25일까지 50km를 완주하신 회원 대상")])),
        gx("band", "roller"), pt("2027 WINTER PT REWARD", "새해 목표 달성을 위한 1:1 맞춤 PT 프로그램입니다.", winter=True),
        nextissue([("2월호 주제", "다이어트, 왜 번번이 실패할까요?", "실패하는 이유와 잘못 알려진 상식을 바로잡아 드립니다."),
              ("2월 챌린지", "체지방량 2kg 감량 챌린지", "인바디 측정으로 시작과 끝을 비교합니다.")],
             tz=dict(art="scale", en="February Issue · Diet Reset", title="다이어트,<br>왜 번번이 실패할까요?",
                     lead="굶고, 참고, 다시 무너지는 다이어트.<br>이번에는 다를 수 있을까요?",
                     questions=["왜 매번<br>요요가 올까요?", "이 식단만 하면<br>정말 빠질까요?", "의지가 약해서<br>실패하는 걸까요?"],
                     month="2월", date="2027. 02", challenge="2월 챌린지 · 체지방량 2kg 감량")), guide()]))

# ---- 2027-02
ISSUES.append(dict(
    gx=("circuit", "band"), id="2027-02", no="02", month="February 2027", ko="2월호", theme="다이어트", tag="Diet Reset", poster=True, icons=dict(letter="scale", routine="meal", challenge="flag"),
    hero=("tg-weights.jpg", PHOTOS["tg-weights.jpg"]), hero2=("tg-floor.jpg", "tg-lane.jpg"), ch=("2월 체지방 감량 챌린지", "2027-02-01", "2027-02-28"),
    cert=dict(type="pair", unit="kg", goal=2, label="체지방량 (kg)", photo=True),
    h1="다이어트,<br>왜 번번이 실패할까요?",
    sub="다이어트에 실패하는 이유를 짚어 보고, 잘못 알려진 상식을 바로잡아 건강한 다이어트로 안내해 드립니다.",
    note=["새해 다짐으로 시작한 다이어트, 지금도 이어 가고 계신가요? 많은 다이어트가 실패하는 이유는 의지가 약해서가 아니라, 처음부터 오래 이어 가기 어려운 방법을 택했기 때문입니다.",
          "2월호에서는 다이어트에 실패하는 이유를 짚어 보고, 잘못 알려진 상식을 바로잡아 무리 없이 꾸준히 이어 가는 건강한 다이어트로 안내해 드립니다."],
    tips=[("잠부터 충분히", "잠이 부족하면 식욕이 커지고 의지는 줄어듭니다."),
          ("식사는 25분 이상", "천천히 먹을수록 적게 먹어도 배가 부릅니다."),
          ("하루가 아닌 일주일 단위로", "일주일 섭취량 안에서 생활에 맞게 조절해 보세요."),
          ("조금 먹고 힘든 운동은 금물", "식사와 운동의 균형이 오래가는 비결입니다."),
          ("하루 벗어나도 괜찮습니다", "다음 끼니부터 원래 식단으로 돌아오면 됩니다.")],
    prizes=[("리워드", "달성자 중 추첨 · 3인 증정", "2월 말까지 체지방량 2kg 감량에 성공하신 회원 대상"),
            ("결과 발표", "3월 5일", "3월호 웰니스 레터와 The Gym 데스크 공지를 통해 안내해 드립니다.")],
    tiles=[("letter", "Wellness Insight", "다이어트,<br>왜 번번이 실패할까요?", "이달의 건강 정보"),
           ("routine", "Trainer&#8217;s Prescription", "식단은<br>마라톤입니다", "의지를 습관으로 바꾸는 5가지"),
           ("challenge", "Wellness Challenge", "Body Reset<br>Challenge", "체지방량 2kg 감량"),
           ("results", "January Results", "러닝 챌린지<br>결과", "2월 5일 발표"),
           ("gx", "GX Schedule", "GX 프로그램 안내", "화 · 목 점심 20분 · 최대 5명"),
           ("pt", "PT Promotion", "WINTER PT<br>REWARD", "운동복 · 회원권 · 추가 세션"),
           ("next", "Next Issue", "3월호 예고", "유연성, 타고나는 걸까요?"),
           ("info", "Information", "이용 안내", "운영 시간 · 위치")],
    sheets=lambda: [
        sheet("letter", "Wellness Insight · Diet Reset", "이달의 건강 정보", "다이어트,<br>왜 번번이 실패할까요?",
              "다이어트에 실패하는 이유를 짚어 보고, 잘못 알려진 상식을 바로잡아 드립니다.",
              parts([
                  ("왜 번번이 실패할까요?", [
                      "많은 다이어트가 체중 감량이라는 숫자에 집중합니다. 숫자에 집중할수록 마음이 조급해지고, 결국 실패로 이어지기 쉽습니다.",
                      "체중은 주가처럼 급등과 급락을 반복합니다. 체중이 단기간에 크게 줄었다면 <strong>요요 현상이라는 반등</strong>이 뒤따르기 마련입니다. 우리 몸은 무리한 변화를 누구보다 먼저 알아차립니다."]),
                  ("“이 식단만 지키면 00kg 빠집니다”", [
                      "다이어트를 시작하면 특정 식단의 달콤한 유혹이 찾아옵니다. 하지만 특정 식단을 꾸준히 유지하는 분은 많지 않습니다.",
                      "“이것만 먹어야 살이 빠진다”, “이 음식은 무조건 나쁘다” 같은 절대적인 식단이 오히려 다이어트를 어렵게 합니다. 식단을 벗어나면 <strong>죄책감 → 더 강한 제한 → 폭식 → 더 큰 체중 변동</strong>으로 이어지고, 변동 폭이 클수록 목표 체중에서 멀어집니다."]),
                  ("의지보다 습관이 중요합니다", [
                      "의지에는 한계가 있습니다. 의지는 무한하지 않으며, 강박적인 식단은 의지를 빠르게 소모시킵니다.",
                      "그래서 <strong>의지를 습관으로 만드는 것</strong>이 진정한 다이어트입니다."])])
              + '\n    <blockquote class="pq">중요한 것은 보상이 아니라 지속입니다.</blockquote>'),
        sheet("routine", "Trainer&#8217;s Prescription", "식단은 마라톤입니다", "식단은<br>마라톤입니다",
              "운동 강도를 점진적으로 높이듯, 식단도 단계적으로 조절해야 합니다. 일주일에 7kg을 감량하는 식단은 없습니다.",
              parts([("하루 벗어나도 괜찮습니다", ["하루 벗어났다고 자책하실 필요는 없습니다. <strong>다음 끼니 또는 다음 날 첫 끼부터</strong> 원래 식단으로 돌아오시면 됩니다."]),
                     ("현실적이고 꾸준히 할 수 있는 목표 세우기", ["중요한 것은 보상이 아니라 지속입니다. 의지는 최소한으로 사용하시고, 아래 다섯 가지 습관부터 시작해 보시기 바랍니다."])])
              + '\n    <h3 class="sub-h">의지를 습관으로 바꾸는 5가지</h3>\n'
              + dl([("01", "충분한 수면 취하기", "잠이 부족하면 식욕이 커지고 의지는 줄어듭니다."),
                    ("02", "일주일 칼로리 섭취량 정하기", "일주일 섭취량을 정하고, 그 범위 안에서 생활 패턴에 맞추어 섭취합니다."),
                    ("03", "식사와 운동의 균형 맞추기", "적게 먹고 무리하게 운동하지 않습니다."),
                    ("04", "꾸준히 할 수 있는 운동 찾기", "러닝, 등산, 수영, 구기 종목 등 즐겁게 이어 갈 운동을 찾아 실천합니다."),
                    ("05", "식사 시간 여유 있게 갖기", "25분 이상 천천히 식사합니다.")])
              + '\n    <p class="notice">매일 고강도 운동, 탄수화물 완전 제한과 같은 극단적인 식단, 단기간의 급격한 감량은 삼가 주시기 바랍니다. 어지럼증, 무기력 등 이상 증상이 나타나면 즉시 중단해 주시기 바랍니다.</p>'),
        sheet("challenge", "Wellness Challenge", "Body Reset Challenge", "Body Reset<br>Challenge",
              "균형 잡힌 식단과 꾸준한 운동으로 건강하게 체지방량 2kg을 감량합니다.",
              '    <div class="goal"><span class="n">−2<small>KG</small></span><p>2월 한 달간 체지방량을 2kg 이상 감량하면 달성입니다.</p></div>\n    '
              + art.fig(art.inbody()) + "\n"
              + OVERVIEW("체지방량 2kg 감량 챌린지", "2027년 2월", "한 달간 체지방량 2kg 감량", "The Gym 측정실(4층) 인바디 측정 결과지로 시작과 종료 기록 비교")
              + '\n    <h3 class="sub-h">진행 일정</h3>\n'
              + plan([("참가 신청 · 2월 1일부터", ["The Gym 데스크에서 성함과 소속 입주사를 기재하고 신청합니다", "등록을 마친 회원은 레터에서 챌린지에 참여합니다"]),
                      ("시작 측정 · 챌린지 시작일", ["인바디 최초 측정 후 결과지 사진을 올립니다"]),
                      ("최종 측정 · 챌린지 마감 전", ["최초 측정과 동일한 조건으로 최종 측정 후 결과지 사진을 올립니다"]),
                      ("달성 확인 · 2월 말", ["체지방량 2kg 이상 감량 시 달성으로 인정합니다", "달성하신 분 중에서 추첨합니다"]),
                      ("결과 발표 · 3월 5일", ["3월호 웰니스 레터와 The Gym 데스크 공지를 통해 안내해 드립니다"])])
              + "\n" + cert()
              + '\n    <h3 class="sub-h">리워드</h3>\n'
              + dl([("증정 방식", "달성자 중 추첨 · 3인 증정", "2월 말까지 체지방량 2kg 감량에 성공하신 회원 대상")])
              + '\n    <h3 class="sub-h">유의 사항</h3>\n'
              + '    <ul class="rules"><li>최초 측정과 최종 측정은 동일한 조건(시간대, 공복 여부, 복장)에서 진행합니다.</li><li>4층 The GYM 측정실에서 측정한 인바디 결과지만 인정합니다.</li><li>매일 고강도 운동을 하는 것은 삼가 주시기 바랍니다.</li><li>탄수화물 완전 제한과 같은 극단적인 식단은 삼가 주시기 바랍니다.</li><li>단기간의 급격한 감량은 삼가 주시기 바랍니다.</li><li>어지럼증, 무기력 등 이상 증상이 나타나면 즉시 챌린지를 중단해 주시기 바랍니다.</li></ul>'),
        results("New Year Running Challenge", "2월 5일"),
        gx("circuit", "band", tentative=True), pt("2027 WINTER PT REWARD", "체성분 변화를 위한 1:1 맞춤 PT 프로그램입니다.", winter=True),
        nextissue([("3월호 주제", "유연성, 타고나는 것이 아니라 만들어집니다", "유연성의 의미와 트레이너 처방 스트레칭을 소개해 드립니다."),
              ("3월 챌린지", "TOUCH THE FLOOR!", "유연성 향상 챌린지입니다.")],
             tz=dict(art="stretch", en="March Issue · Flexibility", title="유연성,<br>타고나는 걸까요?",
                     lead="겨우내 굳은 몸,<br>다시 부드러워질 수 있을까요?",
                     questions=["유연성은<br>타고나는 것일까요?", "스트레칭은<br>매일 해도 될까요?", "한 동작은 얼마나<br>유지해야 할까요?"],
                     month="3월", date="2027. 03", challenge="3월 챌린지 · TOUCH THE FLOOR!")), guide()]))

# ---- 2027-03
ISSUES.append(dict(
    gx=("roller", "circuit"), id="2027-03", no="03", month="March 2027", ko="3월호", theme="유연성", tag="Flexibility", icons=dict(letter="stretch", routine="pose", challenge="ruler"),
    hero=("tg-studio.jpg", PHOTOS["tg-studio.jpg"]), hero2=("tg-weights.jpg", "tg-lane.jpg"), ch=("3월 유연성 챌린지", "2027-03-01", "2027-03-31"),
    cert=dict(type="count", unit="회", goal=8, label="", photo=False),
    h1="유연성, 타고나는 것이 아니라<br>만들어집니다",
    sub="겨우내 굳은 몸을 깨우고, 일상과 운동에 필요한 유연성을 기르는 3월 웰니스 프로젝트",
    note=["봄의 시작과 함께 몸도 새롭게 깨울 시간입니다.",
          "오래 앉아 있는 생활과 부족한 신체활동은 근육과 관절의 움직임을 제한해 몸을 뻣뻣하게 만듭니다. 유연성은 단순히 몸을 잘 늘리는 능력이 아니라, 일상에서 편안하게 움직이고 운동 시 다양한 동작을 안전하게 수행하기 위한 기본 요소입니다.",
          "3월호에서는 유연성의 의미와 관리 방법, 그리고 트레이너가 처방한 스트레칭을 소개해 드립니다."],
    tips=[("나비 자세 20~30초 × 2회", "고관절 주변과 허벅지 안쪽을 이완합니다."),
          ("체전굴 20~30초 × 2회", "요가 블록을 활용해 상체를 천천히 숙입니다."),
          ("코브라 자세 15~20초 × 2회", "복부와 가슴 앞쪽을 이완하고 척추를 폅니다."),
          ("운동 전에는 동적 웜업", "정적 스트레칭은 운동을 마친 뒤에 권장합니다."),
          ("반동 없이, 통증 없는 범위에서", "호흡을 유지하며 규칙적으로 실천해 주세요.")],
    prizes=[("리워드", "달성자 중 추첨 · 3인 증정", "3월 말까지 최종 목표를 달성하신 회원 대상"),
            ("결과 발표", "4월 5일", "4월호 웰니스 레터와 The Gym 데스크 공지를 통해 안내해 드립니다.")],
    tiles=[("letter", "Wellness Insight", "유연성, 왜<br>관리해야 할까요?", "유연성의 이해 · Q&amp;A"),
           ("routine", "Trainer&#8217;s Prescription", "트레이너 처방<br>스트레칭 3선", "나비 · 체전굴 · 코브라"),
           ("challenge", "Wellness Challenge", "TOUCH<br>THE FLOOR!", "월 8회 실천 · 전후 측정"),
           ("results", "February Results", "Body Reset<br>챌린지 결과", "3월 5일 발표"),
           ("gx", "GX Schedule", "GX 프로그램 안내", "화 · 목 점심 20분 · 최대 5명"),
           ("pt", "PT Promotion", "SPRING PT<br>REWARD", "1:1 맞춤 PT 프로그램"),
           ("next", "Next Issue", "4월호 예고", "항산화"),
           ("info", "Information", "이용 안내", "운영 시간 · 위치")],
    sheets=lambda: [
        sheet("letter", "Wellness Insight · Flexibility", "이달의 건강 정보", "유연성, 왜<br>관리해야 할까요?",
              "자유롭게, 그리고 안전하게 움직이기 위한 기본입니다.",
              parts([
                  ("유연성이란?", [
                      "유연성(Flexibility)은 근육, 힘줄, 관절 주변 조직이 늘어나며 <strong>관절이 움직일 수 있는 범위</strong>를 의미합니다.",
                      "유연성이 부족하면 일상생활이나 운동 중 움직임이 제한되고, 특정 자세를 유지하거나 다양한 동작을 수행하기 어려워집니다."],
                   art.fig(art.rom()))])
              + '\n    <h3 class="sub-h">유연성을 관리해야 하는 이유</h3>\n'
              + dl([("관절 가동범위 향상", "더 부드러운 움직임", "관절을 다양한 방향으로 부드럽게 움직일 수 있도록 돕습니다."),
                    ("근육 긴장 완화", "굳은 근육의 이완", "장시간 앉아 있거나 반복적인 움직임으로 굳은 근육을 이완합니다."),
                    ("올바른 운동 자세 유지", "안정적인 동작", "스쿼트, 런지 등 운동 동작을 본인의 가동범위 내에서 원활하게 수행하도록 돕습니다."),
                    ("움직임 효율 향상", "편안한 일상 동작", "몸을 숙이거나 팔을 뻗는 등 일상 동작을 보다 편안하게 만들어 줍니다.")])
              + '\n    <h3 class="sub-h">Q&amp;A · 유연성에 관한 궁금증</h3>\n'
              + """    <dl class="qa">
      <div><dt>Q1. 유연성은 타고나는 것일까요?</dt><dd>선천적인 차이는 있지만, 꾸준한 스트레칭으로 충분히 개선할 수 있습니다.</dd></div>
      <div><dt>Q2. 스트레칭은 매일 해도 될까요?</dt><dd>통증이 없는 범위에서 규칙적으로 실천하시는 것이 좋습니다.</dd></div>
      <div><dt>Q3. 스트레칭은 언제 하는 것이 좋을까요?</dt><dd>운동 전에는 동적 웜업, 운동 후에는 정적 스트레칭을 권장합니다.</dd></div>
      <div><dt>Q4. 한 동작은 얼마나 유지해야 할까요?</dt><dd>정적 스트레칭은 한 동작당 약 10~30초 유지가 일반적입니다.</dd></div>
    </dl>"""),
        sheet("routine", "Trainer&#8217;s Prescription", "스트레칭 3선", "트레이너 처방<br>스트레칭 3선",
              "고관절, 허벅지 뒤쪽, 척추와 가슴. 하루 5분이면 충분합니다.",
              art.fig_row([(art.BUTTERFLY, "나비 자세", "20~30초 × 2회"), (art.FORWARD_FOLD, "체전굴", "20~30초 × 2회"), (art.COBRA, "코브라 자세", "15~20초 × 2회")])
              + "\n" + plan([("나비 자세 · 20~30초 × 2회", ["목적: 고관절 주변과 허벅지 안쪽 이완", "양 발바닥을 붙이고 앉아 무릎을 양옆으로 자연스럽게 열어 줍니다"]),
                    ("체전굴 · 20~30초 × 2회", ["목적: 허벅지 뒤쪽과 허리 주변 이완", "다리를 앞으로 뻗고 앉아 요가 블록을 활용해 상체를 천천히 숙입니다"]),
                    ("코브라 자세 · 15~20초 × 2회", ["목적: 복부와 가슴 앞쪽 이완, 척추 신전", "엎드린 상태에서 양손으로 바닥을 밀어 상체를 부드럽게 들어 올립니다"])])
              + '\n    <p class="notice">반동을 주지 말고, 통증이 느껴지지 않는 범위에서 호흡을 유지하며 진행해 주세요.</p>'),
        sheet("challenge", "Wellness Challenge", "TOUCH THE FLOOR!", "TOUCH<br>THE FLOOR!",
              "한 달간의 꾸준한 스트레칭으로 손끝이 바닥에 닿는 변화를 경험해 보세요.",
              '    <div class="goal"><span class="n">8<small>TIMES</small></span><p>월 8회 이상 처방 스트레칭을 실천하고, 시작보다 유연성을 높이는 것이 목표입니다.</p></div>\n    '
              + art.fig(art.checks8()) + "\n"
              + OVERVIEW("TOUCH THE FLOOR!", "2027년 3월", "월 8회 이상 Trainer&#8217;s Prescription 스트레칭 실천, 시작 대비 유연성 향상", "운영자 입회하에 시작과 종료 시 스탠딩 포워드 벤드 측정 및 사진 기록")
              + '\n    <h3 class="sub-h">진행 일정</h3>\n'
              + plan([("참가 신청 · 3월 1일부터", ["The Gym 데스크에서 성함과 소속 입주사를 기재하고 신청합니다", "최초 측정 일정을 개별로 안내해 드립니다"]),
                      ("최초 측정 · 챌린지 시작일", ["운영자 입회하에 최초 유연성 측정과 사진 촬영을 진행합니다"]),
                      ("실천 기록 · 챌린지 기간", ["처방 스트레칭을 실천하고 참여 횟수를 체크합니다 (월 8회 이상)", "실천한 날 아래 인증하기에서 체크해 주세요"]),
                      ("최종 측정 · 챌린지 종료일", ["최초와 동일한 방법으로 최종 측정과 사진 촬영을 진행합니다", "시작과 종료의 변화량을 비교합니다"]),
                      ("결과 발표 · 4월 5일", ["4월호 웰니스 레터와 The Gym 데스크 공지를 통해 안내해 드립니다"])])
              + "\n" + cert()
              + '\n    <h3 class="sub-h">Measurement · 측정 기준</h3>\n    '
              + art.fig(art.STAND_FOLD.replace('class="art-fig"', 'class="art-svg art-pose"'), "손끝과 바닥 사이의 거리를 잽니다") + "\n"
              + dl([("측정 동작", "스탠딩 포워드 벤드", "양발을 모으고 무릎을 편 상태에서 상체를 앞으로 숙입니다."),
                    ("측정 항목", "손끝과 바닥 사이 거리 (cm)", "손바닥이 바닥에 닿으면 목표 달성으로 기록합니다."),
                    ("측정 도구", "요가 매트 · 줄자 · 스마트폰", "사진 촬영으로 기록을 남깁니다."),
                    ("측정 원칙", "동일한 자세와 기준", "최초와 최종 측정에 같은 자세와 기준을 적용합니다.")])
              + '\n    <h3 class="sub-h">리워드</h3>\n'
              + dl([("증정 방식", "달성자 중 추첨 · 3인 증정", "3월 말까지 최종 목표를 달성하신 회원 대상")])
              + '\n    <h3 class="sub-h">유의 사항</h3>\n'
              + '    <ul class="rules"><li>측정 전 가벼운 준비운동을 실시합니다.</li><li>무릎을 굽히거나 반동을 이용하지 않습니다.</li><li>통증이 발생하면 즉시 중단해 주세요.</li><li>개인별 신체 조건에 따라 유연성에는 차이가 있으므로 무리한 동작은 삼가 주시기 바랍니다.</li></ul>'),
        results("Body Reset Challenge", "3월 5일"),
        gx("roller", "circuit", tentative=True), pt("2027 SPRING PT REWARD", "바른 자세와 가동성 향상을 위한 1:1 맞춤 PT 프로그램입니다."),
        nextissue([("4월호 주제", "항산화", "고단백 · 항산화 밥상을 소개해 드립니다."),
              ("4월 챌린지", "한 끼 채소 우선 섭취", "샐러드 인증 사진으로 참여합니다.")]), guide()]))


# --------------------------------------------------------------------------- pages
def issue_page(it):
    art._n[0] = 0  # figure numbers restart in every issue
    tiles = "\n".join(
        f'    <button type="button" data-open="dlg-{k}"><span class="ti">{_ic(ICONS[it.get("icons", {}).get(k, TILE_ICON[k])])}</span><span class="no">{i:02d}</span><span class="lbl">{lbl}</span><b>{t.replace("<br>", " <br>")}</b><span class="d">{d}</span></button>'
        for i, (k, lbl, t, d) in enumerate(it["tiles"], 1))
    # A shortcut straight to the proof form, placed where the grid of four has an empty cell (it adds no row on a wide screen).
    if it.get("cert") and len(it["tiles"]) % 4:
        tiles += (f'\n    <button type="button" class="idx-cert" id="idxCert"><span class="ti">{_ic(ICONS["camera"])}</span><span class="no">{len(it["tiles"]) + 1:02d}</span>'
                  '<span class="lbl">Quick Certify</span><b>챌린지 인증하기</b><span class="d">오늘의 기록 바로 올리기</span></button>')
    # One-page poster of the issue (assets/poster/<id>.jpg, made with tools/poster.py): a button on the front page opens it.
    poster_btn = poster_dlg = ""
    if it.get("poster"):
        poster_btn = f'    <button type="button" class="poster-mini" data-open="dlg-poster" data-zoom aria-label="{it["ko"]} 포스터 크게 보기"><img src="../assets/poster/{it["id"]}-s.jpg" alt="" width="560" height="396"><span class="pm-tap" aria-hidden="true"><svg viewBox="0 0 46 30" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M42 26C30 27 14 23 9 6"/><path d="M3.5 12.5 8.6 5l6.6 5.6"/></svg><i>tap</i></span></button>\n'
        poster_dlg = f"""
<dialog class="sheet" id="dlg-poster" aria-labelledby="dlg-poster-t">
  <div class="sheet-bar"><div><span class="lbl">Wellness Letter · {it['month']}</span><strong id="dlg-poster-t">{it['ko']} 한 장으로 보기</strong></div><button type="button" class="close" data-close>닫기</button></div>
  <div class="sheet-body poster-body">
    <div class="poster-view"><img src="../assets/poster/{it['id']}.jpg" alt="{it['ko']} 웰니스 레터 포스터: {it['theme']}" width="2246" height="1588"></div>
    <p class="poster-acts"><a class="linkbtn" href="../assets/poster/{it['id']}.pdf" target="_blank" rel="noopener">PDF로 열기</a><button type="button" class="btn ghost" data-close2>닫기</button></p>
  </div>
</dialog>"""
    prizes = dl(it["prizes"])
    note = "\n".join(f"    <p>{t}</p>" for t in it["note"])
    tipjs = ",".join('["%s","%s"]' % t for t in it["tips"])
    c0 = it["cert"]
    homejs = ('\n<script>window.GC_TIPS=[%s];window.GC_CERT={type:"%s",unit:"%s",goal:%s};</script>\n<script src="../assets/home.js"></script>'
              % (tipjs, c0["type"], c0["unit"], c0["goal"]))
    routine = ""
    if it.get("routine"):
        r = it["routine"]
        steps = [dict(t=t, mv=mv, fig=(r["figs"][i] if r.get("figs") else "")) for i, (t, mv) in enumerate(r["steps"])]
        routine = "<script>window.ROUTINE=" + json.dumps(dict(sec=r["sec"], steps=steps), ensure_ascii=False).replace("</", "<\\/") + ";</script>\n"
    certjs = ""
    if CERT_URL and it.get("cert"):
        c = it["cert"]
        certjs = ('\n<script>window.CERT={url:"%s",month:"%s",type:"%s",unit:"%s",goal:%s,label:"%s",photo:%s};</script>\n'
                  '<script src="../assets/cert.js"></script>') % (CERT_URL, it["id"], c["type"], c["unit"], c["goal"], c["label"], "true" if c["photo"] else "false")
    # A future issue is not shown yet: send the visitor to the current one. Add ?preview to the address to look ahead.
    guard = ('<script>(()=>{const d=new Date(),now=d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0");'
             'try{if(/[?&]preview/.test(location.search))sessionStorage.setItem("gc-preview","1");'
             'if(sessionStorage.getItem("gc-preview"))return}catch(e){}'
             f'if("{it["id"]}">now&&"{it["id"]}"!=="{ISSUES[0]["id"]}")location.replace("../")}})();</script>\n')
    guard += '<script>window.GC_CH={name:"%s",start:"%s",end:"%s"};</script>\n' % it["ch"]
    guard += '<script>window.GC_GX={2:"%s",4:"%s",cap:%d};</script>\n' % (GX_PROG[it["gx"][0]][0], GX_PROG[it["gx"][1]][0], GX_CAP)
    guard += '<script>window.GC_ISSUE={id:"%s",no:"%s",month:"%s"};</script>\n' % (it["id"], it["no"], it["month"]) + INTRO_JS
    intro = (f'<div class="intro" id="intro" aria-hidden="true"><div class="in-box">{SVG["mark"]}<span class="in-line"></span>'
             f'<span class="in-a">The Gym · Wellness Letter</span><span class="in-b">No. {it["no"]} · {it["month"]}</span></div></div>\n')
    qz = QUIZ.get(it["id"])
    quiz_card = quiz_dlg = quizjs = ""
    if qz:
        quiz_card = (f'\n    <button type="button" class="td td-quiz" id="quizCard" data-open="dlg-quiz"><span class="lbl">The Quiz</span><span class="td-t">이달의 퀴즈</span>'
                     f'<b class="qc-q">{qz["q"].replace("<br>", " ")}</b><span class="linkbtn qc-go">풀어 보기</span></button>')
        quiz_dlg = sheet("quiz", f"The Quiz · {it['month']}", "이달의 퀴즈", "이달의 퀴즈", "이번 호 건강 정보에서 한 문제를 골랐습니다.", '    <div class="quiz" id="quizPane"></div>')
        quizjs = "<script>window.GC_QUIZ=" + json.dumps(dict(issue=it["id"], url=CERT_URL, **qz), ensure_ascii=False).replace("</", "<\\/") + ";</script>\n"
    # "오늘의 웰니스" and the quiz are cards of the dark today row, which is swiped sideways: they add no height to the page.
    ritual = f"""    <div class="td td-rt" id="ritual"><span class="lbl">Daily Ritual</span><span class="td-t">오늘의 웰니스 <span class="rt-count"><b id="rtN">0</b> / 3</span><span id="rtDone" hidden> · 모두 마치셨습니다</span></span>
      <ul>
        <li data-r="read"><button type="button" data-open="dlg-letter"><i aria-hidden="true">✓</i><span>건강 정보 읽기</span></button></li>
        <li data-r="routine"><button type="button" data-open="dlg-routine"><i aria-hidden="true">✓</i><span>{"5분 루틴 마치기" if it.get("routine") else "이달의 루틴 따라 하기"}</span></button></li>
        <li data-r="cert"><button type="button" data-open="dlg-challenge"><i aria-hidden="true">✓</i><span>챌린지 기록 올리기</span></button></li>
      </ul>
    </div>{quiz_card}"""
    # the cover moves through two more photographs of the floor, each fading in over the first
    hero2 = "".join(f'<img class="cv-x" style="--i:{i}" src="../assets/img/{f}" alt="" width="1024" height="768">' for i, f in enumerate(it.get("hero2", ()), 1))
    return (head(f"The Gym 웰니스 레터 {it['ko']}", 1, guard, intro=intro) + f"""
<main class="wrap deck">
  <!-- The front page is read sideways: two pages in a row, moved with a swipe, the arrows, the tabs or the arrow keys. -->
  <div class="dk-nav" id="dkNav"><button type="button" class="dk-prev" aria-label="이전 장">‹</button><div class="dk-tabs" role="tablist"><button type="button" role="tab">표지 · 오늘</button><button type="button" role="tab">차례 · 리워드</button></div><span class="dk-count" aria-hidden="true"></span><button type="button" class="dk-next" aria-label="다음 장">›</button></div>
  <div class="dk-track" id="deck">
  <section class="dk-slide">
  <section class="cover">
    <img src="../assets/img/{it['hero'][0]}" alt="{it['hero'][1]}" width="1400" height="788">{hero2}
    <div class="cover-txt">
      <span class="lbl">The Gym · Wellness Letter · No. {it['no']} · {it['month']}</span>
      <span class="cover-tag">{it['tag']}</span>
      <h1>{it['h1']}</h1>
      <p class="cover-sub">{it['sub']}</p>
    </div>
  </section>
  <div class="hello-row">
    <p class="hello" id="hello"></p>
{poster_btn}  </div>
  <section class="ednote">
    <span class="lbl">Trainer&#8217;s Note · 여는 글</span>
{note}
    <button type="button" class="linkbtn note-more" id="noteMore">여는 글 더 읽기</button>
  </section>

  <div class="today-wrap">
  <div class="td-nav" aria-hidden="true"><button type="button" id="tdPrev" tabindex="-1">‹</button><button type="button" id="tdNext" tabindex="-1">›</button></div>
  <section class="today" id="today" aria-label="오늘">
    <div class="td" id="tdCh"><span class="lbl">My Challenge</span><span class="td-t">{it['ch'][0]}</span><b id="tdChV">–</b><div class="bar"><i id="tdChBar" style="width:0"></i></div><span id="tdChS"></span><span id="tdChR"></span><button type="button" class="linkbtn" id="tdGo">인증하러 가기</button></div>
{ritual}
    <div class="td" id="tdGx"><span class="lbl">Next GX Class</span><span class="td-t">다음 GX 수업</span><b></b><span></span></div>
    <div class="td" id="tdTip"><span class="lbl">Today&#8217;s Tip</span><span class="td-t">오늘의 한 가지</span><b></b><span></span></div>
  </section>
  </div>
  <button type="button" class="dk-hint" data-dk="1">이번 호 차례와 리워드 <i aria-hidden="true">→</i></button>
  </section>
  <section class="dk-slide">

  <div class="sec-head"><span class="lbl">In This Issue</span><span class="hint">이번 호 차례</span></div>
  <nav class="idx" aria-label="이번 호 차례">
{tiles}
  </nav>

  <div class="sec-head"><span class="lbl">Rewards</span><span class="hint">이달의 리워드</span></div>
  <div class="rewards">
{prizes}
  </div>
  </section>
  </div>
</main>
""" + FOOT + TABBAR.replace("__INFO__", "안내") + "".join(it["sheets"]()) + poster_dlg + quiz_dlg + f"""

{routine}<script src="../assets/letter.js"></script>{certjs}{homejs}
{quizjs}<script src="../assets/ritual.js"></script>
<script src="../assets/award.js"></script>
<script src="../assets/deck.js"></script>
</body></html>
""")


def index_page():
    """The QR code lands here. It forwards straight to this month's issue
    (the newest issue that has started; before the first issue, the first one)."""
    ids = ",".join(f'"{it["id"]}"' for it in ISSUES)
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
{pwa("")}
<title>The Gym 웰니스 레터</title>
<script>
(()=>{{const ids=[{ids}],d=new Date(),now=d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0");
const past=ids.filter(i=>i<=now);location.replace((past.length?past[past.length-1]:ids[0])+"/"+location.hash)}})();
</script>
</head>
<body>
<noscript><p><a href="{ISSUES[0]["id"]}/">The Gym 웰니스 레터 보기</a></p></noscript>
</body></html>
"""


def gate_js():
    # tools/gate.template.js holds the entry-gate code; only the tenant list and the sheet address are filled in here.
    tpl = (PARTS / "gate.template.js").read_text(encoding="utf8")
    return tpl.replace("__URL__", CERT_URL).replace("__LIST__", ",".join(f'"{n}"' for n in tenants_sorted()))


def admin_page():
    """Operator view at /admin/. Not linked from the letter. The password is checked by the sheet script, never here."""
    return (head("The Gym 웰니스 레터 · 관리자", 1, frame=False).replace('<script src="../assets/gate.js"></script>\n', "") + f"""
<main class="wrap adm">
  <div class="sec-head" style="margin-top:8px"><span class="lbl">Operator View</span><span class="hint">관리자 전용</span></div>
  <form class="panel" id="aLogin">
    <h3>관리자 로그인</h3>
    <label class="clab">관리자 비밀번호<input class="inp" id="aKey" type="password" autocomplete="current-password" maxlength="100"></label>
    <button class="btn" type="submit">들어가기</button>
    <p class="msg" id="aMsg" aria-live="polite"></p>
  </form>
  <section id="aBody" hidden>
    <dl class="stat3" id="aStats"></dl>
    <div class="tabs" id="aTabs" role="tablist"></div>
    <div id="aView"></div>
    <p class="small" id="aAt"></p>
  </section>
</main>
<script>window.GC_API="{CERT_URL}";</script>
<script src="../assets/admin.js"></script>
</body></html>
""")


if __name__ == "__main__":
    (ROOT / "admin").mkdir(exist_ok=True)
    (ROOT / "admin" / "index.html").write_text(admin_page(), encoding="utf8")
    (ROOT / "assets" / "gate.js").write_text(gate_js(), encoding="utf8")
    (ROOT / "index.html").write_text(index_page(), encoding="utf8")
    (ROOT / "manifest.webmanifest").write_text(json.dumps(dict(
        name="The Gym 웰니스 레터", short_name="The Gym", description="Grand Central The Gym 월간 웰니스 레터",
        lang="ko", start_url="./", scope="./", display="standalone", background_color="#14161A", theme_color="#14161A",
        icons=[dict(src="assets/icon/icon-192.png", sizes="192x192", type="image/png"),
               dict(src="assets/icon/icon-512.png", sizes="512x512", type="image/png"),
               dict(src="assets/icon/icon-maskable-512.png", sizes="512x512", type="image/png", purpose="maskable")]),
        ensure_ascii=False, indent=1), encoding="utf8")
    for it in ISSUES:
        d = ROOT / it["id"]
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(issue_page(it), encoding="utf8")
    print("built", 1 + len(ISSUES), "pages")
