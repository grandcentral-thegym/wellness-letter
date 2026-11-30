#!/usr/bin/env python3
"""The Gym Wellness Letter — static site generator.

Run from the repository root:   python3 tools/build.py
Writes index.html and one folder per issue (2027-01/index.html …).
Each month's wording lives in the ISSUES list below; edit it there and re-run.
"""
import pathlib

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
    "법무법인(유한)지평", "서민금융진흥원", "락앤락", "포스코인터내셔널", "THE SG", "절강화유코발트", "현대오일터미널",
    "현대캐피탈", "BCG", "밀러코리아", "피유코어", "발렌티노코리아", "한화라이프랩", "엔카닷컴",
]


def tenants_sorted():
    hangul = lambda n: "가" <= n[0] <= "힣"
    return sorted(TENANTS, key=lambda n: (0 if hangul(n) else 1, n.lower()))


HOURS = "평일 06:30 – 22:00"
BREAK = "10:00 – 11:00 / 15:00 – 16:00"


def head(title, depth, guard=""):
    up = "../" * depth
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500&family=Noto+Serif+KR:wght@300;400;500&family=Noto+Sans+KR:wght@300;400;500&display=swap">
<link rel="stylesheet" href="{up}assets/letter.css">
{guard}<script src="{up}assets/gate.js"></script>
</head>
<body>
<header class="top">{SVG['mark']}{SVG['word']}</header>
"""


FOOT = f"""
<footer class="foot"><div class="wrap">{SVG['lock']}<span>Members Only · {HOURS} · 문의 The Gym 데스크</span><span>Operated by Haevichi Hotels &amp; Resorts</span></div></footer>
"""


def sheet(key, lbl, title, h2, lede, body, wide=False):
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
    out = []
    for i, (h, ps) in enumerate(rows, 1):
        out.append(f'    <section class="part"><span class="no">{i:02d}</span><h3>{h}</h3>{"".join(f"<p>{p}</p>" for p in ps)}</section>')
    return "\n".join(out)


def cert():
    # Placeholder shown until CERT_URL is set; assets/cert.js replaces it with the upload form.
    return '    <div class="panel" id="cert"><p class="notice">인증 사진 올리는 곳은 준비 중입니다. 열리기 전까지는 The Gym 데스크에 사진을 보여 주세요.</p></div>'


def gx():
    return sheet("gx", "Group Exercise", "GX 시간표", "GX 시간표",
                 "점심시간 20분, 가볍게 참여하실 수 있는 수업입니다.",
                 """    <div class="tbl"><table style="min-width:0">
      <thead><tr><th>DAY</th><th>TIME</th><th>CLASS</th></tr></thead>
      <tbody>
        <tr><td>화요일</td><td class="t">12:10–12:30</td><td>서킷 트레이닝</td></tr>
        <tr><td>목요일</td><td class="t">12:10–12:30</td><td>폼롤러 스트레칭</td></tr>
      </tbody>
    </table></div>
    <p class="small">참여 문의는 The Gym 데스크로 부탁드립니다.</p>""")


def pt():
    return sheet("pt", "Personal Training", "PT 프로모션", "2027 WINTER<br>PT REWARD",
                 "겨울 시즌 PT 프로모션을 진행합니다.",
                 '    <p class="small">프로모션 내용과 신청은 The Gym 데스크에서 안내해 드립니다.</p>')


def info(next_rows):
    return sheet("info", "Information", "이용 안내 · 다음 달 예고", "이용 안내와<br>다음 달 예고", "",
                 '    <div class="hero"><img src="../assets/img/entrance.jpg" alt="그랜드센트럴 정문" width="500" height="352" loading="lazy"></div>\n'
                 + dl([("위치", "그랜드센트럴 A동 4층", "서울시 중구 세종대로 14"), ("운영 시간", HOURS, "주말·공휴일 휴관"), ("Break Time", BREAK, "")])
                 + '\n    <h3 class="sub-h">다음 달 예고</h3>\n' + dl(next_rows))


def results(prev, when):
    return sheet("results", "Challenge Results", "지난달 챌린지 결과", f"{prev}<br>결과 발표", "",
                 dl([("발표일", when, "The Gym 데스크 앞 공지와 이 페이지에서 안내해 드립니다."),
                     ("경품 수령", "The Gym 데스크", "당첨되신 분께는 개별로 연락드립니다.")])
                 + '\n    <p class="small">결과는 발표일에 이 페이지에 올라옵니다.</p>')


TIMER = """    <div class="rx">
      <div class="rx-timer">
        <span class="lbl" id="rxStep" aria-live="polite">Ready</span>
        <span class="rx-clock" id="rxClock">00:00</span>
        <div class="rx-seg" id="rxSeg"></div>
        <div class="rx-btns">
          <button class="btn" type="button" id="rxGo">타이머 시작</button>
          <button class="btn ghost" type="button" id="rxNext">다음 동작</button>
          <button class="btn ghost" type="button" id="rxReset">처음부터</button>
        </div>
      </div>
      <ol class="rx-steps" id="rxSteps"></ol>
    </div>"""

OVERVIEW = lambda name, period, goal, how: dl([
    ("프로그램", name, ""), ("운영 기간", period, ""), ("운영 장소", "그랜드센트럴 The Gym", ""),
    ("참가 대상", "입주사 피트니스 카드 소지 회원", ""), ("참가 목표", goal, ""), ("참가 방식", how, "")])

# --------------------------------------------------------------------------- issues
ISSUES = []

# ---- 2027-01
ISSUES.append(dict(
    id="2027-01", no="01", hero=("gym-run.jpg", "창가에 러닝머신이 줄지어 선 The Gym"), ch=("1월 러닝 챌린지", "2027-01-01", "2027-01-25"),
    tips=[("점심 식사 후 10분 걷기", "짧은 시간이라도 활동량을 늘리는 데 도움이 됩니다."),
          ("엘리베이터 대신 계단", "무리하지 않는 속도로 심장을 깨워 보세요."),
          ("한 시간에 한 번 일어나기", "오래 앉아 있었다면 잠시 일어나 몸을 움직여 주세요."),
          ("5분 순환 루틴 한 번", "30초씩 열 동작, 타이머와 함께 따라 하실 수 있습니다."),
          ("이번 주 유산소 3번", "가벼운 강도로 시작해 조금씩 늘려 가세요.")],
    prizes=[("달성상 · 추첨 3명", "해비치 어메니티", "50km를 완주하신 분 중에서 추첨합니다."), ("참여상 · 추첨 5명", "그린라운지 아메리카노", "인증을 한 번 이상 올리신 분 중에서 추첨합니다."),
            ("발표", "2월 5일", "The Gym 데스크 앞 공지와 2월호에서 안내해 드립니다.")], month="January 2027", ko="1월호", theme="심혈관질환 예방",
    cert=dict(type="sum", unit="km", goal=50, label="오늘 달린 거리 (km)", photo=True),
    h1="새해 목표,<br>심혈관 건강부터 챙기세요",
    intro="추운 겨울에는 혈관이 수축하고 혈압이 오르기 쉬워 심장과 혈관의 부담이 커집니다. 거창한 목표보다, 하루하루 꾸준히 움직이는 습관부터 만들어 보세요.",
    tiles=[("letter", "Health Info", "겨울철 심장을<br>지키는 습관", "이달의 건강정보"),
           ("routine", "Prescription", "하루 5분<br>순환 루틴", "타이머와 함께 따라 하기"),
           ("challenge", "January Challenge", "New Year<br>Running Challenge", "트레드밀 누적 50km"),
           ("gx", "Group Exercise", "GX 시간표", "화 · 목 점심"),
           ("pt", "Personal Training", "WINTER PT<br>REWARD", "겨울 시즌 프로모션"),
           ("info", "Information", "이용 안내 ·<br>2월호 예고", "과일, 얼마나 어떻게 먹을까요")],
    routine=dict(sec=30, steps=[
        ("제자리 걷기", ["팔을 자연스럽게 앞뒤로 흔들며 가볍게 걷기", "천천히 체온을 올리며 시작합니다"]),
        ("어깨 돌리기", ["양쪽 어깨를 으쓱 올렸다가 뒤로 천천히 돌리기", "앞뒤 방향을 번갈아 반복합니다"]),
        ("가슴 열기", ["양팔을 옆으로 활짝 벌렸다가 가슴 앞으로 모으기", "굽어 있던 어깨와 가슴을 부드럽게 풉니다"]),
        ("옆구리 스트레칭", ["한쪽 팔을 머리 위로 올리고 반대쪽으로 천천히 기울이기", "좌우 번갈아 진행합니다"]),
        ("발목 돌리기", ["한쪽 발을 살짝 들어 발목을 안팎으로 천천히 돌리기", "양쪽을 번갈아 움직입니다"]),
        ("뒤꿈치 들기", ["양발을 어깨너비로 벌리고 뒤꿈치를 천천히 들었다 내리기", "종아리 근육을 움직여 줍니다"]),
        ("무릎 들어 올리기", ["허리를 곧게 펴고 양쪽 무릎을 번갈아 들기", "팔도 자연스럽게 함께 움직입니다"]),
        ("스쿼트", ["엉덩이를 뒤로 빼며 의자에 앉았다 일어나는 느낌으로", "천천히 반복해 하체 근육을 깨웁니다"]),
        ("가볍게 제자리 걷기", ["편안한 속도로 팔과 다리를 움직이기", "무리하지 않고 호흡을 유지합니다"]),
        ("호흡 정리", ["걷는 속도를 천천히 줄이기", "어깨와 종아리를 풀며 편안하게 호흡합니다"])]),
    sheets=lambda: [
        sheet("letter", "Health Info · 심혈관질환 예방", "겨울철 심장을 지키는 습관", "새해 첫 건강 습관,<br>심장을 깨우는 움직임",
              "겨울철 심혈관질환, 예방은 매일의 움직임에서 시작됩니다.",
              parts([
                  ("추운 겨울, 심장은 더 많은 일을 합니다", [
                      "기온이 낮아지면 우리 몸은 체온을 유지하려고 혈관을 수축시킵니다. 이 과정에서 <strong>혈압이 오르고 심장의 부담이 커질 수 있습니다.</strong>",
                      "고혈압, 당뇨병, 이상지질혈증 같은 위험 요인이 있다면 겨울철 심혈관 건강에 더욱 신경 써 주세요."]),
                  ("오래 앉아 있는 습관은 적신호입니다", [
                      "장시간 앉아 생활하고 신체활동이 부족하면 혈액순환과 대사 건강에 좋지 않은 영향을 줄 수 있습니다.",
                      "운동 시간을 따로 내는 것만큼, <strong>업무 중에도 틈틈이 몸을 움직이는 습관</strong>이 중요합니다."]),
                  ("하루 30분, 심장을 위한 유산소 운동", [
                      "걷기, 자전거 타기, 수영 같은 유산소 운동은 심폐체력을 높이고 혈압과 혈당 관리에 도움을 줄 수 있습니다.",
                      "세계보건기구(WHO)는 성인에게 <strong>주당 150~300분의 중강도 유산소 신체활동</strong>을 권장합니다. 처음부터 무리하지 말고 체력에 맞춰 조금씩 늘려 가세요."])])
              + '\n    <h3 class="sub-h">건강 처방 TIP</h3>\n'
              + dl([("점심시간", "식사 후 10분 걷기", "짧은 시간이라도 일상 속 활동량을 늘리는 데 도움이 됩니다."),
                    ("이동할 때", "엘리베이터 대신 계단", "체력에 맞춰 무리하지 않는 속도로 오르세요."),
                    ("일주일에 3번", "유산소 운동", "트레드밀 걷기나 실내 자전거로 가볍게 시작해 점차 늘립니다.")])
              + '\n    <p class="small">가슴 통증이나 숨이 차는 증상이 있으면 운동을 멈추고 의료진과 상담해 주세요.</p>'),
        sheet("routine", "Trainer&#8217;s Prescription", "하루 5분 순환 루틴", "심장을 깨우는<br>하루 5분 순환 루틴",
              "30초씩 열 가지 동작입니다. 오래 앉아 있던 몸을 깨우고 편안한 호흡으로 따라 해 보세요. 통증이 느껴지면 멈추고 트레이너에게 말씀해 주세요.",
              TIMER, wide=True),
        sheet("challenge", "January Challenge", "New Year Running Challenge", "2027 New Year<br>Running Challenge",
              "1월 한 달 동안 트레드밀 누적 50km에 도전합니다.",
              '    <div class="goal"><span class="n">50<small>KM</small></span><p>1월 25일까지 트레드밀 누적 거리 50km를 채우면 완주입니다.</p></div>\n'
              + OVERVIEW("2027 New Year Running Challenge", "2027년 1월", "트레드밀 누적 러닝 거리 50km", "사전 등록 후 러닝 거리 사진 인증")
              + '\n    <h3 class="sub-h">참여 방법</h3>\n'
              + plan([("참가 등록", ["The Gym 데스크에서 참가 신청", "성함과 소속 입주사를 적어 주세요"]),
                      ("사진 기록과 인증", ["러닝머신 종료 화면의 거리를 사진으로 촬영", "날짜와 운동 거리가 보이도록 올려 주세요"]),
                      ("목표 달성 확인", ["1월 25일까지 누적 50km 이상이면 완주 인정", "인증 기록을 기준으로 개인별 누적 거리를 집계합니다"]),
                      ("당첨자 발표", ["2월 5일 발표", "The Gym 데스크 앞 공지와 레터로 안내해 드립니다"])])
              + "\n" + cert()
              + '\n    <h3 class="sub-h">시상</h3>\n'
              + dl([("달성상 · 추첨 3명", "해비치 어메니티", "50km를 완주하신 분 중에서 추첨합니다."),
                    ("참여상 · 추첨 5명", "그린라운지 아메리카노", "인증을 한 번 이상 올리신 분 중에서 추첨합니다.")])),
        gx(), pt(),
        info([("2월의 주제", "과일, 얼마나 어떻게 먹을까요", "과일을 건강하게 먹는 양과 방법을 알아봅니다."),
              ("2월 챌린지", "체성분 체크 챌린지", "인바디 측정으로 시작과 끝을 비교합니다.")])]))

# ---- 2027-02
ISSUES.append(dict(
    id="2027-02", no="02", hero=("lounge.jpg", "창가에 노란 의자가 놓인 그린라운지"), ch=("2월 체성분 체크 챌린지", "2027-02-01", "2027-02-28"),
    tips=[("주스 대신 생과일", "주스의 당은 줄여야 하는 당류에 해당합니다."),
          ("한 번에 한 주먹만큼", "하루 한두 번으로 나누어 드세요."),
          ("과일을 더했다면 밥은 조금 덜", "한 끼의 탄수화물 양을 맞춰 보세요."),
          ("바나나에는 그릭 요거트", "탄수화물에 단백질을 더하는 조합입니다."),
          ("사과에는 견과류", "식이섬유와 건강한 지방을 함께 드세요.")],
    prizes=[("달성상 · 추첨 3명", "해비치 어메니티", "시작과 최종 측정을 마치고 체지방량을 1kg 이상 줄이신 분 중에서 추첨합니다."),
            ("참여상 · 추첨 5명", "그린라운지 아메리카노", "측정을 한 번 이상 올리신 분 중에서 추첨합니다."),
            ("발표", "3월 5일", "The Gym 데스크 앞 공지와 3월호에서 안내해 드립니다.")],
    month="February 2027", ko="2월호", theme="과일",
    cert=dict(type="pair", unit="kg", goal=1, label="체지방량 (kg)", photo=True),
    h1="과일,<br>얼마나 어떻게 먹을까요",
    intro="과일은 비타민과 식이섬유가 풍부한 좋은 식품입니다. 다만 당분과 열량도 함께 들어 있습니다. 이번 달에는 과일을 건강하게 먹는 양과 방법을 알아봅니다.",
    tiles=[("letter", "Health Info", "과일,<br>알고 먹기", "이달의 건강정보"),
           ("routine", "Prescription", "과일,<br>이렇게 드세요", "먹는 법 · 시너지 조합"),
           ("challenge", "February Challenge", "체성분 체크<br>챌린지", "인바디로 시작과 끝을 확인"),
           ("results", "January Results", "러닝 챌린지<br>결과", "2월 5일 발표"),
           ("gx", "Group Exercise", "GX 시간표", "화 · 목 점심"),
           ("pt", "Personal Training", "WINTER PT<br>REWARD", "겨울 시즌 프로모션"),
           ("info", "Information", "이용 안내 ·<br>3월호 예고", "유연성")],
    sheets=lambda: [
        sheet("letter", "Health Info · 과일", "과일, 알고 먹기", "과일,<br>얼마나 어떻게 먹을까요",
              "과일은 좋은 식품입니다. 중요한 것은 양과 먹는 형태입니다.",
              parts([
                  ("채소와 과일은 충분히 드세요", [
                      "세계보건기구(WHO)는 성인에게 <strong>채소와 과일을 하루 400g 이상</strong> 먹도록 권장합니다. 과일에는 비타민, 미네랄, 식이섬유가 들어 있어 건강을 지키는 데 도움이 됩니다."]),
                  ("주스보다 생과일이 좋습니다", [
                      "WHO는 꿀, 시럽, <strong>과일 주스에 들어 있는 당</strong>을 줄여야 하는 당류로 분류합니다. 설탕을 넣지 않은 주스도 마찬가지입니다.",
                      "같은 과일이라도 즙을 내어 마시기보다 통째로 씹어 먹는 쪽이 식이섬유를 그대로 섭취할 수 있습니다."]),
                  ("과일에도 당분과 열량이 있습니다", [
                      "과일은 몸에 좋지만 많이 먹을수록 좋은 것은 아닙니다. 한 번에 많이 먹기보다 <strong>적당한 양을 나누어</strong> 드시는 것이 좋습니다."])])
              + '\n    <blockquote class="pq">과일은 좋은 식품입니다.<br>양과 형태만 챙기면 됩니다.</blockquote>'
              + '\n    <p class="small">출처: 세계보건기구(WHO), Healthy diet.</p>'),
        sheet("routine", "Trainer&#8217;s Prescription", "과일, 이렇게 드세요", "과일은 어떻게<br>먹느냐가 중요합니다",
              "과일을 줄이는 것이 아니라, 알맞게 먹는 방법입니다.",
              '    <h3 class="sub-h">먹는 법</h3>\n'
              + plan([("주스 대신 생과일", ["즙을 내지 않고 통째로 씹어서 드세요"]),
                      ("한 번에 한 주먹", ["한 주먹 분량을 하루 한두 번으로 나누어 드세요"]),
                      ("식사와 균형 맞추기", ["식사에 과일을 더한 날에는 밥, 빵, 면의 양을 조금 줄여 보세요"]),
                      ("운동 후 간식으로", ["운동을 마친 뒤는 과일을 먹기 좋은 때입니다"])])
              + '\n    <h3 class="sub-h">과일 시너지 조합</h3>\n'
              + dl([("바나나 + 그릭 요거트", "탄수화물 + 단백질", ""),
                    ("블루베리 + 오트밀", "식이섬유 + 항산화", ""),
                    ("사과 + 견과류", "식이섬유 + 건강한 지방", ""),
                    ("딸기 + 무가당 요거트", "비타민 C + 단백질", "")])
              + '\n    <p class="small">당뇨 등으로 식사 관리를 하고 계신 분은 담당 의료진의 안내를 먼저 따라 주세요.</p>'),
        sheet("challenge", "February Challenge", "체성분 체크 챌린지", "체성분 체크<br>챌린지",
              "2월 한 달, 인바디로 내 몸의 시작과 끝을 확인합니다. 측정만 두 번 마쳐도 참여상 대상입니다.",
              '    <div class="goal"><span class="n">−1<small>KG</small></span><p>시작과 최종 측정을 마치고 체지방량을 1kg 이상 줄이면 달성입니다.</p></div>\n'
              + OVERVIEW("체성분 체크 챌린지", "2027년 2월", "측정 2회 완료, 체지방량 1kg 이상 감량", "사전 등록 후 인바디 측정 사진 인증")
              + '\n    <h3 class="sub-h">참여 방법</h3>\n'
              + plan([("참가 등록", ["The Gym 데스크에서 참가 신청"]),
                      ("시작 측정", ["챌린지 시작일에 인바디를 측정하고 결과 사진과 체지방량을 올립니다"]),
                      ("최종 측정", ["2월 28일까지 최종 인바디 결과 사진과 체지방량을 올립니다"]),
                      ("결과 발표", ["3월 5일 발표", "The Gym 데스크 앞 공지와 레터로 안내해 드립니다"])])
              + "\n" + cert()
              + '\n    <h3 class="sub-h">시상</h3>\n'
              + dl([("달성상 · 추첨 3명", "해비치 어메니티", "측정 2회를 마치고 체지방량을 1kg 이상 줄이신 분"),
                    ("참여상 · 추첨 5명", "그린라운지 아메리카노", "측정을 한 번 이상 올리신 분")])
              + '\n    <h3 class="sub-h">유의 사항</h3>\n'
              + '    <ul class="rules"><li>시작과 최종 측정은 같은 조건에서 진행해 주세요.</li><li>4층 The Gym 측정실에서 측정한 인바디 결과지만 인정됩니다.</li><li>결과지는 체지방량이 보이는 부분만 촬영하셔도 됩니다.</li><li>무리한 식사 제한보다 꾸준한 운동과 균형 잡힌 식사를 권해 드립니다.</li></ul>'),
        results("New Year Running Challenge", "2월 5일"),
        gx(), pt(),
        info([("3월의 주제", "유연성", "유연성을 높이는 동작 세 가지를 소개합니다."),
              ("3월 챌린지", "TOUCH THE FLOOR!", "월 8회 이상 실천하고 시작과 끝의 유연성을 비교합니다.")])]))

# ---- 2027-03
ISSUES.append(dict(
    id="2027-03", no="03", hero=("gym-floor.jpg", "매트와 운동 기구가 놓인 The Gym 전경"), ch=("3월 유연성 챌린지", "2027-03-01", "2027-03-31"),
    tips=[("나비 자세 20–30초", "고관절 주변과 허벅지 안쪽을 풀어 줍니다. 2회 반복하세요."),
          ("체전굴 20–30초", "허벅지 뒤쪽을 천천히 늘립니다. 반동은 주지 않습니다."),
          ("코브라 자세 15–20초", "굽어 있던 가슴과 복부 앞쪽을 열어 줍니다."),
          ("운동 전에는 동적 웜업", "정적 스트레칭은 운동을 마친 뒤에 하세요."),
          ("통증 없는 범위에서", "매일 조금씩, 규칙적으로 하는 것이 좋습니다.")],
    prizes=[("달성상 · 추첨 3명", "해비치 어메니티", "월 8회 이상 실천하신 분 중에서 추첨합니다."),
            ("참여상 · 추첨 5명", "그린라운지 아메리카노", "실천을 한 번 이상 체크하신 분 중에서 추첨합니다."),
            ("발표", "4월 5일", "The Gym 데스크 앞 공지와 4월호에서 안내해 드립니다.")], month="March 2027", ko="3월호", theme="유연성",
    cert=dict(type="count", unit="회", goal=8, label="", photo=False),
    h1="유연성, 타고나는 게 아니라<br>만들어지는 겁니다",
    intro="오래 앉아 있는 생활과 부족한 신체활동은 근육과 관절의 움직임을 제한해 몸을 뻣뻣하게 만듭니다. 뻣뻣해진 몸을 깨우는 3월 건강 프로젝트를 시작합니다.",
    tiles=[("letter", "Health Info", "유연성,<br>왜 관리할까요", "이달의 건강정보 · Q&amp;A"),
           ("routine", "Prescription", "유연성 높이는<br>동작 3가지", "나비 · 체전굴 · 코브라"),
           ("challenge", "March Challenge", "TOUCH<br>THE FLOOR!", "월 8회 · 전후 비교"),
           ("results", "February Results", "체성분 체크<br>챌린지 결과", "3월 5일 발표"),
           ("gx", "Group Exercise", "GX 시간표", "화 · 목 점심"),
           ("pt", "Personal Training", "WINTER PT<br>REWARD", "겨울 시즌 프로모션"),
           ("info", "Information", "이용 안내 ·<br>4월호 예고", "항산화")],
    sheets=lambda: [
        sheet("letter", "Health Info · 유연성", "유연성, 왜 관리할까요", "유연성, 타고나는 게 아니라<br>만들어지는 겁니다",
              "유연성은 몸을 잘 늘리는 능력만이 아니라, 일상에서 편안하게 움직이고 운동 동작을 원활하게 해내는 데 중요한 요소입니다.",
              parts([
                  ("유연성이란 무엇일까요", [
                      "유연성(Flexibility)은 근육과 힘줄, 관절 주변 조직이 늘어나면서 <strong>관절이 움직일 수 있는 범위</strong>를 뜻합니다.",
                      "유연성이 부족하면 일상이나 운동 중 움직임이 제한되고, 특정 자세를 유지하거나 다양한 동작을 하기가 어려워집니다."])])
              + '\n    <h3 class="sub-h">유연성을 관리해야 하는 이유</h3>\n'
              + dl([("관절 가동범위", "더 부드럽게 움직입니다", "관절을 다양한 방향으로 움직일 수 있도록 돕습니다."),
                    ("근육 긴장 완화", "뻣뻣함을 풀어 줍니다", "오래 앉아 있거나 반복된 움직임으로 굳은 근육을 이완합니다."),
                    ("운동 자세", "올바른 자세를 유지합니다", "스쿼트, 런지 같은 동작을 자신의 가동범위 안에서 원활하게 합니다."),
                    ("움직임의 효율", "일상이 편안해집니다", "몸을 숙이거나 팔을 뻗는 동작이 한결 수월해집니다.")])
              + '\n    <h3 class="sub-h">유연성 Q&amp;A</h3>\n'
              + """    <dl class="qa">
      <div><dt>Q. 유연성은 타고나는 걸까요?</dt><dd>선천적인 차이는 있지만 꾸준한 스트레칭으로 개선할 수 있습니다.</dd></div>
      <div><dt>Q. 스트레칭은 매일 해도 될까요?</dt><dd>통증이 없는 범위에서 규칙적으로 실천하는 것이 좋습니다.</dd></div>
      <div><dt>Q. 스트레칭은 언제 하는 게 좋을까요?</dt><dd>운동 전에는 동적 웜업, 운동 후에는 정적 스트레칭을 추천합니다.</dd></div>
      <div><dt>Q. 한 동작은 얼마나 유지해야 할까요?</dt><dd>정적 스트레칭은 한 동작당 10–30초 정도 유지하는 것이 일반적입니다.</dd></div>
    </dl>"""),
        sheet("routine", "Trainer&#8217;s Prescription", "유연성 높이는 동작 3가지", "유연성 높이는<br>동작 3가지",
              "고관절, 허벅지 뒤쪽, 척추와 가슴을 차례로 풀어 줍니다. 통증이 없는 범위에서 천천히 진행해 주세요.",
              dl([("고관절", "나비 자세", "양 발바닥을 붙이고 앉아 무릎을 양옆으로 자연스럽게 엽니다. 고관절 주변과 허벅지 안쪽을 늘립니다. 20–30초 유지, 2회."),
                  ("허벅지 뒤쪽", "체전굴", "다리를 앞으로 뻗고 앉아 요가 블록을 활용해 상체를 천천히 숙입니다. 허벅지 뒤쪽과 허리 주변을 늘립니다. 20–30초 유지, 2회."),
                  ("척추와 가슴", "코브라 자세", "엎드린 상태에서 양손으로 바닥을 밀어 상체를 부드럽게 들어 올립니다. 복부와 가슴 앞쪽을 늘립니다. 15–20초 유지, 2회.")])
              + '\n    <p class="small">반동을 주지 말고, 숨을 길게 내쉬며 버텨 주세요.</p>'),
        sheet("challenge", "March Challenge", "TOUCH THE FLOOR!", "TOUCH<br>THE FLOOR!",
              "3월 한 달 동안 유연성 운동을 8회 이상 실천하고, 시작과 끝의 유연성을 비교합니다.",
              '    <div class="goal"><span class="n">8<small>TIMES</small></span><p>월 8회 이상 실천하고, 시작보다 손끝이 바닥에 가까워지는 것이 목표입니다.</p></div>\n'
              + OVERVIEW("TOUCH THE FLOOR!", "2027년 3월", "월 8회 이상 유연성 운동 실천과 유연성 향상", "참가 등록 후 운영자와 최초 유연성 측정")
              + '\n    <h3 class="sub-h">참여 방법</h3>\n'
              + plan([("참가 등록", ["The Gym 데스크에서 참가 신청", "성함과 소속 입주사를 적어 주세요", "등록 후 최초 측정 일정을 안내해 드립니다"]),
                      ("측정과 기록", ["시작일: 운영자 입회하에 최초 측정과 사진 촬영", "진행 기간: 스트레칭 실천과 참여 횟수 체크", "종료일: 같은 방법으로 최종 측정과 사진 촬영"]),
                      ("목표 달성 확인", ["월 8회 이상 실천하면 달성입니다", "시작과 종료 측정 기록으로 나의 유연성 변화를 확인해 드립니다", "달성하신 분 중 추첨으로 해비치 어메니티를 드립니다"])])
              + "\n" + cert()
              + '\n    <h3 class="sub-h">측정 기준</h3>\n'
              + dl([("동작", "스탠딩 포워드 벤드", "양발을 모으고 무릎을 편 상태에서 상체를 앞으로 숙입니다."),
                    ("측정 항목", "손끝과 바닥 사이 거리 (cm)", "손바닥이 바닥에 닿으면 목표 달성으로 기록합니다."),
                    ("측정 도구", "요가매트 · 줄자 · 스마트폰", "최초와 최종 측정에 같은 자세와 기준을 적용합니다.")])
              + '\n    <h3 class="sub-h">유의 사항</h3>\n'
              + '    <ul class="rules"><li>측정 전 가벼운 준비운동을 해 주세요.</li><li>통증이 생기면 즉시 중단합니다.</li><li>무릎을 굽히거나 반동을 이용하지 않습니다.</li><li>신체 조건에 따라 유연성에는 차이가 있으니 무리한 동작은 하지 않습니다.</li></ul>'),
        results("체성분 체크 챌린지", "3월 5일"),
        gx(), pt(),
        info([("4월의 주제", "항산화", "고단백·항산화 밥상을 소개합니다."),
              ("4월 챌린지", "한 끼 채소 먼저 먹기", "샐러드 인증 사진으로 참여합니다.")])]))


# --------------------------------------------------------------------------- pages
def issue_page(it):
    tiles = "\n".join(
        f'    <button type="button" data-open="dlg-{k}"><span class="no">{i:02d}</span><span class="lbl">{lbl}</span><b>{t}</b><span class="d">{d}</span></button>'
        for i, (k, lbl, t, d) in enumerate(it["tiles"], 1))
    prizes = dl(it["prizes"])
    tipjs = ",".join('["%s","%s"]' % t for t in it["tips"])
    c0 = it["cert"]
    homejs = ('\n<script>window.GC_TIPS=[%s];window.GC_CERT={type:"%s",unit:"%s",goal:%s};</script>\n<script src="../assets/home.js"></script>'
              % (tipjs, c0["type"], c0["unit"], c0["goal"]))
    routine = ""
    if it.get("routine"):
        r = it["routine"]
        steps = ",".join('{t:"%s",mv:[%s]}' % (t, ",".join(f'"{m}"' for m in mv)) for t, mv in r["steps"])
        routine = f'<script>window.ROUTINE={{sec:{r["sec"]},steps:[{steps}]}};</script>\n'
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
    return (head(f"The Gym 웰니스 레터 {it['ko']}", 1, guard) + f"""
