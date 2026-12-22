#!/usr/bin/env python3
"""Builds assets/cards/*.svg for the profile README.   pip install fonttools brotli && python3 tools/make_cards.py

Same card as the Chatrphol-Chula-Coursework profile: a 16:9 picture plus a coloured footer.
The picture is either tools/covers/<name>.jpg or one of the drawings below. Text becomes
outlines, because GitHub does not load fonts inside README images.
"""
import base64, math, pathlib
from html import escape
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/cards"
W, PH, H = 760, 428, 556   # shown about 270 px wide, three to a row, so the footer text is large
FONTS = {}
for w in (500, 700, 800):
    f = TTFont(ROOT / f"tools/fonts/manrope-latin-{w}-normal.woff2")
    FONTS[w] = (f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)

def width(s, size, w=700):
    gs, cm, u = FONTS[w]
    return sum(gs[cm[ord(c)]].width for c in s) * size / u

def T(x, y, s, size, fill, w=700, a="start"):
    gs, cm, u = FONTS[w]
    k = size / u
    x -= {"start": 0, "middle": .5, "end": 1}[a] * width(s, size, w)
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = gs[cm[ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

def R(x, y, w, h, fill, r=0, st="none", sw=0, ex=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}" stroke="{st}" stroke-width="{sw}" {ex}/>'
def C(x, y, r, fill, st="none", sw=0):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>'
def P(d, st="none", sw=0, fill="none", ex=""):
    return f'<path d="{d}" fill="{fill}" stroke="{st}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {ex}/>'
def L(x1, y1, x2, y2, st, sw=3, ex=""):
    return P(f"M{x1:g} {y1:g}L{x2:g} {y2:g}", st, sw, ex=ex)

# Drawings fill about x 440-730, y 50-380. k=ink, a/b=accents, s=soft tint.
# python, essentials and pipeline are the coursework cards' drawings, so a TA card matches its course card.
def python(k, a, b, s):
    o = R(440, 84, 286, 250, k, 16) + "".join(C(464 + i * 20, 108, 6, c) for i, c in enumerate((b, a, s)))
    for i, (ind, parts) in enumerate([(0, [(44, a), (96, s)]), (1, [(30, b), (70, s), (40, a)]), (2, [(110, s)]),
                                      (2, [(54, b), (66, s)]), (1, [(58, a), (44, s)]), (0, [(80, b), (60, s)])]):
        x = 484 + ind * 24
        o += T(456, 151 + i * 29, str(i + 1), 14, s, 500)
        for w, c in parts:
            o += R(x, 140 + i * 29, w, 13, c, 6); x += w + 9
    return o + R(590, 312, 136, 58, b, 14) + T(658, 349, ">>> TA", 24, k, 800, "middle")

def essentials(k, a, b, s):
    o = R(440, 66, 200, 150, "#fff", 14, k, 4)
    for r in range(4):
        for c in range(6):
            v = "010011100110010101101001"[r * 6 + c]
            o += T(464 + c * 30, 104 + r * 32, v, 23, a if v == "1" else "#B9AFA6", 800, "middle")
    o += R(510, 190, 216, 150, k, 14) + C(532, 210, 5, a) + C(548, 210, 5, b) + C(564, 210, 5, s)
    o += R(520, 226, 196, 104, "#fff", 8) + R(534, 240, 70, 76, s, 6)
    o += R(616, 242, 84, 12, a, 6) + R(616, 264, 62, 10, "#D8CFC6", 5) + R(616, 284, 74, 10, "#D8CFC6", 5) + R(616, 303, 44, 14, b, 7)
    return o + P("M556 262l-12 16l12 16M582 262l12 16l-12 16", k, 5)

def grader(k, a, b, s):
    # A grader result sheet: test cases passing, one failing, and the score.
    o = R(440, 66, 286, 270, "#fff", 18, k, 4) + R(440, 66, 286, 52, k, 18) + R(440, 100, 286, 18, k)
    o += T(464, 100, "GRADER", 22, "#fff", 800) + R(640, 80, 66, 24, a, 12) + T(673, 98, "Py", 17, k, 800, "middle")
    for i, ok in enumerate((1, 1, 0, 1, 1)):
        y = 146 + i * 38
        o += T(464, y + 6, f"#{i + 1}", 17, k, 700) + R(504, y - 6, 120 - (i * 17) % 50, 12, s, 6)
        o += C(690, y, 13, a if ok else b)
        o += P(f"M684 {y}l5 5l9 -10", "#fff", 4) if ok else P(f"M685 {y - 5}l10 10M695 {y - 5}l-10 10", "#fff", 4)
    return o + R(574, 312, 152, 58, b, 14) + T(650, 350, "80 / 100", 24, "#fff", 800, "middle")

def pipeline(k, a, b, s):
    o = ""
    for y, c in ((92, a), (182, b), (272, s)):
        o += P(f"M440 {y}V{y + 44}A34 11 0 0 0 508 {y + 44}V{y}", k, 4, c) + f'<ellipse cx="474" cy="{y}" rx="34" ry="11" fill="#fff" stroke="{k}" stroke-width="4"/>'
        o += P(f"M514 {y + 22}C540 {y + 22} 530 204 556 204", k, 4)
    o += P("M590 160L628 182V226L590 248L552 226V182Z", k, 4, b) + P("M594 176L574 208H590L584 232L606 200H590Z", fill="#fff") + L(628, 204, 648, 204, k, 4)
    o += R(650, 110, 78, 188, "#fff", 12, k, 4) + "".join(R(662 + i * 19, 280 - h, 14, h, c, 3) for i, (h, c) in enumerate(((34, s), (58, b), (84, a))))
    return o + P("M664 174L682 156L696 164L716 134", k, 4)

def dept_icon(d, x, y, c, bg):
    """A ~30 px icon for one Intania department, centred on (x, y)."""
    f = lambda d_: P(d_, fill=c)
    s = lambda d_, w=3: P(d_, c, w)
    return {
     "CP": R(x - 14, y - 12, 28, 19, "none", 3, c, 3) + s(f"M{x} {y + 7}V{y + 12}M{x - 8} {y + 13}H{x + 8}"),
     "EE": f(f"M{x + 3} {y - 15}L{x - 9} {y + 2}H{x - 1}L{x - 4} {y + 15}L{x + 9} {y - 3}H{x + 1}Z"),
     "IE": f(f"M{x - 14} {y + 12}V{y - 2}L{x - 6} {y + 3}V{y - 2}L{x + 2} {y + 3}V{y - 13}H{x + 9}V{y + 12}Z"),
     "ME": C(x, y, 11, "none", c, 6).replace("/>", ' stroke-dasharray="4.3 4.3"/>') + C(x, y, 8, c) + C(x, y, 3.5, bg),
     "CE": P(f"M{x - 11} {y + 5}A11 11 0 0 1 {x + 11} {y + 5}Z", fill=c) + R(x - 15, y + 5, 30, 5, c, 2) + R(x - 2, y - 7, 4, 8, bg, 1),
     "CHE": s(f"M{x - 4} {y - 13}V{y - 4}L{x - 12} {y + 12}H{x + 12}L{x + 4} {y - 4}V{y - 13}M{x - 7} {y - 13}H{x + 7}") + f(f"M{x - 8} {y + 4}L{x - 12} {y + 12}H{x + 12}L{x + 8} {y + 4}Z"),
     "ENV": s(f"M{x} {y + 14}V{y - 2}") + f(f"M{x} {y - 2}C{x - 2} {y - 12} {x - 12} {y - 13} {x - 14} {y - 10}C{x - 13} {y - 2} {x - 5} {y + 1} {x} {y - 2}Z")
            + f(f"M{x} {y + 3}C{x + 2} {y - 7} {x + 11} {y - 9} {x + 14} {y - 6}C{x + 13} {y + 2} {x + 5} {y + 6} {x} {y + 3}Z"),
     "SV": C(x - 3, y - 3, 8, "none", c, 3.5) + s(f"M{x + 3} {y + 3}L{x + 12} {y + 12}", 5),
     "PE": f(f"M{x} {y - 15}C{x + 7} {y - 4} {x + 11} {y + 1} {x + 11} {y + 4}A11 11 0 0 1 {x - 11} {y + 4}C{x - 11} {y + 1} {x - 7} {y - 4} {x} {y - 15}Z"),
     "AE": R(x - 15, y - 2, 30, 11, c, 4) + f(f"M{x - 9} {y - 1}L{x - 5} {y - 10}H{x + 5}L{x + 9} {y - 1}Z") + C(x - 8, y + 10, 4.5, c, bg, 2) + C(x + 8, y + 10, 4.5, c, bg, 2),
     "MT": f(f"M{x - 14} {y + 12}L{x - 11} {y + 3}H{x - 2}L{x + 1} {y + 12}ZM{x - 1} {y + 12}L{x + 2} {y + 3}H{x + 11}L{x + 14} {y + 12}ZM{x - 7} {y + 1}L{x - 4} {y - 8}H{x + 5}L{x + 8} {y + 1}Z"),
     "NT": "".join(f'<ellipse cx="{x}" cy="{y}" rx="15" ry="5.5" fill="none" stroke="{c}" stroke-width="2.5" transform="rotate({r} {x} {y})"/>' for r in (0, 60, 120)) + C(x, y, 3.5, c),
     "GE": f(f"M{x - 15} {y + 12}L{x - 5} {y - 7}L{x} {y}L{x + 5} {y - 4}L{x + 15} {y + 12}Z") + P(f"M{x - 8} {y - 1}L{x - 5} {y - 7}L{x - 2} {y - 3}", bg, 2),
    }[d]

def departments(k, a, b, s):
    # The 13 Intania departments as icon tiles, five over four over four; CP is the dream pick.
    rows = (("CP", "EE", "IE", "ME", "CE"), ("CHE", "ENV", "SV", "PE"), ("AE", "MT", "NT", "GE"))
    o = ""
    for r, row in enumerate(rows):
        x0 = 434 + (31 if r else 0)
        for i, d in enumerate(row):
            x, y = x0 + i * 62, 74 + r * 74
            hit = d == "CP"
            o += R(x, y, 56, 64, a if hit else "#fff", 12, "none" if hit else s, 0 if hit else 3)
            o += dept_icon(d, x + 28, y + 25, "#fff" if hit else k, a if hit else "#fff")
            o += T(x + 28, y + 57, d, 13, "#fff" if hit else k, 800, "middle")
    pin = P("M0 0C-9 -17 -25 -28 -25 -46A25 25 0 1 1 25 -46C25 -28 9 -17 0 0Z", "#fff", 3, b) + C(0, -46, 9, "#fff")
    o += f'<g transform="translate(462 82) scale(.62)">{pin}</g>'
    heart = lambda x, y: P(f"M{x} {y + 9}L{x - 10} {y - 1}A5.5 5.5 0 0 1 {x} {y - 8}A5.5 5.5 0 0 1 {x + 10} {y - 1}Z", fill=b)
    return o + R(470, 314, 236, 54, k, 27) + heart(500, 342) + T(522, 350, "MY DREAM · CP", 22, "#fff", 800)

D = lambda *x: x
# name: (footer line 1, footer line 2, footer colour, alt, cover file OR drawing spec)
# drawing spec: (fn, background, ink, accent a, accent b, soft, label, title lines, subtitle)
CARDS = {
 # Teaching
 "ta-2110101": ("TA · 2110101 · AY2025", "Survey Eng. Section 10 and general sections", "#28527A", "Teaching assistant, 2110101 Computer Programming",
   D(python, "#EEF4FA", "#1F3B57", "#4B8BBE", "#FFD04A", "#C9DCEB", "TEACHING ASSISTANT · 2110101", ["COMPUTER", "PROGRAMMING"], "Python · Grader · Q&A")),
 "ta-2110221": ("TA · 2110221 · AY2025 S2", "Grading, Q&A and coding help", "#A64B1D", "Teaching assistant, 2110221 Computer Engineering Essentials",
   D(essentials, "#FFF3EA", "#4A2413", "#E2703A", "#F2B35E", "#FBD9C2", "TEACHING ASSISTANT · 2110221", ["COMPUTER", "ENGINEERING", "ESSENTIALS"], "Data · CPU · Web · ML")),
 "ta-2190101": ("TA · 2190101 · AY2025", "Computer Programming for ISE students", "#22604F", "Teaching assistant, 2190101 Computer Programming (ISE)",
   D(grader, "#EDF7F2", "#173F34", "#3FA37F", "#E8724C", "#CDE8DC", "TEACHING ASSISTANT · 2190101", ["COMPUTER", "PROGRAMMING", "(ISE)"], "Python · Grader · International")),
 "ta-2100202": ("TA · 2100202 · AY2026 S2", "Planned, for non-CP students", "#6B3A8C", "Teaching assistant (planned), 2100202 Introduction to Big Data",
   D(pipeline, "#F6F0FB", "#33204A", "#9B6BD0", "#F3A33C", "#8CC5BF", "TEACHING ASSISTANT · 2100202", ["INTRODUCTION", "TO BIG DATA"], "Planned · AY2026 Semester 2")),
 # Personal projects
 "project-lendrisk": ("LendRisk · Credit Risk Modeling", "589k loans, scorecard, Streamlit app", "#2C5A4B", "LendRisk, credit risk modeling on Lending Club loan data", "lendrisk"),
 "project-intania-calc": ("Intania Dept. Calculator · 2025", "Streamlit app in pure Python, 1,500+ views", "#8E1B1B", "Intania Department Calculator 2025", "intania-calc"),
 # AI-assisted side projects
 "side-dream-dept": ("Find Your Dream Department", "Department guide for Intania freshmen", "#C2514E", "Find Your Dream Department",
   D(departments, "#FDF0EE", "#6E2422", "#D9605A", "#F2A541", "#F3D2CE", "WEB APP · INTANIA", ["FIND YOUR", "DREAM", "DEPARTMENT"], "13 departments · Freshmen")),
 "side-grad-checklist": ("CP Graduation Roadmap · 2566", "Prerequisite map, credits and GPAX", "#7A2E45", "CompEngChula Graduation Roadmap, curriculum 2566", "grad-checklist"),
 # Clubs and student organisations
 "exp-cu-blockchain": ("CU Blockchain · Tech Team 2026", "AI apps and data pipelines for the club", "#7A1622", "Technology Team, CU Blockchain Society 2026", "cu-blockchain"),
 "exp-stage-play": ("Intania Stage Play Club · 2026", "Lighting, props and backstage coordination", "#3B3355", "Intania Stage Play Club", "stage-play"),
 "exp-spanisit": ("Spanisit68 · Statistics Affairs", "Secretary, data cleaning in Sheets and Colab", "#A8406F", "Student Council of Chulalongkorn University, Spanisit68", "spanisit"),
 "exp-sgcu": ("SGCU68 · Wellness Practitioner", "Wellness policy and graphics for SGCU", "#B23A48", "Student Government of Chulalongkorn University, SGCU68", "sgcu"),
 "exp-cuee-camp": ("CUEE Camp III · Front-end Dev", "Camp website, HTML, Bootstrap, JS", "#56663F", "CUEE Camp III website, front-end developer", "cuee-camp"),
 # Competitions
 "comp-agriguard": ("AgriGuard · CU LegalTech Year 8", "Pre-harvest fruit deals, AI contracts", "#2F6B3A", "AgriGuard, team ReLaw's prototype for Chula LegalTech Year 8", "agriguard"),
 "comp-gci": ("GCI World 2026 · DS & AI", "Data science and ML program, in progress", "#3A4A63", "GCI World 2026, data science and AI program", "gci"),
 "comp-aihack": ("AIHack Financial · 2025 and 2026", "Debtor prediction with Random Forest", "#A3263A", "AIHack Thailand 2025 certificate of participation", "aihack"),
}
LINKED = {  # cards that open something get the arrow
 "ta-2110101", "ta-2110221", "project-lendrisk", "project-intania-calc", "exp-spanisit", "exp-cuee-camp", "comp-agriguard", "side-dream-dept", "side-grad-checklist",
}

def picture(pic):
    if isinstance(pic, str):
        b = base64.b64encode((ROOT / f"tools/covers/{pic}.jpg").read_bytes()).decode()
        return f'<image width="{W}" height="{PH}" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{b}"/>'
    fn, bg, k, a, b, s, label, lines, tag = pic
    size = min(52, *(385 / width(l, 1, 800) for l in lines))
    lh = size * 1.14
    y = 214 - (len(lines) * lh) / 2 + size * .8
    art = R(0, 0, W, PH, bg) + T(34, y - size * .8 - 24, label, 24, k, 700)
    art += "".join(T(34, y + i * lh, l, size, k, 800) for i, l in enumerate(lines))
    return art + T(34, y + (len(lines) - 1) * lh + 48, tag, 28, k, 500) + fn(k, a, b, s)

def build(name, head, sub, foot, alt, pic):
    assert width(head, 40, 800) < 640 and width(sub, 30, 500) < 640, name
    if not isinstance(pic, str):
        assert width(pic[6], 24, 700) < 400 and width(pic[8], 28, 500) < 400, name
    arrow = P("M690 510L726 474M696 474H726V504", "#FFFFFF", 5) if name in LINKED else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img"><title>{escape(alt)}</title>'
           f'<clipPath id="c"><rect width="{W}" height="{H}" rx="24"/></clipPath><g clip-path="url(#c)">{R(0, 0, W, H, foot)}{picture(pic)}{R(0, PH, W, H - PH, foot)}'
           + T(32, 482, head, 40, "#FFFFFF", 800) + T(32, 528, sub, 30, "#FFFFFF", 500)
           + arrow + f'</g>{R(1.5, 1.5, W - 3, H - 3, "none", 23, foot, 3)}</svg>')
    (OUT / f"{name}.svg").write_text(svg)

# Buttons: a short wide banner that links out. name: (small label, title, address, colour, accent, alt, icon)
BW, BH = 760, 190

def browser_icon(c, a):
    return (R(36, 40, 140, 110, "#fff", 16) + R(36, 40, 140, 30, a, 16) + R(36, 58, 140, 12, a)
            + C(54, 55, 5, "#fff") + C(70, 55, 5, "#fff") + C(86, 55, 5, "#fff")
            + R(52, 84, 58, 50, c, 8, ex='fill-opacity=".25"') + R(120, 86, 42, 10, c, 5) + R(120, 104, 32, 10, "#D9D2E6", 5) + R(120, 122, 38, 10, "#D9D2E6", 5))

def cards_icon(c, a):
    # Three stacked course cards; the front one has the coloured footer.
    o = ""
    for dx, dy, foot in ((64, 30, "#8E9AC9"), (50, 44, "#B7C0E3"), (36, 58, a)):
        o += R(dx, dy, 132, 96, "#fff", 14) + P(f"M{dx} {dy + 66}H{dx + 132}V{dy + 82}Q{dx + 132} {dy + 96} {dx + 118} {dy + 96}H{dx + 14}Q{dx} {dy + 96} {dx} {dy + 82}Z", fill=foot)
    return o + R(52, 74, 70, 12, c, 6, ex='fill-opacity=".25"') + R(52, 94, 96, 10, c, 5, ex='fill-opacity=".15"')

BUTTONS = {
 "btn-portfolio": ("VISIT MY", "Web Portfolio", "chatrphol-nine-portfolio.vercel.app", "#2E2142", "#BC97DD", "Visit my web portfolio", browser_icon),
 "btn-coursework": ("BROWSE MY", "Chula Coursework", "Every course and project, one card each", "#1B2450", "#F5AE72", "Browse my Chula coursework", cards_icon),
}

def button(name, small, title, addr, c, a, alt, icon):
    assert width(title, 44, 800) < 470 and width(addr, 21, 500) < 470, name
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{BW}" height="{BH}" viewBox="0 0 {BW} {BH}" role="img"><title>{escape(alt)}</title>'
           + R(0, 0, BW, BH, c, 24) + icon(c, a)
           + T(212, 68, small, 19, a, 800) + T(212, 118, title, 44, "#FFFFFF", 800) + T(212, 152, addr, 21, "#D8D4E4", 500)
           + C(700, 95, 30, a) + P("M688 107L712 83M692 83H712V103", c, 4) + "</svg>")
    (OUT / f"{name}.svg").write_text(svg)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n, c in CARDS.items():
        build(n, *c)
    for n, b in BUTTONS.items():
        button(n, *b)
    print(len(CARDS), "cards,", len(BUTTONS), "buttons")
