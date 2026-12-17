"""Line illustrations for the letter's pages, drawn as inline SVG.

One visual language throughout: ink strokes with round ends, a filled head for people,
a warm accent for what moves or matters, and a pale tint for surfaces.
"""
import math

# Fine ink line with a muted brass accent: closer to an engraved plate in a hotel publication than to a pictogram.
INK, ACC, TINT, MUT, WHITE = "#16181A", "#A07E4F", "#F2F0EC", "#A3A09A", "#FFFFFF"


def svg(w, h, body, label, cls="art-svg"):
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" fill="none" stroke="{INK}" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')


def pl(pts, color=None, w=None, dash=None):
    a = "".join([f' stroke="{color}"' if color else "", f' stroke-width="{w}"' if w else "", f' stroke-dasharray="{dash}"' if dash else ""])
    return f'<path d="M{" L".join(f"{x} {y}" for x, y in pts)}"{a}/>'


def dot(x, y, r=5.6, color=INK):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="none"/>'


def ring(x, y, r, color=INK, w=2, fill="none"):
    return f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{color}" stroke-width="{w}" fill="{fill}"/>'


def rect(x, y, w, h, fill=TINT, stroke="none", rx=0, sw=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def text(x, y, s, size=9, color=INK, anchor="middle", weight=400):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" stroke="none" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-family="Noto Sans KR, sans-serif">{s}</text>')


def arrow(x1, y1, x2, y2, color=ACC, w=1.5, head=4.5):
    a = math.atan2(y2 - y1, x2 - x1)
    h1 = (x2 - head * math.cos(a - 0.5), y2 - head * math.sin(a - 0.5))
    h2 = (x2 - head * math.cos(a + 0.5), y2 - head * math.sin(a + 0.5))
    r = lambda p: (round(p[0], 1), round(p[1], 1))
    return pl([(x1, y1), (x2, y2)], color, w) + pl([r(h1), (x2, y2), r(h2)], color, w)


def arc(cx, cy, r, a0, a1, color=ACC, w=1.5, tip=True):
    """Arc from angle a0 to a1 (degrees, clockwise on screen) with an arrow tip at the end."""
    p = lambda a: (round(cx + r * math.cos(math.radians(a)), 1), round(cy + r * math.sin(math.radians(a)), 1))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    large = 1 if abs(a1 - a0) > 180 else 0
    sweep = 1 if a1 > a0 else 0
    s = f'<path d="M{x0} {y0} A{r} {r} 0 {large} {sweep} {x1} {y1}" stroke="{color}" stroke-width="{w}"/>'
    if tip:
        t = math.radians(a1) + (math.pi / 2 if sweep else -math.pi / 2)
        h = 4.5
        s += pl([(round(x1 - h * math.cos(t - 0.55), 1), round(y1 - h * math.sin(t - 0.55), 1)), (x1, y1),
                 (round(x1 - h * math.cos(t + 0.55), 1), round(y1 - h * math.sin(t + 0.55), 1))], color, w)
    return s


GROUND = pl([(14, 101), (86, 101)], MUT, 1)


PAPER = "#FBFAF8"


def _cap(p1, r1, p2, r2, color=INK):
    """A tapered limb segment: a round joint at each end and the flesh between them."""
    (x1, y1), (x2, y2) = p1, p2
    d = math.hypot(x2 - x1, y2 - y1) or 1e-6
    nx, ny = -(y2 - y1) / d, (x2 - x1) / d
    f = lambda v: round(v, 2)
    quad = f"M{f(x1 + nx * r1)} {f(y1 + ny * r1)} L{f(x2 + nx * r2)} {f(y2 + ny * r2)} L{f(x2 - nx * r2)} {f(y2 - ny * r2)} L{f(x1 - nx * r1)} {f(y1 - ny * r1)}Z"
    return (f'<path d="{quad}" fill="{color}" stroke="none"/><circle cx="{f(x1)}" cy="{f(y1)}" r="{r1}" fill="{color}" stroke="none"/>'
            f'<circle cx="{f(x2)}" cy="{f(y2)}" r="{r2}" fill="{color}" stroke="none"/>')


def _chain(pts, radii, color=INK, grow=0.0):
    return "".join(_cap(pts[i], radii[i] + grow, pts[i + 1], radii[i + 1] + grow, color) for i in range(len(pts) - 1))


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def person(head, torso, limbs, r=7.2, tw=None, lw=None):
    """A figure at another size (r is the old head radius, 7.2 = full size): drawn at full size and scaled."""
    k = r / 7.2
    if abs(k - 1) < 1e-9:
        return _person(head, torso, limbs)
    sc = lambda p: (p[0] / k, p[1] / k)
    return f'<g transform="scale({round(k, 4)})">' + _person((head[0] / k, head[1] / k + 2.5 - 2.5 / k), [sc(p) for p in torso], [[sc(p) for p in l] for l in limbs]) + "</g>"


def _person(head, torso, limbs):
    """A figure with human proportions, built from the same joint points as a stick figure:
    a small head on a neck, shoulders wider than the waist, limbs that taper to wrist and ankle, hands and feet.
    Arms in front of the body are set off from it by a sliver of paper."""
    hc = (head[0], head[1] - 2.5)
    sh, hip = (torso[0], torso[-1]) if _dist(torso[0], hc) <= _dist(torso[-1], hc) else (torso[-1], torso[0])
    tl = _dist(sh, hip) or 1e-6
    ux, uy = (hip[0] - sh[0]) / tl, (hip[1] - sh[1]) / tl        # down the spine
    px, py = -uy, ux                                             # across the shoulders
    arms, legs = [], []
    for l in limbs:
        l = list(l)
        if min(_dist(l[-1], sh), _dist(l[-1], hip)) < min(_dist(l[0], sh), _dist(l[0], hip)):
            l.reverse()                                          # always from the body outwards
        (arms if _dist(l[0], sh) < _dist(l[0], hip) else legs).append(l)
    front = len(arms) == 2 and len(legs) == 2                    # seen from the front: shoulders and hips have width
    chest = (sh[0] + ux * 4.5, sh[1] + uy * 4.5)
    out = ""
    # legs
    leg_svg = ""
    for i, l in enumerate(legs):
        foot = None
        if len(l) >= 3 and _dist(l[-1], l[-2]) <= 12.5:
            foot, l = (l[-2], l[-1]), l[:-1]
        if front:
            side = (l[1][0] - hip[0]) * px + (l[1][1] - hip[1]) * py
            side = (1 if side > 0 else -1) if abs(side) > 0.5 else (-1 if i == 0 else 1)
            l[0] = (hip[0] + px * 3.5 * side, hip[1] + py * 3.5 * side)
        if len(l) == 2:
            l = [l[0], _lerp(l[0], l[1], 0.5), l[1]]
        radii = [5.2] + [3.9] * (len(l) - 2) + [2.8]
        leg_svg += _chain(l, radii)
        ankle, knee = l[-1], l[-2]
        if foot is None:
            dx, dy = ankle[0] - knee[0], ankle[1] - knee[1]
            if abs(dy) > abs(dx) and ankle[1] > 84:              # a standing foot, flat on the floor
                s = ankle[0] - hip[0]
                if abs(s) <= 2:
                    s = hc[0] - hip[0] if abs(hc[0] - hip[0]) > 4 else (-1 if i == 0 else 1)
                foot = (ankle, (ankle[0] + (6.2 if s > 0 else -6.2), ankle[1] + 0.6))
        if foot:
            a, b = foot
            d = _dist(a, b) or 1e-6
            b = (a[0] + (b[0] - a[0]) / d * max(d, 6.2), a[1] + (b[1] - a[1]) / d * max(d, 6.2))
            leg_svg += _cap(a, 2.7, b, 2.1)
    out += leg_svg
    # torso: chest wider than the waist, shoulders across the top when seen from the front
    out += _cap(chest, 7.4 if front else 6.6, hip, 5.9 if front else 5.6)
    if front:
        out += _cap((chest[0] - px * 6.4, chest[1] - py * 6.4 - 1.2), 3.7, (chest[0] + px * 6.4, chest[1] + py * 6.4 - 1.2), 3.7)
    out += _cap(sh, 3.0, hc, 2.6)                                 # neck
    # arms
    for i, l in enumerate(arms):
        if front:
            side = (l[1][0] - sh[0]) * px + (l[1][1] - sh[1]) * py
            side = (1 if side > 0 else -1) if abs(side) > 0.5 else (-1 if i == 0 else 1)
            l[0] = (chest[0] + px * 8.2 * side, chest[1] + py * 8.2 * side - 1.2)
        else:
            l[0] = chest
        if len(l) == 2:
            l = [l[0], _lerp(l[0], l[1], 0.5), l[1]]
        radii = [3.6] + [3.0] * (len(l) - 2) + [2.3]
        d = _dist(l[-1], l[-2]) or 1e-6
        hand = (l[-1][0] + (l[-1][0] - l[-2][0]) / d * 2.4, l[-1][1] + (l[-1][1] - l[-2][1]) / d * 2.4)
        halo = [_lerp(l[0], l[1], 0.55)] + l[1:]
        out += _chain(halo, [3.2] + radii[1:], PAPER, 1.0) + f'<circle cx="{round(hand[0], 2)}" cy="{round(hand[1], 2)}" r="3.8" fill="{PAPER}" stroke="none"/>'
        out += _chain(l, radii) + f'<circle cx="{round(hand[0], 2)}" cy="{round(hand[1], 2)}" r="2.8" fill="{INK}" stroke="none"/>'
    # head, a little taller than wide
    out += f'<ellipse cx="{hc[0]}" cy="{hc[1]}" rx="5.5" ry="6.3" fill="{INK}" stroke="{PAPER}" stroke-width="0.9"/>'
    return out


def man(head, *limbs, extra="", label="", ground=True):
    """A pictogram on a 100 x 108 canvas: head centre, then the torso, then each limb as a list of points."""
    return svg(100, 108, (GROUND if ground else "") + person(head, limbs[0], limbs[1:]) + extra, label, "art-fig")


# ------------------------------------------------------------------ January: 5-minute circulation routine
ROUTINE_JAN = [
    man((50, 16), [(50, 24), (50, 58)], [(50, 32), (37, 45), (41, 57)], [(50, 32), (62, 44), (67, 35)],
        [(50, 58), (45, 78), (45, 100)], [(50, 58), (60, 72), (55, 88)],
        extra=arrow(72, 92, 72, 78) + arrow(30, 50, 30, 62), label="제자리 걷기"),
    man((50, 16), [(50, 24), (50, 58)], [(50, 32), (39, 46), (39, 58)], [(50, 32), (61, 46), (61, 58)],
        [(50, 58), (45, 100)], [(50, 58), (55, 100)],
        extra=arc(28, 30, 8, 200, -60) + arc(72, 30, 8, -20, 240), label="어깨 돌리기"),
    man((50, 16), [(50, 24), (50, 58)], [(50, 33), (22, 33)], [(50, 33), (78, 33)],
        [(50, 58), (45, 100)], [(50, 58), (55, 100)],
        extra=arrow(30, 22, 16, 22) + arrow(70, 22, 84, 22), label="가슴 열기"),
    man((59, 19), [(50, 58), (55, 27)], [(55, 31), (67, 15), (79, 20)], [(54, 34), (42, 46), (49, 56)],
        [(50, 58), (45, 100)], [(50, 58), (55, 100)],
        extra=arc(40, 40, 22, 250, 310), label="옆구리 스트레칭"),
    man((46, 16), [(46, 24), (46, 58)], [(46, 32), (36, 46), (38, 57)], [(46, 32), (56, 46), (54, 57)],
        [(46, 58), (43, 100)], [(46, 58), (58, 76), (64, 92), (70, 91)],
        extra=arc(68, 92, 11, 20, 320), label="발목 돌리기"),
    man((50, 12), [(50, 20), (50, 54)], [(50, 28), (40, 42), (40, 53)], [(50, 28), (60, 42), (60, 53)],
        [(50, 54), (46, 93), (40, 100)], [(50, 54), (54, 93), (60, 100)],
        extra=arrow(76, 96, 76, 80) + pl([(42, 98), (48, 93)], ACC, 2) + pl([(58, 98), (52, 93)], ACC, 2), label="뒤꿈치 들기"),
    man((48, 16), [(48, 24), (48, 58)], [(48, 32), (38, 42), (34, 32)], [(48, 32), (58, 44), (56, 55)],
        [(48, 58), (46, 100)], [(48, 58), (64, 58), (64, 78)],
        extra=arrow(76, 72, 76, 56), label="무릎 들어 올리기"),
    man((54, 30), [(51, 38), (38, 64)], [(50, 41), (74, 43)], [(38, 64), (60, 70), (55, 100)],
        extra=arrow(24, 52, 24, 68) + pl([(26, 74), (26, 100), (16, 100)], MUT, 1.5, "3 3"), label="스쿼트"),
    man((50, 16), [(50, 24), (50, 58)], [(50, 32), (39, 44), (42, 56)], [(50, 32), (61, 44), (67, 52)],
        [(50, 58), (43, 78), (41, 97)], [(50, 58), (59, 78), (59, 97)], label="가볍게 제자리 걷기"),
    man((50, 16), [(50, 24), (50, 58)], [(50, 32), (36, 44), (30, 56)], [(50, 32), (64, 44), (70, 56)],
        [(50, 58), (45, 100)], [(50, 58), (55, 100)],
        extra=pl([(76, 26), (80, 22), (84, 26), (88, 22)], ACC, 2) + pl([(76, 34), (80, 30), (84, 34), (88, 30)], ACC, 2), label="호흡 정리"),
]

# ------------------------------------------------------------------ March: prescribed stretches and the measuring pose
BUTTERFLY = man((50, 26), [(50, 34), (50, 74)], [(50, 74), (24, 82), (50, 92)], [(50, 74), (76, 82), (50, 92)],
                [(50, 42), (38, 60), (34, 76)], [(50, 42), (62, 60), (66, 76)],
                extra=arrow(22, 70, 14, 78) + arrow(78, 70, 86, 78), label="나비 자세")
FORWARD_FOLD = man((70, 62), [(28, 90), (63, 70)], [(28, 90), (86, 90), (86, 78)], [(62, 72), (82, 80)],
                   extra=rect(88, 74, 7, 16, TINT, INK, 1, 2) + arc(34, 70, 20, 205, 290), label="체전굴")
COBRA = man((80, 50), [(50, 96), (73, 62)], [(14, 96), (50, 96)], [(72, 64), (76, 96)],
            extra=arc(52, 80, 16, 250, 320), label="코브라 자세")
STAND_FOLD = man((66, 80), [(40, 54), (60, 68)], [(40, 97), (40, 54)], [(59, 70), (64, 88)],
                 extra=pl([(76, 88), (76, 100)], ACC, 2) + pl([(72, 88), (80, 88)], ACC, 2) + pl([(72, 100), (80, 100)], ACC, 2)
                 + text(88, 97, "cm", 8, ACC), label="스탠딩 포워드 벤드 측정")


# ------------------------------------------------------------------ diagrams
def vessel():
    """A relaxed vessel and a constricted one: same wall, narrower channel, higher pressure."""
    def tube(y, gap, cap):
        return (rect(20, y, 150, 34, TINT, INK, 17, 2) + rect(30, y + 17 - gap / 2, 130, gap, WHITE, "none", gap / 2)
                + "".join(dot(42 + i * 22, y + 17, 2.6, ACC) for i in range(6 if gap > 14 else 4))
                + text(196, y + 14, cap[0], 10, INK, "start", 500) + text(196, y + 27, cap[1], 9, MUT, "start"))
    return svg(300, 110, tube(10, 20, ("평소", "혈관이 넓은 상태")) + tube(64, 9, ("추운 날", "혈관 수축 · 혈압 상승"))
               + arrow(184, 92, 184, 76), "평소의 혈관과 추운 날 수축한 혈관 비교")


def sit_to_move():
    seat = (rect(20, 64, 32, 4, INK) + pl([(25, 68), (25, 96)]) + pl([(49, 68), (49, 96)]) + pl([(21, 64), (21, 38)])
            + person((38, 24), [(38, 36), (38, 58)], [[(38, 59), (62, 59), (62, 93)], [(38, 42), (54, 50), (68, 47)]], 6.2, 9, 6.4)
            + rect(64, 49, 34, 4, INK) + pl([(94, 53), (94, 96)]))
    walk = person((236, 22), [(236, 34), (236, 62)], [[(236, 40), (225, 52), (229, 62)], [(236, 40), (247, 52), (253, 45)],
                                                   [(236, 63), (228, 80), (227, 93)], [(236, 63), (248, 78), (245, 93)]], 6.2, 9, 6.4)
    clock = ring(150, 46, 15, MUT, 1.5) + pl([(150, 46), (150, 37)], MUT, 1.5) + pl([(150, 46), (157, 50)], MUT, 1.5)
    return svg(300, 110, pl([(10, 97), (290, 97)], MUT, 1.5) + seat + walk + clock + arrow(118, 78, 196, 78)
               + text(157, 73, "틈틈이 일어나기", 9, ACC, "middle", 500), "오래 앉아 있다가 틈틈이 일어나 움직이는 모습")


def week_150():
    days, body = "월화수목금토일", ""
    for i, d in enumerate(days):
        x, on = 28 + i * 41, i < 5
        body += ring(x, 40, 15, INK if on else MUT, 2, INK if on else "none") + text(x, 44, "30" if on else "", 10, WHITE, "middle", 500) + text(x, 74, d, 10, INK if on else MUT)
    return svg(300, 100, body + text(150, 94, "하루 30분 × 주 5일 = 150분", 10, ACC, "middle", 500), "하루 30분씩 주 5일이면 150분")


def tips3():
    walk = person((30, 20), [(30, 31), (30, 50)], [[(30, 35), (21, 46)], [(30, 35), (39, 44)], [(30, 51), (24, 70)], [(30, 51), (38, 68)]], 5.6, 8, 5.6)
    stairs = pl([(118, 70), (132, 70), (132, 58), (146, 58), (146, 46), (160, 46), (160, 34), (174, 34)]) + arrow(126, 46, 150, 24)
    mill = (rect(232, 62, 52, 5, INK) + pl([(238, 67), (238, 72)]) + pl([(278, 67), (278, 72)]) + pl([(276, 62), (282, 34), (270, 34)])
            + person((254, 20), [(254, 31), (254, 48)], [[(254, 36), (268, 35)], [(254, 49), (247, 60)], [(254, 49), (262, 60)]], 5.6, 8, 5.6))
    cap = text(30, 92, "점심 후 10분", 9.5) + text(146, 92, "계단 이용", 9.5) + text(258, 92, "주 3회 유산소", 9.5)
    return svg(300, 100, walk + stairs + mill + cap, "점심 후 10분 걷기, 계단 이용하기, 주 3회 유산소 운동")


def track(goal, unit, marks):
    body = pl([(20, 44), (280, 44)], TINT, 10) + pl([(20, 44), (280, 44)], INK, 1.5, "2 6")
    for v in marks:
        x = 20 + 260 * v / goal
        body += dot(x, 44, 6, INK if v == goal else WHITE) + ring(x, 44, 6, INK, 2) + text(x, 70, f"{v}{unit}", 10, INK if v == goal else MUT, "middle", 500 if v == goal else 400)
    body += pl([(280, 30), (280, 10), (296, 15), (280, 21)], ACC, 2) + text(20, 26, "START", 8, MUT, "start")
    return svg(300, 80, body, f"{goal}{unit}까지의 진행 구간")


def treadmill_screen():
    return svg(300, 120, rect(60, 8, 180, 96, INK, "none", 8) + rect(70, 18, 160, 76, WHITE, "none", 4)
               + text(84, 36, "2027.01.12", 10, MUT, "start") + text(150, 68, "5.20", 30, INK, "middle", 500) + text(196, 68, "km", 11, MUT, "start")
               + text(84, 86, "TIME 32:10", 8, MUT, "start") + text(216, 86, "CAL 310", 8, MUT, "end")
               + ring(84, 32, 26, ACC, 1.5).replace('r="26"', 'r="0"') + rect(76, 24, 62, 17, "none", ACC, 3, 1.5) + rect(112, 44, 106, 32, "none", ACC, 3, 1.5)
               + text(150, 116, "날짜와 거리가 보이도록 촬영합니다", 9.5, ACC, "middle", 500), "트레드밀 종료 화면에서 날짜와 거리가 보이게 촬영하는 예시")


def apple_shape(x, y, s=1.0, half=False):
    p = (f'<path d="M{x} {y - 10 * s} c{-7 * s} {-6 * s} {-20 * s} {-3 * s} {-20 * s} {11 * s} c0 {12 * s} {9 * s} {24 * s} {20 * s} {20 * s}'
         + ("z" if half else f' c{11 * s} {4 * s} {20 * s} {-8 * s} {20 * s} {-20 * s} c0 {-14 * s} {-13 * s} {-17 * s} {-20 * s} {-11 * s} z') + f'" fill="{TINT}" stroke="{INK}" stroke-width="1.5"/>')
    return p + pl([(x, y - 10 * s), (x + 3 * s, y - 19 * s)], INK, 2)


def fruit_equation():
    drop = f'<path d="M124 22 c-10 14 -12 20 -12 26 a12 12 0 0 0 24 0 c0 -6 -2 -12 -12 -26 z" fill="{TINT}" stroke="{INK}" stroke-width="1.5"/>'
    cube = rect(180, 30, 26, 26, TINT, INK, 3, 2) + pl([(180, 38), (206, 38)], INK, 1.2) + pl([(188, 30), (188, 56)], INK, 1.2)
    store = ring(264, 43, 17, INK, 2, TINT) + text(264, 47, "체지방", 8.5, INK, "middle", 500)
    return svg(300, 100, apple_shape(50, 44, 1.05) + text(86, 48, "=", 16, MUT) + drop + text(155, 48, "+", 16, MUT) + cube + arrow(216, 43, 240, 43)
               + store + text(50, 88, "과일", 10) + text(124, 88, "수분", 10) + text(193, 88, "당류", 10) + text(264, 88, "남으면 저장", 9.5, ACC, "middle", 500),
               "과일은 수분과 당류로 이루어져 있고 남는 에너지는 체지방으로 저장됩니다")


def portion():
    mandarin = ring(132, 44, 15, INK, 2, TINT) + pl([(132, 30), (135, 24)], INK, 2) + dot(132, 44, 1.6, MUT)
    plate = lambda x: ring(x, 44, 17, INK, 2, WHITE) + ring(x, 44, 10, MUT, 1.2)
    return svg(300, 100, apple_shape(52, 46, 0.9, half=True) + text(92, 49, "또는", 9, MUT) + mandarin + pl([(166, 16), (166, 78)], MUT, 1, "2 4")
               + plate(212) + plate(256) + text(92, 90, "1회 약 100g", 10, INK, "middle", 500) + text(234, 90, "하루 2회 이내", 10, ACC, "middle", 500),
               "사과 반 개 또는 귤 한 개가 1회 분량이며 하루 2회 이내로 먹습니다")


def after_workout():
    bell = pl([(30, 36), (30, 56)], INK, 2.6) + pl([(40, 30), (40, 62)], INK, 2.6) + pl([(40, 46), (84, 46)]) + pl([(84, 30), (84, 62)], INK, 2.6) + pl([(94, 36), (94, 56)], INK, 2.6)
    return svg(300, 100, bell + arrow(118, 46, 168, 46) + apple_shape(226, 48, 1.05) + text(62, 90, "운동 직후", 10) + text(226, 90, "과일 먹기 좋은 때", 10, ACC, "middle", 500)
               + text(143, 38, "30분 안에", 8.5, MUT), "운동 직후가 과일을 먹기 가장 좋은 때입니다")


def inbody():
    bar = lambda x, h, c: rect(x, 76 - h, 34, h, c, "none", 2)
    return svg(300, 100, pl([(40, 76), (260, 76)], MUT, 1.5) + bar(74, 50, MUT) + bar(192, 34, INK) + text(91, 20, "시작", 10) + text(209, 36, "최종", 10)
               + arrow(120, 40, 180, 54) + text(150, 34, "−2kg", 12, ACC, "middle", 500) + text(91, 92, "첫 측정", 9.5, MUT) + text(209, 92, "마지막 측정", 9.5, MUT),
               "시작 측정과 최종 측정의 체지방량을 비교합니다")


def rom():
    def fan(cx, a, cap):
        s = pl([(cx, 74), (cx, 30)], MUT, 1.5, "3 3") + arc(cx, 74, 30, -90, -90 + a, ACC, 2)
        x2, y2 = cx + 44 * math.cos(math.radians(-90 + a)), 74 + 44 * math.sin(math.radians(-90 + a))
        return s + pl([(cx, 74), (round(x2, 1), round(y2, 1))], INK, 3) + dot(cx, 74, 4.5) + text(cx + 14, 96, cap, 10, INK, "middle", 500)
    return svg(300, 104, fan(70, 40, "가동범위가 좁을 때") + fan(196, 105, "가동범위가 넓을 때"), "관절이 움직일 수 있는 범위의 비교")


def checks8():
    body = ""
    for i in range(8):
        x = 30 + i * 34.5
        body += ring(x, 34, 12, INK, 2, INK if i < 3 else "none") + (pl([(x - 5, 34), (x - 1, 38), (x + 6, 30)], WHITE, 2) if i < 3 else text(x, 38, str(i + 1), 9, MUT))
    return svg(300, 70, body + text(150, 64, "실천한 날마다 체크, 한 달에 8번", 10, ACC, "middle", 500), "한 달에 8번 실천을 체크합니다")


def gx_week(tue="서킷", thu="폼롤러"):
    body = ""
    for i, d in enumerate("월화수목금"):
        x, on = 16 + i * 55, d in "화목"
        body += rect(x, 14, 48, 62, INK if on else TINT, "none", 3) + text(x + 24, 34, d, 11, WHITE if on else MUT, "middle", 500)
        if on:
            body += text(x + 24, 52, "12:10", 9.5, WHITE) + text(x + 24, 66, tue if d == "화" else thu, 9, WHITE)
    return svg(300, 90, body, "GX 수업은 화요일과 목요일 12시 10분에 있습니다")


def hours_bar():
    x = lambda t: round(20 + 260 * (t - 6) / 17, 1)
    body = pl([(20, 40), (280, 40)], TINT, 14) + pl([(x(6.5), 40), (x(22), 40)], INK, 14)
    for a, b in ((10, 11), (15, 16)):
        body += pl([(x(a), 40), (x(b), 40)], WHITE, 14) + pl([(x(a), 40), (x(b), 40)], ACC, 14, "2 4").replace('stroke-linecap', 'x')
    for t, lab in ((6.5, "06:30"), (10, "10"), (11, "11"), (15, "15"), (16, "16"), (22, "22:00")):
        body += pl([(x(t), 52), (x(t), 57)], MUT, 1.2) + text(x(t), 69, lab, 9, MUT)
    return svg(300, 84, body + text(150, 22, "운영 06:30 – 22:00 · 정리 시간 10–11시, 15–16시", 9.5, INK, "middle", 500), "평일 운영 시간과 정리 시간")


def pt_benefits():
    shirt = f'<path d="M36 26 l10 -6 q8 6 16 0 l10 6 l-7 10 l-5 -3 v30 h-20 v-30 l-5 3 z" fill="{TINT}" stroke="{INK}" stroke-width="1.5"/>'
    card = rect(122, 28, 56, 36, TINT, INK, 4, 2) + pl([(122, 40), (178, 40)], INK, 2) + pl([(130, 54), (150, 54)], MUT, 2)
    plus = ring(244, 46, 20, INK, 2, TINT) + pl([(244, 36), (244, 56)], ACC, 2.5) + pl([(234, 46), (254, 46)], ACC, 2.5)
    return svg(300, 100, shirt + card + plus + text(54, 90, "운동복 제공", 10) + text(150, 90, "회원권 증정", 10) + text(244, 90, "추가 세션", 10), "운동복 제공, 회원권 증정, 추가 세션")


def podium():
    return svg(300, 100, rect(110, 34, 80, 48, INK, "none", 2) + rect(30, 50, 80, 32, MUT, "none", 2) + rect(190, 60, 80, 22, TINT, "none", 2)
               + text(150, 62, "1", 18, WHITE, "middle", 500) + text(70, 72, "2", 15, WHITE, "middle", 500) + text(230, 76, "3", 13, INK, "middle", 500)
               + pl([(142, 22), (150, 12), (158, 22)], ACC, 2) + pl([(150, 12), (150, 26)], ACC, 2), "시상대")


_n = [0]


def fig(svg_html, caption=""):
    """A plate: the drawing in a hairline frame, numbered like a figure in a printed journal."""
    _n[0] += 1
    cap = f'<figcaption><i>Fig. {_n[0]:02d}</i>{caption}</figcaption>'
    return f'<figure class="art">{svg_html}{cap}</figure>'


def fig_row(items):
    """items: [(svg, title, text)] shown side by side, stacking on narrow screens."""
    cells = "".join(f'<div>{s}<b>{t}</b><span>{d}</span></div>' for s, t, d in items)
    return f'<div class="art-row n{len(items)}">{cells}</div>'