<main class="wrap">
  <section class="cover">
    <img src="../assets/img/{it['hero'][0]}" alt="{it['hero'][1]}" width="1400" height="788">
    <div class="cover-txt">
      <span class="lbl">The Gym · Wellness Letter · No. {it['no']} · {it['month']}</span>
      <h1>{it['h1']}</h1>
    </div>
  </section>
  <p class="hello" id="hello"></p>
  <p class="intro">{it['intro']}</p>

  <section class="today" aria-label="오늘">
    <div class="td" id="tdCh"><span class="lbl">My Challenge</span><span class="td-t">{it['ch'][0]}</span><b id="tdChV">–</b><div class="bar"><i id="tdChBar" style="width:0"></i></div><span id="tdChS"></span><button type="button" class="linkbtn" id="tdGo">인증하러 가기</button></div>
    <div class="td" id="tdGx"><span class="lbl">Next GX Class</span><span class="td-t">다음 GX 수업</span><b></b><span></span></div>
    <div class="td" id="tdTip"><span class="lbl">Today&#8217;s Tip</span><span class="td-t">오늘의 한 가지</span><b></b><span></span></div>
  </section>

  <div class="sec-head"><span class="lbl">In This Issue</span><span class="hint">이번 호 차례</span></div>
  <nav class="idx" aria-label="이번 호 차례">
{tiles}
  </nav>

  <div class="sec-head"><span class="lbl">Rewards</span><span class="hint">이달의 경품</span></div>
{prizes}
</main>
""" + FOOT + "".join(it["sheets"]()) + f"""

{routine}<script src="../assets/letter.js"></script>{certjs}{homejs}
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
    return (head("The Gym 웰니스 레터 · 관리자", 1).replace('<script src="../assets/gate.js"></script>\n', "") + f"""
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
    for it in ISSUES:
        d = ROOT / it["id"]
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(issue_page(it), encoding="utf8")
    print("built", 1 + len(ISSUES), "pages")
